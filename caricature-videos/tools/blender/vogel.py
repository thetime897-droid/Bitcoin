"""Realistische Stadttaube für die Kino-Orte: Körper aus einer Linie mit echten Maßen, Deckfedern und schillernder Hals als Material (tools/kino.py),
einzeln gebaute Schwung- und Schwanzfedern, seitliche Augen mit Lidring, Wachshaut am Schnabel, rote Läufe mit Krallen, zweiteiliger Flügelschlag.

    taube(r, x, y, z, k)   schaut nach −y, z = Boden, Höhe rund 2,35 k; Kopfmitte (x, y − 0,46 k, z + 2,14 k)
"""
import math

import numpy as np

import worlds8 as w8

w, w6, sup, TAU = w8.w, w8.w6, w8.sup, w8.TAU
DUNKEL, LICHT = w8.DUNKEL, w8.LICHT
RGB = lambda c: np.array(w.rgb(c), float)
GRAU, KOPF, BAUCH, DECK, BINDE, HAND, LAUF = "#76839B", "#566279", "#8390A7", "#9FABBE", "#262B39", "#434A5C", "#B84A52"


def kurve(u, A):
    A = np.asarray(A, float); h = np.diff(u)[:, None]; d = np.diff(A, axis=0) / h; m = np.zeros_like(A); a, b = d[:-1], d[1:]; g = a * b > 0; m[1:-1][g] = (2 * a * b / np.where(g, a + b, 1))[g]; m[0], m[-1] = d[0], d[-1]
    def f(t):
        t = np.asarray(t, float); i = np.clip(np.searchsorted(u, t, "right") - 1, 0, len(u) - 2); H = h[i]; q = ((t - u[i])[:, None]) / H
        return (1 + 2 * q) * (1 - q) ** 2 * A[i] + q * (1 - q) ** 2 * H * m[i] + q * q * (3 - 2 * q) * A[i + 1] + q * q * (q - 1) * H * m[i + 1]
    return f


def gitter(r, V, C, M=None, zu=False, flach=False, N=None):
    """Fläche aus Punktgitter V (a × b × 3), Farbe C und Material M je Punkt; zu = zweite Richtung geschlossen"""
    a, b = V.shape[:2]; C = np.broadcast_to(C, (a, b, 3)); M = np.zeros((a, b, 3)) if M is None else M
    if N is None:
        dv = (np.roll(V, -1, 1) - np.roll(V, 1, 1)) if zu else np.gradient(V, axis=1); N = np.cross(dv, np.gradient(V, axis=0)); L = np.linalg.norm(N, axis=-1, keepdims=True); N = N / np.maximum(L, 1e-12)
        if zu: Z = V - V.mean(1, keepdims=True); N *= np.sign((N * Z).sum(-1).mean() or 1)
    i, j = np.meshgrid(np.arange(a - 1), np.arange(b if zu else b - 1), indexing="ij"); i, j = i.ravel(), j.ravel(); J = (j + 1) % b; A, B, D, E = i * b + j, i * b + J, (i + 1) * b + J, (i + 1) * b + j
    T = np.concatenate([np.stack([A, B, D], 1), np.stack([A, D, E], 1)]); P, Q = V.reshape(-1, 3), N.reshape(-1, 3); g = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); f = (g * Q[T].sum(1)).sum(1) < 0; T[f] = T[f][:, [0, 2, 1]]
    if zu: M = M.copy()
    X = np.concatenate([P[T], Q[T], C.reshape(-1, 3)[T], M.reshape(-1, 3)[T]], -1)
    if zu:                                                                                # Naht: Material läuft über den Umlauf weiter
        s = X[..., 10]; h = M.reshape(-1, 3)[:, 1].max(); X[..., 10] = np.where((s.max(1, keepdims=True) - s) > h / 2, s + h + h / max(1, b - 1), s)
    X = X.reshape(-1, 12); (r.flat if flach else r.smooth).append(np.hstack([X, np.full((len(X), 1), r.cur), np.zeros((len(X), 1))]).astype("f4"))


