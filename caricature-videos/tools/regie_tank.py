"""Regie „Tanken, 3 Dinge“ (9 Szenen): was sich je Szene wann bewegt. Zeiten = Wörter (E). Wird von realcomp.py geladen."""
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from realcomp import F, H, W, frei, punkt, sc, sm, staubkorn

sys.path[:0] = [str(Path(__file__).parent / "real"), str(Path(__file__).parent / "blender")]
import tank_blatt as TB  # noqa: E402
import tank_kappe as TK  # noqa: E402
from bilder_tank import breite, sieben  # noqa: E402

LOOK = dict(gamma=0.90, kontrast=0.10, warm=0.012, vig=0.16, glanz=0.20, saett=1.05); NAH = 0.10; STREU = ("nacht",); SCHLIEREN = True
an = lambda t, a, d: sm((t - a) / d)
aus = lambda t, a, d: 1 - (1 - min(1, max(0, (t - a) / d))) ** 3
LED = np.array([0.10, 0.46, 1.0], "f4")


# ------------------------------------------------------------------------------------------------ Bausteine
def scheibe(im, r):
    """Unschärfe wie im Objektiv: runde Zerstreuungskreise, helle Punkte bleiben hell"""
    if r < 0.8: return im
    q = 2 if r > 5 else 1; a = cv2.resize(im, (W // q, H // q), interpolation=cv2.INTER_AREA) if q > 1 else im; r = r / q; n = int(math.ceil(r)) * 2 + 1; y, x = np.mgrid[0:n, 0:n] - n // 2; k = np.clip(r + .5 - np.hypot(x, y), 0, 1).astype("f4"); k /= k.sum()
    b = np.clip(a, 0, 1) ** 2.4; b = b + np.clip(b - .72, 0, 1) * 5; b = cv2.filter2D(b, -1, k, borderType=cv2.BORDER_REFLECT); b = np.clip(b, 0, None) ** (1 / 2.4); return np.clip(cv2.resize(b, (W, H), interpolation=cv2.INTER_LINEAR) if q > 1 else b, 0, 1.25)


def tiefenschaerfe(im, d, grenze, fern, nah):
    """ferne und nahe Ebene getrennt unscharf (Ferne wird hinter den nahen Kanten weitergemalt, damit kein Saum entsteht)"""
    if fern < .8 and nah < .8: return im
    m = cv2.GaussianBlur((cv2.resize(d.astype("f4"), (W, H), interpolation=cv2.INTER_LINEAR) > grenze).astype("f4"), (0, 0), 1.0)[..., None]; r = max(fern, nah, 4); f = im * m + cv2.GaussianBlur(im * m, (0, 0), r) / np.maximum(cv2.GaussianBlur(m, (0, 0), r)[..., None], .04) * (1 - m); f = scheibe(f, fern)
    n, a = im * (1 - m), 1 - m
    if nah >= .8: n, a = cv2.GaussianBlur(n, (0, 0), nah * .55), cv2.GaussianBlur(a, (0, 0), nah * .55)[..., None]
    return f * (1 - a) + n


def regen(im, t, c, si, n, x, y, saat=1, k=1.0, vmax=1.5):
    """Regen im Raum: jeder Tropfen fällt mit 7,5 m/s, Belichtung 1/45 s, hell nur vor Licht"""
    if k < .01: return im
    r = np.random.default_rng(saat); X, Y, Z = r.uniform(*x, n), r.uniform(*y, n), r.uniform(0, 5, n); o = np.zeros((H, W), "f4")
    for a, b, z0, g in zip(X, Y, Z, r.uniform(.5, 1, n)):
        z = (z0 - t * 7.5) % 5.2; p, q = punkt(c, si, (a, b, z)), punkt(c, si, (a + .012, b, z + .17))
        if p[2] < .5 or not (-50 < p[0] < W + 50 and -200 < p[1] < H + 200): continue
        cv2.line(o, (int(p[0] * 8), int(p[1] * 8)), (int(q[0] * 8), int(q[1] * 8)), float(g * min(1, 1.6 / p[2] ** .5) * .55), 2 if p[2] < 2.2 else 1, cv2.LINE_AA, 3)
    l = cv2.resize(cv2.GaussianBlur(cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H)); return im + cv2.GaussianBlur(o, (0, 0), .7)[..., None] * (l * 1.3 + .055) * k


def ringe(im, t, c, si, n, x, y, saat=3, k=1.0, extra=()):
    """Tropfen schlagen auf dem nassen Boden auf: Ringe laufen auseinander"""
    r = np.random.default_rng(saat); L = [(a, b, (t / T + p) % 1, .10 * g, 1.0) for a, b, p, T, g in zip(r.uniform(*x, n), r.uniform(*y, n), r.random(n), r.uniform(.5, .8, n), r.uniform(.6, 1.2, n))] + [(a, b, u, g, 2.2) for a, b, u, g in extra if 0 < u < 1]; o = np.zeros((H, W), "f4")
    for a, b, u, g, st in L:
        px, py, z = punkt(c, si, (a, b, 0)); ho = punkt(c, si, (a, b + g, 0))[1]
        if z < .4: continue
        R = g * si[0] * F / z; e = max(.12, abs(ho - py) / max(R, 1e-3)); w = (1 - u) ** 1.5 * st
        for q, s in ((1.0, 1), (.62, .6)): cv2.ellipse(o, (int(px * 8), int(py * 8)), (int(R * u * q * 8) + 1, int(R * u * q * e * 8) + 1), 0, 0, 360, float(min(1, .6 * w * s)), 1 if R < 60 else 2, cv2.LINE_AA, 3)
    o = cv2.GaussianBlur(o, (0, 0), .8)[..., None] * k; return im + o * (im * .9 + .05)


def tafel(im, c, si, E4, bild, art, blur=0.0, k=1.0):
    """gezeichnete Anzeige (L-Bild) perspektivisch richtig auf ein Schild im Raum setzen: art „lcd“ = dunkle Ziffern, „led“ = leuchtende"""
    a = np.asarray(bild).astype("f4") / 255; h, w = a.shape[:2]; P = [punkt(c, si, p) for p in E4]
    if min(p[2] for p in P) < .12: return im
    q = max(1.0, w / max(1, math.dist(P[0][:2], P[1][:2]))); a = cv2.GaussianBlur(a, (0, 0), .42 * q); M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w, 0], [w, h], [0, h]]), np.float32([p[:2] for p in P])); m = cv2.warpPerspective(a, M, (W, H), flags=cv2.INTER_LINEAR)
    if art == "lcd": return im * (1 - .93 * k * m[..., None]) + .010 * m[..., None]
    g = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 4); g = cv2.resize(g, (W, H)); return im * (1 - m[..., None]) + (m[..., None] * (LED * .92 + .10) + g[..., None] * LED * .55) * k


