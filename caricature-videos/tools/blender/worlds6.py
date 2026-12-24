"""Story-Orte „Panda investiert Talks: Bargeld“ (9 Stationen) + Bausteine: iphone (Konto, wird gesperrt), mensch, bank, tram, europakarte (Natural Earth), kasten.

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds6.py OUTDIR [--only a,b]     (Karte: npm-Paket world-atlas@2 in /tmp/claude-0/geo/package oder $GEO)
Datentreu: 45 und 90 Warnschilder = gemeldete Cybervorfälle, Scheine 50+20 = 70, +20+10 = 100. Keine Logos, keine Porträts, Scheine frei gezeichnet.
"""
import json
import math
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import worlds as w  # noqa: E402
import worlds2 as w2  # noqa: E402
import worlds3 as w3  # noqa: E402
import worlds4 as w4  # noqa: E402
import worlds5 as w5  # noqa: E402

w.R.clear()
room, INK, TAU, peg, skyline, rd, schein, fassade, house, bund = w.room, w.INK, w.TAU, w2.peg, w2.skyline, w4.rd, w4.schein, w5.fassade, w2.house, w3.bund
WHITE, GOLD, RED, GREEN, BLUE, GLAS, PASTELL = "#FFFFFF", "#F2B632", "#E2434F", "#35B98A", "#2F6FDB", w5.GLAS, w5.PASTELL
FEST = -9.0                                                                              # „weg“ ab FEST = feste Verschiebung


def vorn(P): return P if sum(a[0] * b[2] - b[0] * a[2] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]                 # Umlauf so, dass die Fläche zur Kamera zeigt (sonst grau)


def kreuz(r, x, y, z, k=1.0, c=RED, zeichen="x"):
    r.disc(x, y, z, k, c, n=44); q = 0.42 * k
    if zeichen == "x": [r.poly(vorn([(x + s * (-q - 0.1 * k), y - 0.03, z - q + 0.1 * k), (x + s * (-q + 0.1 * k), y - 0.03, z - q - 0.1 * k), (x + s * (q + 0.1 * k), y - 0.03, z + q - 0.1 * k), (x + s * (q - 0.1 * k), y - 0.03, z + q + 0.1 * k)]), WHITE, 0) for s in (-1, 1)]
    else: r.poly(vorn([(x - 0.52 * k, y - 0.03, z), (x - 0.36 * k, y - 0.03, z + 0.15 * k), (x - 0.12 * k, y - 0.03, z - 0.1 * k), (x - 0.12 * k, y - 0.03, z - 0.42 * k)]), WHITE, 0); r.poly(vorn([(x - 0.12 * k, y - 0.031, z - 0.42 * k), (x + 0.52 * k, y - 0.031, z + 0.3 * k), (x + 0.36 * k, y - 0.031, z + 0.46 * k), (x - 0.12 * k, y - 0.031, z - 0.1 * k)]), WHITE, 0)


def glatt(r, V, N, T, c):
    """Glatte Fläche; Dreiecke werden nach außen gedreht"""
    V, N = [tuple(map(float, v)) for v in V], [tuple(map(float, n)) for n in N]; O = []
    for t in T:
        a, b, q = (V[k] for k in t); u, v = [b[k] - a[k] for k in range(3)], [q[k] - a[k] for k in range(3)]; m = [N[t[0]][k] + N[t[1]][k] + N[t[2]][k] for k in range(3)]
        O.append(t if (u[1] * v[2] - u[2] * v[1]) * m[0] + (u[2] * v[0] - u[0] * v[2]) * m[1] + (u[0] * v[1] - u[1] * v[0]) * m[2] >= 0 else (t[0], t[2], t[1]))
    r._put(r.smooth, V, O, c, n=N)


def loft(r, R, c, n=20):
    """Körper aus Ellipsen übereinander: (z, rx, ry, cx, cy)"""
    V, N, m = [], [], len(R)
    for k, (z, a, b, x, y) in enumerate(R):
        p, q = R[max(0, k - 1)], R[min(m - 1, k + 1)]; st = ((p[1] + p[2]) - (q[1] + q[2])) / 2 / max(1e-6, q[0] - p[0])
        for i in range(n): u, v = math.cos(TAU * i / n), math.sin(TAU * i / n); V.append((x + a * u, y + b * v, z)); l = math.sqrt(1 + st * st); N.append((u / l, v / l, st / l))
    glatt(r, V, N, [t for k in range(m - 1) for i in range(n) for t in ((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n), (k * n + i, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))], c)


HAUT, HAAR = ["#F1C7A5", "#E3AE86", "#C98D63", "#8E5B3C", "#F5D3B6"], ["#3A2A22", "#6B4530", "#1F1C22", "#B98A4E", "#8C8F98", "#7A3B24"]
JACKE, HOSE = ["#3E5C86", "#A8443F", "#4C7A5B", "#C79A3E", "#6A5688", "#3B4250", "#B96F4A", "#5F8FA8"], ["#2E3850", "#4A4F5C", "#3A3230", "#5B6B86"]


def mensch(r, x, y, z=0.0, i=0, k=1.0, dreh=0.0, handy=True, schau=None, schal=True):
    """Kleiner Mensch: Schuhe, Hose, Jacke, Arme mit Handy, Gesicht, Frisur/Mütze. schau = Ereignis, zu dem der Kopf vom Handy hochgeht"""
    hs, hr, jc, ho = HAUT[i * 3 % 5], HAAR[i * 5 % 6], JACKE[i * 3 % 8], HOSE[i % 4]; frau = i % 2 == 1; Z = lambda v: z + v * k; b = (0.92 if frau else 1.05) * k
    with r.part(("tilt", "z", (x, y, z), dreh)):
        for q in (-1, 1):
            X = x + q * 0.092 * k; r.sph(X, y - 0.05 * k, Z(0.05), 0.075 * k, "#2B2A30", sy=1.7, sz=0.72, n=14); loft(r, [(Z(0.05), 0.066 * k, 0.074 * k, X, y), (Z(0.45), 0.074 * k, 0.08 * k, X, y), (Z(0.88), 0.10 * k, 0.11 * k, X * 0.6 + x * 0.4, y)], ho, 16)
        s0 = 0.66 if frau else 0.78                                                       # Mantel oder Jacke
        loft(r, [(Z(s0), 0.02 * b, 0.02 * b, x, y), (Z(s0 + 0.001), 0.215 * b, 0.15 * b, x, y), (Z(s0 + 0.03), 0.222 * b, 0.156 * b, x, y), (Z(1.02), (0.178 if frau else 0.2) * b, 0.133 * b, x, y), (Z(1.2), 0.205 * b, 0.138 * b, x, y), (Z(1.32), 0.208 * b, 0.128 * b, x, y), (Z(1.39), 0.17 * b, 0.108 * b, x, y), (Z(1.43), 0.11 * b, 0.085 * b, x, y), (Z(1.46), 0.065 * b, 0.065 * b, x, y)], jc, 26)
        r.path([(x, y - 0.158 * b, Z(s0 + 0.04)), (x, y - 0.139 * b, Z(1.02)), (x, y - 0.143 * b, Z(1.2)), (x, y - 0.133 * b, Z(1.32))], 0.5, "#23283A")
        for q in (-1, 1):                                                                 # Arme
            S, E, H = (x + q * 0.168 * b, y, Z(1.31)), (x + q * 0.25 * b, y - 0.03 * k, Z(1.07)), (x + q * (0.055 if handy else 0.245) * k, y - (0.27 if handy else 0.08) * k, Z(1.17 if handy else 0.84))
            r.sph(*S, 0.068 * k, jc, n=16); r.pipe([S, E], 0.056 * k, jc, n=16); r.sph(*E, 0.056 * k, jc, n=14); M = tuple(e + 0.82 * (h - e) for e, h in zip(E, H)); r.pipe([E, M], 0.05 * k, jc, n=16); r.sph(*H, 0.042 * k, hs, sz=1.15, n=14)
        if handy: r.box(x - 0.047 * k, x + 0.047 * k, y - 0.325 * k, y - 0.308 * k, Z(1.13), Z(1.33), "#23262F", 0.4); r.disc(x - 0.022 * k, y - 0.327 * k, Z(1.298), 0.012 * k, "#5E6472", n=12, edge=0)
        loft(r, [(Z(1.40), 0.055 * k, 0.055 * k, x, y), (Z(1.58), 0.05 * k, 0.05 * k, x, y)], hs, 14)
        if schal and i % 3 != 1: r.torus(x, y, Z(1.455), 0.074 * k, 0.04 * k, JACKE[(i * 3 + 3) % 8], axis="z", n=26, m=12)
        with r.part(*([("kippvon", "x", (x, y, Z(1.52)), 14, schau, 4)] if schau else [("tilt", "x", (x, y, Z(1.52)), 3)])):
            kz, R = 1.69, 0.15 * k; r.sph(x, y, Z(kz), R, hs, sx=0.9, sy=0.94, sz=1.08, n=32)                                       # Kopf etwas größer als echt, damit man das Gesicht liest
            F = lambda u, v: y - 0.94 * R * math.sqrt(max(0.0, 1 - (u / 0.9) ** 2 - (v / 1.08) ** 2)); P = lambda u, v, d=0.0: (x + u * R, F(u, v) - d * k, Z(kz) + v * R)
            for q in (-1, 1):
                r.sph(x + q * 0.9 * R, y + 0.01 * k, Z(kz - 0.008), 0.03 * k, hs, sx=0.5, sz=1.25, n=12)
                for c, e, d in (("#FFFFFF", 0.0235, 0.0), ("#4A3226", 0.0145, 0.0105)): X, Y, q2 = P(q * 0.36, 0.06); r.disc(X, Y - 0.008 * k - d * k * 0.4, q2, e * k, c, n=18, edge=0)
                r.disc(P(q * 0.36, 0.06)[0] - 0.004 * k, P(q * 0.36, 0.06)[1] - 0.016 * k, Z(kz) + 0.06 * R + 0.005 * k, 0.0045 * k, "#FFFFFF", n=8, edge=0)
                r.path([P(q * (0.36 + a), 0.34 - 0.05 * (a / 0.16) ** 2, 0.006) for a in (-0.16, 0.0, 0.16)], 0.8, hr)
            r.sph(P(0, -0.12)[0], P(0, -0.12)[1] - 0.004 * k, P(0, -0.12)[2], 0.019 * k, tuple(min(1, a * 0.97) for a in w.rgb(hs)), sz=1.1, n=14)
            r.path([P(0.23 * a, -0.47 - 0.05 * (1 - a * a), 0.004) for a in (-1, -0.5, 0, 0.5, 1)], 0.65, "#9A4A42")
            if i % 4 == 2:                                                               # Mütze
                c = JACKE[(i * 3 + 5) % 8]; r.sph(x, y + 0.012 * k, Z(kz + 0.055), 0.152 * k, c, sx=0.95, sz=0.98, n=28); r.torus(x, y + 0.004 * k, Z(kz + 0.082), 0.127 * k, 0.026 * k, "#F2EDE4", axis="z", n=30, m=10); r.sph(x, y + 0.012 * k, Z(kz + 0.22), 0.04 * k, "#F2EDE4", n=14)
            else: r.sph(x, y + 0.034 * k, Z(kz + 0.034), 0.153 * k, hr, sx=0.97, sz=1.04, n=30); r.sph(x + 0.03 * k * (1 if i % 4 else -1), y - 0.05 * k, Z(kz + 0.118), 0.085 * k, hr, sx=1.3, sy=0.95, sz=0.5, n=18)
            if frau: loft(r, [(Z(1.40), 0.03 * k, 0.02 * k, x, y + 0.09 * k), (Z(1.41), 0.12 * k, 0.045 * k, x, y + 0.09 * k), (Z(1.55), 0.145 * k, 0.07 * k, x, y + 0.075 * k), (Z(1.72), 0.146 * k, 0.1 * k, x, y + 0.05 * k)], hr, 22)
            elif i % 6 == 4: r.sph(x, y - 0.012 * k, Z(kz - 0.112), 0.1 * k, hr, sx=1.14, sy=1.0, sz=0.6, n=20)                       # Bart