def koerper(r, x, y, z, k, S, zelle=0.052, umlauf=18, n=48, m=12, art=1):
    """S = [(y, z, halbe Breite, halbe Dicke, Farbe oben, Farbe unten, Schiller)] vom Hals zum Schwanz"""
    A = np.array([q[:4] for q in S], float); u = np.r_[0, np.cumsum(np.hypot(np.diff(A[:, 0]), np.diff(A[:, 1])))]; f = kurve(u, np.hstack([A, [[*RGB(q[4]), *RGB(q[5]), q[6]] for q in S]])); t = np.unique(np.concatenate([np.linspace(a, b, m) for a, b in zip(u, u[1:])]))
    P = f(t); D = np.gradient(P[:, :2], t, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; ny, nz = -D[:, 1:2], D[:, :1]; s = np.where(nz.mean() < 0, -1, 1); ny, nz = ny * s, nz * s; a = np.arange(n) * TAU / n; c, q = np.cos(a), np.sin(a)
    V = np.stack([x + k * P[:, 2:3] * np.sign(c) * np.abs(c) ** 0.92, y + k * (P[:, :1] + ny * P[:, 3:4] * q), z + k * (P[:, 1:2] + nz * P[:, 3:4] * q)], -1); o = np.clip(0.5 + 0.9 * q, 0, 1)[None, :, None]; C = P[:, None, 7:10] * (1 - o) + P[:, None, 4:7] * o
    M = np.stack([np.broadcast_to(t[:, None] / zelle, V.shape[:2]), np.broadcast_to(np.arange(n) / n * umlauf, V.shape[:2]), art + 0.9 * np.broadcast_to(np.clip(P[:, 10:11], 0, 1), V.shape[:2]) * (art == 1)], -1); gitter(r, V, C, M, zu=True)


def kugel(r, m, rad, C, n=40, achse=None, art=0.0, sk=(1, 1, 1), schiller=0.0, zelle=(9, 14), hb=None):
    """Ellipsoid; achse = Blickachse (Material = Abstand zur Achse, für Augen), sonst Federreihen vom Schnabel nach hinten (Achse +y)"""
    a = np.linspace(0, math.pi, n // 2 + 1)[:, None]; b = (np.arange(n) * TAU / n)[None]; e = np.array(achse if achse is not None else (0, -1, 0), float); e /= np.linalg.norm(e); h = np.array((0, 0, 1.0)); u = np.cross(h, e); u /= np.linalg.norm(u); v = np.cross(e, u)
    Q = np.cos(a)[..., None] * e + np.sin(a)[..., None] * (np.cos(b)[..., None] * u + np.sin(b)[..., None] * v); V = np.array(m) + rad * Q * np.array(sk); N = Q / np.array(sk); N /= np.linalg.norm(N, axis=-1, keepdims=True); sh = V.shape[:2]
    M = np.stack([np.sin(a) * np.cos(b) / 0.92, np.sin(a) * np.sin(b) / 0.92, np.where(np.cos(a) * np.ones_like(b) > 0, art, 0)], -1) if art == 4 else np.stack([np.broadcast_to(a / math.pi * zelle[0], sh), np.broadcast_to(np.arange(n)[None] / n * zelle[1], sh), np.full(sh, art + 0.9 * schiller)], -1)
    if art == 4: M[np.cos(a)[:, 0] < 0.35] = (0.95, 0, 4)
    C = RGB(C) if isinstance(C, str) else C(V); gitter(r, V, np.broadcast_to(C, (*sh, 3)), M, zu=True, N=N) if art == 4 or art == 0 else gitter(r, V, np.broadcast_to(C, (*sh, 3)), M, zu=True, N=N)


def feder(r, o, d, q, L, B, c, spitze=None, ab=0.8, wolb=0.10, hoch=None, n=9, schief=0.0):
    """Eine Schwungfeder: Ursprung o, Richtung d, Querrichtung q, Länge, halbe Breite; spitze = Farbe ab Anteil ab"""
    o, d, q = (np.asarray(v, float) for v in (o, d, q)); d /= np.linalg.norm(d); q = q - d * (q @ d); q /= np.linalg.norm(q); h = np.cross(d, q) if hoch is None else np.asarray(hoch, float); u = np.linspace(0, 1, n)[:, None]; v = np.array([-1, -0.5, 0, 0.5, 1.0])[None]
    b = B * np.interp(u, [0, .12, .5, .82, .94, 1], [.35, .75, 1, .9, .55, .06]); V = o + (L * u)[..., None] * d + (b * v * np.where(v < 0, 1 + schief, 1 - schief))[..., None] * q + (wolb * L * (u ** 2) * -1)[..., None] * h * 0.6 - (B * 0.35 * v ** 2 * np.ones_like(u))[..., None] * h
    C = np.repeat(np.where(u > ab, RGB(spitze or c), RGB(c))[:, None, :].reshape(n, 1, 3), 5, 1); M = np.stack([np.broadcast_to(u * L / 0.9, (n, 5)), np.broadcast_to(v, (n, 5)), np.full((n, 5), 2.0)], -1); gitter(r, V, C, M, flach=True)


def kopfteil(r, x, y, z, k, technik=True, zu=None, ph=1.6):
    Y, Z = (lambda v: y + v * k), (lambda v: z + v * k); fein = 88 if zu is not None else 44
    kugel(r, (x, Y(-0.47), Z(2.13)), 0.215 * k, KOPF, fein, art=1, sk=(0.90, 1.10, 0.97), schiller=0.08, zelle=(13, 26))
    for s in (-1, 1):                                                                      # Augen sitzen seitlich, leicht nach vorn gedreht
        e = (s * 0.86, -0.50, 0.10); m = np.array((x + s * 0.128 * k, Y(-0.545), Z(2.165))); kugel(r, m, 0.082 * k, "#66718A", fein, sk=(1, 1, 0.96), art=1, zelle=(5, 12))
        kugel(r, m, 0.0865 * k, "#FFFFFF", fein, achse=e, art=4); e = np.array(e) / np.linalg.norm(e); q = np.cross(e, (0, 0, 1.0)); q /= np.linalg.norm(q)
        with r.part(("lid", tuple(m), tuple(-q), zu, 3.1, ph)): lid(r, m, 0.0905 * k, e, q, 52, fein)
        lid(r, m, 0.0900 * k, e, q, 118, fein, True)
    B = lambda S, c: schnabel(r, x, y, z, k, S, c)
    B([(-0.655, 2.100, .070, .058), (-0.73, 2.092, .048, .040), (-0.82, 2.076, .034, .030), (-0.89, 2.056, .024, .024), (-0.925, 2.032, .010, .014), (-0.93, 2.022, .002, .003)], "#3E4350"); B([(-0.655, 2.060, .058, .034), (-0.75, 2.052, .036, .020), (-0.85, 2.040, .020, .012), (-0.89, 2.034, .003, .003)], "#343843")
    for s in (-1, 1): sup(r, x + s * 0.026 * k, Y(-0.715), Z(2.132), 0.030 * k, 0.062 * k, 0.026 * k, "#EDEAE4", 1, 1, 26)
    if technik:
        r.cyl(x, Y(-0.44), Z(2.325), Z(2.385), 0.095 * k, DUNKEL, n=36, edge=0); r.cyl(x, Y(-0.44), Z(2.385), Z(2.402), 0.072 * k, "#7C89A6", n=36, edge=0)
        with r.part(("blink", (x, Y(-0.44), Z(2.42)), 1.4, 0)): r.sph(x, Y(-0.44), Z(2.42), 0.026 * k, LICHT, n=18)


def lid(r, m, rad, e, q, winkel, n, unten=False):
    """Halbkugel über dem Auge; Kante um winkel° über der Blickachse (offen), dreht sich um q (Op „lid“)"""
    h = np.cross(q, e); w_ = math.radians(winkel); f = math.cos(w_) * e + math.sin(w_) * h; g = np.cross(q, f); a = np.linspace(0, math.pi, n // 2)[:, None]; b = np.linspace(0, math.pi, n)[None]
    N = np.cos(b)[..., None] * q + np.sin(b)[..., None] * (np.cos(a)[..., None] * f + np.sin(a)[..., None] * g); V = np.array(m) + rad * N; kante = np.clip(1 - (math.pi - a if unten else a) / 0.16, 0, 1)[..., None]; C = RGB("#5B6780") * (1 - kante) + RGB("#A58F92") * kante
    gitter(r, V, np.broadcast_to(C, V.shape), np.stack([np.broadcast_to(a * 2.6, V.shape[:2]), np.broadcast_to(b * 4, V.shape[:2]), np.where(kante[..., 0] > 0, 0.0, 1.0) * np.ones(V.shape[:2])], -1), N=N)


def schnabel(r, x, y, z, k, S, c):
    A = np.array(S, float); u = np.r_[0, np.cumsum(np.hypot(np.diff(A[:, 0]), np.diff(A[:, 1])))]; P = kurve(u, A)(np.linspace(0, u[-1], 22)); a = np.arange(26) * TAU / 26
    gitter(r, np.stack([x + k * P[:, 2:3] * np.cos(a), np.broadcast_to(y + k * P[:, :1], (22, 26)), z + k * (P[:, 1:2] + P[:, 3:4] * np.sin(a))], -1), RGB(c), zu=True)


def kabel(r, P, d, c, n=16):
    A = np.array(P, float); u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(A, axis=0), axis=1))]; t = np.linspace(0, u[-1], n * 2); X = kurve(u, A)(t); D = np.gradient(X, t, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9
    h = np.zeros(3); h[np.argmin(np.abs(D).max(0))] = 1; U = np.cross(D, h); U /= np.linalg.norm(U, axis=1, keepdims=True) + 1e-9; W = np.cross(D, U); a = np.arange(12)[None, :, None] * TAU / 12; gitter(r, X[:, None] + d * (np.cos(a) * U[:, None] + np.sin(a) * W[:, None]), RGB(c), zu=True)


def technik_(r, x, y, z, k):
    """Kamera vor der Brust, Rucksack, Gurte, drei Kabel vom Kopf zum Rucksack"""
    Y, Z = (lambda v: y + v * k), (lambda v: z + v * k); sup(r, x, Y(0.30), Z(1.66), 0.21 * k, 0.19 * k, 0.125 * k, "#2F3A56", 0.3, 0.35, 40); sup(r, x, Y(0.30), Z(1.788), 0.165 * k, 0.145 * k, 0.012 * k, "#3F6FD0", 0.3, 0.3, 30); [r.ln((x + q * 0.055 * k, Y(0.16), Z(1.803)), (x + q * 0.055 * k, Y(0.44), Z(1.803)), 0.8, "#A9C4F5") for q in (-2, -1, 0, 1, 2)]
    r.pipe([(x + 0.15 * k, Y(0.42), Z(1.76)), (x + 0.17 * k, Y(0.47), Z(2.16))], 0.010 * k, "#5A6786"); r.sph(x + 0.17 * k, Y(0.47), Z(2.18), 0.024 * k, "#E2434F", n=16)
    for s in (-1, 1): kabel(r, [(x + s * 0.11 * k, Y(-0.79), Z(1.32)), (x + s * 0.30 * k, Y(-0.66), Z(1.45)), (x + s * 0.40 * k, Y(-0.36), Z(1.62)), (x + s * 0.30 * k, Y(0.02), Z(1.70)), (x + s * 0.16 * k, Y(0.18), Z(1.70))], 0.021 * k, "#2F3A56")
    for i, c in enumerate(("#E2434F", "#F2B632", "#3E7BE8")): q = (i - 1) * 0.05; kabel(r, [(x + q * k, Y(-0.40), Z(2.39)), (x + 1.8 * q * k, Y(-0.18), Z(2.43)), (x + 2.0 * q * k, Y(0.04), Z(2.12)), (x + 1.4 * q * k, Y(0.20), Z(1.77))], 0.0125 * k, c, 22)
    sup(r, x, Y(-0.835), Z(1.27), 0.145 * k, 0.075 * k, 0.105 * k, "#262C3B", 0.3, 0.3, 40); r.cyl(x, Z(1.27), Y(-0.975), Y(-0.89), 0.080 * k, "#4A556F", axis="y", n=44, edge=0); r.cyl(x, Z(1.27), Y(-0.985), Y(-0.97), 0.066 * k, "#0B0F1A", axis="y", n=44, edge=0); sup(r, x, Y(-0.975), Z(1.27), 0.052 * k, 0.022 * k, 0.052 * k, "#2B63D6", 1, 1, 36)
    with r.part(("blink", (x + 0.105 * k, Y(-0.91), Z(1.345)), 1.2, 0)): r.sph(x + 0.105 * k, Y(-0.905), Z(1.345), 0.014 * k, "#FF3B4E", n=14)


def beine(r, x, y, z, k, stand=True):
    Y, Z = (lambda v: y + v * k), (lambda v: z + v * k)
    for s in (-1, 1) if stand else ():
        X = x + s * 0.17 * k; kugel(r, (X, Y(0.06), Z(0.66)), 0.15 * k, "#7F8CA3", 28, art=1, sk=(0.85, 1.0, 1.35), zelle=(6, 9))
        r.pipe([(X, Y(0.06), Z(0.56)), (X, Y(0.10), Z(0.40)), (X, Y(-0.01), Z(0.06))], 0.034 * k, LAUF, n=16); r.sph(X, Y(0.10), Z(0.40), 0.042 * k, LAUF, n=16); r.sph(X, Y(-0.01), Z(0.055), 0.046 * k, LAUF, n=16); [r.torus(X, Y(0.085 - 0.105 * i / 5), Z(0.36 - 0.27 * i / 5), 0.032 * k, 0.006 * k, "#A8434C", axis="z", n=16, m=6) for i in range(6)]
        for a, b in ((-0.13, -0.24), (0.0, -0.31), (0.13, -0.24), (0.02, 0.17)): r.pipe([(X, Y(-0.01), Z(0.05)), (X + 0.55 * a * k, Y(-0.01 + 0.55 * b), Z(0.055)), (X + a * k, Y(b), Z(0.025))], 0.024 * k, LAUF, n=12); r.sph(X + 0.55 * a * k, Y(-0.01 + 0.55 * b), Z(0.055), 0.028 * k, LAUF, n=12); r.sph(X + 1.08 * a * k, Y(1.09 * b), Z(0.018), 0.018 * k, "#2A2530", sy=1.8, sz=0.7, n=10)


def fluegel_zu(r, x, y, z, k):
    """Angelegter Flügel: Schale mit Deckfedern und zwei dunklen Binden, darunter lange Hand- und Armschwingen"""
    for s in (-1, 1):
        a, b = np.linspace(0, 1, 46)[:, None], np.linspace(0, 1, 26)[None]; Y0, Z0 = -0.40 + 1.32 * a, 1.50 - 0.62 * a - 0.10 * np.sin(math.pi * a); h = np.interp(a, [0, .08, .3, .6, .85, 1], [.10, .34, .60, .58, .34, .05]); q = b - 0.36
        zz = Z0 + (-q) * h * 0.92; yy = Y0 + (-q) * h * 0.30; br = np.interp(a, [0, .15, .4, .7, 1], [.34, .455, .50, .40, .17]); xx = br * np.sqrt(np.clip(1 - (1.18 * (b - 0.62)) ** 2 * 1.35, .03, 1)) + 0.035 * np.sin(math.pi * np.clip(a, 0, 1)); V = np.stack([x + s * k * xx, y + k * yy, z + k * zz], -1)
        w_ = a + 0.16 * (1 - b) + 0.012 * np.sin(b * 60); bi = np.clip(1 - np.abs(w_ - 0.63) / 0.032, 0, 1) * (b > .12) + np.clip(1 - np.abs(w_ - 0.80) / 0.040, 0, 1); bi = np.clip(bi * 2.2, 0, 1)[..., None]; C = RGB(DECK) * (1 - bi) + RGB(BINDE) * bi
        gitter(r, V, C, np.stack([a * 24 * np.ones_like(b), b * 13 * np.ones_like(a), np.full(V.shape[:2], 1.0)], -1), N=None if s > 0 else -np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)) / (np.linalg.norm(np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0)), axis=-1, keepdims=True) + 1e-12))
        for i in range(7): u = i / 6; feder(r, (x + s * (0.40 - 0.05 * u) * k, y + (0.36 + 0.03 * i) * k, z + (1.13 - 0.085 * i) * k), (-s * (0.16 + 0.03 * u), 1.0, -0.40 + 0.03 * i), (s * 0.35, 0.35, 0.9), (0.80 + 0.10 * (1 - u)) * k, 0.085 * k, "#8C98AD", BINDE, 0.86, 0.02)
        for i in range(6): feder(r, (x + s * (0.265 - 0.012 * i) * k, y + (0.80 + 0.03 * i) * k, z + (0.90 - 0.020 * i) * k), (-s * 0.20, 1.0, -0.20 + 0.018 * i), (s * 0.30, 0.1, 1.0), (0.66 + 0.055 * i) * k, 0.062 * k, HAND, "#343A4B", 0.55, 0.02)


