"""Story-Kamera (ohne bpy): jede Station hat eigene Kamera-Schlüssel (Zeit, x, y, z, Neigung, Gier) und einen eigenen Auftritt.
Der Panda steht fest in der Welt – fährt die Kamera weg, bleibt er zurück (er fliegt nie mit). Übergänge am Schnitt:
  hoch     Kamera schwenkt in den Himmel, im neuen Ort wieder herunter        schwenk+/-  Reißschwenk nach rechts/links
  tief     Kamera senkt sich nach unten durch                        plan["weich"] = kurze Schwenks, längere Mischung
  (Station "mass": Maßstab des Ortes für alle Wege, 1 = großer Platz, 0.07 = Nahaufnahme)
  rein     Kamera stößt nach vorn durch (Staub/Blitz), neuer Ort zieht auf    staub       nur helle Überblendung (Wolke füllt das Bild)
"""
import math

import numpy as np
from scipy.interpolate import PchipInterpolator

LENS, SENS, H, W = 27.0, 36.0, 1920, 1080
F = LENS / SENS * H
PANDA_M, UNITS = 3.5, 821.0
NAH = 0.4                        # näher wird nichts angezeigt (kleine Bühne: 0.03)
OUT, IN = 0.34, 0.62             # Dauer der Bewegung vor / nach dem Schnitt
_c = {}
SAFE = [1.0, W / 2, H / 2]       # Safezone: Maßstab und Bildmitte der ganzen Szene (plan["safe"]); TikTok-Bedienung bleibt außerhalb


def out3(u): u = min(1, max(0, u)); return 1 - (1 - u) ** 3
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def _path(s):
    k = id(s["cam"])
    if k not in _c:
        a = np.array(s["cam"], float); _c[k] = (a, PchipInterpolator(a[:, 0], a[:, 1:]) if len(a) > 1 else None)
    a, p = _c[k]; return a, p


def index(plan, t):
    st = plan["stations"]; return next((k for k, s in enumerate(st) if t < s["t1"]), len(st) - 1)


def camera(plan, t, i=None):
    """→ x, y, z, Neigung°, Gier° (90 = waagerecht, Gier + = nach links), Station"""
    st = plan["stations"]; i = index(plan, t) if i is None else i; s = st[i]; a, p = _path(s)
    c = a[0, 1:].copy() if p is None or t <= a[0, 0] else a[-1, 1:].copy() if t >= a[-1, 0] else p(t)
    for a_, b_ in plan.get("fahrt") or []:                                                                      # weiche Fahrt: gleiche Wege, aber ruckfrei anfahren und auslaufen (Quintik, passt an beiden Enden in Ort und Tempo)
        if p is not None and a_ < t < b_:
            d_ = p.derivative(); T_ = b_ - a_; u = (t - a_) / T_; P0, P1, V0, V1 = p(a_), p(b_), d_(a_) * T_, d_(b_) * T_; D_ = P1 - P0
            q5 = lambda u: P0 + V0 * u + (10 * D_ - 6 * V0 - 4 * V1) * u ** 3 + (-15 * D_ + 8 * V0 + 7 * V1) * u ** 4 + (6 * D_ - 3 * V0 - 3 * V1) * u ** 5
            G_ = np.array([q5(v) for v in np.linspace(0, 1, 21)]); weit = np.maximum(G_.max(0) - np.maximum(P0, P1), np.minimum(P0, P1) - G_.min(0)) > .03 + .05 * np.abs(D_)
            c = np.where(weit, p(t), q5(u))                                                                      # schießt eine Richtung übers Ziel hinaus (Kamera sinkt noch, wenn die Fahrt beginnt), bleibt sie auf ihrem eigenen Weg – sonst taucht die Kamera unter den Boden
    b = t + plan.get("versatz", 0); c = np.array(c, float); m = s.get("mass", 1.0); c[0] += 0.05 * m * math.sin(b * 0.7); c[2] += 0.035 * m * math.sin(b * 0.9 + 1)          # lebt minimal
    R = plan.get("ruhig"); o_, i_, g = (0.60, 1.10, 0.66) if R else (OUT, IN, 1.0)                              # ruhig: längere Fahrten, kleinere Wege
    for t_, amp in plan.get("stoss") or []:                                                                     # Einschlag: kurzer, abklingender Ruck
        d = t - t_
        if 0 <= d < 0.9: f = amp * math.exp(-7 * d) * min(1, d / 0.02); c[3] += f * math.sin(62 * d); c[4] += 0.7 * f * math.sin(47 * d + 1.2)
    nx = st[i + 1]["enter"] if i + 1 < len(st) else ""; u = max(0.0, 1 - (s["t1"] - t) / o_); v = 1 - out3((t - s["t0"]) / i_)
    ya = math.radians(c[4]); fw = np.array([-math.sin(ya), math.cos(ya), 0])
    q = plan.get("schwung") or (0.5 * (0.84 if R else 1) if plan.get("weich") else 1); hub = (plan.get("schwung") or 0.42) / 0.42                                                                      # weich: kürzerer Schwenk, kein leerer Himmel
    if nx == "hoch": c[3] += (22 * min(1, hub) if q < 1 else 62) * u ** 2.3; c[2] += 1.5 * m * u ** 2
    if nx == "tief": c[3] -= 22 * min(1, hub) * u ** 2.3; c[2] -= 1.2 * m * min(1, hub) * u ** 2
    if nx[:7] == "schwenk": c[4] += (-1 if nx[-1] == "+" else 1) * 78 * q * u ** 2.4
    if nx == "rein": c[:3] += fw * 6.5 * m * g * min(1, hub) * u ** 2.4
    if s["enter"] == "hoch": c[3] += (24 * min(1, hub) if q < 1 else 60) * v ** 1.25
    if s["enter"] == "tief": c[3] += 9 * min(1, hub) * v ** 1.25; c[2] += 3.4 * m * min(1, hub) * v
    if s["enter"][:7] == "schwenk": c[4] += (1 if s["enter"][-1] == "+" else -1) * 78 * q * v ** 1.2
    if s["enter"] == "rein": c[:3] -= fw * 7 * m * g * min(1, hub) * v
    return (*c, i)


