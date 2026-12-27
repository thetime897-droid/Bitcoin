#!/usr/bin/env python3
"""Rendert Story-Orte (blender/worlds2.py) mit der Story-Kamera (blender/storycam.py): Orte bauen sich auf, Dinge passieren auf Wort-Ereignisse
(Dominos, Steine ziehen, Einsturz aus der Blender-Physik mit Zurückspulen), Bewegungsunschärfe nach Kamera-Tempo.

    python3 tools/storyrender.py WELT plan.json OUTDIR [--frames a:b] [--step n] [--at sek,sek,…]   (--at: Standbilder zu Videozeiten)
"""
import argparse
import json
import math
import re
from pathlib import Path

import cv2
import numpy as np

import worldrender as wr
import storycam as sc
import kino

CTX = dict(ev={}, t0=0.0, phys=None, ruhe=1.0)
_ops, _lens = wr.op, wr.lens
wr.lc.LENS, wr.lc.SENS = sc.LENS, sc.SENS


def when(T):
    """Zeit in Sekunden seit Stationsbeginn: Zahl oder „ereignis+0.3“"""
    if not isinstance(T, str): return T
    m = re.match(r"[a-zA-Z_]\w*", T); return CTX["ev"][m[0]] + sum(float(x) for x in re.findall(r"[+-][\d.]+", T[m.end():])) - CTX["t0"]


def spr(u, k=7.5, w=12.0): return 0.0 if u <= 0 else 1 - math.exp(-k * u) * math.cos(w * u)
def bounce(u):
    if u <= 0: return 0.0
    if u < 0.62: return (u / 0.62) ** 2
    if u < 1: v = (u - 0.62) / 0.38; return 1 - 0.09 * 4 * v * (1 - v)
    return 1.0
def SC(x, y, z): return np.diag([max(x, 1e-4), max(y, 1e-4), max(z, 1e-4), 1.0])
def lerpT(v, k): return wr.T(np.array(v, float) * k)


