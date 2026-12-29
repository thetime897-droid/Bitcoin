#!/usr/bin/env python3
"""Setzt fotorealistische Szenen zusammen: Cycles-Platten mit Tiefe (blender/real_*.py) + Freisteller + Meer, Rauch, Schnee, Lichtstrahlen + Farblook.

    python3 tools/realcomp.py PLATTEN plan.json REGIE.py OUTDIR [--frames a:b] [--step n] [--at sek,sek]
Kamerafahrt: jede Platte wird mit ihrer Tiefenkarte auf die Kamera des Bildes umgerechnet (echte Parallaxe), Freisteller liegen auf ihrer Raumtiefe.
Die Regie-Datei liefert je Szene eine Funktion (t, E, S) → Liste von Schichten (siehe regie_kuba.py).
"""
import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path

import cv2  # noqa: E402
import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent / "blender"))
import storycam as sc  # noqa: E402

BILD = Path("/tmp/claude-0/real/bild")
W, H, F = 1080, 1920, sc.F
sm = sc.sm
STREU = False                           # genauere Umrechnung für große Kamerawege (Regie: STREU = (Szenen,))
NAH = 0.35                              # näher als das wird nichts gezeichnet (Regie darf kleiner stellen)


def lade(p):
    a = cv2.imread(str(p), cv2.IMREAD_UNCHANGED); assert a is not None, p; a = a.astype(np.float32) / (65535 if a.dtype == np.uint16 else 255)
    if a.ndim == 3 and a.shape[2] == 4: a[..., :3] *= a[..., 3:]
    return a


DUNST_Y = {"karte": 16.5, "hafen": 18.5, "naehe": 16.0}