def schwanz(r, x, y, z, k, breit=9.0):
    for i in range(12):
        a = math.radians((i - 5.5) * breit / 5.5 * 2.0); feder(r, (x + 0.022 * (i - 5.5) * k, y + 0.78 * k, z + (0.84 + 0.006 * abs(i - 5.5)) * k), (math.sin(a), math.cos(a), -0.33), (math.cos(a), -math.sin(a), 0.05 * (1 if i > 5 else -1)), 0.98 * k, 0.082 * k, "#7C889F", BINDE, 0.80, 0.03)


def fluegel_auf(r, x, y, z, k, hz, amp, ph, fw=0):
    """Schlagender Flügel: Arm mit Deckfedern, Hand mit spitzen Schwingen schlägt nach (Phase −0,9)"""
    Y, Z = (lambda v: y + v * k), (lambda v: z + v * k)
    for s in (-1, 1):
        S = (x + s * 0.30 * k, Y(-0.08), Z(1.42)); E = (x + s * 0.98 * k, Y(-0.16), Z(1.44))
        with r.part(("swing", "y", S, amp * s, hz, ph), ("tilt", "y", S, 10 * s), ("tilt", "x", S, fw)):
            fl(r, S, (E[0] + s * 0.05 * k, E[1], E[2]), s, k, 0.13, 0.085, 11)
            for i in range(10): u = i / 9; feder(r, (S[0] + s * (0.02 + 0.68 * u) * k, Y(0.02), Z(1.42 - 0.004 * i)), (s * (0.05 + 0.16 * u), 1.0, -0.04), (1, 0, 0), (0.62 - 0.05 * u) * k, 0.082 * k, "#8F9BB0", BINDE, 0.80, 0.05)
            for i in range(8): u = i / 7; feder(r, (S[0] + s * (0.03 + 0.64 * u) * k, Y(-0.02), Z(1.455)), (s * (0.05 + 0.12 * u), 1.0, -0.05), (1, 0, 0), 0.38 * k, 0.080 * k, DECK, "#8D99AE", 0.72, 0.05)
            with r.part(("swing", "y", E, amp * 0.75 * s, hz, ph - 0.95)):
                fl(r, E, (E[0] + s * 0.42 * k, Y(-0.02), Z(1.43)), s, k, 0.085, 0.03, 8)
                for i in range(10): u = i / 9; a = math.radians(80 - 68 * u); feder(r, (E[0] + s * (0.02 + 0.36 * u) * k, Y(-0.06 + 0.03 * u), Z(1.435 - 0.004 * i)), (s * math.cos(a), math.sin(a), 0.02), (math.sin(a), -s * math.cos(a), 0), (0.62 + 0.42 * u - 0.10 * (u > .93)) * k, (0.080 - 0.018 * u) * k, "#7E8AA0", "#333A4B", 0.52 + 0.2 * (1 - u), 0.05)
                for i in range(6): u = i / 5; a = math.radians(78 - 60 * u); feder(r, (E[0] + s * (0.02 + 0.32 * u) * k, Y(-0.08 + 0.03 * u), Z(1.462)), (s * math.cos(a), math.sin(a), 0), (math.sin(a), -s * math.cos(a), 0), 0.34 * k, 0.075 * k, DECK, None, 1, 0.04)


