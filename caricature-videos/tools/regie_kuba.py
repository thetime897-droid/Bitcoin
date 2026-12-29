"""Regie „Kuba-Angriff, echt“: was sich je Szene wann bewegt (Zeiten = Wörter der Sprecherstimme). Wird von realcomp.py geladen."""
import math
import os
from pathlib import Path

import cv2
import numpy as np
from realcomp import F, H, W, Meer, Rauch, frei, lade, lege, punkt, sc, schnee, sm, staubkorn

REAL = Path(os.environ.get("REAL", "/tmp/claude-0/real")); LOOK = dict(gamma=0.86, kontrast=0.12, warm=0.018, vig=0.15, glanz=0.15, saett=1.10)
an = lambda t, a, d: sm((t - a) / d)
aus = lambda t, a, d: 1 - (1 - min(1, max(0, (t - a) / d))) ** 3          # schnell los, weich an
_r, _m = [], {}


def rauch():
    if not _r: _r.append(Rauch(REAL / "puff"))
    return _r[0]


def blitz(im, c, si, P, t, gr=1.6, k=0.55):
    """kurzes warmes Aufleuchten im Rauch statt einer Explosion"""
    if not 0 < t < 0.5: return im
    x, y, z = punkt(c, si, P); r = gr * si[0] * F / z; g = np.exp(-(((np.arange(W) - x) / r) ** 2)[None] - (((np.arange(H) - y) / r) ** 2)[:, None]).astype("f4") * k * min(1, t / 0.05) * (1 - t / 0.5) ** 1.5; return im + (1 - im) * g[..., None] * np.array([0.55, 0.82, 1.0], "f4")


def karte(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); A = S.m["anker"]; H_ = np.array(A["havanna"]); a = E["angriff"] + 0.05
    im = blitz(im, c, si, H_, t - a, 0.8); im = rauch().fahne(im, c, si, H_, t - a, wind=(0.34, 0.05, 0.56), rate=34, gr=(0.13, 0.58), saat=1, dunkel=(0.40, 0.85), dichte=0.7)
    u = an(t, 0.30, 1.35); J = np.array(S.m["frei"]["jet"]["mitte"]); z = H_ + np.array([1.5, 1.6, 2.2]) - J; d = z * u ** 1.25 + np.array([0.05 * math.sin(9 * t), 0, 0.10 * math.sin(6.5 * t) - 0.35 * (1 - an(t, 0, 0.5))]) * (1 - u); w = an(t, 1.7, 1.6)
    d = d + np.array([2.2, 3.5, 2.6]) * w; return frei(im, S, c, si, "jet", d, (1 - 0.70 * u) * (1 - 0.4 * w), dreh=-10 * an(t, 0.1, 0.5) + 16 * u, a=1 - an(t, 2.7, 0.5))


def post(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); j = an(t, E["praez"] - 0.05, 0.22) + an(t, E["gegen"], 0.25); im = frei(im, S, c, si, "handy", j=min(j, 1.999), s=1 + 0.012 * math.exp(-((t - E["praez"] - 0.12) / 0.10) ** 2))
    for n, a, x, z in (("drohne", E["drohnen"] - 0.18, 5.0, 1.4), ("rakete", E["raketen"] - 0.18, 5.0, -0.6)):
        if t > a: u = aus(t, a, 0.7); im = frei(im, S, c, si, n, (x * (1 - u) + 0.03 * math.sin(3 * t), 0, z * (1 - u) + 0.06 * math.sin(4.2 * (t - a))), dreh=(1 - u) * (14 if n == "drohne" else -10) + 1.5 * math.sin(3.1 * t))
    return im