def lcd(l, e):
    im = Image.new("L", (1460, 1100), 0); d = ImageDraw.Draw(im); f = lambda v, n: f"{v:.{n}f}".replace(".", ",")
    for i, b in enumerate((f(l, 2), "16,7", f(e, 2))): h = 196; w = breite(b, h); sieben(d, b, 1340 - w, 40 + i * 350 + 92, h, 255, None, .16, .06)
    return im


def led(zeilen, h):
    im = Image.new("L", (1240, h), 0); d = ImageDraw.Draw(im); q = (h - 300) / len(zeilen)
    for i, v in enumerate(zeilen): b = f"{v / 100:.2f}".replace(".", ","); hh = min(q - 290, 300); w = breite(b, hh) + hh * .42; x = sieben(d, b, 1130 - w - 20, 275 + i * q + 195, hh, 255, None, .15, .07); sieben(d, "9", x + 6, 275 + i * q + 190, hh * .45, 255, None, .17, .07)
    a = np.asarray(im).astype("f4"); r = np.add.outer(np.arange(h) % 12 < 9, np.arange(1240) % 12 < 9) == 2; return (a * (.62 + .38 * r)).astype("u1")


def rinnsal(im, t, c, si, L):
    """einzelne Tropfen laufen übers Glas: kleine Linse, dreht das Bild dahinter um"""
    for x, z0, a, v, r in L:
        q = t - a
        if q < 0: continue
        z = z0 - v * (q + .25 * math.sin(q * 3 + x * 40) ** 2 * .5); px, py, pz = punkt(c, si, (x + .0025 * math.sin(z * 60), 4.396, z)); R = r * si[0] * F / pz; n = int(R * 1.6) + 2; X, Y = int(px), int(py)
        if z < 1.19 or X < n * 3 or Y < n * 3 or X > W - n * 3 or Y > H - n * 3: continue
        yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype("f4"); d = np.hypot(xx, yy * .82) / R; m = np.clip((1 - d) * R * .7, 0, 1)[..., None]; g = im[Y - n:Y + n + 1, X - n:X + n + 1]; s = cv2.remap(im, (X - xx * 1.7).astype("f4"), (Y - yy * 1.7).astype("f4"), cv2.INTER_LINEAR); li = np.exp(-((xx + R * .35) ** 2 + (yy + R * .4) ** 2) / (R * .24) ** 2)[..., None]; ra = np.clip((d - .62) * 2.2, 0, 1)[..., None] * (yy < 0)[..., None]; im[Y - n:Y + n + 1, X - n:X + n + 1] = g * (1 - m) + (s * (1 - .45 * ra) + li * .8) * m
    return im


