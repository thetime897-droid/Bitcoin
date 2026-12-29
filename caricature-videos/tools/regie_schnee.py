"""Regie „Schnee in NRW, 3 Dinge“ (10 Szenen): was sich je Szene wann bewegt. Zeiten = Wörter (E). Wird von realcomp.py geladen."""
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from realcomp import F, H, W, frei, punkt, sc, sm, staubkorn

sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).parent / "blender")]
import schnee_wisch as SW  # noqa: E402
from regie_tank import regen, ringe, scheibe  # noqa: E402

LOOK = dict(gamma=0.90, kontrast=0.11, warm=0.012, vig=0.14, glanz=0.14, saett=1.06); NAH = 0.10; STREU = (); SCHLIEREN = True
KAMM = json.loads((Path(__file__).resolve().parents[1] / "examples/schnee_kamm.json").read_text())                  # Schneekante der Wehe (auch Maske für den Panda)
an = lambda t, a, d: sm((t - a) / d)
_R = cv2.GaussianBlur(np.pad(np.random.default_rng(5).random((256, 256)).astype("f4"), 16, "wrap"), (0, 0), 3)[16:-16, 16:-16]; _R = (_R - _R.mean()) / _R.std()


def rausch(x, y, s=1.0):
    """weiches, kachelbares Rauschen an Weltpunkten"""
    x, y = np.broadcast_arrays(x, y)
    return cv2.remap(_R, ((x * s) % 256).astype("f4"), ((y * s) % 256).astype("f4"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)


def welt(c, si, d):
    """Weltpunkt je Bildpunkt aus der Tiefe d (H×W)"""
    k, cx, cy = si; R = sc.basis(c[3], c[4]); yy, xx = np.mgrid[0:H, 0:W].astype("f4"); V = np.stack([(xx - cx) / k / F, -(yy - cy) / k / F, -np.ones_like(xx)], -1) @ R.T.astype("f4"); return V, *(c[i] + V[..., i] * d for i in range(3))


gross = lambda d: cv2.resize(d.astype("f4"), (W, H), interpolation=cv2.INTER_LINEAR)


def flocken(im, t, c, si, n=420, box=((-3, 3), (.25, 9), (-.5, 4.5)), wind=(-.12, 0), v=.95, r=.0075, saat=1, k=1.0, scharf=2.6, zeile=1 / 60):
    """Schneefall im Raum: jede Flocke hat Ort und Tiefe, nahe Flocken sind groß und weich, Belichtung zieht schnelle zu Strichen"""
    q = np.random.default_rng(saat); (x0, x1), (y0, y1), (z0, z1) = box; A = q.random((n, 5)); lay = [np.zeros((H, W), "f4"), np.zeros((H // 4, W // 4), "f4")]
    for a, b, e, g, p in A:
        y = c[1] + y0 + (y1 - y0) * b ** 1.5; br = max(1, (y - c[1]) * .75); sp = v * (.7 + .6 * g); z = z1 - (e * (z1 - z0) + t * sp) % (z1 - z0); x = c[0] + ((a * 2 - 1) * br + wind[0] * t * (.7 + .6 * g) + .10 * math.sin(t * 1.7 + p * 6.3) + br) % (2 * br) - br; u = zeile
        X, Y, Z = punkt(c, si, (x, y, z)); X2, Y2, _ = punkt(c, si, (x - wind[0] * u * (.7 + .6 * g), y, z + sp * u))
        if Z < .15 or not (-90 < X < W + 90 and -90 < Y < H + 90): continue
        R = r * (.6 + .8 * p) * F / Z; un = abs(1 / Z - 1 / scharf) * 9; al = min(.95, .95 * (R / (R + un)) ** 1.1); R2 = max(.75, R + un * .8); i = 1 if R2 > 7 else 0; m = (1, .25)[i]; cv2.line(lay[i], (int(X * m * 8), int(Y * m * 8)), (int(X2 * m * 8), int(Y2 * m * 8)), float(al), max(1, int(round(R2 * 2 * m))), cv2.LINE_AA, 3)
    o = np.maximum(cv2.GaussianBlur(lay[0], (0, 0), .7), cv2.resize(cv2.GaussianBlur(lay[1], (0, 0), 1.5), (W, H))); return im + (np.array([.98, .97, .96], "f4") - im) * (np.clip(o, 0, 1) * k)[..., None]


def weiss(im, k=1.0):
    """Schnee wird heller und kühler, bunte Flächen (Latte, Dächer) bleiben"""
    hi, lo = im.max(2), im.min(2); m = np.clip((.30 - (hi - lo) / np.maximum(hi, .05)) / .14, 0, 1) * np.clip((hi - .34) / .22, 0, 1) * k; m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]; return im * (1 + m * (np.array([1.24, 1.15, 1.09], "f4") - 1))


def pegel(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); im = weiss(im); P = np.array([p[:2] for p in (punkt(c, si, q) for q in KAMM) if p[2] > .3]); P = P[np.argsort(P[:, 0])]
    def ueber(x0, y0, x1, y1): ky = np.interp(np.arange(x0, x1), P[:, 0], P[:, 1])[None]; ky = ky + 2.5 * np.sin(np.arange(x0, x1) * .19)[None]; return np.clip((ky + 1 - np.arange(y0, y1)[:, None]) / 3, 0, 1).astype("f4")
    im = frei(im, S, c, si, "latte", um=(.36, -.16, .22), maske=ueber); return flocken(im, t, c, si, 520, r=.0068, saat=3, k=.92)


def zeitung(t, E, S, c, si, st):
    """Hand wischt den Schnee weg: frei ist, wo die Hand schon war; am Rand schiebt sich ein kleiner Wall auf. Danach malt ein roter Stift einen Kringel"""
    a, d = S.fest(c, si, [1.0, 0.0]); b, _ = S.fest(c, si, [0.0, 1.0]); a, b = weiss(a, .7), weiss(b, .9); V, x, y, _ = welt(c, si, gross(d)); q = (SW.TISCH - c[2]) / np.minimum(V[..., 2], -1e-3); x, y = c[0] + V[..., 0] * q, c[1] + V[..., 1] * q
    x0, y0 = int(0), 0; f = 4; xs, ys = x[::f, ::f], y[::f, ::f]; D = np.full(xs.shape, 9., "f4"); a0 = E["wischt"]; n = int(max(0, (min(t, a0 + 1.6) - a0)) * 60)
    for i in range(n + 1 if t > a0 else 0): px, py, _ = SW.wisch(a0 + i / 60, E); D = np.minimum(D, np.hypot(xs - px, (ys - py) * 1.05))
    D = cv2.resize(D, (W, H), interpolation=cv2.INTER_LINEAR) + .007 * rausch(x, y, 900) + .003 * rausch(x, y, 3400); m = np.clip((.100 - D) / .006, 0, 1)[..., None]; wall = np.exp(-((D - .107) / .010) ** 2)[..., None] * (D < 1)[..., None]; schatten = np.exp(-((D - .093) / .012) ** 2)[..., None]
    im = b * (1 + .16 * wall) * (1 - m) + a * (1 - .42 * schatten) * m
    if t > E["kringel"]:
        o = np.zeros((H, W), "f4"); n = int(min(1, (t - E["kringel"]) / .62) * 60); P = [punkt(c, si, SW.ring(E["kringel"] + .62 * i / 60, E)) for i in range(n + 1)]
        for i, (p, w) in enumerate(zip(P, P[1:])): cv2.line(o, (int(p[0] * 8), int(p[1] * 8)), (int(w[0] * 8), int(w[1] * 8)), 1., int(8 + 3 * math.sin(i * .13)), cv2.LINE_AA, 3)
        o = (cv2.GaussianBlur(o, (0, 0), .8) * (.86 + .10 * np.clip(rausch(x, y, 5200), -1, 1)))[..., None]; im = im * (1 - o) + o * np.array([.10, .06, .74], "f4") * (.45 + .6 * a)
    return flocken(im, t, c, si, 200, ((-1, 1), (.10, .9), (.8, 1.9)), v=.30, r=.0011, saat=5, k=.85, scharf=.75)


GRAD = lambda g: 1.795 - (1080 - (g + 20) * 15.4) / 1300 * .495
def temp(t, E):
    """Beispielwerte: erst mild, bei „kälter“ knapp über null"""
    u = min(1, max(0, (t - E["silvester"] + .10) / (E["kaelter"] + .16 - E["silvester"] + .10))); return 12 - 11 * sm(u) + .5 * math.sin(26 * max(0, t - E["kaelter"] - .1)) * math.exp(-6 * max(0, t - E["kaelter"] - .1))


def thermometer(t, E, S, c, si, st):
    w = sm((12 - temp(t, E)) / 11 * 1.3 - .3); im, d = S.fest(c, si, [1.0, 0.0]); b, _ = S.fest(c, si, [0.0, 1.0]); V, x, y, z = welt(c, si, gross(d)); fr = np.clip((w * 1.5 - .25 - (1.86 - z) * .9 + .10 * rausch(x, z, 700)) / .16, 0, 1)[..., None]; im = im * (1 - fr) + b * fr      # Frost kriecht von oben herunter
    o = np.zeros((H, W), "f4"); p, q = punkt(c, si, (0, .043, GRAD(-20))), punkt(c, si, (0, .043, GRAD(temp(t, E)))); br = .0036 * si[0] * F / p[2]; cv2.line(o, (int(p[0] * 8), int(p[1] * 8)), (int(q[0] * 8), int(q[1] * 8)), 1., int(br * 2), cv2.LINE_AA, 3); o = cv2.GaussianBlur(o, (0, 0), 1.0); xx = (np.arange(W) - p[0]) / br; ro = np.clip(1.05 - .45 * xx ** 2 + .55 * np.exp(-((xx + .35) / .16) ** 2), .2, 1.6)[None, :, None].astype("f4")
    im = im * (1 - o[..., None]) + o[..., None] * np.array([.10, .07, .80], "f4") * ro; return flocken(im, t, c, si, 260, ((-1, 1), (.12, .55), (1.2, 1.95)), v=.45, r=.0014, saat=7, k=.9 * w, scharf=.5)


def berge(t, E, S, c, si, st):
    """Schneegrenze wandert herunter bis 300–400 m (1 Einheit = 100 m), das Band leuchtet auf, Wolkenschatten ziehen"""
    g, d = S.fest(c, si, [1.0, 0.0]); b, _ = S.fest(c, si, [0.0, 1.0]); b = weiss(b, .9); D = gross(d); V, x, y, z = welt(c, si, D); la = D < 60; u = an(t, E["neujahr"] - .1, E["m400"] - E["neujahr"] + .1); L = 8.6 - 5.4 * u; m = np.where(la, np.clip((z - L + .32 * rausch(x, y, 26)) / .35, 0, 1), 1)[..., None]; im = g * (1 - m) + b * m
    s = np.sin(x * .42 + t * .5) * np.sin(y * .35 - t * .3 + 1); im = im * (1 - .16 * np.clip(s, 0, 1) * la)[..., None]; h = an(t, E["m300"] - .12, .5); px = np.maximum(D / F, 1e-4)
    if h > 0:
        ba = np.clip((z - 3.0) / .05, 0, 1) * np.clip((4.0 - z) / .05, 0, 1) * la * (y > -3) * h; im = im * (1 - ba[..., None] * np.array([.0, .07, .15], "f4"))
        for q, a in ((3.0, E["m300"] - .12), (4.0, E["m400"] - .12)): v = an(t, a, .6); li = np.clip((.030 - np.abs(z - q)) / px / 1.2 + .5, 0, 1) * la * (y > -3) * np.clip((v * 22 - 11 - x) * 1.5, 0, 1); li = cv2.GaussianBlur(li.astype("f4"), (0, 0), .8)[..., None]; im = im * (1 - li * .92) + li * .92 * np.array([1., .99, .97], "f4")
    ob = np.clip((1250 - np.arange(H)[:, None]) / 380, 0, 1).astype("f4")[..., None]; f = flocken(im, t, c, si, 520, ((-3, 3), (.6, 7), (1.5, 8)), v=1.1, r=.012, saat=9, k=.9 * an(t, E["rechnet"], 1.2), scharf=5); return im * (1 - ob) + f * ob


def tal(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); im = ringe(im, t, c, si, 120, (-2.2, 1.8), (-1.8, 7), k=.75); return regen(im, t, c, si, 760, (-4.5, 4.5), (-2.6, 9), saat=4, k=1.5)


def sturm(im, t, c, si, n=300, saat=11, k=1.0):
    """Schnee waagerecht im Sturm + Schneefahnen über dem Boden"""
    im = flocken(im, t, c, si, n, ((-3, 3), (.3, 8), (-.4, 4.2)), wind=(9.5, 0), v=1.7, r=.0072, saat=saat, k=k, zeile=1 / 45); y = np.arange(H)[:, None].astype("f4"); x = np.arange(W)[None].astype("f4"); hz = punkt(c, si, (0, 60, 0))[1]; s = np.clip((y - hz) / 700, .02, 2); a = np.clip(rausch(x / (12 * s ** .5) - t * 260, 60 / s, 1.0) * .5 + rausch(x / (5 * s ** .5) - t * 420, 23 / s + 90, 1.0) * .4 - .15, 0, 1) * (y > hz + 4) * np.clip((y - hz) / 60, 0, 1) * .55 * k
    return im + (.96 - im) * cv2.GaussianBlur(a.astype("f4"), (0, 0), sigmaX=6, sigmaY=1.5)[..., None]


def windsack(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); im = weiss(im, .9); im = frei(im, S, c, si, "sack", j=((t * 26) % 24), dreh=2.5 * math.sin(t * 5.1) + 1.5 * math.sin(t * 8.3), um=(-.35, .9, 2.72)); return sturm(im, t, c, si)


def kipp(t, E):
    """Grad: Böe drückt die Rakete um, sie pendelt in der schrägen Lage aus"""
    q = t - E["kipp"]; return 1.6 * math.sin(t * 9) * (q < 0) if q < 0 else -19 * (1 - math.exp(-7 * q) * math.cos(11 * q))


def rakete(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); im = im * (1 + .05 * math.sin(t * 13) * math.sin(t * 4.7)); im = frei(im, S, c, si, "rakete", (-.27, 0, 0), dreh=kipp(t, E), um=(.52, 0, -.06), schatten=(16, 5, 1.0, 10, .22)); return flocken(im, t, c, si, 360, wind=(2.6, 0), v=1.1, r=.0070, saat=13, k=.8)


def strasse(t, E, S, c, si, st):
    """Fahrt über die glatte Straße: Schneefahnen treiben quer, bei „Glätte“ läuft ein Lichtreflex über das Eis"""
    im, d = S.fest(c, si, [1.0]); im = weiss(im, .6); D = gross(d); V, x, y, z = welt(c, si, D); ku = -1.0 - .012 * np.maximum(0, y - 2) ** 1.7; bo = (z < .10) & (D < 60); fahr = cv2.GaussianBlur((bo & (np.abs(x - ku) < 1.72)).astype("f4"), (0, 0), 2)
    a = np.clip(rausch(x * 9 - t * 26, y * 34, 1.0) * .55 + rausch(x * 24 - t * 60, y * 80 + 40, 1.0) * .35 - .25, 0, 1) * bo * np.clip(1.2 - D / 26, 0, 1) * .5; im = im + (np.array([.80, .76, .72], "f4") - im) * cv2.GaussianBlur(a.astype("f4"), (0, 0), 1.6)[..., None]
    u = t - E["glaette"] + .05
    if u > 0: g = np.exp(-((y - (-1.5 + 17 * min(1, u / 1.5))) / (1.1 + 2 * u)) ** 2) * fahr * np.clip(.55 + .45 * rausch(x, y, 30), 0, 1.3); im = im + (g * .62)[..., None] * np.array([1., .93, .82], "f4") * (.35 + im)
    im = frei(im, S, c, si, "schild"); im = frei(im, S, c, si, "pfosten"); return flocken(im, t, c, si, 380, wind=(1.6, 0), v=1.1, r=.0070, saat=17, k=.75)


HOEHEN = (.10, .14, .18, .22, .26, .30)
def stand(t, E):
    """Schneehöhe (Stufe 0–5): mal hoch, mal tief, niemand weiß es genau"""
    P = [(st_, v) for st_, v in ((E["drittens"] - .8, 1.5), (E["d30"] - .30, 1.6), (E["zentimeter"] + .02, 4.2), (E["zentimeter"] + .42, 4.3), (E["keine"] - .02, 1.0), (E["sichere"] + .12, 3.8), (E["vorhersage"] + .10, .4), (E["vorhersage"] + .70, 2.2), (99, 2.2))]
    for (a, p), (b, q) in zip(P, P[1:]):
        if t < b: return p + (q - p) * sm((t - a) / (b - a))
    return 2.2


def schwanken(t, E, S, c, si, st):
    v = min(4.999, max(0, stand(t, E))); i = int(v); w = v - i; alt = S.bild; S.bild = {(0, 0): alt[0, i], (0, 1): alt[0, i + 1]}; im, _ = S.fest(c, si, [1 - w, w]); S.bild = alt; im = weiss(im, .8); return flocken(im, t, c, si, 460, r=.0070, saat=19, k=.9)


def fuellung(t, E):
    """Anteil je Zylinder: links bis 30 cm, rechts bis 15 cm"""
    a = E["so"] - .10; return sm((t - a) / (E["einzelne"] + .42 - a)), sm((t - E["einzelne"] - .10) / (E["wettermodelle"] + .30 - E["einzelne"]))


def modelle(t, E, S, c, si, st):
    im, d = S.fest(c, si, [1.0]); aus = cv2.GaussianBlur((gross(d) > 3.2).astype("f4"), (0, 0), 1)[..., None]; im = im + (flocken(im, t, c, si, 260, ((-2, 2), (2.8, 6), (.2, 3)), v=.6, r=.010, saat=23, k=.8, scharf=3.5) - im) * aus; q = np.random.default_rng(29)
    for n, u, x0, ho, N in zip(("links", "rechts"), fuellung(t, E), (-.215, .215), (.30, .15), (23, 13)):
        vor = im; im = frei(im, S, c, si, n, j=round(u * N)); g_ = cv2.GaussianBlur((np.abs(im - vor).max(2) > .02).astype("f4"), (0, 0), 2)[..., None]; im = im + (weiss(im, 1.5) - im) * g_; o = np.zeros((H, W), "f4")
        if .004 < u < .985:
            for a, b, e, g in q.random((70, 4)):                                                       # Flocken rieseln ins Glas
                w = a * math.tau; r = .080 * b ** .5; zz = .985 + .55 - ((e * .55 + t * (.55 + .3 * g)) % .55)
                if zz < .987 + ho * u: continue
                X, Y, Z = punkt(c, si, (x0 + r * math.cos(w), r * math.sin(w), zz)); cv2.circle(o, (int(X * 8), int(Y * 8)), int((1.3 + 2.2 * g) * 8), .85, -1, cv2.LINE_AA, 3)
            im = im + (.98 - im) * cv2.GaussianBlur(o, (0, 0), .8)[..., None]
        else: q.random((70, 4)) if False else None
    return im


SZENE = {f.__name__: f for f in (pegel, zeitung, thermometer, berge, tal, windsack, rakete, strasse, schwanken, modelle)}