def fl(r, A, B, s, k, d0, d1, u_):
    """Armteil: flacher, gefiederter Schlauch von A nach B"""
    t = np.linspace(0, 1, 16)[:, None]; b = np.arange(24) * TAU / 24; A, B = np.array(A), np.array(B); d = (d0 + (d1 - d0) * t) * np.sqrt(np.clip(1 - (2 * t - 1) ** 6, 0.0004, 1)) * k; V = (A + (B - A) * t)[:, None, :] + np.stack([np.zeros((16, 24)), d * np.cos(b) * 1.0, d * np.sin(b) * 0.42], -1)
    gitter(r, V, RGB(DECK), np.stack([(np.cos(b) * 0.5 + 0.5) * 4 * np.ones_like(t), t * u_ * np.ones_like(b), np.full((16, 24), 1.0)], -1), zu=True)


def taube(r, x, y, z, k=1.0, technik=True, flug=False, hz=2.2, ph=0.0, zu=None, kopf=(), amp=34, fw=0, ruck=16):
    koerper(r, x, y, z, k, [(-0.47, 2.18, .10, .12, KOPF, KOPF, .1), (-0.46, 2.02, .182, .20, KOPF, KOPF, .15), (-0.475, 1.86, .212, .230, "#5E6A84", "#5E6A84", .75), (-0.475, 1.68, .27, .285, "#6A748E", "#6A748E", 1), (-0.42, 1.48, .365, .36, GRAU, "#737A94", .55), (-0.25, 1.27, .445, .435, GRAU, "#7D86A0", .04), (0.02, 1.12, .47, .45, "#8F9BB0", BAUCH, 0), (0.36, 1.00, .42, .37, "#A3AEC0", BAUCH, 0), (0.70, 0.90, .29, .23, "#BCC5D2", BAUCH, 0), (0.98, 0.80, .19, .10, "#A3AEC0", BAUCH, 0), (1.12, 0.75, .15, .03, "#8A96AC", BAUCH, 0)], umlauf=40)
    H = (x, y - 0.46 * k, z + 2.05 * k)
    with r.part(*([("ruck", H, ruck, x + ph)] if ruck else []), *kopf): kopfteil(r, x, y, z, k, technik, zu, 1.6 + ph)
    if technik: technik_(r, x, y, z, k)
    schwanz(r, x, y, z, k, 17.0 if flug else 6.0); beine(r, x, y, z, k, not flug)
    fluegel_auf(r, x, y, z, k, hz, amp, ph, fw) if flug else fluegel_zu(r, x, y, z, k)