def rrect(x, z, b, h, q, n=9):
    P = []
    for cx, cz, a in ((b / 2 - q, h / 2 - q, 0), (-b / 2 + q, h / 2 - q, 90), (-b / 2 + q, -h / 2 + q, 180), (b / 2 - q, -h / 2 + q, 270)): P += [(x + cx + q * math.cos(math.radians(a + 90 * i / n)), z + cz + q * math.sin(math.radians(a + 90 * i / n))) for i in range(n + 1)]
    return P


def blatt(r, y, P, c, edge=0): r.poly(vorn([(a, y, b) for a, b in P]), c, edge)


def iphone(r, x, y, z, b, h, aus=None):
    """iPhone (ohne Logo): Titanrahmen, Tasten, Insel, Banking-App mit Konto; zum Ereignis fährt das gesperrte Konto hoch, das Schloss schnappt zu"""
    X, Z, C = (lambda u: x - b / 2 + u * b), (lambda v: z + v * h), z + h / 2; d = 0.105 * b; P = rrect(x, C, b, h, 0.165 * b, 12); m = len(P); T = "#A8A39B"
    N = [(math.cos(math.radians(90 * (i // 13) + 90 * (i % 13) / 12)), 0, math.sin(math.radians(90 * (i // 13) + 90 * (i % 13) / 12))) for i in range(m)]
    glatt(r, [(a, y, q) for a, q in P] + [(a, y + d, q) for a, q in P], N * 2, [t for i in range(m) for t in ((i, (i + 1) % m, m + (i + 1) % m), (i, m + (i + 1) % m, m + i))], T); r.path([(a, y, q) for a, q in P], 1.2, close=True)
    for u, v0, v1 in ((0, 0.70, 0.735), (0, 0.615, 0.675), (0, 0.535, 0.595), (1, 0.60, 0.695)): r.box(X(u) - 0.018 * b, X(u) + 0.018 * b, y + d * 0.32, y + d * 0.66, Z(v0), Z(v1), "#8F8A82", 0.4)
    blatt(r, y - 0.004, P, "#C9C4BB"); blatt(r, y - 0.012, rrect(x, C, b * 0.976, h - b * 0.024, 0.155 * b, 12), "#0B0C10"); bb, hh = b * 0.925, h - b * 0.075; S = rrect(x, C, bb, hh, 0.13 * b, 12); f = y - 0.02
    Tx = lambda t, u, v, g, c, e=0.03, al="CENTER": r.text(t, X(u), f - e, Z(v), g * b, c, 0.006, edge=0, align=al); karte = lambda u0, u1, v0, v1, c, e, q=0.045: blatt(r, f - e, rrect((X(u0) + X(u1)) / 2, (Z(v0) + Z(v1)) / 2, (u1 - u0) * b, (v1 - v0) * h, q * b), c)
    def leiste(c, e):
        Tx("10:24", 0.19, 0.957, 0.052, c, e, "CENTER"); karte(0.79, 0.86, 0.950, 0.963, c, e, 0.012); [karte(0.70 + 0.019 * i, 0.713 + 0.019 * i, 0.950, 0.954 + 0.003 * i, c, e, 0.003) for i in range(4)]
    blatt(r, f, S, "#F2F3F8"); leiste("#14161C", 0.02)
    Tx("Girokonto", 0.09, 0.885, 0.078, "#14161C", 0.02, "LEFT"); r.disc(X(0.87), f - 0.02, Z(0.887), 0.045 * b, "#C9D6EE", n=22, edge=0); r.sph(X(0.87), f - 0.02, Z(0.892), 0.016 * b, "#6E84AE", sy=0.2, n=10)
    karte(0.075, 0.925, 0.685, 0.848, "#2458C9", 0.02, 0.055); Tx("Kontostand", 0.13, 0.818, 0.042, "#CFDDFB", 0.04, "LEFT"); Tx("2.483,50 €", 0.13, 0.767, 0.108, WHITE, 0.04, "LEFT"); Tx("PT50 •••• 4821", 0.13, 0.716, 0.040, "#CFDDFB", 0.04, "LEFT")
    for i, t in enumerate(("Senden", "Karten", "Sparen")): u = 0.21 + 0.29 * i; karte(u - 0.115, u + 0.115, 0.612, 0.662, "#E1E8F8", 0.02, 0.035); Tx(t, u, 0.637, 0.044, "#2458C9", 0.035)
    karte(0.075, 0.925, 0.175, 0.585, WHITE, 0.02, 0.055); Tx("Umsätze", 0.13, 0.553, 0.046, "#8A90A0", 0.035, "LEFT")
    for i, (t, w_, c) in enumerate((("Supermarkt", "-54,20 €", "#F3A33B"), ("Gehalt", "+2.150,00 €", GREEN), ("Miete", "-780,00 €", "#8E6BE8"), ("Geschenke", "-89,90 €", RED))):
        v = 0.497 - 0.085 * i; r.disc(X(0.165), f - 0.035, Z(v), 0.035 * b, c, n=20, edge=0); Tx(t, 0.235, v, 0.047, "#1B1E27", 0.035, "LEFT"); Tx(w_, 0.89, v, 0.045, "#1F9A6B" if w_[0] == "+" else "#1B1E27", 0.035, "RIGHT")
        if i < 3: r.ln((X(0.235), f - 0.032, Z(v - 0.042)), (X(0.9), f - 0.032, Z(v - 0.042)), 0.4, "#DDE1EA")
    karte(0.075, 0.925, 0.085, 0.15, "#2458C9", 0.02, 0.05); Tx("Überweisen", 0.5, 0.117, 0.052, WHITE, 0.04); karte(0.34, 0.66, 0.038, 0.045, "#14161C", 0.02, 0.008)
    if aus:
        with r.part(("auf", (x, y, Z(0.02)), aus, "r")):
            blatt(r, f - 0.07, S, "#AEB4C2"); leiste("#3A3F4C", 0.085); Tx("Girokonto", 0.09, 0.885, 0.078, "#6A7080", 0.085, "LEFT"); karte(0.075, 0.925, 0.685, 0.848, "#8B94A8", 0.085, 0.055); Tx("•••••• €", 0.13, 0.767, 0.108, "#C6CCD8", 0.1, "LEFT")
            karte(0.075, 0.925, 0.085, 0.15, "#9AA2B4", 0.085, 0.05); [karte(0.13, 0.62 - 0.1 * (i % 2), 0.20 + 0.03 * i, 0.212 + 0.03 * i, "#9AA2B4", 0.085, 0.01) for i in range(2)]
        with r.part(("auf", (x, y - 0.1, Z(0.45)), f"{aus}+0.32", "s")):
            e = 0.12; karte(0.085, 0.915, 0.27, 0.655, "#FFFFFF", e, 0.075); r.path([(a, f - e - 0.002, q) for a, q in rrect(x, Z(0.4625), 0.83 * b, 0.385 * h, 0.075 * b)], 0.7, "#8A90A0", close=True)
            u, v = X(0.5), Z(0.565); r.disc(u, f - e - 0.015, v, 0.115 * b, "#FBE3E4", n=40, edge=0)
            with r.part(("weg", (0, 0, -0.035 * b), f"{aus}+0.75", 0.16)): r.torus(u, f - e - 0.03, v + 0.05 * b, 0.036 * b, 0.0105 * b, "#B9313C", a0=0, a1=math.pi, n=24, m=10); [r.pipe([(u + q * 0.036 * b, f - e - 0.03, v + 0.052 * b), (u + q * 0.036 * b, f - e - 0.03, v + 0.0 * b)], 0.0105 * b, "#B9313C") for q in (-1, 1)]
            blatt(r, f - e - 0.05, rrect(u, v - 0.03 * b, 0.118 * b, 0.09 * b, 0.018 * b), RED); r.disc(u, f - e - 0.06, v - 0.024 * b, 0.013 * b, WHITE, n=14, edge=0); r.ln((u, f - e - 0.062, v - 0.026 * b), (u, f - e - 0.062, v - 0.05 * b), 1.0, WHITE)
            Tx("Zugriff gesperrt", 0.5, 0.468, 0.082, "#14161C", e + 0.02); Tx("Dein Konto ist gerade", 0.5, 0.418, 0.050, "#5A6070", e + 0.02); Tx("nicht erreichbar.", 0.5, 0.387, 0.050, "#5A6070", e + 0.02); r.ln((X(0.085), f - e - 0.01, Z(0.342)), (X(0.915), f - e - 0.01, Z(0.342)), 0.5, "#D5D9E2"); Tx("OK", 0.5, 0.306, 0.062, "#2458C9", e + 0.02)
    blatt(r, f - 0.2 if aus else f - 0.06, rrect(x, Z(0.957), 0.27 * b, 0.075 * b, 0.0374 * b), "#050608"); r.disc(X(0.59), (f - 0.2 if aus else f - 0.06) - 0.01, Z(0.957), 0.016 * b, "#1B2440", n=16, edge=0)


def weihnachtsbaum(r, x, y, h):
    r.cyl(x, y, 0, h * 0.2, 0.04 * h, "#A8703F", n=12)
    for k, (z, q) in enumerate(((0.14, 0.31), (0.36, 0.25), (0.58, 0.18))):
        r.cyl(x, y, z * h, (z + 0.4) * h, q * h, ["#2F9A6C", "#38A777", "#43B484"][k], 0.02, n=24)
        for i in range(7):
            a = -math.pi * (0.06 + 0.88 * i / 6); R = q * h * 0.86; P = (x + R * math.cos(a), y + R * math.sin(a), (z + 0.045) * h)
            with r.part(("pulse", P, 0.16, 0.9, i * 1.3 + k)): r.sph(*P, 0.026 * h, [RED, GOLD, "#5AA9F0", WHITE][(i + k) % 4], n=12)
    with r.part(("swing", "y", (x, y, h * 0.98), 8, 0.5, 0)): r.poly([(x + (0.085 if i % 2 == 0 else 0.038) * h * math.sin(TAU * i / 10), y - 0.05, h * 1.02 + (0.085 if i % 2 == 0 else 0.038) * h * math.cos(TAU * i / 10)) for i in range(10)], "#FFD34A")


def euro(r, x, y, z, k, wert, c):
    """Schein, frei gezeichnet (nur Zahl und Farbe)"""
    b, h = 0.62 * k, 0.33 * k; rd(r, x - b, x + b, y, z - h, z + h, c); rd(r, x - b + 0.05 * k, x + b - 0.05 * k, y - 0.01, z - h + 0.05 * k, z + h - 0.05 * k, "#FFFFFF", 0.4); rd(r, x - b + 0.08 * k, x + b - 0.08 * k, y - 0.02, z - h + 0.08 * k, z + h - 0.08 * k, c, 0); r.disc(x + 0.3 * k, y - 0.03, z, 0.15 * k, "#FFFDF4", n=22, edge=0.6); r.text("€", x + 0.3 * k, y - 0.05, z, 0.2 * k, INK, 0.01, edge=0); r.text(str(wert), x - 0.18 * k, y - 0.04, z, 0.42 * k, WHITE, 0.02, edge=0.4)


_n = [0]


def schein(r, k=1.0):
    """Fliegender Euro-Schein (frei gezeichnet), von beiden Seiten"""
    v, c = ((50, "#E8904A"), (20, "#4C86D6"), (10, "#D9645A"), (50, "#E8904A"), (100, "#5BAF7C"))[_n[0] % 5]; _n[0] += 1; q = 0.82 * k; euro(r, 0, -0.012, 0, q, v, c); b, h = 0.62 * q, 0.33 * q
    r.poly([(b, 0.0, -h), (-b, 0.0, -h), (-b, 0.0, h), (b, 0.0, h)], c, 0); r.poly([(b * 0.86, 0.012, -h * 0.74), (-b * 0.86, 0.012, -h * 0.74), (-b * 0.86, 0.012, h * 0.74), (b * 0.86, 0.012, h * 0.74)], "#FFF6E6", 0); r.poly([(b * 0.8, 0.018, -h * 0.64), (-b * 0.8, 0.018, -h * 0.64), (-b * 0.8, 0.018, h * 0.64), (b * 0.8, 0.018, h * 0.64)], c, 0)


def segel(r, n, xs, ys, z=6.4, k=0.95):
    for i in range(n):
        x = (-1) ** i * (xs[0] + (i * 7 % n) / n * (xs[1] - xs[0]))
        with r.part(("schein", (x, ys[0] + (i * 5 % n) / n * (ys[1] - ys[0]), z), (0, 0, 0.2), -6.0, 3.2, i / n, i * 1.7)): schein(r, k)


# ------------------------------------------------------------------------------------------------ 1 Einstieg: Haus voller Scheine, Riesen-Handy, Weihnachtsbaum, Panda davor
@room("start", top="#78C6F2", bot="#FFF1E2", gnd="#EFF4FB", tile=0, line="#DCE7F4")
def b1(r):
    r.cyl(0, 14, 0, 0.35, 3.6, WHITE, n=56); r.cyl(0, 14, 0.35, 0.6, 3.1, "#DCE6F6", n=56); r.box(-1.1, 1.1, -9, 10, 0.004, 0.03, "#D8434F", 0.6); iphone(r, 0, 14, 0.6, 4.5, 9.4, "ploetz+0.0")
    fassade(r, -7.6, -3.4, 13, 0, 3, 3, "#FBE3B8", d=3.4, dach="#C9663F", laden="#3F8CF0"); r.box(-5.0, -4.3, 13.6, 14.4, 5.4, 6.9, "#B9603F")
    for i in range(6): r.sph(-7.3 + i * 0.75, 12.8, 5.35, 0.3, WHITE, 0.5, n=12)
    for i in range(7):                                                                   # Scheine steigen aus dem Schornstein
        with r.part(("puff", (0.9 * (-1) ** i, -0.6, 4.2), 2.6, i / 7, (-4.65, 13.7, 7.0), 0.5, 1.1)):
            with r.part(("weg", (-4.65, 13.7, 7.0), FEST, 0.1), ("swing", "y", (0, 0, 0), 26, 0.7, i)): schein(r, 1.35)
    weihnachtsbaum(r, 5.1, 13, 7.6)
    for i, (x, y, c) in enumerate(((4.0, 11.2, RED), (4.9, 10.8, BLUE), (5.9, 11.3, GOLD))): r.cb(x, y, 0, 0.8, 0.7, 0.62 + 0.1 * i, c); r.box(x - 0.08, x + 0.08, y - 0.37, y + 0.36, 0, 0.63 + 0.1 * i, WHITE, 0.6)
    for i in range(14):                                                                  # Menschen vor dem Handy: erst Blick aufs Handy, dann hoch
        q = i % 7; x = (q - 3) * 1.12 + (0.5 if i > 6 else -0.1) + 0.12 * math.sin(i * 2.3); y = 9.8 - 1.55 * (i // 7) - 0.1 * abs(q - 3); g = 1.02 + 0.09 * math.sin(i * 1.9)
        with r.part(("auf", (x, y, 0), f"mio{-0.35 + 0.05 * i:+.3f}", "s")):
            mensch(r, x, y, 0, i, g, 16 * math.sin(i * 2.1), schau=f"ploetz{0.15 + 0.03 * i:+.2f}")
            if i % 3 == 0:
                with r.part(("auf", (x, y - 0.1, 2.15 * g), f"ploetz{0.45 + 0.03 * i:+.2f}", "s")): kreuz(r, x, y - 0.1, 2.15 * g, 0.17)
    skyline(r, 34, PASTELL, [9, 13, 8, 12, 11, 9, 13, 10, 12, 8, 13, 10], -25, 4.3, grow=False); w5.schneefall(r, 24, 6.5, (0, 12), 13)
    for x, y, z, k in ((-10, 46, 27, 2.2), (11, 48, 24, 2.3)): r.cloud(x, y, z, k, 0.7, x)
    segel(r, 10, (1.7, 3.7), (0.4, 6.0), 6.4, 1.0)


# ------------------------------------------------------------------------------------------------ 2 Portugals größte Bank: Käfer greifen an, Alarmfenster, Fahne steigt auf
def bank(r, x, y, z, k=1.0, name="BANCO"):
    W, S, A = "#FDFBF4", "#E3DCCB", "#5B8FD0"
    for i in range(5): r.box(x - (4.4 - 0.12 * i) * k, x + (4.4 - 0.12 * i) * k, y - (2.6 - 0.32 * i) * k, y, z + 0.2 * i * k, z + 0.2 * (i + 1) * k, W, 0.7)
    b = z + 1.0 * k; r.box(x - 3.8 * k, x + 3.8 * k, y, y + 4 * k, b, b + 5.0 * k, W)
    for s in (-1, 1):
        a0, a1 = sorted((x + s * 3.8 * k, x + s * 8.2 * k)); r.box(a0, a1, y + 0.5 * k, y + 4 * k, z, b + 3.9 * k, W); r.box(a0 - 0.12 * k, a1 + 0.12 * k, y + 0.3 * k, y + 4 * k, b + 3.9 * k, b + 4.2 * k, S)
        for i in range(3):
            c = x + s * (4.75 + 1.25 * i) * k
            for j in (0, 1): Z = b + (0.35 + 1.85 * j) * k; r.box(c - 0.42 * k, c + 0.42 * k, y + 0.4 * k, y + 0.5 * k, Z - 0.1 * k, Z + 1.32 * k, S, 0.6); rd(r, c - 0.32 * k, c + 0.32 * k, y + 0.38 * k, Z, Z + 1.2 * k, GLAS[(i + j) % 3], 0.6); r.ln((c, y + 0.36 * k, Z), (c, y + 0.36 * k, Z + 1.2 * k), 1.4, W)
        for i in range(14): X = a0 + (a1 - a0) * (i + 0.5) / 14; r.poly([(X - 0.14 * k, y + 0.47 * k, z + 0.5 * k), (X, y + 0.47 * k, z + 0.36 * k), (X + 0.14 * k, y + 0.47 * k, z + 0.5 * k), (X, y + 0.47 * k, z + 0.64 * k)], A, 0)          # Azulejo-Band
    rd(r, x - 0.75 * k, x + 0.75 * k, y - 0.02, b, b + 3.0 * k, "#8A5A3A"); r.ln((x, y - 0.04, b), (x, y - 0.04, b + 3.0 * k), 1.6)
    for q in (-2.6, -1.55, 1.55, 2.6): rd(r, x + (q - 0.32) * k, x + (q + 0.32) * k, y - 0.02, b + 0.7 * k, b + 2.9 * k, GLAS[1], 0.7)
    for i in range(6): X = x + (i - 2.5) * 1.3 * k; r.cyl(X, y - 0.85 * k, b, b + 4.1 * k, 0.25 * k, W, 0.21 * k, n=18, ribs=9); r.cb(X, y - 0.85 * k, b + 4.1 * k, 0.66 * k, 0.66 * k, 0.16 * k, S, 0.6)
    r.box(x - 3.95 * k, x + 3.95 * k, y - 1.25 * k, y + 4 * k, b + 4.26 * k, b + 5.15 * k, W); r.text(name, x, y - 1.3 * k, b + 4.7 * k, 0.78 * k, "#3B4A7C", 0.03, edge=0)
    r.poly([(x - 4.15 * k, y - 1.35 * k, b + 5.15 * k), (x + 4.15 * k, y - 1.35 * k, b + 5.15 * k), (x, y - 1.35 * k, b + 6.7 * k)], W); r.poly([(x - 3.0 * k, y - 1.37 * k, b + 5.3 * k), (x + 3.0 * k, y - 1.37 * k, b + 5.3 * k), (x, y - 1.37 * k, b + 6.4 * k)], "#CFE0F5", 0.6); r.disc(x, y - 1.4 * k, b + 5.72 * k, 0.34 * k, GOLD, n=26); r.text("€", x, y - 1.44 * k, b + 5.72 * k, 0.44 * k, WHITE, 0.02, edge=0)


def tram(r, x, y, z, k=1.0):
    r.box(x - 2.3 * k, x + 2.3 * k, y, y + 1.5 * k, z + 0.35 * k, z + 1.3 * k, "#FFC93C"); r.box(x - 2.25 * k, x + 2.25 * k, y, y + 1.5 * k, z + 1.3 * k, z + 2.35 * k, "#FFF6E0"); r.box(x - 2.45 * k, x + 2.45 * k, y - 0.1 * k, y + 1.6 * k, z + 2.35 * k, z + 2.6 * k, "#F6F1E4")
    [rd(r, x + (i - 2.5) * 0.74 * k - 0.29 * k, x + (i - 2.5) * 0.74 * k + 0.29 * k, y - 0.02, z + 1.42 * k, z + 2.2 * k, GLAS[i % 3], 0.7) for i in range(6)]; r.pipe([(x, y + 0.7 * k, z + 2.6 * k), (x + 0.9 * k, y + 0.7 * k, z + 3.5 * k)], 0.04 * k, "#5B6178"); r.box(x - 1.6 * k, x + 1.6 * k, y - 0.03, y, z + 0.72 * k, z + 0.84 * k, WHITE, 0.4)
    for q in (-1.2, 1.2): r.cyl(x + q * k, z + 0.32 * k, y - 0.06, y + 0.2 * k, 0.32 * k, "#3E4860", axis="y", n=24)


def hacker(r, x, y, k=1.0):
    """Hacker im Kapuzenpulli von hinten, tippt"""
    H, D = "#2C3142", "#232736"; Z = lambda v: v * k
    r.cyl(x, y, 0, Z(0.06), 0.3 * k, "#4A5064", n=24); r.cyl(x, y, Z(0.06), Z(0.48), 0.045 * k, "#6B7288", n=12); r.box(x - 0.27 * k, x + 0.27 * k, y - 0.24 * k, y + 0.26 * k, Z(0.46), Z(0.55), "#4A5064", 0.7)
    for q in (-1, 1): r.pipe([(x + q * 0.12 * k, y, Z(0.6)), (x + q * 0.15 * k, y + 0.5 * k, Z(0.6))], 0.085 * k, "#3E5C86", n=14); r.pipe([(x + q * 0.15 * k, y + 0.5 * k, Z(0.6)), (x + q * 0.16 * k, y + 0.45 * k, Z(0.08))], 0.07 * k, "#3E5C86", n=14)
    loft(r, [(Z(0.54), 0.2 * k, 0.15 * k, x, y), (Z(0.6), 0.25 * k, 0.19 * k, x, y), (Z(0.85), 0.24 * k, 0.17 * k, x, y + 0.02 * k), (Z(1.05), 0.265 * k, 0.17 * k, x, y + 0.05 * k), (Z(1.17), 0.23 * k, 0.15 * k, x, y + 0.07 * k), (Z(1.25), 0.12 * k, 0.11 * k, x, y + 0.09 * k)], H, 28)
    r.text("</>", x, y - 0.165 * k, Z(0.9), 0.2 * k, "#FF5A5F", 0.01, edge=0)
    for q in (-1, 1):
        S, E, F = (x + q * 0.225 * k, y + 0.06 * k, Z(1.1)), (x + q * 0.33 * k, y + 0.2 * k, Z(0.84)), (x + q * 0.15 * k, y + 0.52 * k, Z(0.86)); r.sph(*S, 0.085 * k, H, n=16); r.pipe([S, E], 0.072 * k, H, n=16); r.sph(*E, 0.072 * k, H, n=14)
        with r.part(("bob", (0, 0, 0.012 * k), 5.0, q)): r.pipe([E, F], 0.06 * k, H, n=16); r.sph(*F, 0.055 * k, "#E3AE86", n=12)
    with r.part(("swing", "z", (x, y, 0), 5, 0.45, 0)): r.sph(x, y + 0.08 * k, Z(1.4), 0.185 * k, H, sx=0.96, sy=1.05, sz=1.16, n=30); r.torus(x, y + 0.07 * k, Z(1.225), 0.15 * k, 0.05 * k, D, axis="z", n=28, m=10); r.path([(x + 0.0 * k, y + 0.08 * k - 0.196 * k * math.cos(a), Z(1.4) + 0.216 * k * math.sin(a)) for a in [-0.6 + 0.2 * q for q in range(9)]], 0.7, "#161926")


def schirm(r, x, y, z, b, h, dreh=0.0):
    """Bildschirm auf Fuß; gibt Zeichen-Hilfen zurück"""
    r.box(x - 0.05, x + 0.05, y + 0.06, y + 0.14, z - 0.3, z + 0.1, "#6B7288", 0.6); r.box(x - 0.3, x + 0.3, y - 0.12, y + 0.25, z - 0.3, z - 0.26, "#6B7288", 0.6)
    r.box(x - b / 2 - 0.05, x + b / 2 + 0.05, y, y + 0.09, z - 0.05, z + h + 0.05, "#2F3546"); rd(r, x - b / 2, x + b / 2, y - 0.01, z, z + h, "#141A2C", 0)


def angriff(r, Y):
    """Cyberangriff: Hacker mit drei Schirmen, Datenströme zur Bank, Schutzschild bricht, Bank geht offline"""
    x, y = 0.0, 2.6
    with r.part(("ab", (x, y, 0), "gehoert-0.42")):
        r.box(-2.35, 2.35, y - 0.45, y + 0.5, 1.04, 1.13, "#C98B52"); [r.box(q - 0.05, q + 0.05, y - 0.35, y + 0.4, 0, 1.04, "#8A6A4A", 0.6) for q in (-2.2, 2.2)]; r.box(-0.42, 0.42, y - 0.38, y - 0.14, 1.13, 1.17, "#3A4056", 0.6)
        for X, b in ((-1.55, 1.25), (0, 1.6), (1.55, 1.25)): schirm(r, X, y + 0.2, 1.43, b, 1.15)
        f = y + 0.18
        for q in range(9):                                                               # links: Code läuft
            z = 2.47 - 0.115 * q; u = -2.08
            with r.part(("blink", (-1.55, f, z), 0.5, q * 1.9)):
                for n in range(3): l = 0.12 + 0.05 * ((q * 5 + n * 3) % 5); r.box(u, u + l, f - 0.012, f, z - 0.024, z + 0.024, ["#FF5A5F", "#5AD1A0", "#FFC93C", "#8FB4F0"][(q + n * 2) % 4], 0); u += l + 0.05
        r.text("ANGRIFF LÄUFT", 0, f - 0.02, 2.4, 0.165, "#FF5A5F", 0.01, edge=0); r.path([(-0.68, f - 0.015, 2.1), (0.68, f - 0.015, 2.1), (0.68, f - 0.015, 2.27), (-0.68, f - 0.015, 2.27)], 0.6, "#8A93B0", close=True)
        for q in range(12):
            X = -0.605 + 0.11 * q
            with r.part(("auf", (X, f, 2.185), f"hacker{0.1 + 0.15 * q:+.2f}", "s")): rd(r, X - 0.044, X + 0.044, f - 0.02, 2.13, 2.24, "#FF5A5F", 0)
        P = [(1.55 + a * 0.36, f - 0.02, 2.0 + b_ * 0.36) for a, b_ in ((0, 1.1), (0.95, 0.75), (0.9, -0.3), (0, -1.15), (-0.9, -0.3), (-0.95, 0.75))]; r.poly(vorn(P), "#3F8CF0", 0)            # rechts: Ziel im Fadenkreuz
        r.text("€", 1.55, f - 0.04, 2.0, 0.42, WHITE, 0.01, edge=0)
        with r.part(("pulse", (1.55, f, 2.0), 0.06, 1.4, 0)): r.path([(1.55 + 0.47 * math.cos(TAU * q / 32), f - 0.045, 2.0 + 0.47 * math.sin(TAU * q / 32)) for q in range(32)], 1.5, "#FF5A5F", close=True); [r.ln((1.55 + a * 0.36, f - 0.045, 2.0 + c * 0.36), (1.55 + a * 0.56, f - 0.045, 2.0 + c * 0.56), 1.5, "#FF5A5F") for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        hacker(r, 0, 1.55, 1.38)
    A = [(-1.75, 2.7, 3.0), (0, 2.7, 3.0), (1.75, 2.7, 3.0)]; B = [(-1.75, Y - 3.3, 3.5), (0, Y - 3.3, 5.3), (1.75, Y - 3.3, 3.5)]
    for i, (a, b, h) in enumerate(((0, 0, 2.5), (0, 1, 3.5), (2, 1, 3.5), (2, 2, 2.5))):                                             # Leitungen und Ströme aus 0 und 1
        S, V = A[a], [B[b][q] - A[a][q] for q in range(3)]; bahn = [(S[0] + V[0] * u, S[1] + V[1] * u, S[2] + V[2] * u + h * 4 * u * (1 - u) - 0.34) for u in [q / 22 for q in range(23)]]
        with r.part(("ab", (0, 8, 3), "gehoert-0.5"), ("auf", (S[0], S[1], S[2]), f"hacker{0.12 + 0.06 * i:+.2f}", "s")): r.pipe(bahn, 0.022, "#FF8A8D", n=8)
        for n in range(4):
            with r.part(("strom", S, V, h, 1.3, -n / 4, f"hacker{0.2 + 0.06 * i:+.2f}", "gehoert-0.9")): c = RED if n % 3 else "#B92E3A"; r.box(-0.23, 0.23, -0.05, 0.12, -0.23, 0.23, c, 0.7); r.text(str((n + i) % 2), 0, -0.07, 0, 0.4, WHITE, 0.01, edge=0)
    y0, k, cz = Y - 3.0, 2.05, 3.55; H = [(0, 1.12), (0.2, 1.07), (0.45, 0.97), (0.72, 0.88), (0.98, 0.83)] + [(0.98 * (1 - max(0.0, (0.25 - v) / 1.45) ** 2.1), v) for v in [0.8 - 0.1 * q for q in range(20)]] + [(0, -1.2)]; R = [(0.0, 1.12), (0.16, 0.7), (-0.12, 0.35), (0.14, -0.1), (-0.1, -0.5), (0.0, -1.2)]   # Schild mit Zickzack-Bruch
    for s in (-1, 1):
        kante = [(s * a, b) for a, b in H]; T = kante + R[::-1][1:-1]
        with r.part(("weg", (s * 2.6, -0.4, -1.2), "angegr+0.12", 0.6), ("ab", (s * 1.0, y0, cz), "angegr+0.42"), ("kipp", "y", (0, y0, cz - 2), -s * 26, "angegr+0.05", 4)):
            with r.part(("auf", (0, y0, cz), 0.35, "s"), ("swing", "y", (0, y0, cz), 1.6, 3.2, 0)):
                for g, c, d in ((1.12, WHITE, 0.0), (1.0, "#3F8CF0", 0.03), (0.8, "#6FACF6", 0.05)):
                    # Hälfte aus Trapezen (nicht konvex): je Höhenstreifen von der Bruchkante zur Außenkante
                    ro = lambda v, L: next((L[q][0] + (L[q + 1][0] - L[q][0]) * (L[q][1] - v) / (L[q][1] - L[q + 1][1] + 1e-9) for q in range(len(L) - 1) if L[q + 1][1] - 1e-6 <= v <= L[q][1] + 1e-6), 0.0); N = sorted({b for _, b in H + R} | {1.05, 0.9, 0.55, -0.8}, reverse=True)
                    for v0, v1 in zip(N, N[1:]):
                        q4 = [(ro(v0, R), v0), (s * max(ro(v0, H) * g, 0.0) if abs(v0) < 1.119 or v0 < 0 else 0.0, v0), (s * ro(v1, H) * g, v1), (ro(v1, R), v1)]; q4 = [((min if s < 0 else max)(a, ro(v, R)) if n in (1, 2) else a, v) for n, (a, v) in enumerate(q4)]
                        P = vorn([(a * k, y0 - d, cz + v * k * g) for a, v in q4]); [r.poly([P[0], P[m], P[m + 1]], c, 0) for m in (1, 2)]
                r.path([(a * k * 1.12, y0 - 0.01, cz + b * k * 1.12) for a, b in kante], 1.6)
                r.box(*sorted((0, s * 0.62)), y0 - 0.12, y0 - 0.06, cz - 0.62, cz + 0.18, WHITE, 0); r.torus(0, y0 - 0.09, cz + 0.2, 0.36, 0.085, WHITE, a0=0 if s > 0 else math.pi / 2, a1=math.pi / 2 if s > 0 else math.pi, n=16, m=10)
    with r.part(("auf", (0, y0, cz), "angegr+0.05", "s"), ("ab", (0, y0, cz), "angegr+0.34")): r.poly([((1.9 if q % 2 == 0 else 0.95) * math.sin(TAU * q / 18), y0 - 0.3, cz + (1.9 if q % 2 == 0 else 0.95) * math.cos(TAU * q / 18)) for q in range(18)], "#FFD54A")          # Einschlag
    with r.part(("ab", (0, y0, cz), "staat-0.45"), ("auf", (0, y0, cz), "angegr+0.42", "s")):                             # Fehlerfenster
        r.box(-2.35, 2.35, y0 - 0.1, y0, 2.1, 5.0, WHITE); r.box(-2.35, 2.35, y0 - 0.13, y0, 4.4, 5.0, RED); [r.disc(1.95 - 0.36 * q, y0 - 0.15, 4.7, 0.11, WHITE, n=16, edge=0) for q in range(3)]; r.text("WARNUNG", -1.05, y0 - 0.15, 4.7, 0.36, WHITE, 0.01, edge=0)
        r.poly([(-1.95, y0 - 0.12, 2.75), (-0.75, y0 - 0.12, 2.75), (-1.35, y0 - 0.12, 3.85)], "#FFC93C", 1); r.text("!", -1.35, y0 - 0.14, 3.17, 0.68, INK, 0.01, edge=0); r.text("SYSTEM", 0.75, y0 - 0.12, 3.62, 0.56, INK, 0.01, edge=0); r.text("OFFLINE", 0.75, y0 - 0.12, 2.93, 0.56, RED, 0.01, edge=0)


def fahne_pt(r, x, y, z, b, h, n=12):
    W = lambda u: 0.26 * u; r.cyl(x, y, z - 1.6, z + h + 0.25, 0.07, "#C9CEDB", n=10); r.sph(x, y, z + h + 0.32, 0.14, GOLD, n=12)
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n; c = "#1F8A4C" if u1 <= 0.42 else "#E0343C"
        for j in (0, 1): r._put(r.flat, [(x + b * u0, y, z + h * j / 2), (x + b * u1, y, z + h * j / 2), (x + b * u1, y, z + h * (j + 1) / 2), (x + b * u0, y, z + h * (j + 1) / 2)], [(0, 1, 2), (0, 2, 3)], c, wave=[W(u0), W(u1), W(u1), W(u0)])
        for Z in (z, z + h): r.ln((x + b * u0, y, Z), (x + b * u1, y, Z), 1, wave=(W(u0), W(u1)))
    r.ln((x + b, y, z), (x + b, y, z + h), 1, wave=(W(1), W(1)))
    for R, c, d in ((0.25, "#FFD54A", 0.03), (0.15, "#E0343C", 0.06), (0.09, WHITE, 0.09)): P = [(x + b * 0.415 + R * h * math.cos(TAU * i / 20), y - d, z + h / 2 + R * h * math.sin(TAU * i / 20)) for i in range(20)]; r.poly(P, c, 0.6, wave=[W((p[0] - x) / b) for p in P])


@room("bank", top="#7CC9F4", bot="#FFF6E8", gnd="#EDE3D2", tile=1.6, line="#DACCB4")
def b2(r):
    Y = 15; bank(r, 0, Y, 0, 0.98)
    for i, (x, z) in enumerate([(s * (4.65 + 1.225 * a), 1.35 + 1.81 * j) for s in (-1, 1) for a in range(3) for j in (0, 1)]):
        with r.part(("auf", (x, Y + 0.3, z + 0.55), f"angegr{-0.1 + 0.05 * (i % 6):+.2f}", "s"), ("pulse", (x, Y + 0.3, z + 0.55), 0.06, 2.2, i)): rd(r, x - 0.34, x + 0.34, Y + 0.3, z, z + 1.2, "#FF5A5F", 0.8); r.text("!", x, Y + 0.27, z + 0.6, 0.85, WHITE, 0.02, edge=0)
    angriff(r, Y)
    with r.part(("auf", (0, Y + 1.0, 7.6), "staat-0.3", "z")): fahne_pt(r, 0, Y + 1.0, 9.0, 3.2, 2.1)
    for x0, b, f, c, Y2, d in ((-12.6, 3.9, 4, "#F9D9A8", 13.5, "#C9663F"), (-16.5, 3.8, 5, "#BFD9F2", 15, "#B9573A"), (8.8, 3.9, 4, "#F5C6BC", 13.5, "#C9663F"), (12.9, 3.8, 5, "#FBEFC6", 15, "#B9573A")): fassade(r, x0, x0 + b, Y2, 0, f, 3, c, dach=d)
    for i, (x, y, g) in enumerate(((-2.1, 11.6, 24), (-1.45, 11.9, -20), (2.0, 11.5, 14))): mensch(r, x, y, 0, i + 3, 1.05, g)
    r.box(-30, 30, 7.0, 9.4, 0, 0.02, "#B9BFCC", 0.6); [r.box(-30, 30, q, q + 0.08, 0.02, 0.05, "#8791A5", 0) for q in (7.7, 8.7)]
    with r.part(("weg", (-7.4, 0, 0), "gehoert-0.25", 1.6)): tram(r, 13.0, 7.5, 0.03, 0.95)
    for s in (-1, 1): r.cyl(s * 3.7, 11.2, 0, 0.6, 0.42, "#D98A5A", 0.5); r.tree(s * 3.7, 11.2, 2.6, "#4DB884", s); w2.lamp(r, s * 5.4, 10.4, 4.0)
    r.cloud(-9, 44, 25, 2, 0.6, 1); r.cloud(9, 44, 29, 2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 3 App tot: Schein prallt am Handy ab, vier Tage klappen auf
@room("app", top="#F3E3D0", bot="#FFFDF9", gnd="#D9AE7E", tile=1.2, line="#C99A68")
def b3(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#FFF3E2"); r.box(-9, 9, 8.88, 9, 0, 1.0, WHITE); r.box(-3.9, -0.7, 8.8, 9, 2.6, 7.4, WHITE); rd(r, -3.7, -0.9, 8.78, 2.8, 7.2, "#BFE0F3"); r.poly([(-3.4, 8.77, 4.2), (-1.8, 8.77, 7.1), (-1.3, 8.77, 7.1), (-2.9, 8.77, 4.2)], "#E3F3FB", 0); r.ln((-2.3, 8.76, 2.8), (-2.3, 8.76, 7.2), 3, WHITE); r.ln((-3.7, 8.76, 5.0), (-0.9, 8.76, 5.0), 3, WHITE)
    [r.cyl(-2.3 + s * 1.95, 8.65, 2.0, 7.8, 0.24, "#D8604F", n=12, edge=0.5) for s in (-1, 1)]; r.box(-5.4, -1.4, 6.3, 8.2, 0, 1.0, "#5B8FD0"); r.box(-5.4, -1.4, 7.7, 8.3, 1.0, 2.2, "#4A7CBC"); [r.box(q - 0.9, q + 0.9, 6.2, 7.7, 1.0, 1.3, "#78A7E0") for q in (-4.4, -2.45)]
    weihnachtsbaum(r, 4.1, 7.2, 5.6); r.cyl(1.05, 3.6, 0, 0.18, 1.95, WHITE, n=50); r.cyl(1.05, 3.6, 0.18, 0.3, 1.7, "#7FB6E8", n=46); iphone(r, 1.05, 3.5, 0.3, 2.65, 5.5, "tot+0.05")
    with r.part(("weg", (-1.0, -0.9, -7.5), "keine-0.02", 0.6), ("bogen", (-1.7, -1.2, -0.7), 0.35, "ueber-0.05", 0.62), ("weg", (0.75, 2.6, 3.0), FEST, 0.1)):
        with r.part(("spinab", "y", (0, 0, 0), -330, "keine-0.02")): schein(r, 1.5)
    for i in range(4):
        x, z = 1.05 + (-0.72 if i % 2 == 0 else 0.72), 3.35 - 1.55 * (i // 2)
        with r.part(("auf", (x, 3.0, z), f"tagelang{-0.22 + 0.10 * i:+.2f}", "s")): r.box(x - 0.62, x + 0.62, 2.95, 3.12, z - 0.65, z + 0.65, WHITE); r.box(x - 0.62, x + 0.62, 2.92, 3.13, z + 0.25, z + 0.65, RED); r.text("TAG", x, 2.9, z + 0.44, 0.28, WHITE, 0.02, edge=0); r.text(str(i + 1), x, 2.92, z - 0.2, 0.72, INK, 0.02, edge=0)


# ------------------------------------------------------------------------------------------------ 4 Geld sicher, Karte läuft: Tresor + Kartengerät
@room("tresor", top="#C9D9EE", bot="#FCFDFF", gnd="#E6ECF5", tile=1.6, line="#CBD6E6")
def b4(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#E4ECF6"); [r.box(x - 0.09, x + 0.09, 8.95, 9, 0, 24, "#CCD8E8", 0.5) for x in range(-9, 10, 3)]; C = (0, 5.0)
    r.cyl(*C, 8.4, 8.95, 3.75, "#AAB6CC", axis="y", n=60, cap="#C9D3E4"); r.torus(0, 8.35, 5.0, 3.3, 0.17, "#8794B0", n=70); [r.disc(2.85 * math.cos(q * TAU / 14), 8.3, 5.0 + 2.85 * math.sin(q * TAU / 14), 0.18, "#8794B0", n=14) for q in range(14)]
    with r.part(("turnto", "y", (0, 8.2, 5.0), 0, 210, 0.0, 1.0)): [r.pipe([(0, 8.15, 5.0), (1.75 * math.cos(q * TAU / 5), 8.15, 5.0 + 1.75 * math.sin(q * TAU / 5))], 0.12, "#6B7896") for q in range(5)]; r.torus(0, 8.15, 5.0, 1.75, 0.13, "#6B7896")
    with r.part(("auf", (0, 7.9, 5.2), "sicher-0.12", "s"), ("pulse", (0, 7.9, 5.2), 0.02, 1.0, 0)): r.poly(vorn([(0, 7.9, 6.75), (1.35, 7.9, 6.25), (1.3, 7.9, 4.8), (0.75, 7.9, 3.95), (0, 7.9, 3.5), (-0.75, 7.9, 3.95), (-1.3, 7.9, 4.8), (-1.35, 7.9, 6.25)]), WHITE); kreuz(r, 0, 7.85, 5.2, 1.02, GREEN, "ok")
    for s in (-1, 1):
        r.box(s * 4.7 - 0.95, s * 4.7 + 0.95, 6.6, 8.6, 0, 0.4, "#5B6FA8")
        for q in range(5): [bund(r, s * 4.7 - 0.88 + 0.9 * c, s * 4.7 - 0.04 + 0.9 * c, 6.8, 8.2, 0.42 + 0.44 * q, 0.84 + 0.44 * q, c + q, 0.16) for c in (0, 1)]
    r.box(0.75, 3.0, 2.3, 3.7, 0, 1.25, "#5B8FD0"); r.box(0.6, 3.15, 2.15, 3.8, 1.25, 1.4, "#F7E3C2"); x, y = 1.85, 2.5                                                    # Kartengerät
    r.box(x - 0.62, x + 0.62, y - 0.1, y + 0.45, 1.4, 3.35, "#3E4860"); rd(r, x - 0.5, x + 0.5, y - 0.12, 2.45, 3.2, "#CFE6F5"); r.text("KARTE", x, y - 0.14, 2.83, 0.25, INK, 0.01, edge=0); [r.box(x - 0.4 + 0.3 * (i % 3), x - 0.2 + 0.3 * (i % 3), y - 0.15, y - 0.1, 1.55 + 0.26 * (i // 3), 1.72 + 0.26 * (i // 3), [WHITE, "#D5DCE8"][i % 2], 0.5) for i in range(9)]
    with r.part(("auf", (x, y - 0.15, 2.83), "karten+0.18", "s")): rd(r, x - 0.5, x + 0.5, y - 0.16, 2.45, 3.2, GREEN); r.text("OK", x, y - 0.18, 2.83, 0.5, WHITE, 0.02, edge=0)
    for i in range(3):
        with r.part(("auf", (x, y, 3.5), f"karten{0.2 + 0.1 * i:+.2f}", "s"), ("pulse", (x, y, 3.4), 0.05, 1.8, -i)): r.torus(x, y + 0.1, 3.4, 0.35 + 0.28 * i, 0.055, GREEN, a0=0.25 * math.pi, a1=0.75 * math.pi, n=20, m=8)


# ------------------------------------------------------------------------------------------------ 5 Zentralbankchef: Megafon über der Stadt, Scheine fallen in die Häuser
@room("podium", top="#8CCDF3", bot="#FFF8EC", gnd="#DCEBD2", tile=0, line="#C6DDB8")
def b5(r):
    for i, (x, y, k, c) in enumerate(((-4.4, 9.5, 3.0, "#FBE3B8"), (-1.5, 11.5, 3.1, "#F5C6BC"), (1.6, 12.0, 3.0, "#BFD9F2"), (4.7, 10.0, 3.1, "#FBEFC6"), (-7.6, 13, 3.2, "#D9D3F5"), (7.8, 13.5, 3.2, "#CDEBDD"))):
        house(r, x, y, 0, k, c, "#C9663F"); r.box(x + 0.22 * k, x + 0.36 * k, y - 0.1 * k, y + 0.06 * k, 0.72 * k, 1.12 * k, "#B9603F")
        with r.part(("auf", (x, y - 0.5 * k - 0.05, 0.3 * k), f"bar2{0.18 + 0.06 * i:+.2f}", "s")): [rd(r, x + (q - 0.1) * k, x + (q + 0.1) * k, y - 0.5 * k - 0.05, 0.2 * k, 0.42 * k, "#FFDD6B", 0.7) for q in (-0.32, 0.32)]
        with r.part(("ab", (x + 0.29 * k, y, 1.15 * k), f"bar2{0.12 + 0.06 * i:+.2f}"), ("weg", (0, 0, -7.0), f"habt{-0.1 + 0.06 * i:+.2f}", 0.55), ("weg", (x + 0.29 * k, y - 0.1, 1.2 * k + 7.0), FEST, 0.1), ("swing", "y", (0, 0, 0), 14, 1.1, i)): schein(r, 2.0)
    r.cyl(1.75, 4.2, 0, 0.35, 1.7, WHITE, n=46); r.cyl(1.75, 4.2, 0.35, 0.6, 1.45, "#DCE6F6", n=46); r.box(1.1, 2.4, 3.7, 4.5, 0.6, 2.3, "#9A6236"); r.box(0.95, 2.55, 3.55, 4.6, 2.3, 2.46, "#B9783F"); rd(r, 1.28, 1.72, 3.68, 1.0, 1.95, "#1F8A4C", 0.6); rd(r, 1.72, 2.22, 3.68, 1.0, 1.95, "#E0343C", 0.6); r.disc(1.7, 3.66, 1.47, 0.17, "#FFD54A", n=20, edge=0.6)
    with r.part(("swing", "y", (1.75, 4.0, 2.7), 5, 1.4, 0), ("tilt", "y", (1.75, 4.0, 3.2), 14)):                    # Megafon zeigt nach links
        r.pipe([(1.85, 4.0, 2.4), (1.85, 4.0, 3.1)], 0.09, "#5B6178"); r.cyl(4.0, 3.3, 0.55, 1.9, 0.98, RED, 0.3, axis="x", n=36, cap="#FFE9E6"); r.cyl(4.0, 3.3, 1.9, 2.55, 0.32, WHITE, 0.32, axis="x", n=28); r.cyl(4.0, 3.3, 2.55, 2.72, 0.38, "#5B6178", axis="x", n=28); r.torus(0.55, 4.0, 3.3, 0.98, 0.08, WHITE, axis="x", n=40, m=8)
        for i in range(3):
            with r.part(("auf", (0.3, 4.0, 3.3), f"chef{-0.1 + 0.1 * i:+.2f}", "s"), ("pulse", (0.9, 4.0, 3.3), 0.06, 1.6, -i * 1.2)): r.torus(0.9, 4.0, 3.3, 0.95 + 0.42 * i, 0.07, GOLD, axis="y", a0=0.84 * math.pi, a1=1.16 * math.pi, n=20, m=8)
    for i, (x, y, g) in enumerate(((-0.35, 7.6, 30), (0.35, 8.1, 20), (3.35, 6.6, -34), (4.05, 7.3, -30), (-3.3, 8.2, 34))): mensch(r, x, y, 0, i + 5, 1.15, g, handy=False)
    for s in (-1, 1): r.tree(s * 5.6, 7.4, 3.4, "#5CC08A", s); r.tree(s * 3.1, 14.5, 3.8, "#6CC894", s)
    skyline(r, 34, PASTELL, [7, 10, 6, 9, 8, 7, 10, 8, 9, 6, 10, 7], -25, 4.3, grow=False); r.cloud(-9, 40, 22, 2, 0.6, 1); r.cloud(7, 42, 26, 2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 6 Europakarte: Portugal hebt sich, Banken in ganz Europa, EZB-Turm in Frankfurt
def ringe():
    """world-atlas (Natural Earth, 1:50 Mio.) → {Land: [Ring in Grad]}"""
    d = json.loads((Path(os.environ.get("GEO", "/tmp/claude-0/geo/package")) / "countries-50m.json").read_text()); (sx, sy), (tx, ty) = d["transform"]["scale"], d["transform"]["translate"]; A = []
    for a in d["arcs"]:
        x = y = 0; L = []
        for dx, dy in a: x += dx; y += dy; L.append((x * sx + tx, y * sy + ty))
        A.append(L)
    out = {}
    for g in d["objects"]["countries"]["geometries"]:
        for P in ([g["arcs"]] if g["type"] == "Polygon" else g.get("arcs", [])):
            R = []
            for i in P[0]: L = A[i] if i >= 0 else A[~i][::-1]; R += L[1:] if R else L
            if max(p[0] for p in R) - min(p[0] for p in R) > 300: R = [(x + 360 if x < 0 else x, y) for x, y in R]      # über die Datumsgrenze
            out.setdefault(g["properties"]["name"], []).append(R[:-1])
    return out


def clip(P, x0, x1, y0, y1):
    for ax, v, s in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
        Q = []
        for a, b in zip(P, P[1:] + P[:1]):
            i, j = s * (a[ax] - v) >= 0, s * (b[ax] - v) >= 0
            if i: Q.append(a)
            if i != j: u = (v - a[ax]) / (b[ax] - a[ax]); Q.append((a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])))
        P = Q
        if not P: return P
    return P


ORT = lambda lon, lat: ((lon - 9) * 0.27, (lat - 50) * 0.42 + 9)


@room("europa", top="#8FCBF0", bot="#D9F0FB", gnd="#A9DDF2", tile=0, line="#BCE6F6")
def b6(r):
    from mathutils.geometry import tessellate_polygon
    F = ["#CDEBC0", "#FBE7B9", "#F9D6C4", "#D9D3F5", "#CFE3F7", "#F6E0EC", "#DDF1DC"]; k = 0
    for n, RR in sorted(ringe().items()):
        k += 1; pt = n == "Portugal"; H = 0.42 if pt else 0.22
        with r.part(*([("heb", 0.35, "denkt-0.1", 0.4), ("bob", (0, 0, 0.05), 0.8, 0)] if pt else [])):
            for R in RR:
                P = [ORT(*p) for p in clip(R, -25, 46, 30, 71)]; Q = []
                for p in P:
                    if not Q or math.dist(p, Q[-1]) > 0.05: Q.append(p)
                if len(Q) < 5 or max(p[0] for p in Q) - min(p[0] for p in Q) < 0.12: continue
                if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(Q, Q[1:] + Q[:1])) < 0: Q.reverse()
                V = [(*p, H) for p in Q]; c = "#E2434F" if pt else "#E9E6DF" if n in ("Russia", "Ukraine", "Belarus") else F[k * 5 % 7]; r._put(r.flat, V, [t if (V[t[1]][0] - V[t[0]][0]) * (V[t[2]][1] - V[t[0]][1]) - (V[t[1]][1] - V[t[0]][1]) * (V[t[2]][0] - V[t[0]][0]) > 0 else t[::-1] for t in tessellate_polygon([[__import__("mathutils").Vector(v) for v in V]])], c)
                m = len(Q); r._put(r.flat, V + [(*p, 0) for p in Q], [t for i in range(m) for t in ((i, m + i, m + (i + 1) % m), (i, m + (i + 1) % m, (i + 1) % m))], tuple(q * 0.82 for q in w.rgb(c))); r.path(V, 0.55, close=True)
    x, y = ORT(-8.2, 39.6)
    with r.part(("auf", (x, y, 0.8), 0.25, "f", 0.35, 5), ("bob", (0, 0, 0.12), 0.9, 0)): r.cyl(x, y, 0.8, 1.7, 0.02, RED, 0.42, n=22); r.sph(x, y, 1.95, 0.46, RED, n=24); r.sph(x, y - 0.3, 2.05, 0.2, WHITE, n=16)
    for i, (lo, la) in enumerate(((-3.7, 40.4), (2.3, 47.6), (12.5, 42.6), (16.4, 48.0), (21, 52.2), (4.7, 52.0), (-7.6, 53.1), (24.6, 60.9), (15.5, 59.6), (25.5, 45.4), (22.6, 39.7), (-1.0, 43.9), (10.5, 53.5))):
        x, y = ORT(lo, la)
        with r.part(("auf", (x, y, 0.22), f"nur{0.05 + 0.05 * i:+.2f}", "s")):
            z = 0.22; r.box(x - 0.36, x + 0.36, y - 0.2, y + 0.2, z, z + 0.1, WHITE, 0.6); [r.box(x + q * 0.2 - 0.045, x + q * 0.2 + 0.045, y - 0.2, y - 0.12, z + 0.1, z + 0.42, WHITE, 0.5) for q in (-1, 0, 1)]; r.box(x - 0.3, x + 0.3, y - 0.1, y + 0.2, z + 0.1, z + 0.42, "#BFD4F5", 0.5); r.box(x - 0.38, x + 0.38, y - 0.24, y + 0.22, z + 0.42, z + 0.5, WHITE, 0.6); r.poly([(x - 0.38, y - 0.24, z + 0.5), (x + 0.38, y - 0.24, z + 0.5), (x, y - 0.24, z + 0.72)], WHITE, 0.7); r.poly([(x - 0.38, y - 0.24, z + 0.5), (x, y - 0.24, z + 0.72), (x, y + 0.22, z + 0.72), (x - 0.38, y + 0.22, z + 0.5)], "#6E8FD0", 0.6); r.poly([(x + 0.38, y - 0.24, z + 0.5), (x, y - 0.24, z + 0.72), (x, y + 0.22, z + 0.72), (x + 0.38, y + 0.22, z + 0.5)], "#6E8FD0", 0.6)
    x, y = ORT(8.7, 50.1)
    with r.part(("auf", (x, y, 0.22), "ezb-0.15", "z")):                                # EZB: zwei verdrehte Glastürme, frei vereinfacht
        for s, h in ((-1, 2.5), (1, 2.9)):
            X = x + s * 0.3; r.box(X - 0.26, X + 0.26, y - 0.28, y + 0.28, 0.22, 0.22 + h, "#8FC3E2"); [r.ln((X - 0.26, y - 0.29, 0.22 + h * q / 9), (X + 0.26, y - 0.29, 0.22 + h * q / 9), 0.8, WHITE) for q in range(1, 9)]; r.poly([(X - 0.26, y - 0.28, 0.22 + h), (X + 0.26, y - 0.28, 0.22 + h + s * 0.0), (X + 0.26, y + 0.28, 0.5 + h), (X - 0.26, y + 0.28, 0.5 + h)], "#6E9FC8")
        with r.part(("tilt", "x", (x, y - 1.0, 0.5), -42)): r.disc(x, y - 1.0, 1.05, 0.72, BLUE, n=38); r.text("€", x, y - 1.05, 1.05, 1.0, "#FFD54A", 0.02, edge=0)
    for i in range(3):
        with r.part(("auf", (x, y, 0.3), "ezb+0.05", "s"), ("puff", (0, 0, 0.02), 1.5, i / 3, (x, y, 0.34), 0.3, 3.6)): r.torus(x, y, 0.34, 1.0, 0.035, BLUE, axis="z", n=60, m=6)


# ------------------------------------------------------------------------------------------------ 7 Gezählt: 45 Vorfälle im Vorjahr, 90 in diesem Jahr
def warn(r, x, y, z, k, c): r.poly([(x - 0.5 * k, y, z), (x + 0.5 * k, y, z), (x, y, z + 0.88 * k)], c); r.poly([(x + 0.5 * k, y + 0.08, z), (x - 0.5 * k, y + 0.08, z), (x, y + 0.08, z + 0.88 * k)], c, 0); rd(r, x - 0.055 * k, x + 0.055 * k, y - 0.012, z + 0.27 * k, z + 0.6 * k, WHITE, 0); rd(r, x - 0.055 * k, x + 0.055 * k, y - 0.012, z + 0.1 * k, z + 0.2 * k, WHITE, 0)


@room("zaehl", top="#B9D3F4", bot="#FBFDFF", gnd="#E8EEF8", tile=0, line="#D5DFF0")
def b7(r):
    for x0, x1, t, c in ((-3.35, -0.75, "VORJAHR", "#6E84AE"), (-0.45, 3.95, "DIESES JAHR", RED)): r.box(x0, x1, 3.0, 11.2, 0, 0.14, WHITE); r.box(x0, x1, 2.86, 3.0, 0, 0.78, c); r.text(t, (x0 + x1) / 2, 2.83, 0.4, 0.42, WHITE, 0.02, edge=0)
    for i in range(45):
        x, y = -3.0 + (i % 5) * 0.47, 3.5 + (i // 5) * 0.86
        with r.part(("auf", (x, y, 0.14), f"meldet{0.0 + 0.007 * i:+.3f}", "s")): warn(r, x, y, 0.14, 0.42, "#8FA3C8")
    for i in range(90):
        x, y = -0.12 + (i % 10) * 0.42, 3.5 + (i // 10) * 0.86
        with r.part(("auf", (x, y, 0.14), f"doppelt{0.0 + 0.0125 * i:+.4f}", "s")): warn(r, x, y, 0.14, 0.4, RED)
    x, y = 5.6, 22
    for s, h in ((-1, 13), (1, 15)): X = x + s * 1.3; r.box(X - 1.1, X + 1.1, y - 1, y + 1, 0, h, "#A9D3EC"); [r.ln((X - 1.1, y - 1.03, h * q / 14), (X + 1.1, y - 1.03, h * q / 14), 1.0, WHITE) for q in range(1, 14)]
    skyline(r, 30, PASTELL, [8, 11, 7, 12, 9, 11, 8, 10, 12, 8], -21, 4.3, grow=False); [r.tree(x, y, h, "#5CC08A", x) for x, y, h in ((-5.6, 12, 4), (-4.2, 15, 4.2), (6.0, 14, 4.2), (1.2, 16, 4.0))]; r.cloud(-7, 26, 17, 1.6, 0.6, 1)
    for i in range(6):                                                                   # Rat zu Bargeld: Scheine segeln
        with r.part(("schein", (0.4 + 0.55 * i, 1.6 + 0.3 * i, 6.0), (0, 0, 0.2), "raet-0.2", 2.2, i / 9, i * 1.7)): schein(r, 1.1)


# ------------------------------------------------------------------------------------------------ 8 Küche: 70 bis 100 Euro liegen bereit, Vorrat für drei Tage
@room("kueche", top="#F7E2C4", bot="#FFFDF8", gnd="#D9AE7E", tile=1.2, line="#C99A68")
def b8(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#EAF4EF"); [r.ln((-9 + 0.9 * i, 8.98, 2.4), (-9 + 0.9 * i, 8.98, 5.0), 0.6, "#C7DDD3") for i in range(21)]; [r.ln((-9, 8.98, 2.4 + 0.52 * i), (9, 8.98, 2.4 + 0.52 * i), 0.6, "#C7DDD3") for i in range(6)]
    r.box(-9, 9, 7.4, 9, 0, 2.2, "#F7F3EA"); [r.box(-8.9 + i * 1.8, -7.2 + i * 1.8, 7.33, 7.4, 0.2, 2.0, "#FDFBF4", 0.7) for i in range(10)]; r.box(-9.1, 9.1, 7.2, 9, 2.2, 2.4, "#B9783F")
    r.box(2.6, 4.6, 7.3, 9, 2.4, 7.6, "#D8E3EE"); r.ln((2.6, 7.28, 5.2), (4.6, 7.28, 5.2), 1.4); [r.box(2.8, 2.92, 7.16, 7.3, a, a + 1.0, "#8794B0", 0.7) for a in (3.8, 5.6)]; r.cyl(-3.6, 7.9, 2.4, 3.3, 0.5, "#E2574C", 0.42, n=26); r.pipe([(-4.1, 7.9, 3.0), (-4.5, 7.9, 3.2)], 0.07, "#E2574C")
    for x, ev, cols in ((-1.75, "oester", ("#E0343C", WHITE, "#E0343C")), (1.0, "finn", None)):       # Fahnen von Österreich und Finnland
        with r.part(("auf", (x, 8.6, 8.4), f"{ev}-0.08", "s"), ("swing", "y", (x, 8.6, 8.4), 3, 0.6, x)):
            b, h, z = 1.15, 1.45, 6.75; r.pipe([(x - b - 0.15, 8.62, 8.3), (x + b + 0.15, 8.62, 8.3)], 0.07, "#B9783F")
            if cols: [rd(r, x - b, x + b, 8.6, z + h * (2 - i) / 3, z + h * (3 - i) / 3, c, 0.7) for i, c in enumerate(cols)]
            else: rd(r, x - b, x + b, 8.6, z, z + h, WHITE); rd(r, x - b * 0.45, x - b * 0.1, 8.58, z, z + h, "#1F4E9E", 0); rd(r, x - b, x + b, 8.57, z + h * 0.37, z + h * 0.63, "#1F4E9E", 0)
    r.box(-3.3, 3.3, 1.0, 2.0, 1.1, 1.24, "#C98B52"); r.box(-3.15, 3.15, 1.06, 1.94, 0, 1.1, "#5B8FD0"); [r.box(-3.05 + i * 1.55, -1.65 + i * 1.55, 1.02, 1.06, 0.15, 0.98, "#6FA0DE", 0.7) for i in range(4)]
    r.box(-0.25, 2.65, 1.62, 1.72, 1.24, 3.0, "#F3E3C6")                                  # Holzhalter für die Scheine
    for x, z, v, c, ev in ((0.5, 2.5, 50, "#F08A3C", "siebzig-0.08"), (1.9, 2.5, 20, "#3F8CF0", "siebzig+0.06"), (0.5, 1.68, 20, "#3F8CF0", "hundert-0.08"), (1.9, 1.68, 10, "#E2574C", "hundert+0.06")):
        with r.part(("auf", (x, 1.5, z), ev, "s")): euro(r, x, 1.52, z, 1.06, v, c)
    for i in range(3):                                                                   # Vorrat: Brot, Milch, Äpfel
        x = -2.75 + 0.55 * i
        with r.part(("auf", (x, 1.35, 1.24), f"drei{-0.12 + 0.12 * i:+.2f}", "s")):
            if i == 0: r.box(x - 0.24, x + 0.24, 1.15, 1.45, 1.24, 1.9, "#F4F7FC"); r.poly([(x - 0.24, 1.15, 1.9), (x + 0.24, 1.15, 1.9), (x, 1.3, 2.15)], "#3F8CF0"); r.text("MILCH", x, 1.13, 1.6, 0.13, BLUE, 0.01, edge=0)
            if i == 1: r.sph(x + 0.08, 1.2, 1.44, 0.26, "#D9964E", 0.8, sx=1.35, n=20); [r.ln((x - 0.12 + 0.17 * q, 0.96, 1.5), (x - 0.02 + 0.17 * q, 0.97, 1.6), 2.2, "#A9683F") for q in range(3)]
            if i == 2: r.sph(x + 0.22, 1.15, 1.4, 0.17, RED, n=16); r.sph(x + 0.5, 1.2, 1.4, 0.17, "#6DBB2E", n=16)
    for i in range(3):                                                                   # drei Tage
        x = -0.95 + 1.15 * i
        with r.part(("auf", (x, 6.8, 5.5), f"drei{-0.05 + 0.13 * i:+.2f}", "s")): r.disc(x, 6.8, 5.5, 0.5, "#FFD35C", n=32); [r.ln((x + 0.56 * math.cos(TAU * q / 10), 6.8, 5.5 + 0.56 * math.sin(TAU * q / 10)), (x + 0.7 * math.cos(TAU * q / 10), 6.8, 5.5 + 0.7 * math.sin(TAU * q / 10)), 2.6, "#F0A21C") for q in range(10)]; r.text(str(i + 1), x, 6.76, 5.5, 0.62, INK, 0.02, edge=0)


# ------------------------------------------------------------------------------------------------ 9 Bargeld im Museum? Die Glashaube hebt sich wieder
@room("museum", top="#E6D9F2", bot="#FFFDFC", gnd="#E9DDCB", tile=1.8, line="#D6C6AE")
def b9(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#F3ECF8"); r.box(-9, 9, 8.85, 9, 0, 1.2, "#D9CBE8"); [r.cyl(s * 4.9, 8.2, 0, 11, 0.55, "#FDFBF6", 0.48, n=26, ribs=13) for s in (-1, 1)]; [r.box(s * 4.9 - 0.75, s * 4.9 + 0.75, 7.5, 8.9, 0, 0.5, WHITE) for s in (-1, 1)]
    for x, c in ((-2.6, "#CFE0F5"), (2.4, "#F9DFC4")): r.box(x - 1.15, x + 1.15, 8.75, 8.9, 3.6, 6.4, "#C99A45"); rd(r, x - 0.95, x + 0.95, 8.73, 3.8, 6.2, c)
    r.cyl(-2.6, 5.0, 8.66, 8.72, 0.62, "#C9B27A", axis="y", n=34, cap="#D9C48E"); r.text("€", -2.6, 8.62, 5.0, 0.85, "#8A6A2E", 0.02, edge=0); r.box(1.75, 3.05, 8.6, 8.72, 4.55, 5.35, "#9A6236"); r.disc(2.4, 8.58, 4.95, 0.17, GOLD, n=18)
    x, y = 1.15, 3.2; r.box(x - 1.35, x + 1.35, y - 0.9, y + 0.9, 0, 0.3, WHITE); r.box(x - 1.1, x + 1.1, y - 0.7, y + 0.7, 0.3, 1.7, "#5B4A78"); r.box(x - 1.25, x + 1.25, y - 0.8, y + 0.8, 1.7, 1.86, GOLD); r.box(x - 0.85, x + 0.85, y - 0.74, y - 0.7, 0.72, 1.3, "#F7E9C2", 0.7); r.text("BARGELD", x, y - 0.77, 1.02, 0.33, "#5B4A78", 0.02, edge=0)
    with r.part(("heb", 0.35, "frage-0.1", 0.6), ("swing", "z", (x, y, 0), 10, 0.45, 0)): euro(r, x, y, 2.75, 1.45, 50, "#F08A3C"); r.poly([(x + 0.9, y + 0.02, 2.27), (x - 0.9, y + 0.02, 2.27), (x - 0.9, y + 0.02, 3.23), (x + 0.9, y + 0.02, 3.23)], "#F08A3C")
    with r.part(("weg", (0, 0, 13), "abschaffen+0.3", 1.1)):                           # Haube: Kanten + Lichtstreifen
        a, b, c, d, z0, z1 = x - 1.15, x + 1.15, y - 0.72, y + 0.72, 1.86, 3.9
        for X in (a, b): [r.pipe([(X, Y, z0), (X, Y, z1)], 0.035, "#8FB4CE") for Y in (c, d)]; r.pipe([(X, c, z1), (X, d, z1)], 0.035, "#8FB4CE")
        for Y in (c, d): r.pipe([(a, Y, z1), (b, Y, z1)], 0.035, "#8FB4CE")
        r.poly([(a + 1.15, c, 2.2), (a + 1.3, c, 2.2), (a + 1.9, c, 3.7), (a + 1.75, c, 3.7)], "#FFFFFF", 0); r.poly([(a + 1.4, c, 2.2), (a + 1.47, c, 2.2), (a + 2.07, c, 3.7), (a + 2.0, c, 3.7)], "#FFFFFF", 0); r.sph(x, y, z1 + 0.12, 0.14, GOLD, n=16)
    for q in (-0.75, 3.05): r.cyl(q, 1.7, 0, 0.08, 0.3, GOLD, n=22); r.cyl(q, 1.7, 0.08, 1.05, 0.06, GOLD, n=12); r.sph(q, 1.7, 1.12, 0.12, GOLD, n=14)
    P = [(-0.75 + 3.8 * u, 1.7, 0.95 - 0.42 * 4 * u * (1 - u)) for u in [i / 12 for i in range(13)]]; r.pipe(P, 0.07, "#C2404C")
    for i in range(10):
        with r.part(("schein", ((-1) ** i * (0.6 + 0.35 * i), 1.0 + 0.4 * i, 6.6), (0, 0, 0.2), "frage-0.1", 2.4, i / 14, i * 1.7)): schein(r, 1.05)


if __name__ == "__main__":
    w.main()