def tropfen(im, scharf, c, si, P, r, lang=1.0, farbe=(.36, .74, 1.0)):
    """fallender Benzintropfen als echte Linse: dreht das Bild dahinter um, dunkler Rand, Glanzpunkt, Bernsteinton"""
    x, y, z = punkt(c, si, P)
    if z < NAH: return im
    R = r * si[0] * F / z; n = int(R * 2.2 * max(1, lang)) + 3; X, Y = int(x), int(y)
    if R < 1.5 or X - n < 0 or Y - n < 0 or X + n >= W or Y + n >= H: return im
    yy, xx = np.mgrid[-n:n + 1, -n:n + 1].astype("f4"); yy = yy - (y - Y); xx = xx - (x - X); u = yy / (R * lang); b = np.where(u < 0, 1 - .42 * np.clip(-u, 0, 1) ** 1.3 * min(1, max(0, lang - .92) * 5), 1); d = np.hypot(xx / (R * b), u); m = np.clip((1 - d) * R * .8 + .5, 0, 1)[..., None]
    q = np.clip(d, 0, 1) ** 2; s = cv2.remap(scharf, (X - xx * (4.5 + 5 * q)).astype("f4"), (Y - yy * (4.5 + 5 * q)).astype("f4"), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); s = np.clip(s * 1.25 + .05, 0, 1.1) * np.array(farbe, "f4"); s = s * (1 - .72 * np.clip((d - .70) / .30, 0, 1) ** 1.6)[..., None]
    l = np.exp(-((xx + R * .34) ** 2 + (yy + R * .38) ** 2) / (R * .17) ** 2) + .55 * np.exp(-((xx - R * .36) ** 2 / (R * .30) ** 2 + (yy - R * .52) ** 2 / (R * .10) ** 2)); g = im[Y - n:Y + n + 1, X - n:X + n + 1]; im[Y - n:Y + n + 1, X - n:X + n + 1] = g * (1 - m) + (s + l[..., None] * np.array([.75, .92, 1.0], "f4")) * m; return im