class Szene:
    def __init__(s, pfad):
        s.p = Path(pfad); s.m = json.loads((s.p / "meta.json").read_text()); s.v = [np.array(c, float) for c in s.m["blicke"]]; s.q = s.m["skala"]; s.bild, s.z, s.sp = {}, {}, {}
        for i in range(len(s.v)):
            for f in sorted(s.p.glob(f"fest_{i}_[0-9].png")): s.bild[i, int(f.stem[-1])] = lade(f)
            s.z[i] = np.minimum(np.load(s.p / f"fest_{i}_z.npy"), 800).astype(np.float32)
        s.kante = {}
        s.res = [sc.basis(c[3], c[4]) for c in s.v]; yd = DUNST_Y.get(s.p.name)
        if yd is not None:  # durchsichtiges Dunstband zählt für die Tiefe als Himmel, sonst schneidet es die Wolken ab
            for i, v in enumerate(s.v):
                Z = s.z[i]; h, w = Z.shape; f = F * s.q; u, q = np.meshgrid((np.arange(w) + .5 - w / 2) / f, -(np.arange(h) + .5 - h / 2) / f); y = v[1] + Z * (u * s.res[i][1, 0] + q * s.res[i][1, 1] - s.res[i][1, 2]); Z[np.abs(y - yd) < 0.06] = 800

    def frei(s, n, j=0):
        """Freisteller mit Verkleinerungsstufen"""
        if (n, j) not in s.sp:
            m = s.m["frei"][n]; a = lade(s.p / f"{n}_{0 if m.get('schirm') else j}.png")
            if m.get("schirm"): a = s.schirm(a, m, j)
            st = [a]
            while min(st[-1].shape[:2]) > 24 and len(st) < 6: st.append(cv2.resize(st[-1], None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
            s.sp[n, j] = st
        return s.sp[n, j]

    def schirm(s, a, m, j):
        """Bildschirminhalt nach dem Filmlook einsetzen (Farben bleiben echt), Spiegelung des Glases darüber"""
        b = cv2.imread(str(BILD / f"{m['inhalt'][j]}.png")).astype(np.float32) / 255; h, w = b.shape[:2]; k = np.zeros((h, w), np.uint8); r = int(w * 0.125); cv2.rectangle(k, (r, 0), (w - r, h), 255, -1); cv2.rectangle(k, (0, r), (w, h - r), 255, -1); [cv2.circle(k, (x, y), r, 255, -1, cv2.LINE_AA) for x in (r, w - r) for y in (r, h - r)]; cv2.line(k, (int(w * .40), 76), (int(w * .60), 76), 0, 62, cv2.LINE_AA)
        Z = np.array(m["schirm"], np.float32); M = cv2.getPerspectiveTransform(np.array([[0, 0], [w, 0], [w, h], [0, h]], np.float32), Z); q = max(1.0, w / np.linalg.norm(Z[1] - Z[0])); b, k = (cv2.GaussianBlur(x, (0, 0), 0.42 * q) for x in (b, k)); g = (a.shape[1], a.shape[0]); B = cv2.warpPerspective(b, M, g, flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); K = cv2.warpPerspective(k, M, g, flags=cv2.INTER_LINEAR)[..., None].astype(np.float32) / 255
        gl = np.clip(cv2.GaussianBlur(a[..., :3], (0, 0), 14) - 0.35, 0, 1) * 0.10; a = a.copy(); a[..., :3] = a[..., :3] * (1 - K) + np.clip(B * 0.97 + gl, 0, 1) * K * a[..., 3:]; return a

    def karte(s, i, c, k, cx, cy, R):
        """Rückrechnung: Bildpunkt der neuen Kamera → Punkt auf Platte i (feste Punktsuche über die Tiefe)"""
        g = 3; h, w = H // g, W // g; u, v = np.meshgrid((np.arange(w) + 0.5) * g, (np.arange(h) + 0.5) * g); u = (u - cx) / k; v = (v - cy) / k; D = np.stack([u / F, -v / F, -np.ones_like(u)], -1) @ R.T; Z = s.z[i]; zh, zw = Z.shape; C = s.v[i]; Ri = s.res[i]; o = np.array(c[:3]) - C[:3]; fw = -R[:, 2]; f = F * s.q; d = None
        if STREU: d = s.streu(i, c, k, cx, cy, R, g, o, Ri)
        for it in range(0 if STREU else 7):
            if d is None: d = np.full((h, w), float(np.median(Z[Z < 700])) if (Z < 700).any() else 50.0, np.float32)
            P = (o + D * d[..., None]) @ Ri; t = np.maximum(-P[..., 2], 0.05); mx = zw / 2 + f * P[..., 0] / t; my = zh / 2 - f * P[..., 1] / t
            zq = cv2.remap(Z, (mx - 0.5).astype(np.float32), (my - 0.5).astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE)
            # Punkt auf der Platte in Tiefe zq → Tiefe in der neuen Kamera
            Q = np.stack([(mx - zw / 2) / f * zq, -(my - zh / 2) / f * zq, -zq], -1) @ Ri.T - o; dn = np.maximum(Q @ fw, 0.05).astype(np.float32); d = dn if it < 3 else 0.5 * d + 0.5 * dn
        d = cv2.GaussianBlur(cv2.medianBlur(d.astype(np.float32), 5), (0, 0), 0.8) if not STREU else d; P = (o + D * d[..., None]) @ Ri; t = np.maximum(-P[..., 2], 0.05); mx = zw / 2 + f * P[..., 0] / t - 0.5; my = zh / 2 - f * P[..., 1] / t - 0.5
        zq = cv2.remap(Z, (mx).astype(np.float32), (my).astype(np.float32), cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE); g0 = (np.abs(zq - t) / np.maximum(np.minimum(zq, t), .1) < (0.07 if STREU else 0.25)).astype(np.float32)
        if STREU:                                                                                  # Hintergrundpunkte direkt neben einer Vorderkante tragen deren Farbe: nur nehmen, wenn keine andere Platte hilft
            if i not in s.kante: s.kante[i] = (cv2.erode(Z, np.ones((9, 9), np.uint8)) > Z * 0.93).astype(np.float32)
            g0 = g0 * (0.12 + 0.88 * cv2.remap(s.kante[i], mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE))
        s.gut = cv2.resize(cv2.GaussianBlur(g0, (0, 0), 0.6 if STREU else 1.5), (W, H), interpolation=cv2.INTER_LINEAR)
        return cv2.resize(mx.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), cv2.resize(my.astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR), d

    def streu(s, i, c, k, cx, cy, R, g, o, Ri):
        """Tiefe der Platte Punkt für Punkt in die neue Kamera werfen (nächster Punkt gewinnt): Kanten bleiben gerade, Lücken bekommen die Tiefe des Hintergrunds"""
        Z = s.z[i]; zh, zw = Z.shape; f = F * s.q; h, w = H // g, W // g; u, v = np.meshgrid(np.arange(zw) + .5 - zw / 2, np.arange(zh) + .5 - zh / 2); Q = np.stack([u / f * Z, -v / f * Z, -Z], -1).reshape(-1, 3).astype(np.float32) @ (Ri.T @ R).astype(np.float32) - (o @ R).astype(np.float32); t = -Q[:, 2]; q = t > 0.05; Q, t = Q[q], t[q]
        x = np.floor((cx + k * F * Q[:, 0] / t) / g).astype(int); y = np.floor((cy - k * F * Q[:, 1] / t) / g).astype(int); q = (x >= 0) & (x < w) & (y >= 0) & (y < h); x, y, t = x[q], y[q], t[q]; r = np.argsort(-t, kind="stable"); d = np.zeros(h * w, np.float32); d[(y * w + x)[r]] = t[r]; d = d.reshape(h, w)
        # feine Risse (Vergrößerung) schließen: hat ein Punkt ringsum viel nähere Nachbarn, gehört er dazu
        for _ in range(2): b = np.where(d > 0, d, 1e4).astype(np.float32); m = cv2.medianBlur(b, 5); d = np.where((m < 1e4) & (b > m * 1.12), m, d)
        n = 0
        while (d <= 0).any() and n < 400:                                                        # Lücken von außen füllen, der fernere Nachbar gewinnt
            m = cv2.dilate(d, np.ones((3, 3), np.uint8)); d = np.where(d > 0, d, m); n += 1
        return np.where(d > 0, d, 50).astype(np.float32)

    def fest(s, c, sicht, mische):
        """Hintergrund aus den nächsten Platten; mische = Gewichte der Schatten-Fassungen"""
        k, cx, cy = sicht; R = sc.basis(c[3], c[4]); d = np.array([np.linalg.norm(v[:3] - np.array(c[:3])) for v in s.v]); o = np.argsort(d)[:2]; w = [1.0]
        if len(o) > 1: e = np.linalg.norm(s.v[o[0]][:3] - s.v[o[1]][:3]); vor = 1.0 if s.v[o[0]][1] > s.v[o[1]][1] else -1.0; x = sm(0.5 + ((d[o[1]] - d[o[0]]) / max(e, 1e-3) - 0.42 * vor) * 2.6); w = [x, 1 - x]  # hintere Platte früher nehmen: sie sieht mehr
        ok = np.zeros((H, W), np.float32); aus = 0; tief = None; ges = 0; rest = [int(i) for i in np.argsort(d)]; w = {int(i): g for i, g in zip(o, w)}
        for i in rest:
            g = w.get(i, 0.0); offen = tief is not None and float(np.min(ges)) < 0.05  # Rand der nahen Platten reicht nicht: nächste Platte füllt auf
            if g < 0.01 and not offen: continue
            b = s.bild[i, 0]; mx, my, dd = s.karte(i, c, k, cx, cy, R); zh, zw = b.shape[:2]
            if len(mische) > 1 and (i, 1) in s.bild and mische[1] > 0.003: b = b * (1 - mische[1]) + s.bild[i, 1] * mische[1]
            m = max(g, 0.001) * (np.clip(np.minimum(np.minimum(mx, zw - 1 - mx), np.minimum(my, zh - 1 - my)) / 160, 0, 1) ** 2 * s.gut ** 2 + 1e-6) if len(s.v) > 1 else np.ones_like(mx)
            aus = aus + m[..., None] * cv2.remap(b, mx, my, cv2.INTER_CUBIC if s.q >= 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); ges = ges + m; tief = dd if tief is None else tief
            if STREU: ok = np.maximum(ok, s.gut * (np.minimum(np.minimum(mx, zw - 1 - mx), np.minimum(my, zh - 1 - my)) > 2))
        aus = aus / ges[..., None]
        if STREU: aus = flicken(aus, ok, tief)
        return np.clip(aus, 0, 1).astype(np.float32), tief


def flicken(im, ok, d):
    """Stellen, die keine Platte sieht: zeilenweise aus dem Hintergrund daneben (der fernere Nachbar gewinnt, gleich ferne gehen ineinander über)"""
    l = ok < 0.8; l = cv2.dilate(l.astype(np.uint8), np.ones((3, 9), np.uint8)) > 0; z = np.where(l.any(1))[0]
    if not len(z): return im
    l = l[z]; I = im[z]; D = cv2.resize(d.astype(np.float32), (W, H), interpolation=cv2.INTER_NEAREST)[z]; x = np.arange(W)[None]; a = np.maximum.accumulate(np.where(l, -1, x), 1); b = np.minimum.accumulate(np.where(l, W, x)[:, ::-1], 1)[:, ::-1]; q = np.arange(len(z))[:, None]
    da = np.where(a >= 0, D[q, np.maximum(a, 0)], 0); db = np.where(b < W, D[q, np.minimum(b, W - 1)], 0); u = (x - a) / np.maximum(b - a, 1); u = np.where(da < db * 0.93, 1.0, np.where(db < da * 0.93, 0.0, u))[..., None]
    f = I[q, np.maximum(a, 0)] * (1 - u) + I[q, np.minimum(b, W - 1)] * u; f = cv2.blur(f.astype(np.float32), (1, 5)); w = cv2.blur(l.astype(np.float32), (3, 1))[..., None]; im = im.copy(); im[z] = I * (1 - w) + f * w; return im


def _alpha(s, c, sicht):
    """durchsichtige Platte (Szene mit gerechnetem Meer) als RGBA, Farbe mit Alpha multipliziert"""
    R = sc.basis(c[3], c[4]); mx, my, d = s.karte(0, c, *sicht, R); return np.clip(cv2.remap(s.bild[0, 0], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE), 0, 1), d


Szene.fest_a = _alpha


def punkt(c, sicht, P):
    R = sc.basis(c[3], c[4]); v = R.T @ (np.asarray(P, float) - np.array(c[:3])); d = -v[2]; k, cx, cy = sicht; d_ = max(d, min(0.3, NAH)); return cx + k * F * v[0] / d_, cy - k * F * v[1] / d_, d


def lege(im, st, A, a=1.0, hell=1.0, farbe=None, unschaerfe=0.0, maske=None, versatz=None, spiegel=None):
    """premultiplizierten Freisteller mit 2×3-Matrix A (Quelle → Bild) auflegen"""
    s = math.sqrt(abs(np.linalg.det(A[:, :2]))); l = 0
    while s < 0.5 and l < len(st) - 1: l += 1; s *= 2
    b = st[l]; q = b.shape[1] / st[0].shape[1]; B = A.copy(); B[:, :2] = A[:, :2] / q; h, w = b.shape[:2]; E = (B @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1.0]])); rand = int(3 * unschaerfe + 2); x0, y0 = np.maximum(np.floor(E.min(1)).astype(int) - rand, 0); x1, y1 = np.ceil(E.max(1)).astype(int) + rand; x1, y1 = min(x1, W), min(y1, H)
    if x1 - x0 < 1 or y1 - y0 < 1 or a < 0.004: return im
    B[:, 2] -= (x0, y0); o = cv2.warpAffine(b, B, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_CUBIC if s > 1.05 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); o = np.clip(o, 0, 1)
    if maske is not None: o = o * maske(x0, y0, x1, y1)[..., None]
    if unschaerfe > 0.4: o = cv2.GaussianBlur(o, (0, 0), unschaerfe)
    if farbe is not None: o = np.concatenate([o[..., 3:] * np.array(farbe, "f4")[None, None], o[..., 3:]], -1)
    r = im[y0:y1, x0:x1]; r[...] = r * (1 - o[..., 3:4] * a) + o[..., :3] * (a * hell); return im