def basis(pitch, yaw):
    a, y = math.radians(pitch), math.radians(yaw); ca, sa, cy, sy = math.cos(a), math.sin(a), math.cos(y), math.sin(y)
    return np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])


def project(cam, P):
    """Weltpunkt → Bildschirm x, y, Pixel je Meter (None hinter der Kamera)"""
    v = basis(cam[3], cam[4]).T @ (np.array(P, float) - np.array(cam[:3])); d = -v[2]
    k, cx, cy = SAFE; return None if d < NAH else (cx + k * F * v[0] / d, cy - k * F * v[1] / d, k * F / d)


sm_ = lambda u: u * u * (3 - 2 * u)               # für Felder


def _bild(s): q = [*(s.get("bild") or [1.0, 0, 0]), W / 2, W / 2][:5] if len(s.get("bild") or []) < 5 else s["bild"]; return q[0], q[4] + q[0] * (W / 2 - q[3]), q[2] + q[0] * (H / 2 - q[1])


def view(plan, t):
    """Safezone-Ausschnitt mit kleinen Zooms: plan["zoom"] = [Bildpunkt x, y, [[Beginn, Zielwert, Dauer], …]] → Maßstab, Bildmitte"""
    k, cx, cy = plan.get("safe") or (1.0, W / 2, H / 2); z = 1.0
    if any(s.get("bild") for s in plan.get("stations", [])):                                                     # Bildlage je Station: bild = [Maßstab, y alt, y neu, x alt, x neu] rückt die Welt nach oben, unten bleibt Platz für den Panda
        st = plan["stations"]; i = index(plan, t); L = [_bild(q) for q in st]; k, cx, cy = L[i]
        D_ = plan.get("bild_dauer") or .32                                                                       # große Welt: Bildlage wandert so lange wie die Kamerafahrt
        for j, u in ((i - 1, .5 + (t - st[i]["t0"]) / D_), (i + 1, .5 + (st[i]["t1"] - t) / D_)):
            if 0 <= j < len(st) and u < 1: g = sm(u); k, cx, cy = (a * g + b * (1 - g) for a, b in zip((k, cx, cy), L[j]))
        V = [_bild({"bild": [1.0, *q["bild"][1:3]]}) if q.get("bild") and q["bild"][0] < 1 else L[n] for n, q in enumerate(st)]   # Schwenk bei verkleinertem Motiv: kurz bildfüllend, damit nichts am Rand des gerechneten Bildes abgeschnitten wirkt, dann zieht es sich an seinen Platz zurück
        for j, d in ((i, t - st[i]["t0"]), (i + 1, t - st[i]["t1"])):
            if 0 < j < len(st) and st[j]["enter"][:7] == "schwenk":
                w = (1 - sm((d - .30) / .36) if d >= 0 else 1 - sm((-d - .06) / .26)) if L[i][0] < 1 else float(abs(d) < .16)
                if w > 0: h = sm(.5 + d / .32); k, cx, cy = ((a * h + b * (1 - h)) * w + c * (1 - w) for a, b, c in zip(V[j], V[j - 1], (k, cx, cy)))
    if not plan.get("zoom"): return k, cx, cy
    x, y, Z = plan["zoom"]
    for a, q, d in Z:
        if t > a: u = min(1, (t - a) / d); z += (q - z) * (1 - (1 - u) ** 3 if d < 0.7 else sm(u))
    return k * z, x + z * (cx - x), y + z * (cy - y)


def speed(plan, t, dt=0.5 / 30):
    """Bildverschiebung in Pixeln während der Belichtung (steuert die Bewegungsunschärfe)"""
    a = camera(plan, t); b = camera(plan, t + dt, a[5]); m = plan["stations"][a[5]].get("mass", 1.0); return F * math.radians(abs(b[3] - a[3]) + abs(b[4] - a[4])) + F * math.dist(a[:3], b[:3]) / 11 / m