# ------------------------------------------------------------------------------------------------ Szenen
def nacht(t, E, S, c, si, st):
    im, d = S.fest(c, si, [1.0]); f = 1 - an(t, .42, .85); im = ringe(im, t, c, si, 90, (-4.5, 3.5), (-6.4, 1.2), k=.8 * (1 - f), extra=[(.17 - .02, .02, (t - .74) / .9, .42), (.15, .02, (t - .86) / .9, .30)])
    im = scheibe(im, 44 * f ** 1.3); im = regen(im, t, c, si, 620, (-5, 4), (-6.6, 1.4), k=1 - f); ab = max(0.0, -.36 - c[1]) if c[1] < -.36 else 0.0; dx = -.40 * ab - .10 * ab ** 1.5
    q = t - .16; fall = 4.9 * max(0, q) ** 2; zit = .0012 * math.sin(40 * t) * math.exp(-5 * max(0, q)) * (q > 0); los = min(1, max(0, t / .16))
    im = frei(im, S, c, si, "hahn", (dx, 0, zit + .10 * ab)); lang = 1.10 + .22 * los if q < 0 else 1.32 - .30 * min(1, q / .05) + .05 * math.sin(60 * q) * math.exp(-9 * q)
    return tropfen(im, cv2.GaussianBlur(im, (0, 0), 6), c, si, (.1415 + dx * (q < 0), .02, 1.3085 - .004 * los - fall), .0052 + .0012 * los, lang) if fall < 1.3 else im


def liter(t, E): u = min(1, max(0, (t - E["erstens"] + .25) / (E["litern"] + .12 - E["erstens"] + .25))); return 50 * (u if u < .82 else .82 + .18 * math.sin((u - .82) / .18 * math.pi / 2))


def anzeige(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); l = round(liter(t, E), 2); y = 4.3975; E4 = [(.985, y, 1.745), (1.715, y, 1.745), (1.715, y, 1.195), (.985, y, 1.195)]
    for a, i in ((E["cent"] - .15, 1), (E["acht"] - .02, 2)):                                       # Zeile leuchtet kurz auf, wenn sie genannt wird
        g = an(t, a, .12) * (1 - .65 * an(t, a + .35, .5))
        if g > .01: m = np.zeros((1100, 1460), "u1"); m[40 + i * 350:360 + i * 350, 40:1420] = 255; P = np.float32([punkt(c, si, p)[:2] for p in E4]); m = cv2.warpPerspective(m, cv2.getPerspectiveTransform(np.float32([[0, 0], [1460, 0], [1460, 1100], [0, 1100]]), P), (W, H)); im = im * (1 + (cv2.GaussianBlur(m, (0, 0), 6).astype("f4") / 255)[..., None] * g * np.array([.02, .20, .26], "f4"))
    im = tafel(im, c, si, E4, lcd(l, l * .167), "lcd"); return rinnsal(im, t, c, si, [(1.05, 1.79, 3.6, .055, .0052), (1.31, 1.74, 4.6, .075, .0044), (1.60, 1.78, 5.3, .045, .0056), (1.17, 1.76, 6.4, .09, .0046), (1.66, 1.70, 7.4, .08, .0042), (1.44, 1.76, 7.9, .06, .005)])


def kalender(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); g = t - E["griffzeit"]; j = max(0.0, g) * TB.FPS; im = im * (1 + .018 * math.sin(t * 23) * math.sin(t * 7.1)); zone = np.clip(1.15 - np.hypot((np.arange(W)[None] - 780) / 480, (np.arange(H)[:, None] - 520) / 620), 0, 1).astype("f4"); im = staubkorn(im, t, 60, k=.30, zone=zone)
    if j < TB.BILDER - 1: im = frei(im, S, c, si, "blatt", j=round(j), schatten=(10 + 60 * min(1, max(0, g) / .5), 16 + 90 * min(1, max(0, g) / .5), 1.0, 9 + 26 * min(1, max(0, g) / .4), .40 * (1 - .8 * min(1, max(0, g) / .8))))
    return im