def op(o, t):
    k = o[0]
    if k == "auf":           # Aufbau: Drehpunkt, Beginn, Art (z = wächst hoch, s = ploppt, f = fällt, u = von unten), Dauer/Höhe
        u = t - when(o[2]); art = o[3]
        if u <= 0: return SC(0, 0, 0)
        if art == "r": return wr.around(SC(1, 1, sc.sm(u / 0.45)), o[1])                      # Blatt fährt von unten hoch
        u *= CTX["ruhe"]
        if art == "z": s = spr(u); return wr.around(SC(min(1, 0.55 + u * 2.4), min(1, 0.55 + u * 2.4), s), o[1])
        if art == "s": return wr.around(SC(*[spr(u, 8, 13)] * 3), o[1])
        if art == "f": q = bounce(u / o[4]) if len(o) > 4 else bounce(u / 0.5); h = o[5] if len(o) > 5 else 9; return wr.T((0, 0, h * (1 - q)))
        if art == "u": return wr.T((0, 0, -o[4] * (1 - spr(u, 6, 8))))
    if k == "ab":            # verschwindet (schrumpft auf den Drehpunkt)
        u = (t - when(o[2])) / 0.22; s = 1 + 0.18 * math.sin(math.pi * min(1, max(0, u * 2))) if u < 0.5 else 1 - sc.sm((u - 0.5) * 2); return wr.around(SC(s, s, s), o[1])
    if k == "domino":        # Achse x durch Fußpunkt; fällt von der Kamera weg, liegt am Ende auf dem nächsten
        u = t - when(o[2]); d = o[4]
        if u <= 0: a = 0.0
        elif u < d: a = o[3] * (u / d) ** 2.3
        else: a = o[3] + (o[5] - o[3]) * (1 - math.exp(-(u - d) * 7) * math.cos((u - d) * 15))
        return wr.around(wr.Rot("x", -a), o[1])
    if k == "kipp":          # kippt zu Winkel (Achse) ab Ereignis, federt aus
        return wr.around(wr.Rot(o[1], o[3] * spr(t - when(o[4]), o[5] if len(o) > 5 else 4, 9)), o[2])
    if k == "weg": return lerpT(o[1], sc.sm((t - when(o[2])) / o[3]))
    if k == "bogen":         # fliegt im Bogen an seinen Platz: Startversatz, Höhe, Beginn, Dauer (vorher unsichtbar)
        u = (t - when(o[3])) / o[4]
        if u <= 0: return SC(0, 0, 0)
        u = min(1, u); return wr.T(np.array(o[1], float) * (1 - u) + np.array([0, 0, o[2] * 4 * u * (1 - u)]))
    if k == "hinher":        # raus zu Ereignis a, zurück zu Ereignis b
        return lerpT(o[1], sc.sm((t - when(o[2])) / o[3]) * (1 - sc.sm((t - when(o[4])) / o[5])))
    if k == "wackel":        # Turm schwankt: Fuß, Grundausschlag, Ausschlag im Fenster a…b, Tempo
        a, b = when(o[4]), when(o[5]); w = sc.sm((t - a) / 0.35) * (1 - sc.sm((t - b) / 0.8)); A = o[2] + o[3] * w; return wr.around(wr.Rot("y", A * math.sin(t * o[6])) @ wr.Rot("x", 0.4 * A * math.sin(t * o[6] * 0.7 + 1)), o[1])
    if k == "heb": return wr.T((0, 0, o[1] * sc.sm((t - when(o[2])) / o[3])))
    if k == "stempel":       # schlägt zu den Ereignissen nach unten
        z = 0.0
        for e in o[2]: u = t - when(e); z = max(z, math.sin(math.pi * min(1, max(0, (u + 0.12) / 0.34))) ** 2 if -0.12 < u < 0.22 else 0)
        return wr.T((0, 0, -o[1] * z))
    if k == "schein":        # Geldschein: Start, Tempo (vx, vy, vz), Beginn, Umlauf, Phase, Dreh
        u0 = t - when(o[3]) - o[5] * o[4]
        if u0 < 0: return SC(0, 0, 0)
        u = u0 % o[4]; p = np.array(o[1]) + np.array(o[2]) * (1 - math.exp(-1.5 * u)) / 1.5 + np.array([0.25 * math.sin(u * 5 + o[6]), 0, -1.15 * u * u if u < 1 else -1.15 - 1.5 * (u - 1)])
        if p[2] < 0.05: p[2] = 0.05
        s = min(1, u * 8) * min(1, (o[4] - u) * 5); return wr.T(p) @ wr.Rot("x", 70 * math.sin(u * 4 + o[6])) @ wr.Rot("z", 200 * u + o[6] * 50) @ SC(s, s, s)
    if k == "blas":          # Ballon bläht sich auf: Mitte, von, bis, Ereignis, Dauer
        s = o[2] + (o[3] - o[2]) * sc.sm((t - when(o[4])) / o[5]); s *= 1 + 0.02 * math.sin(t * 9); return wr.around(SC(s, s, s), o[1])
    if k == "spinab": return wr.around(wr.Rot(o[1], o[3] * max(0.0, t - when(o[4]))), o[2])
    if k == "blinkab": u = t - when(o[2]); return wr.around(SC(*[1 + (0.35 * math.sin(u * 22) if u > 0 else 0)] * 3), o[1])
    if k == "flug":          # Geschoss (Modell zeigt nach +x): Start, Weg, Bogenhöhe, Umlauf, Phase, ab
        t0 = when(o[6])
        if t < t0: return SC(0, 0, 0)
        u = (t / o[4] + o[5]) % 1; v = np.array(o[2], float); z = v[2] + o[3] * 4 * (1 - 2 * u); th = math.degrees(math.atan2(z, abs(v[0]))); s = min(1, u * 7) * min(1, (1 - u) * 7); p = np.array(o[1], float) + v * u + np.array([0, 0, o[3] * 4 * u * (1 - u)])
        return wr.T(p) @ (np.eye(4) if v[0] > 0 else wr.Rot("z", 180)) @ wr.Rot("y", th) @ SC(s, s, s)
    if k == "strom":         # Datenstrom: Start, Weg, Bogenhöhe, Umlauf, Phase, von, bis (Teile bleiben zur Kamera gedreht)
        a, b = when(o[6]), when(o[7]); q = (t - a) / o[4] + o[5]
        if t < a or q < 0 or t > b + (1 - q % 1) * o[4] * 0.6: return SC(0, 0, 0)
        u = q % 1; s = min(1, u * 6) * min(1, (1 - u) * 9); return wr.T(np.array(o[1], float) + np.array(o[2], float) * u + np.array([0, 0, o[3] * 4 * u * (1 - u)])) @ SC(s, s, s)
    if k == "staub":         # Staubwolke, einmalig: Ort, Weg, Beginn, Dauer, Größe
        u = (t - when(o[3])) / o[4]
        if not 0 < u < 1: return SC(0, 0, 0)
        s = o[5] * (1 - (1 - min(1, u / 0.45)) ** 3) * (1 - sc.sm((u - 0.4) / 0.6)); return wr.T(np.array(o[1], float) + np.array(o[2], float) * (1 - (1 - u) ** 2)) @ SC(s, s, s)
    if k == "splitter":      # Steinsplitter mit Schwerkraft: Ort, Tempo, Beginn, Drehung, Bodenhöhe; bleibt liegen
        u = t - when(o[3])
        if u < 0: return SC(0, 0, 0)
        g, v = 24.0, o[2]; te = (v[2] + math.sqrt(v[2] ** 2 + 2 * g * max(0.0, o[1][2] - o[5]))) / g; q = min(u, te); w = te + 0.25 * (1 - math.exp(-4 * max(0, u - te)))
        return wr.T((o[1][0] + v[0] * min(u, w), o[1][1] + v[1] * min(u, w), o[1][2] + v[2] * q - g * q * q / 2 + (0.12 * abs(math.sin((u - te) * 14)) * math.exp(-6 * (u - te)) if u > te else 0))) @ wr.Rot("x", o[4] * min(u, w)) @ wr.Rot("y", 0.7 * o[4] * min(u, w))
    if k == "auge": u = t - when(o[2]); return wr.around(SC(1, 1, 0.3 if u <= 0 else 0.3 + 0.7 * spr(u, 7, 12)), o[1])                                  # Lidschlag auf: Mitte, Ereignis
    if k == "lid":           # Augenlid: Mitte, Drehachse, Öffnen ab (oder None), Abstand, Phase; Bauzustand = offen
        u = (t + 0.37 * o[5]) % o[4]; z = math.sin(math.pi * u / 0.17) * 112 if u < 0.17 else 0
        if o[3] is not None and t - when(o[3]) < 0.5: v = t - when(o[3]); z = 66 * (1 if v <= 0 else 1 - spr(v, 6, 12))
        a = np.array(o[2], float); a /= np.linalg.norm(a); a, b = a, math.radians(z); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); M = np.eye(4); M[:3, :3] = np.eye(3) + math.sin(b) * K + (1 - math.cos(b)) * K @ K; return wr.around(M, o[1])
    if k == "blinkzu": u = (t + 0.37 * o[3]) % o[2]; return wr.around(SC(1, 1, 1 - 0.93 * math.sin(math.pi * u / 0.16) if u < 0.16 else 1), o[1])     # Augen blinzeln: Mitte, Abstand, Phase
    if k == "ruck":          # Vogelkopf: hält still und springt in kleinen, schnellen Rucken weiter: Mitte, Ausschlag, Saat
        T_ = 0.62; n = math.floor(t / T_ + 0.37 * o[3]); u = sc.sm((t / T_ + 0.37 * o[3] - n) / 0.16); z = lambda q, h: math.sin(q * 12.9898 * h + o[3] * 4.1) * (0 if q % 3 == 0 else 1); w = [o[2] * h * (z(n - 1, f) + (z(n, f) - z(n - 1, f)) * u) for h, f in ((1.0, 1.0), (0.45, 1.7), (0.35, 2.3))]; return wr.around(wr.Rot("z", w[0]) @ wr.Rot("y", w[1]) @ wr.Rot("x", w[2]), o[1])
    if k == "an": return SC(1, 1, 1) if t >= when(o[1]) and (len(o) < 3 or t < when(o[2])) else SC(0, 0, 0)                                              # ab Ereignis sichtbar
    if k == "dreh": return wr.around(wr.Rot(o[1], o[3] * sc.sm((t - when(o[4])) / o[5])), o[2])                        # weiche Drehung: Achse, Drehpunkt, Winkel, ab, Dauer
    if k == "druck": q = sc.sm((t - when(o[3])) / o[4]); f = 1 + (o[2] - 1) * q; b = 1 + (1 - f) * 0.35; return wr.around(SC(b, b, f), o[1])      # wird zusammengepresst: Fuß, Resthöhe, ab, Dauer
    if k == "rollen": return wr.around(wr.Rot("y", o[2] * sc.sm((t - when(o[3])) / o[4])), o[1])                    # Rad: Winkel, ab, Dauer (gleiche Kurve wie weg)
    if k == "schwing": return wr.around(wr.Rot(o[1], o[3] * math.sin(math.tau * o[4] * t + o[5]) * (1 - sc.sm((t - when(o[6])) / 0.3))), o[2])   # schwingt bis zum Ereignis
    if k == "kippvon": return wr.around(wr.Rot(o[1], o[3] * (1 - spr(t - when(o[4]), o[5], 9))), o[2])               # steht gekippt und fällt zum Ereignis in die Nulllage
    if k == "band": e = when(o[2]); return lerpT(o[1], min(t, e) + 0.12 * (1 - math.exp(-max(0, t - e) / 0.12)))      # Förderband läuft bis zum Ereignis
    if k == "zieh": return lerpT(o[1], ((t / o[2] + o[3]) % 1) - 0.12)                                                # Kulisse zieht endlos vorbei
    if k == "phys":          # Block i der Simulation: los, Halt, zurück ab, zurück bis (Tempo vorwärts)
        a, h, r, e = (when(x) for x in o[2:6]); v = o[6]; q = (min(t, h) - a) * v; q = max(0, q)
        if t > r: q *= 1 - sc.sm((t - r) / (e - r))
        P = CTX["phys"][o[1]]; f = min(len(P) - 1.001, q * 30); i = int(f); return P[i] * (1 - f + i) + P[i + 1] * (f - i)
    return _ops(o, t)