def frei(im, S, c, sicht, n, d=(0, 0, 0), s=1.0, dreh=0.0, a=1.0, j=0, hell=1.0, um=None, maske=None, blur=0.0, schatten=None, breit=1.0):
    """Freisteller an seinem Platz im Raum: d = Versatz (Welt), s = Größe, dreh = Grad im Bild, um = Drehpunkt (Welt), j = Bildnummer (Kommazahl = weiche Mischung)"""
    if a <= 0.004 or s <= 0.004: return im
    m = S.m["frei"][n]; C0 = np.array(m["blick"], float); q = m["voll"][0] / (W * S.m["rand"]); um = np.array(um if um is not None else m["mitte"], float); R0 = sc.basis(C0[3], C0[4]); v = R0.T @ (um - C0[:3]); z0 = -v[2]; p0 = np.array([m["voll"][0] / 2 + F * q * v[0] / z0, m["voll"][1] / 2 - F * q * v[1] / z0]) - m["rahmen"]
    x, y, z1 = punkt(c, sicht, um + np.array(d, float))
    if z1 < NAH: return im
    g = s * sicht[0] * z0 / z1 / q; w = math.radians(dreh - (c[4] - C0[4]) * 0); M = np.array([[math.cos(w) * breit, math.sin(w)], [-math.sin(w) * breit, math.cos(w)]]) * g; A = np.concatenate([M, (np.array([x, y]) - M @ p0)[:, None]], 1); f = m.get("folge"); j0 = int(math.floor(j)); u = j - j0; n_ = f or m.get("bilder") or 1; idx = lambda i: i % n_ if f else min(max(i, 0), n_ - 1)
    if schatten: dx, dy, gr, bl, kr = schatten; B = A.copy(); B[:, :2] *= gr; B[:, 2] = np.array([x + dx * sicht[0], y + dy * sicht[0]]) - B[:, :2] @ p0; im = lege(im, S.frei(n, idx(j0))[1:] if False else S.frei(n, idx(j0)), B, a * kr, farbe=(0.02, 0.02, 0.03), unschaerfe=bl)
    if u < 0.02 or idx(j0) == idx(j0 + 1): return lege(im, S.frei(n, idx(j0)), A, a, hell, unschaerfe=blur, maske=maske)
    st = [p * (1 - u) + r * u for p, r in zip(S.frei(n, idx(j0)), S.frei(n, idx(j0 + 1)))]; return lege(im, st, A, a, hell, unschaerfe=blur, maske=maske)