def hafen(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); A = S.m["anker"]; a = E["getroffen"] - 0.02
    for i, (k, v) in enumerate(((1, 0.0), (2, 0.16), (0, 0.42))): P = A["hallen"][k]; im = blitz(im, c, si, P, t - a - v, 1.3, 0.5); im = rauch().fahne(im, c, si, P, t - a - v, wind=(0.62, 0.05, 0.95), rate=22, gr=(0.55, 2.3), saat=5 + i, dunkel=(0.58, 1.02))
    for i in (1, 2): u = (t - E["jets"] + 0.25 - 0.18 * i) / 1.7; im = frei(im, S, c, si, f"jet{i}", (-9.5 + 19 * u, 0, -0.9 + 2.6 * max(u, 0.0) ** 1.4 + 0.08 * math.sin(5 * t + i)), a=1.0 if -0.1 < u < 1.4 else 0)
    return im


def beweis(t, E, S, c, si, st):
    k = E["unabh"] + 0.05; u = min(1, max(0, (t - k) / 0.42)); fall = 3.4 * (1 - u * u); hu = 0.12 * math.sin(math.pi * min(1, max(0, (t - k - 0.42) / 0.16))); da = t > k
    im, _ = S.fest(c, si, [1.0, an(t, k + 0.10, 0.34)]); im = staubkorn(im, t, k=0.22); v = aus(t, E["adrohnen"] - 0.25, 0.9); w = an(t, E["bestaetigt"] - 0.1, 0.8)
    im = frei(im, S, c, si, "drohne", (4.8 * (1 - v) + 0.05 * math.sin(2.1 * t), 0, 1.4 * (1 - v) + 0.08 * math.sin(3.3 * t) + 0.7 * w), dreh=12 * (1 - v) + 2 * math.sin(2.4 * t))
    if da: im = frei(im, S, c, si, "karton", (0, 0, fall + hu), dreh=(1 - u) * -9)
    q = t - k - 0.42
    if 0 < q < 1.1:
        for i in range(12): r = np.random.default_rng(i); w_ = (i - 5.5) / 5.5; x, y, z = punkt(c, si, (1.25 + w_ * (1.2 + 0.9 * aus(q, 0, 1.0)), 2.6, 0.05 + 0.16 * r.random())); im = rauch().teil(im, x, y, (0.35 + 0.5 * aus(q, 0, 1.0)) * si[0] * F / z, r.uniform(0, 360), i, 0.20 * (1 - q / 1.1), 0.86)
    return im


def naehe(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); G = np.array(S.m["anker"]["weg"]); ort = lambda u: np.array([np.interp(u * 30, np.arange(31), G[:, i]) for i in range(3)]); a, b = G[0], G[-1]; k = E["florida"] - 0.15; r = aus(t, k, 0.5); u = 1 - (1 - min(1, max(0, (t - E["florida"] - 0.1) / (E["hundert"] + 0.2 - E["florida"])))) ** 3
    if r <= 0: return im
    if u > 0.002:
        p, q = np.array(punkt(c, si, a)[:2]), np.array(punkt(c, si, ort(u))[:2]); L = float(((q - p) ** 2).sum()) ** 0.5 + 1e-3; n = (q - p) / L
        m = lambda x0, y0, x1, y1: np.clip(L - ((np.arange(x0, x1)[None] - p[0]) * n[0] + (np.arange(y0, y1)[:, None] - p[1]) * n[1]) + 0.5, 0, 1).astype("f4")
        im = frei(im, S, c, si, "band", (0, 0, 0), maske=m, schatten=(10, 16, 1.0, 7, 0.34)); im = frei(im, S, c, si, "haken", ort(u) - b)
    ru = 0.02 * math.sin(34 * t) * (1 - u) * (u > 0); return frei(im, S, c, si, "rolle", (0, 0, (1 - r) * 1.6 + ru), s=0.75 + 0.25 * r, a=min(1, 2 * r), schatten=(12, 20, 1.0, 9, 0.35 * r))