def lens(c): P, _ = _lens(0); return P, sc.basis(c[3], c[4])
wr.op, wr.lens = op, lens


class Story(wr.Scene):
    def frame(s, plan, t, i=None):
        k, cx, cy = sc.view(plan, t); wr.VIEW = (k, (cx - 540) / 540, -(cy - 960) / 960); c = sc.camera(plan, t, i); st = plan["stations"][c[5]]; CTX["t0"] = st["t0"]; CTX["ev"] = plan["E"]
        return s.draw(st["room"], t - st["t0"], np.array(c[:3]), c, t + plan.get("versatz", 0))

    def shot(s, plan, t):
        st = plan["stations"]; i = sc.index(plan, t); im = s.frame(plan, t)
        for k, e in ((i, st[i]["t1"]), (i - 1, st[i]["t0"])):                     # weiche Mischung um den Schnitt
            bw = 0.20 if plan.get("ruhig") else 0.11 if plan.get("weich") else 0.07
            if 0 <= k < len(st) - 1 and abs(t - e) < bw:
                m = sc.sm((t - e + bw) / (2 * bw)); a = im if k == i else s.frame(plan, t, i - 1); b = s.frame(plan, t, k + 1) if k == i else im; im = a * (1 - m) + b * m; break
        for k in range(1, len(st)):
            art = st[k]["enter"]; d = t - st[k]["t0"]; w = {"rein": 0.75, "hoch": 0.25, "staub": 0.95}.get(art, 0.12) * (0.3 if plan.get("ruhig") else 0.55 if plan.get("weich") else 1) * math.exp(-(d / (0.16 if d < 0 else 0.24)) ** 2)
            if w > 0.01: im = im + (np.array([255, 253, 250], "f4") - im) * w
        return im


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("world"); ap.add_argument("plan"); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--step", type=int, default=1); ap.add_argument("--at"); a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text()); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); S = kino.mixin(Story)(a.world) if plan.get("licht") == "kino" else Story(a.world)
    S.weich = plan.get("schatten") == "weich"; S.echt = {"echt": 1, "glanz": 2}.get(plan.get("licht"), 0); CTX["ruhe"] = 0.72 if plan.get("ruhig") else 1.0; p = Path(a.world) / "phys.npz"
    if p.exists(): CTX["phys"] = np.load(p)["M"]
    sub = 0.5 / plan["fps"]
    if a.at: fr = [int(float(x) * plan["fps"]) for x in a.at.split(",")]
    else: x, y = map(int, a.frames.split(":")) if a.frames else (0, plan["frames"]); fr = range(x, min(y, plan["frames"]), a.step)
    for f in fr:
        t = f / plan["fps"]; v = sc.speed(plan, t); n = int(min(12, max(1, v / 7))); n = max([n] + [q[2] for q in plan.get("schlieren") or [] if q[0] <= t < q[1]]); S.quality(n < 4); im = S.shot(plan, t)
        for k in range(1, n): im = im + S.shot(plan, t + k / n * sub)
        cv2.imwrite(str(out / f"f_{f:04d}.jpg"), np.clip(im / n + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("fertig", len(fr))


if __name__ == "__main__":
    main()