# ------------------------------------------------------------------------------------------------ Meer
class Meer:
    """Wellen aus FFT-Spektren, Fresnel-Spiegelung des Himmels, Tiefenfarbe, Sonnenglitzern, Schaumkronen, Dunst am Horizont"""
    def __init__(s, z=-0.55, wind=(0.8, 0.6), saat=3):
        s.z = z; N = s.N = 256; r = np.random.default_rng(saat); s.T = []
        for L, amp, lo, hi in ((34.0, 0.060, 0.5, 26), (9.3, 0.075, 3, 60)):
            n = np.fft.fftfreq(N, 1 / N); kx, ky = np.meshgrid(n * math.tau / L, n * math.tau / L); K = np.hypot(kx, ky); K[0, 0] = 1; m = np.hypot(*np.meshgrid(n, n)); co = (kx * wind[0] + ky * wind[1]) / K; P = np.exp(-1 / (K * 2.4) ** 2) / K ** 4 * (0.12 + co ** 2) * (m >= lo * L / 34 * 1.0) * np.exp(-(m / hi) ** 2); h = np.sqrt(P) * (r.normal(size=(N, N)) + 1j * r.normal(size=(N, N))); h[0, 0] = 0; om = np.sqrt(4.2 * K); sl = np.fft.ifft2(1j * kx * h * N * N).real.std(); s.T.append((L, kx, ky, h * amp / sl, om * np.sign(co + 1e-9)))
        q = cv2.GaussianBlur(np.pad(r.random((256, 256)).astype("f4"), 8, "wrap"), (0, 0), 1.2)[8:-8, 8:-8]; s.rausch = (q - q.mean()) / q.std()

    def bild(s, t, c, sicht, himmel, sonne, R):
        k, cx, cy = sicht; u, v = np.meshgrid((np.arange(W) + 0.5 - cx) / k / F, (np.arange(H) + 0.5 - cy) / k / F); D = (np.stack([u, -v, -np.ones_like(u)], -1) @ R.T).astype("f4"); D /= np.linalg.norm(D, axis=-1, keepdims=True); hz = D[..., 2] < -0.0015; y0 = int(np.argmax(hz.any(1))) if hz.any() else H; o = np.zeros((H, W, 3), "f4"); al = np.zeros((H, W), "f4")
        if y0 >= H: return o, al, None
        d = D[y0:]; dz = np.minimum(d[..., 2], -0.0015); r = (s.z - c[2]) / dz; X, Y = c[0] + d[..., 0] * r, c[1] + d[..., 1] * r; fp = r / (F * k); fs = fp / np.maximum(-dz, 0.004); sx = sy = hh = 0; var = 0.0
        for L, kx, ky, h0, om in s.T:
            A = h0 * np.exp(1j * om * t); S_ = np.fft.ifft2((1j * kx - ky) * A * s.N ** 2); Hh = np.fft.ifft2(A * s.N ** 2).real.astype("f4"); mx, my = ((X / L * s.N) % s.N).astype("f4"), ((Y / L * s.N) % s.N).astype("f4"); kc = 9 * math.tau / L; w = np.exp(-(fs * kc * 0.33) ** 2) * 0.86 + 0.14 * np.exp(-(fs * kc * 0.05) ** 2); re = lambda a: cv2.remap(a.astype("f4"), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); a, b = re(S_.real), re(S_.imag); amp = float(S_.real.std()); sx = sx + a * w; sy = sy + b * w; hh = hh + re(Hh) * w; var = var + amp ** 2 * (1 - w ** 2)
        n = np.stack([-sx, -sy, np.ones_like(sx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); cs = np.clip(-(d * n).sum(-1), 0.0, 1); cs = np.sqrt(cs ** 2 + var * 0.35 + 0.016); Fr = 0.02 + 0.98 * (1 - np.clip(cs, 0, 1)) ** 5; q = d + 2 * np.clip(-(d * n).sum(-1), 0, 1)[..., None] * n; q[..., 2] = np.abs(q[..., 2]) + np.sqrt(var) * 0.8; q /= np.linalg.norm(q, axis=-1, keepdims=True); Hi = himmel(q)
        tief = np.array([0.185, 0.125, 0.020], "f4"); gr = np.array([0.33, 0.32, 0.06], "f4"); koe = tief + gr * np.clip(0.25 + 2.6 * hh + 1.1 * np.clip(-(sx * 0.5 + sy * 0.6), 0, 1), 0, 1.3)[..., None] * np.exp(-r / 90)[..., None]; L_ = koe * (1 - Fr[..., None]) + Hi * Fr[..., None]
        hv = np.array(sonne[0], "f4") - d; hv /= np.linalg.norm(hv, axis=-1, keepdims=True); e2 = ((hv[..., 0] / hv[..., 2] - n[..., 0] / n[..., 2]) ** 2 + (hv[..., 1] / hv[..., 2] - n[..., 1] / n[..., 2]) ** 2); sg = var * 0.5 + 0.0016; gl = np.exp(-e2 / (2 * sg)) / (math.tau * sg) * Fr * 0.10 * sonne[1]; L_ += np.minimum(gl, 6)[..., None] * np.array([0.72, 0.9, 1.0], "f4")
        ra = cv2.remap(s.rausch, ((X * 11) % 256).astype("f4"), ((Y * 11 + t * 1.5) % 256).astype("f4"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); fo = np.clip((hh - 0.24) * 8 + ra * 0.13 - 0.12, 0, 1) * np.exp(-r / 45); L_ = L_ * (1 - fo[..., None] * 0.8) + 0.85 * fo[..., None] * 0.8
        nebel = 1 - np.exp(-np.maximum(r - 30, 0) / 520); hor = himmel(np.concatenate([d[..., :2], np.full_like(d[..., :1], 0.02)], -1)); L_ = L_ * (1 - nebel[..., None]) + hor * nebel[..., None]; o[y0:] = np.clip(L_, 0, None) ; al[y0:] = np.clip((-D[y0:, :, 2] - 0.0005) / 0.0012, 0, 1); f = np.zeros((H, W, 2), "f4"); f[y0:] = np.stack([sx, sy], -1); return o, al, f


# ------------------------------------------------------------------------------------------------ Rauch, Schnee, Strahlen, Look
class Rauch:
    def __init__(s, pfad):
        s.p = []
        for f in sorted(Path(pfad).glob("p*.png")):
            a = lade(f); st = [a]
            while st[-1].shape[0] > 20: st.append(cv2.resize(st[-1], None, fx=0.5, fy=0.5, interpolation=cv2.INTER_AREA))
            s.p.append(st)

    def teil(s, im, x, y, gr, dreh, i, a, ton):
        st = s.p[i % len(s.p)]; n = st[0].shape[0]; g = gr / n * 1.55; w = math.radians(dreh); M = np.array([[math.cos(w), math.sin(w)], [-math.sin(w), math.cos(w)]]) * g
        if i % 2: M = M @ np.diag([-1, 1])
        A = np.concatenate([M, (np.array([x, y]) - M @ np.array([n / 2, n * 0.49]))[:, None]], 1); return lege(im, st, A, a, ton)

    def fahne(s, im, c, sicht, quelle, t, wind=(0.55, 0.0, 1.0), dauer=4.6, rate=11, gr=(0.35, 1.7), saat=0, dunkel=(0.30, 0.72), dichte=0.85):
        """Rauchsäule ab t = 0: Ballen steigen, wachsen, werden heller und vergehen"""
        if t <= 0: return im
        L = []
        for k in range(max(0, int((t - dauer) * rate)), int(t * rate) + 1):
            b = k / rate; al = t - b
            if al <= 0 or al >= dauer: continue
            r = np.random.default_rng(saat * 9973 + k); u = al / dauer; st = 1.35 if b < 0.35 else 1.0; auf = (1 - math.exp(-1.5 * al)) * 1.05 + 0.34 * al; p = np.array(quelle, float) + np.array([wind[0] * al ** 1.25 * 0.62 + r.normal() * 0.13 * (1 + al), wind[1] * al, wind[2] * auf * st]) + np.array([0.10 * math.sin(al * 1.7 + k), 0, 0]); x, y, z = punkt(c, sicht, p)
            if z < 0.5: continue
            g = (gr[0] + (gr[1] - gr[0]) * (1 - (1 - u) ** 1.6)) * st * r.uniform(0.8, 1.25); L.append((al, x, y, g * sicht[0] * F / z, r.uniform(0, 360) + al * r.uniform(-22, 22), k * 5 + saat, dichte * min(1, al / 0.18) * (1 - sm((u - 0.45) / 0.55)), dunkel[0] + (dunkel[1] - dunkel[0]) * min(1, u * 1.7)))
        for al, x, y, g, w, i, a, to in sorted(L, key=lambda q: -q[0]): im = s.teil(im, x, y, g, w, i, a, (to * 1.02, to, to * 0.98) if False else to)
        return im


def schnee(im, t, n=260, saat=1, k=1.0):
    r = np.random.default_rng(saat); X, Y, Z, P = r.random(n), r.random(n), r.uniform(0.25, 1, n) ** 1.4, r.random(n) * 6.28; o = np.zeros((H // 2, W // 2), "f4")
    for x, y, z, p in zip(X, Y, Z, P): v = 90 + 260 * z; py = (y * (H + 80) + t * v) % (H + 80) - 40; px = (x * W + 26 * math.sin(t * 1.3 + p) * z - t * 34 * z) % W; cv2.circle(o, (int(px * 8), int(py * 8)), int((1.2 + 4.6 * z ** 2.2) * 8), float(0.30 + 0.45 * (1 - z)), -1, cv2.LINE_AA, 4)
    o = cv2.resize(cv2.GaussianBlur(o, (0, 0), 1.1), (W, H)); return im + (0.97 - im) * (np.clip(o, 0, 1) * k)[..., None]


def staubkorn(im, t, n=70, saat=2, k=0.35, zone=None):
    r = np.random.default_rng(saat); o = np.zeros((H // 2, W // 2), "f4")
    for x, y, z, p in zip(r.random(n), r.random(n), r.random(n), r.random(n) * 6.28): cv2.circle(o, (int(((x * W + 30 * math.sin(t * 0.5 + p) + t * 9 * z) % W) * 8), int(((y * H - t * 12 * z + 20 * math.sin(t * 0.7 + p)) % H) * 8)), int((0.8 + 3.0 * z ** 3) * 8), float(0.2 + 0.5 * abs(math.sin(t * 0.9 + p))), -1, cv2.LINE_AA, 4)
    o = cv2.resize(cv2.GaussianBlur(o, (0, 0), 0.9), (W, H)); o = o if zone is None else o * zone; return im + (o * k)[..., None]


def look(im, saat, gamma=1.0, kontrast=0.10, warm=0.02, vig=0.16, glanz=0.16, korn=0.011, saett=1.06):
    kl = cv2.resize(np.clip(im - 0.78, 0, 1), (W // 4, H // 4), interpolation=cv2.INTER_AREA); b = cv2.GaussianBlur(kl, (0, 0), 9) * 0.6 + cv2.GaussianBlur(kl, (0, 0), 28) * 0.7; im = im + cv2.resize(b, (W, H)) * glanz * 2.2; im = np.clip(im, 0, 1) ** gamma; im = im + kontrast * (im * im * (3 - 2 * im) - im) * 1.6; g = im @ np.array([0.11, 0.59, 0.30], "f4"); im = g[..., None] + (im - g[..., None]) * saett; t = (g - 0.5)[..., None] * 2; im = im + t * np.array([-warm, 0.0, warm], "f4") + (1 - np.abs(t)) * 0; global _V
    if "_V" not in globals(): y, x = np.mgrid[0:H, 0:W]; _V = (np.clip(np.hypot((x - 540) / 760, (y - 960) / 1240) - 0.55, 0, None) ** 1.7).astype("f4")[..., None]
    im = im * (1 - vig * 1.5 * _V); r = np.random.default_rng(saat); k = cv2.resize(r.normal(0, 1, (H // 2, W // 2)).astype("f4"), (W, H), interpolation=cv2.INTER_LINEAR); return im + (k * korn * (1 - 0.55 * g))[..., None]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("platten"); ap.add_argument("plan"); ap.add_argument("regie"); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--step", type=int, default=1); ap.add_argument("--at"); a = ap.parse_args(); cv2.setNumThreads(1)
    plan = json.loads(Path(a.plan).read_text()); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); sp = importlib.util.spec_from_file_location("regie", a.regie); sys.modules["realcomp"] = sys.modules["__main__"]; re_ = importlib.util.module_from_spec(sp); sp.loader.exec_module(re_); cache = {}; globals()["NAH"] = getattr(re_, "NAH", NAH); streu_ = getattr(re_, "STREU", ()); sys.modules["realcomp"].NAH = NAH
    def S(n):
        if n not in cache:
            while len(cache) > 1: cache.pop(next(iter(cache)))
            cache[n] = Szene(Path(a.platten) / n)
        return cache[n]
    st = plan["stations"]; fps = plan["fps"]
    def bild(t, i): globals()["STREU"] = st[i]["room"] in streu_; c = sc.camera(plan, t, i); return re_.SZENE[st[i]["room"]](t, plan["E"], S(st[i]["room"]), c[:5], sc.view(plan, t), st[i])
    def shot(t):
        i = sc.index(plan, t); im = bild(t, i); bw = plan.get("mischung", 0.16)
        for k, e in ((i, st[i]["t1"]), (i - 1, st[i]["t0"])):
            if 0 <= k < len(st) - 1 and abs(t - e) < bw: m = sm((t - e + bw) / (2 * bw)); return (im if k == i else bild(t, i - 1)) * (1 - m) + (bild(t, k + 1) if k == i else im) * m
        return im
    fr = [int(float(x) * fps) for x in a.at.split(",")] if a.at else range(*[(int(p[0]), min(int(p[1]), plan["frames"])) for p in [(a.frames or f"0:{plan['frames']}").split(":")]][0], a.step)
    for f in fr:
        t = f / fps; v = sc.speed(plan, t); n = int(min(16 if getattr(re_, "SCHLIEREN", False) else 9, max(1, v / 9, *[min(q, max(3, math.ceil(v / 5))) for a_, b_, q in plan.get("schlieren") or [] if a_ <= t < b_ and getattr(re_, "SCHLIEREN", False)]))); im = shot(t)
        for k in range(1, n): im = im + shot(t + k / n * 0.5 / fps)
        cv2.imwrite(str(out / f"f_{f:04d}.jpg"), np.clip(look(im / n, f, **getattr(re_, "LOOK", {})) * 255 + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print("fertig", len(fr))


if __name__ == "__main__": main()