def himmel_aus(bild):
    h, w = bild.shape[:2]
    def f(q): u = (np.arctan2(q[..., 0], q[..., 1]) / math.tau + 0.5) * w; v = (0.5 - np.arcsin(np.clip(q[..., 2], -1, 1)) / math.pi) * h; return cv2.remap(bild, (u - 0.5).astype("f4"), np.minimum(v - 0.5, h / 2 - 3).astype("f4"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    return f


def schiffe(t, E, S, c, si, st):
    if "meer" not in _m: g = lade(S.p / "himmel.png"); g[g.shape[0] // 2:] = g[g.shape[0] // 2 - 4]; _m["meer"] = Meer(); _m["h"] = himmel_aus(g); _m["hw"] = himmel_aus(cv2.GaussianBlur(cv2.resize(g, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA), (0, 0), 5))
    M, hi, hw = _m["meer"], _m["h"], _m["hw"]; k, cx, cy = si; R = sc.basis(c[3], c[4]); u, v = np.meshgrid((np.arange(W) + 0.5 - cx) / k / F, (np.arange(H) + 0.5 - cy) / k / F); D = (np.stack([u, -v, -np.ones_like(u)], -1) @ R.T).astype("f4"); D /= np.linalg.norm(D, axis=-1, keepdims=True); im = hi(D)
    e, a = math.radians(36), math.radians(-45); s = np.array([math.cos(e) * math.sin(a) * 1.0, 0.55, 0.62]); s /= np.linalg.norm(s); o, al, f = M.bild(t, c, si, hw, (s, 1.0), R); im = im * (1 - al[..., None]) + o * al[..., None]
    B, K = E["blockade"], E["schiff"]; tx = 11 * (1 - aus(t, st["t0"] - 0.9, B - st["t0"] + 1.1)); tx += 4.2; kx = 13 * (1 - aus(t, K - 0.35, 1.7)); teile = []
    teile.append(("tanker", (tx, 0, 0.05 * math.sin(1.3 * t)), 0.35 * math.sin(1.1 * t), 1.0, 1 - 0.0 * an(t, K, 0.5)))
    if t > B - 0.2: w = aus(t, B - 0.15, 0.7); teile.append(("bojen", (0, 0, -1.2 * (1 - w) + 0.03 * math.sin(2.4 * t)), 0.25 * math.sin(2.0 * t), 1.0, min(1, 1.6 * w)))
    if t > K - 0.35: teile.append(("kriegsschiff", (kx, 0, 0.04 * math.sin(1.6 * t + 1)), 0.5 * math.sin(1.2 * t), 1.0, 1.0))
    N = min(H, int(cy + k * F * 4)); 
    for n, d, dr, s_, q in teile:
        m = S.m["frei"][n]; mi = np.array(m["mitte"], float) + d; fuss = np.array([mi[0], mi[1], -0.55]); x, y, z = punkt(c, si, fuss)
        if z < 0.5 or f is None: continue
        L = np.zeros((H, W, 4), "f4"); sp = _ebene(L, S, c, si, n, d, dr, s_); y0 = int(np.clip(y, 2, H - 2)); yy, xx = np.mgrid[0:H, 0:W].astype("f4"); my = 2 * y0 - yy; amp = float(60 * k * 9 / max(z, 4)); ro = cv2.remap(sp, xx + f[..., 0] * amp, my + f[..., 1] * amp * 2.2, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); ro[:y0] = 0; ro = cv2.GaussianBlur(ro, (1, 0) if False else (3, 9), 0); g = 0.50 * q * np.exp(-np.maximum(yy - y0, 0) / (260 * k))[..., None]; im = im * (1 - ro[..., 3:] * g) + ro[..., :3] * 0.62 * g
        ub = np.clip((y0 + 1.5 + 2.5 * np.sin(xx[:1] * 0.045 + t * 3) * k - yy) / 2, 0, 1)[..., None] if n != "bojen" else 1; sp = sp * ub; im = im * (1 - sp[..., 3:] * q) + sp[..., :3] * q
        if n == "kriegsschiff" and n in S.m["frei"]:                                           # Bugwelle und Schaumlinie am Rumpf
            sch = cv2.GaussianBlur(np.max(sp[max(0, y0 - 14):y0, :, 3], 0)[None], (31, 1), 0)[0] if y0 > 14 else np.zeros(W, "f4"); r_ = M.rausch; ra = r_[(np.arange(40) * 5)[:, None] % 256, ((np.arange(W) + int(t * 210)) // 3)[None] % 256]; band = np.exp(-((np.arange(40) - 14) / (7 + 5 * (kx > 0.4))) ** 2)[:, None] * np.clip(0.55 + 0.45 * ra, 0, 1) * sch[None] * 0.9; yA = max(0, y0 - 14); yB = min(H, yA + 40); im[yA:yB] = im[yA:yB] * (1 - band[:yB - yA, :, None]) + 0.93 * band[:yB - yA, :, None]
    for i in (1, 2, 3): u_ = (t - E["jetzt"] - 0.02 - 0.07 * i) / 1.35; im = frei(im, S, c, si, f"jet{i}", (-10 + 14.0 * u_, 0, -1.2 + 2.0 * u_), a=1.0 if -0.2 < u_ < 1.6 else 0, dreh=-2 * u_)
    P, _ = S.fest_a(c, si) ; return im * (1 - P[..., 3:]) + P[..., :3]


def _ebene(L, S, c, si, n, d, dr, s):
    """Freisteller einzeln in ein leeres RGBA-Bild"""
    a = frei(np.zeros((H, W, 3), "f4"), S, c, si, n, d, s, dr); b = frei(np.ones((H, W, 3), "f4"), S, c, si, n, d, s, dr); L[..., :3] = a; L[..., 3] = np.clip(1 - (b - a).mean(-1), 0, 1); return L


def kontert(t, E, S, c, si, st):
    b = E["bruch"] + 0.02; g = max(0.0, t - b); u = min(1, g / 0.55); ge = u * u * (3 - 2 * u); im, _ = S.fest(c, si, [1.0, 1.0]); n = (t * 0.62) % 1 * 16
    wort = lambda im, n, a: im if t < a else frei(im, S, c, si, n, maske=_wisch(c, si, S, n, aus(t, a, 0.34)))
    for n_, a in (("w1", E["vaterland"] - 0.08), ("w2", E["oder1"] - 0.05), ("w3", E["tod"] - 0.05)): im = wort(im, n_, a)
    im = frei(im, S, c, si, "fahne", j=n); f = (0.5, 6.0, 0.5); f2 = (2.9, 6.0, 0.5); wb = 0.35 * math.sin(38 * g) * math.exp(-6 * g) if g else 0
    im = frei(im, S, c, si, "rechts", (0.10 * ge, 0, 0), dreh=-6.5 * ge + wb, um=f2); im = frei(im, S, c, si, "links", (-0.06 * ge, 0, -0.02 * ge), dreh=5.0 * ge - wb, um=f)
    if 0 < g < 2.2:
        for i in range(26):                                                                    # Brösel fallen, Steinstaub steigt
            r = np.random.default_rng(i + 40); z0 = r.uniform(0.7, 3.4); q = g - r.uniform(0, 0.35)
            if q <= 0: continue
            vx, vz = r.normal() * 0.8, r.uniform(0.2, 1.5); z = z0 + vz * q - 4.9 * q * q; x = 1.7 + r.normal() * 0.08 + vx * q
            if z < 0.54: tl = (vz + math.sqrt(vz * vz + 19.6 * (z0 - 0.54))) / 9.8; x = 1.7 + vx * tl + vx * 0.15 * min(1, (q - tl) * 3); z = 0.54
            px, py, pz = punkt(c, si, (x, 5.75, z)); gr = r.uniform(0.025, 0.075) * si[0] * F / pz; w = r.uniform(0, 6.28) + (0 if z <= 0.54 else 9 * q); P = np.array([[px + gr * (0.8 + 0.4 * math.sin(k * 2.7 + i)) * math.cos(w + k * 1.257), py - gr * (0.8 + 0.4 * math.sin(k * 2.7 + i)) * math.sin(w + k * 1.257)] for k in range(5)]); o = im.copy(); to = r.uniform(0.42, 0.68); cv2.fillPoly(o, [np.round(P * 16).astype(int)], (to * 0.86, to * 0.95, to), cv2.LINE_AA, 4); al = 1 - an(q, 1.6, 0.5); im = im * (1 - al) + o * al if al < 1 else o
        for i in range(14): r = np.random.default_rng(i + 80); x, y, z = punkt(c, si, (1.7 + r.normal() * (0.15 + 0.5 * g), 5.7, 0.8 + 2.6 * i / 14 + 0.25 * g)); im = rauch().teil(im, x, y, (0.30 + 0.9 * aus(g, 0, 1.6)) * si[0] * F / z, r.uniform(0, 360) + 12 * g, i, 0.30 * min(1, g / 0.08) * (1 - g / 2.2) ** 1.4, 1.25)
    return im * 1.16


def _wisch(c, si, S, n, u):
    """Farbe erscheint von links nach rechts, mit rauer Kante"""
    m = S.m["frei"][n]["mitte"]; x0, x1 = (punkt(c, si, (m[0] + s, m[1], m[2]))[0] for s in (-2.1, 2.1)); k = x0 + (x1 - x0) * u * 1.08
    return lambda a, b, d, e: np.clip((k + 14 * np.sin(np.arange(b, e) * 0.21)[:, None] - np.arange(a, d)[None]) / 26 + 0.5, 0, 1).astype("f4")


def kreml(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); return schnee(frei(im, S, c, si, "fahne", j=(t * 0.62) % 1 * 16), t, 230, k=0.85)


def drohung(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); w = an(t, E["aktuell"] - 0.25, 1.25)
    for i in (8, 7, 6, 5, 4, 3, 2, 1, 0):
        a = E["droht"] - 0.45 if i == 0 else E["viel"] - 0.12 + 0.045 * i; u = aus(t, a, 0.95 if i else 0.8)
        if u <= 0: continue
        s = 0 if i == 0 else (-1 if i % 2 else 1); m = np.array(S.m["frei"][f"jet{i}"]["mitte"]); d = np.array([s * 7.5 * (1 - u), (0 if i else 26) * (1 - u), (3.0 if i == 0 else 1.0) * (1 - u) + 0.05 * math.sin(2.6 * t + i * 1.7)]) + np.array([(m[0] - 1) * 0.5, 26, 14]) * w ** 1.6; im = frei(im, S, c, si, f"jet{i}", d, dreh=-s * 16 * (1 - u) + 1.2 * math.sin(2 * t + i), a=1 - an(t, E["aktuell"] + 0.65, 0.35))
    return im


def waage(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); D, L = S.m["anker"]["dreh"], S.m["anker"]["arm"]; w = 1.2 * math.sin(2.2 * t)
    for a, z in ((E["schlaegt2"] - 0.05, -9.5), (E["verhandelt"] - 0.1, 9.5), (E["reden"] - 0.05, 4.5)):
        d = t - a
        if d > 0: w += (z - w) * (1 - math.exp(-4.2 * d) * (math.cos(6.0 * d) + 0.5 * math.sin(6.0 * d)))
    b = math.radians(w); im = frei(im, S, c, si, "balken", dreh=w, um=D)
    for n, s in (("schaleL", -1), ("schaleR", 1)): im = frei(im, S, c, si, n, (s * L * (math.cos(b) - 1), 0, s * L * math.sin(b)), dreh=0.9 * math.sin(2.9 * t + s) + 0.12 * w, um=(D[0] + s * L, D[1], D[2]))
    return im


def ende(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); z = [E["es"] + 0.10, E["was2"] + 0.0, E["postet"] - 0.35]; j = sum(an(t, a, 0.22) for a in z); return frei(im, S, c, si, "handy", j=min(j, 3), s=1 + sum(0.014 * math.exp(-((t - a - 0.12) / 0.09) ** 2) for a in z))


SZENE = {f.__name__: f for f in (karte, post, hafen, beweis, naehe, schiffe, kontert, kreml, drohung, waage, ende)}


def _warm(f):
    """Innenräume: warmes Fensterlicht statt Kaltstich (BGR)"""
    return lambda *a: np.clip(f(*a) * np.array([0.90, 1.00, 1.055], "f4") * 1.07, 0, 1)


for _n in ("post", "waage", "ende"): SZENE[_n] = _warm(SZENE[_n])