def tacho(t, E, S, c, si, st):
    w1 = w2 = 0.0
    for a in (st["t0"] - .1, st["t0"] + 1.5, st["t0"] + 2.7, E["laut5"] + 1.5): p = (t - a) / .75; w1 += math.exp(-((p - .35) / .26) ** 2); w2 += math.exp(-((p - 1.0) / .30) ** 2)      # Lichter vorbeifahrender Autos wandern durchs Cockpit
    b = getattr(S, "_l", None)
    if b is None: b = S._l = [S.bild[0, i] for i in range(3)]
    R = sc.basis(c[3], c[4]); mx, my, d = S.karte(0, c, *si, R); re = lambda q: cv2.remap(q, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101); im = re(b[0])
    for w, i in ((w1, 1), (w2, 2)):
        if w > .01: im = im * (1 - min(1, w) * .75) + re(b[i]) * min(1, w) * .75 + np.clip(re(b[i]) - re(b[0]), 0, 1) * w * .35
    f = an(t, E["laut5"] - .05, 1.0); P = 206; stufe = [(E["preise5"] - .05, 3), (E["sogar"], 3), (E["silvester"] - .02, 3), (E["anziehen"], 4)]; v = 200 + sum(k for a, k in stufe if t >= a); y = 9.85
    m = np.zeros((780, 1240), "f4"); m[252:752, 28:1212] = 1; ma = cv2.warpPerspective(cv2.GaussianBlur(m, (0, 0), 3), cv2.getPerspectiveTransform(np.float32([[0, 0], [1240, 0], [1240, 780], [0, 780]]), np.float32([punkt(c, si, p_)[:2] for p_ in ((-.64, y, 6.84), (2.16, y, 6.84), (2.16, y, 5.08), (-.64, y, 5.08))])), (W, H))[..., None]; hell = np.clip((im.mean(2, keepdims=True) - .52) * 3, 0, 1); im = im * (1 - ma * .35 * (1 - hell))      # Preisfeld dunkel wie bei echten LED-Tafeln, Schrift bleibt
    im = tafel(im, c, si, [(-.64, y, 6.84), (2.16, y, 6.84), (2.16, y, 5.08), (-.64, y, 5.08)], led([v], 780), "led", k=1.0 + .5 * max([0] + [math.exp(-(t - a) * 6) for a, _ in stufe if t >= a]))
    fern = cv2.resize(d.astype("f4"), (W, H)) > 3; o = regen(im, t, c, si, 420, (-7, 7), (4.5, 12), k=.9); im = np.where(fern[..., None], o, im); im = tiefenschaerfe(im, d, 3, 24 * (1 - f), 9 * f); h = np.clip(cv2.resize(im * fern[..., None], (W // 4, H // 4), interpolation=cv2.INTER_AREA) - .72, 0, 1); im = im + cv2.resize(cv2.GaussianBlur(h, (0, 0), 3) * .5 + cv2.GaussianBlur(h, (0, 0), 14) * 1.1, (W, H)) * np.array([.75, .92, 1.0], "f4")      # Schein um Lampen und Leuchtband
    # Nadel: schwingt von leer auf halb
    q = t - (st["t0"] + .30); n = .5 * (1 - math.exp(-3.4 * q) * (math.cos(5.2 * q) + .65 * math.sin(5.2 * q))) if q > 0 else 0.0; n += .004 * math.sin(9 * t); a = math.radians(150 - 120 * n); Z = 1.012; ab, bis = .0135, .078; pt = lambda r_, s_: punkt(c, si, (r_ * math.cos(a) - s_ * math.sin(a), .108, Z + r_ * math.sin(a) + s_ * math.cos(a)))[:2]
    o = np.zeros((H, W), "f4"); cv2.fillPoly(o, [np.round(np.array([pt(ab, .0017), pt(bis, .0008), pt(bis, -.0008), pt(ab, -.0017)]) * 16).astype(int)], 1.0, cv2.LINE_AA, 4); u = 9 * f * .5; o = cv2.GaussianBlur(o, (0, 0), max(.6, u)); g = cv2.GaussianBlur(o, (0, 0), 12); return im * (1 - o[..., None]) + o[..., None] * np.array([.14, .36, 1.0], "f4") + g[..., None] * np.array([.05, .18, .55], "f4")


def spruenge(E):
    """Preissprünge am Mast: einmal am Tag, dann immer schneller"""
    a = E["jederzeit"] - .05; return [(E["regel"] + .05, 3)] + [(a + x, k) for x, k in ((0, 1), (.50, 1), (.88, 1), (1.18, 1), (1.44, 1), (1.66, 2), (1.86, 1), (2.04, 2))]


def mast(t, E, S, c, si, st):
    im, d = S.fest(c, si, [1.0]); L = spruenge(E); v = sum(k for a, k in L if t >= a); bl = max([0] + [math.exp(-(t - a) * 7) for a, _ in L if t >= a]); u = an(t, E["jederzeit"] - .2, 2.3)
    im = im * (1 + .42 * u) * (1 + np.array([-.10, .02, .13], "f4") * u) + np.array([.0, .012, .03], "f4") * u; im = ringe(im, t, c, si, 26, (-2.5, 3), (0, 6), k=.5)
    y = 3.83; x0, x1, z0, z1 = 1.18 - .97, 1.18 + .97, .38, 4.12; b = led([206 + v, 200 + v, 218 + v], 2600); k = 1.0 + .55 * bl
    s = tafel(np.zeros_like(im), c, si, [(x0, y, -z1), (x1, y, -z1), (x1, y, -z0), (x0, y, -z0)], b[::-1] * 0 + b, "led", k=.5); D = cv2.resize(d.astype("f4"), (W, H)); yy = np.arange(H)[:, None]; bo = (yy > punkt(c, si, (0, 3.35, 0))[1]).astype("f4"); im = im + cv2.GaussianBlur(s, (0, 0), sigmaX=7, sigmaY=22) * bo[..., None] * .5 * (.4 + im * 1.6)
    return tafel(im, c, si, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], b, "led", k=k)


def deckel(t, E, S, c, si, st):
    """offener Tank: Deckel baumelt, wird zugedreht (Licht wird warm) und wieder aufgedreht"""
    u = TK.lauf(t, E); w = sm((u - .55) / .45); im, _ = S.fest(c, si, [1 - w, w]); im = staubkorn(im, t, 40, saat=5, k=.18)
    b = E["zubis"]; g = max(0, 1 - abs(t - b - .10) / .28)                                                # Lichtreflex läuft beim Einrasten übers Blech
    if g > 0: x = np.arange(W)[None] - (200 + (t - b + .18) / .56 * 900) + (np.arange(H)[:, None] - 960) * .35; im = im + (np.exp(-(x / 90.) ** 2) * .16 * g)[..., None].astype("f4") * (.3 + im)
    return frei(im, S, c, si, "kappe", j=round(u * (TK.BILDER - 1)), dreh=-TK.pendel(t, E), um=TK.HALT, schatten=(7, 16 - 10 * u, 1.0, 9, .42 * (1 - sm((u - .5) / .3))))


def grenze(E):
    """Obergrenze am Tank: jeder Werktag ein neuer Wert (Höhe in m)"""
    return list(zip((E["obergrenze"] - .10, E["werktagen"] - .05, E["neu"], E["berechnet"] + .15, E["richtet"] + .05), (5.35, 4.95, 5.70, 5.25, 5.95)))


def tanklager(t, E, S, c, si, st):
    im, d = S.fest(c, si, [1.0]); D = cv2.resize(d.astype("f4"), (W, H), interpolation=cv2.INTER_NEAREST); k, cx, cy = si; R = sc.basis(c[3], c[4]); yy, xx = np.mgrid[0:H, 0:W].astype("f4"); V = np.stack([(xx - cx) / k / F, -(yy - cy) / k / F, -np.ones_like(xx)], -1) @ R.T.astype("f4")
    wx, wy = c[0] + V[..., 0] * D, c[1] + V[..., 1] * D; s = np.sin(wx * .23 + t * .55) * np.sin(wy * .11 - t * .38 + 1) + .5 * np.sin(wx * .51 - wy * .2 + t * .8); im = im * (1 - .20 * np.clip(s, 0, 1) * (D < 200))[..., None]       # Wolkenschatten ziehen über den Platz
    X0, Y0, RR = 3.6, 16.0, 5.02; a = V[..., 0] ** 2 + V[..., 1] ** 2; ox, oy = c[0] - X0, c[1] - Y0; b = ox * V[..., 0] + oy * V[..., 1]; q = b * b - a * (ox * ox + oy * oy - RR * RR); ok = q > 0; T = (-b - np.sqrt(np.maximum(q, 0))) / a; z = c[2] + V[..., 2] * T; frei_ = (ok & (T < D + .16) & (z > .1) & (z < 8.2)).astype("f4")
    L = grenze(E); h = 4.4
    for i, (ta, v) in enumerate(L): h += (v - (L[i - 1][1] if i else 4.4)) * (1 - math.exp(-7 * max(0, t - ta)) * math.cos(9 * max(0, t - ta)))
    an_ = sm((t - st["t0"] - .55) / .45); w = np.arctan2(c[1] + V[..., 1] * T - Y0, c[0] + V[..., 0] * T - X0); w0 = math.atan2(oy, ox); lauf_ = np.clip((an_ * 3.4 - (w - w0 + 1.6)) * 4, 0, 1); dz = z - h; px = np.maximum(T / (F * k), 1e-4)
    li = np.clip((.085 - np.abs(dz)) / px + .5, 0, 1); un = np.where(dz < 0, np.exp(dz / .75) * .42, 0); scheiben = np.clip(im.mean(2, keepdims=True) * 1.25, .25, 1)
    im = im * (1 - (un * frei_ * lauf_)[..., None] * np.array([.80, .78, .10], "f4")); m = (li * frei_ * lauf_)[..., None]; im = im * (1 - m) + m * np.array([.10, .07, .86], "f4") * scheiben
    if not hasattr(S, "_t"): from bilder_tank import F as FT, I as IN; g = Image.new("L", (1500, 230), 0); ImageDraw.Draw(g).text((750, 115), "Obergrenze", font=FT(IN, 210), fill=255, anchor="mm"); S._t = np.asarray(g).astype("f4") / 255
    bo = (w - (w0 - .30)) * RR; B, Ho = 3.9, .60; tx, ty = (bo / B + .5) * 1500, (.5 - (dz - .52) / Ho) * 230; tt = cv2.remap(cv2.GaussianBlur(S._t, (0, 0), 1.6), np.where(ok, tx, -9).astype("f4"), np.where(ok, ty, -9).astype("f4"), cv2.INTER_LINEAR, borderValue=0) * frei_ * sm((t - st["t0"] - .95) / .25); m = tt[..., None]; return im * (1 - m) + m * np.array([.10, .07, .80], "f4") * scheiben


def autobahn(t, E, S, c, si, st):
    """Lichter ziehen als Leuchtspur vorbei, die Preise springen bei „höher“ um 35 Cent"""
    im, d = S.fest(c, si, [1.0]); D = cv2.resize(d.astype("f4"), (W, H), interpolation=cv2.INTER_NEAREST); r = np.random.default_rng(6); X = lambda y: 8 * (y + 8) / 308; o, Z = np.zeros((H, W, 3), "f4"), np.full((H, W), 1e3, "f4")
    k, cx, cy = si; R = sc.basis(c[3], c[4]); yy, xx = np.mgrid[0:H, 0:W].astype("f4"); V = np.stack([(xx - cx) / k / F, -(yy - cy) / k / F, -np.ones_like(xx)], -1) @ R.T.astype("f4"); wx, wy, wz = (c[i] + V[..., i] * D for i in range(3)); fb = cv2.GaussianBlur(((wz < .25) & (wx < -1.45 + X(wy)) & (wx > -13 + X(wy)) & (D < 400)).astype("f4"), (0, 0), 1.2)[..., None]; im = im * (1 - fb) + fb * im.mean(2, keepdims=True) * np.array([.50, .40, .36], "f4"); im = im * (1 - (wz < .3)[..., None] * (D < 400)[..., None] * np.array([.0, .10, .20], "f4"))      # Fahrbahn dunkel und kühl wie in der Dämmerung
    sp = np.zeros_like(o)
    for i in range(46):
        weg = i % 2 == 0; a = (-4.6 if weg else -9.6) + r.choice([-1.6, 1.6]) + r.uniform(-.15, .15); v = r.uniform(30, 42) * (1 if weg else -1); y = (r.uniform(0, 190) + v * t) % 190 - 6; h = r.uniform(.62, .80); f = np.array([.05, .09, 1.0] if weg else [.85, .95, 1.0], "f4") * (1.3 if weg else 1.7)
        for s in (-.72, .72):
            ya, yb = y, y - v * .11; ya, yb = max(ya, c[1] + .9), max(yb, c[1] + .9)
            if abs(ya - yb) < .05: continue
            P, Q = punkt(c, si, (a + s + X(ya), ya, h)), punkt(c, si, (a + s + X(yb), yb, h)); n = max(1, int(round(105 / max(1.5, P[2])))); pt = lambda p: (int(np.clip(p[0], -4000, 5000) * 8), int(np.clip(p[1], -4000, 5000) * 8)); cv2.line(o, pt(P), pt(Q), f.tolist(), n, cv2.LINE_AA, 3); cv2.line(Z, pt(P), pt(Q), float(P[2]), n + 2, cv2.LINE_8, 3)
            P, Q = punkt(c, si, (a + s + X(ya), ya, -h)), punkt(c, si, (a + s + X(yb), yb, -h)); cv2.line(sp, pt(P), pt(Q), (f * .30).tolist(), n * 2, cv2.LINE_AA, 3)
    vor = (Z < D + .6)[..., None]; o = o * vor; g = cv2.resize(cv2.GaussianBlur(cv2.resize(o, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7), (W, H)); strasse = cv2.GaussianBlur(((np.arange(H)[:, None] > punkt(c, si, (0, 60, 0))[1]) & (D > 3)).astype("f4"), (0, 0), 2)[..., None]; im = im + cv2.GaussianBlur(sp, (0, 0), sigmaX=4, sigmaY=16) * strasse * (.35 + im); im = im * (1 - np.clip(o.max(2, keepdims=True), 0, 1)) + o + g * .8
    q = E["hoeher"] - .06; u = min(1, max(0, (t - q) / .38)); v = round(35 * (1 - (1 - u) ** 2)); bl = math.exp(-max(0, t - q - .3) * 4) * (t > q); y = 11 - .17; x0, x1, z0, z1 = 1.32 - 1.17, 1.32 + 1.17, 6.5 - 3.82, 6.5 - .08
    m = np.zeros((2600, 1240), "u1")
    for i in range(3): y_ = 275 + i * 2300 / 3; m[int(y_ + 150):int(y_ + 2300 / 3 - 44), 75:1165] = 255
    m = cv2.warpPerspective(m, cv2.getPerspectiveTransform(np.float32([[0, 0], [1240, 0], [1240, 2600], [0, 2600]]), np.float32([punkt(c, si, p)[:2] for p in ((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0))])), (W, H), flags=cv2.INTER_AREA)[..., None] / 255.; im = im * (1 - m) + np.minimum(im, .05) * m.astype("f4")      # Lampen, die sich im Glas spiegeln, stören die Zahlen
    return tafel(im, c, si, [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)], led([206 + v, 200 + v, 218 + v], 2600), "led", k=1.0 + .55 * bl)


def druck(t, E, st):
    """Anteil des Bons, der schon aus dem Drucker ist: zeilenweise, die rote Summe kommt genau auf „100.000“"""
    a, b, e = st["t0"] + .10, E["hundert"] + .12, E["euro14"] + .22; u = .16 + (.60 - .16) * min(1, max(0, (t - a) / (b - a))) + .40 * min(1, max(0, (t - b) / (e - b))); return u - .008 * math.sin(t * 60) * (a < t < e)


def bon(t, E, S, c, si, st):
    im, _ = S.fest(c, si, [1.0]); u = druck(t, E, st); im = im * (1 + .015 * math.sin(t * 17) * math.sin(t * 5.3)); im = staubkorn(im, t, 40, saat=8, k=.22); return frei(im, S, c, si, "zettel", j=min(31, max(0, round(u * 32) - 1)), hell=1.28)


SZENE = {f.__name__: f for f in (nacht, anzeige, kalender, tacho, mast, deckel, tanklager, autobahn, bon)}
