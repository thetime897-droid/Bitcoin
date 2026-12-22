"""Story-Orte „Türkei-Skandal“ (13 Stationen) – gleicher Look + gleiche Bewegungen wie worlds2.py.

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds3.py OUTDIR [--only a,b]     → OUTDIR/<raum>.npz, worlds.json
Datentreu gebaut: 20 Geldbündel = 20 Mrd. $, 678 Figuren (140 davon rot), 159 Goldbarren = 159 Mrd. $ Reserven, 17 fliegen weg.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import worlds as w  # noqa: E402
import worlds2 as w2  # noqa: E402

w.R.clear()
room, INK, TAU, peg, house, skyline = w.room, w.INK, w.TAU, w2.peg, w2.house, w2.skyline
RED, WHITE, GOLD = "#E30A17", "#FFFFFF", "#F2B632"
BUND = ["#7ED6A8", "#8FDDB2", "#74CC9F"]


# ------------------------------------------------------------------------------------------------ Bausteine
def tflag(r, x, y, z, G, amp=0.28, pole=True, n=72):
    """Türkische Flagge nach amtlichen Maßen (Höhe G, Breite 1,5 G), weht: Mondsichel + Stern bewegen sich mit dem Tuch."""
    B = 1.5 * G; W = lambda X: amp * (0.12 + X / B)
    if pole: r.cyl(x - 0.05 * G ** 0.5, y, 0, z + G * 1.06, 0.02 * G + 0.03, "#E9ECF2", n=14); r.sph(x - 0.05 * G ** 0.5, y, z + G * 1.09, 0.035 * G + 0.05, GOLD, n=14)
    for i in range(n):
        a, b = B * i / n, B * (i + 1) / n; Q = 16; r._put(r.flat, [(x + v, y, z + G * h / Q) for h in range(Q + 1) for v in (a, b)], [t for h in range(Q) for t in ((2 * h, 2 * h + 1, 2 * h + 3), (2 * h, 2 * h + 3, 2 * h + 2))], RED, wave=[W(v) for h in range(Q + 1) for v in (a, b)])
        for h in (0, G): r.ln((x + a, y, z + h), (x + b, y, z + h), 1, wave=(W(a), W(b)))
    [r.ln((x + B, y, z + G * h / 12), (x + B, y, z + G * (h + 1) / 12), 1, wave=(W(B), W(B))) for h in range(12)]
    f = y - 0.02 * G ** 0.5; D = 10                                               # Weiß fein unterteilt, damit es der Welle genau folgt
    def patch(P, T): r._put(r.flat, [(x + a * G, f, z + b * G) for a, b in P], T, WHITE, wave=[W(a * G) for a, _ in P])
    m, V, F = 120, [], []
    for i in range(m + 1):
        a = 0.5642 + (TAU - 2 * 0.5642) * i / m; b = 0.7327 + (TAU - 2 * 0.7327) * i / m; o, q = np.array((0.5 + 0.25 * math.cos(a), 0.5 + 0.25 * math.sin(a))), np.array((0.5625 + 0.2 * math.cos(b), 0.5 + 0.2 * math.sin(b))); V += [tuple(o + (q - o) * k / D) for k in range(D + 1)]
    for i in range(m):
        for k in range(D): e = i * (D + 1) + k; F += [(e, e + D + 2, e + 1), (e, e + D + 1, e + D + 2)]
    patch(V, F); c = np.array((0.8208, 0.5)); K = [c + q * np.array((math.cos(math.pi + k * math.pi / 5), math.sin(math.pi + k * math.pi / 5))) for k in range(10) for q in (0.125 if k % 2 == 0 else 0.0478,)]
    for k in range(10):
        a, b = K[k] - c, K[(k + 1) % 10] - c; V = [tuple(c + (a * u + b * v) / 8) for u in range(9) for v in range(9 - u)]; ix = {}; [ix.setdefault((u, v), len(ix)) for u in range(9) for v in range(9 - u)]
        patch(V, [(ix[u, v], ix[u + 1, v], ix[u, v + 1]) for u in range(8) for v in range(8 - u)] + [(ix[u + 1, v], ix[u + 1, v + 1], ix[u, v + 1]) for u in range(7) for v in range(7 - u)])


def mosque(r, x, y, z, k=1.0, c="#FFF3DF", dome="#8FB4D9", minar=4):
    r.box(x - 3 * k, x + 3 * k, y - 2.4 * k, y + 2.4 * k, z, z + 2.6 * k, c); r.box(x - 2.1 * k, x + 2.1 * k, y - 1.9 * k, y + 1.9 * k, z + 2.6 * k, z + 3.9 * k, c)
    r.sph(x, y, z + 3.9 * k, 1.95 * k, dome, 0.95); r.cyl(x, y, z + 5.7 * k, z + 6.6 * k, 0.05 * k, GOLD, n=8, edge=0); r.sph(x, y, z + 6.6 * k, 0.12 * k, GOLD, n=10)
    for q in (-1, 1): r.sph(x + q * 2.2 * k, y - 1.0 * k, z + 2.6 * k, 0.95 * k, dome, 0.9)
    r.sph(x, y - 1.7 * k, z + 2.6 * k, 1.2 * k, dome, 0.85)
    for i in range(7): a = x + (i - 3) * 0.78 * k; f = y - 2.42 * k; r.poly([(a - 0.22 * k, f, z + 0.3 * k), (a + 0.22 * k, f, z + 0.3 * k), (a + 0.22 * k, f, z + 1.5 * k), (a, f, z + 1.9 * k), (a - 0.22 * k, f, z + 1.5 * k)], "#BFD9EE", 0.6)
    for i in range(minar):
        a, b = x + (-1 if i % 2 else 1) * (3.5 + 0.9 * (i // 2)) * k, y + (i // 2) * 2 * k
        r.cyl(a, b, z, z + 6.6 * k, 0.26 * k, WHITE, 0.2 * k, n=14)
        for h in (3.6, 5.2): r.cyl(a, b, z + h * k, z + (h + 0.25) * k, 0.42 * k, c, n=16)
        r.cyl(a, b, z + 6.6 * k, z + 8.2 * k, 0.26 * k, dome, 0.02, n=14)


def ballon(r, x, y, z, k, cols, ph=0.0):
    with r.part(("bob", (0.5, 0, 0.6), 0.08, ph)):
        r.sph(x, y, z, 1.5 * k, cols[0], 1.12, n=26)
        for h, q in ((0.55, 0.0), (-0.5, 0.0)): R = 1.5 * k * math.sqrt(max(0.05, 1 - (h / 1.12) ** 2)); r.torus(x, y, z + h * 1.5 * k, R, 0.13 * k, cols[1], axis="z", n=36, m=8)
        r.cyl(x, y, z - 1.95 * k, z - 1.45 * k, 0.25 * k, cols[1], 0.62 * k, n=20); r.cb(x, y, z - 2.8 * k, 0.55 * k, 0.55 * k, 0.45 * k, "#B9783F"); [r.ln((x + q * 0.25 * k, y - 0.2 * k, z - 2.35 * k), (x + q * 0.3 * k, y - 0.2 * k, z - 1.9 * k), 0.9) for q in (-1, 1)]


def bund(r, x0, x1, y0, y1, z0, z1, i, band=0.34):
    r.box(x0, x1, y0, y1, z0, z1, BUND[i % 3]); m = (x0 + x1) / 2; r.box(m - band, m + band, y0 - 0.02, y1, z0 + 0.004, z1 + 0.012, WHITE, 0.7)


def istanbul(r, y=44, x0=0):
    """Kulisse: Moscheen, Galataturm, Bosporus-Brücke, Hügel"""
    for i, x in enumerate((-30, -18, -5, 8, 20, 32)): r.cyl(x0 + x, y + 16 + i % 2 * 4, -1, 5 + (i * 5 % 4), 11, ["#A9D6A2", "#97CB98", "#B8DFAE"][i % 3], 0.3, n=9)
    for s in (-1, 1): r.box(x0 + s * 13 - 0.7, x0 + s * 13 + 0.7, y + 8, y + 9, 0, 15, "#D9626A"); r.path([(x0 + s * 13, y + 8, 15), (x0 + s * 26, y + 8, 5)], 2.6)
    P = [(x0 - 13 + 26 * i / 16, y + 8, 15 - 9.2 * (1 - (i / 8 - 1) ** 2)) for i in range(17)]; r.path(P, 2.6); r.box(x0 - 28, x0 + 28, y + 7.8, y + 9.2, 4.6, 5.2, "#C9CEDB"); [r.ln(p, (p[0], p[1], 5.2), 1.0) for p in P[1:-1]]


def desk(r, front="#E30A17"):
    r.box(-2.6, 2.6, 0.55, 1.25, 1.16, 1.28, "#F7E3C2"); r.box(-2.45, 2.45, 0.62, 1.2, 0, 1.16, WHITE); r.poly([(-2.45, 0.6, 0.86), (2.45, 0.6, 0.86), (2.45, 0.6, 0.98), (-2.45, 0.6, 0.98)], front, 0.6)


def paint(r, x, y, z, k=1.0):
    """₺-Zeichen aus Linien (die Schrift kennt es nicht)"""
    r.ln((x - 0.12 * k, y, z + 0.5 * k), (x - 0.12 * k, y, z - 0.42 * k), 3.4 * k, WHITE); r.path([(x - 0.12 * k, y, z - 0.42 * k), (x + 0.12 * k, y, z - 0.36 * k), (x + 0.3 * k, y, z - 0.12 * k), (x + 0.34 * k, y, z + 0.06 * k)], 3.4 * k, WHITE)
    for h in (0.02, 0.22): r.ln((x - 0.36 * k, y, z + (h - 0.06) * k), (x + 0.18 * k, y, z + (h + 0.16) * k), 3.0 * k, WHITE)


# ------------------------------------------------------------------------------------------------ 1 Einstieg: Parlament mit Riesenflagge, Panda davor; Kamera fliegt über ihn hinweg die Geldtreppe hoch
@room("istanbul", top="#6FC3F2", bot="#FFF0DA", gnd="#7CCBE8", tile=0, line="#A4DEF2")
def r1(r):
    q, H = 0.33, 6.9; r.box(-9, 9, -9, 24, 0, 0.3, "#F3E3C3"); [r.ln((-9, y, 0.31), (9, y, 0.31), 0.6, "#DCC49A") for y in range(-6, 4, 2)]; r.box(-0.75, 0.75, -9, 4, 0.3, 0.33, "#D81F2A", 0.6)
    for i in range(20):                                                                 # Marmortreppe; darauf fallen 20 Bündel (1 Mrd. $ je Stufe)
        y, z = 4 + i * 0.95, 0.3 + (i + 1) * q; r.box(-2.5, 2.5, y, y + 0.96, 0.3 if i < 1 else z - 2 * q, z - q + 0.002, WHITE); r.box(-0.75, 0.75, y - 0.03, y + 0.96, z - 2 * q if i else 0.3, z - q + 0.02, "#D81F2A", 0.6)
        with r.part(("auf", (0, y, 0), f"zwanzig+{-0.16 + 0.05 * i:.2f}", "f", 0.34, 7)): bund(r, -2.1, 2.1, y, y + 0.96, z - q, z, i, 0.62)
    r.cyl(0, 35, 0, H, 14, "#E6CFA0", 12, n=15); r.cyl(0, 35, H - 0.25, H + 0.05, 12.2, "#9FD39B", n=15)
    for i in range(3): r.box(-9.4 + i * 0.35, 9.4 - i * 0.35, 23.0 + i * 0.4, 34, H + i * 0.25, H + (i + 1) * 0.25, WHITE)
    z = H + 0.75; r.box(-8, 8, 26.2, 34, z, z + 5.2, "#F6E6C8"); r.box(-8.8, 8.8, 24.4, 34, z + 5.2, z + 6.3, "#FFF6E6"); r.text("PARLAMENT", 0, 24.35, z + 5.75, 0.95, "#B4202B", 0.05, edge=0)
    for x in (-7.8, -6.1, -4.4, -2.7, 2.7, 4.4, 6.1, 7.8): r.box(x - 0.36, x + 0.36, 24.6, 25.4, z, z + 5.2, WHITE)
    for x in (-6.95, -5.25, -3.55, 3.55, 5.25, 6.95):
        for h in (0.6, 2.9): r.poly([(x - 0.5, 26.15, z + h), (x + 0.5, 26.15, z + h), (x + 0.5, 26.15, z + h + 1.7), (x - 0.5, 26.15, z + h + 1.7)], "#A9D8F5")
    r.box(-4.6, 4.6, 26.4, 34, z + 6.3, z + 8.0, "#F6E6C8"); r.box(-5.0, 5.0, 25.8, 34, z + 8.0, z + 8.5, "#FFF6E6"); r.window_grid(-4.3, 4.3, 26.37, z + 6.6, z + 7.8, 7, 1, "#A9D8F5", 0.25, 0.1)
    r.box(-1.75, 1.75, 26.05, 26.3, z, z + 4.5, WHITE); r.poly([(-1.35, 26.0, z), (1.35, 26.0, z), (1.35, 26.0, z + 4.1), (-1.35, 26.0, z + 4.1)], "#FFD65A")
    for s in (-1, 1):                                                                   # Türflügel springen auf, Geld schießt heraus
        with r.part(("kipp", "z", (s * 1.35, 25.95, z), s * 112, "skandal-0.12", 5)): r.box(*sorted((0.0, s * 1.35)), 25.86, 25.97, z, z + 4.1, "#8A3B2A"); r.sph(s * 0.2, 25.8, z + 1.9, 0.12, GOLD, n=10); r.poly([(s * 0.3, 25.84, z + 2.4), (s * 1.1, 25.84, z + 2.4), (s * 1.1, 25.84, z + 3.7), (s * 0.3, 25.84, z + 3.7)], "#A9502F")
    def note(k): r.poly([(-0.5 * k, 0, -0.24 * k), (0.5 * k, 0, -0.24 * k), (0.5 * k, 0, 0.24 * k), (-0.5 * k, 0, 0.24 * k)], "#7ED6A8", 0.8); r.disc(0, -0.01, 0, 0.14 * k, WHITE, n=16, edge=0.6)
    for i in range(44):
        a = -1 + 2 * ((i * 17) % 44) / 43
        with r.part(("schein", (a * 0.9, 25.2, z + 1.2 + 0.5 * (i % 5)), (a * 7.5, -9 - (i % 5) * 2.4, 5.5 + (i % 6) * 0.8), "skandal-0.08", 1.8, i / 60, i * 1.3)): note(1.5)
    for i in range(16):                                                                 # Scheine segeln schon im ersten Bild
        x = (-1) ** i * (1.7 + (i * 7 % 16) * 0.16)
        with r.part(("schein", (x, 0.5 + (i * 5 % 16) * 0.42, 6.6), (0, 0, 0.2), -6.0, 3.2, i / 16, i * 1.7)): note(0.95)
    r.cyl(-4.75, 27.4, z + 8.5, z + 16.2, 0.13, "#E9ECF2", n=14); r.sph(-4.75, 27.4, z + 16.3, 0.26, GOLD, n=14); tflag(r, -4.6, 27.4, z + 9.3, 6.6, 0.34, pole=False)
    for s in (-1, 1): tflag(r, s * 7.4 - (1.1 if s < 0 else 1.1), 25, z + 7.0, 1.6, 0.2, n=16)
    istanbul(r); mosque(r, -19, 36, 0.3, 1.45); r.cyl(-19, 36, 0, 0.3, 9, "#F3E3C3", n=24); mosque(r, 21, 46, 0.3, 1.2, "#FDE9D0", "#9CC5B8", 2)
    r.cyl(17, 33, 0, 9.0, 1.7, "#F1D9B0", 1.55, n=24); r.cyl(17, 33, 9.0, 10.4, 1.9, "#FFF3DF", n=24); r.cyl(17, 33, 10.4, 14.0, 1.95, "#6C8FC2", 0.03, n=24); [r.disc(17 + 0.8 * q, 31.3, 6.4, 0.32, "#5B6178", n=16) for q in (-1, 0, 1)]
    for x, y, z, k, c, p in ((-7.6, 19, 10.5, 0.95, ("#E8505B", WHITE), 0), (7.4, 16, 8.6, 0.85, (GOLD, "#E8505B"), 2), (11.5, 36, 20, 1.2, ("#3FA7D6", WHITE), 1), (-12, 36, 19, 1.2, ("#8E6BE8", GOLD), 3), (9.5, 50, 29, 1.1, ("#FF8A3D", WHITE), 4)): ballon(r, x, y, z, k, c, p)
    with r.part(("loop", (44, 0, 0), 15, 0.38), ("bob", (0, 0, 0.12), 0.5, 0)): r.box(-22, -16.6, 15, 16.8, 0.1, 1.0, WHITE); r.box(-21.4, -17.4, 15.2, 16.6, 1.0, 1.9, "#FFF3DF"); r.window_grid(-21.3, -17.5, 15.17, 1.15, 1.75, 7, 1, "#8FCFFF", 0.25, 0.1); r.cyl(-19.4, 15.9, 1.9, 2.9, 0.3, "#E30A17", n=16)
    for i, (x, y, z) in enumerate(((-2.7, 9, 9.5), (3.4, 12, 11.5), (2.4, 6, 7.4))):
        with r.part(("bob", (0.9, 0, 0.3), 0.23, i * 2)): r.path([(x - 0.5, y, z + 0.22), (x - 0.2, y, z + 0.32), (x, y, z), (x + 0.2, y, z + 0.32), (x + 0.5, y, z + 0.22)], 3.2, "#FFFFFF"); r.path([(x - 0.5, y + 0.04, z + 0.2), (x - 0.2, y + 0.04, z + 0.3), (x, y + 0.04, z - 0.04), (x + 0.2, y + 0.04, z + 0.3), (x + 0.5, y + 0.04, z + 0.2)], 2.0)
    for x, y, z, k in ((-9, 60, 26, 2.4), (10, 62, 33, 2.6)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 2 Palast-Saal: drei Sockel (Silhouetten, keine echten Gesichter)
@room("saal", top="#F6D9C6", bot="#FFFBF5", gnd="#F1DFD0", tile=1.8, line="#DEC6B2")
def r2(r):
    r.box(-15, 15, 9, 9.4, 0, 14, "#FBE6D6"); r.box(-15, 15, 8.9, 9, 0, 1.3, "#E9BFA6")
    for i in range(8):
        x = -12.25 + i * 3.5; r.cyl(x, 8.4, 0.4, 9.4, 0.42, WHITE, 0.37, ribs=8); r.cb(x, 8.4, 0, 1.2, 1.2, 0.4, "#EBCDBB"); r.cb(x, 8.4, 9.4, 1.25, 1.25, 0.4, "#EBCDBB")
        if i < 7: r.torus(x + 1.75, 8.9, 7.2, 1.2, 0.12, "#E9BFA6", a0=0, a1=math.pi, n=24); r.poly([(x + 0.7, 8.88, 2.2), (x + 2.8, 8.88, 2.2), (x + 2.8, 8.88, 7.2), (x + 0.7, 8.88, 7.2)], "#CBE9FA"); r.disc(x + 1.75, 8.88, 7.2, 1.05, "#CBE9FA", a1=math.pi, n=20)
    r.box(-15, 15, 0.4, 3.6, 0.005, 0.02, "#D81F2A", 0.6)
    for i, (x, t, ev, c) in enumerate(((-4.6, "EX-MINISTERIN", "minist", "#8E6BE8"), (0, "EX-NOTENBANKCHEF", "chef", "#3F8CF0"), (4.6, "BÖRSE", "boerse", "#E2574C"))):
        with r.part(("auf", (x, 3, 0), f"{ev}-0.32", "z")): r.cyl(x, 3, 0, 1.5, 1.55, WHITE, 1.45, n=40); r.cyl(x, 3, 1.5, 1.66, 1.65, c, n=40); r.cb(x, 1.42, 0.5, 2.9, 0.12, 0.6, INK, 0.6); r.text(t, x, 1.34, 0.8, 0.29 if len(t) > 10 else 0.4, WHITE, 0.03, edge=0)
        if i < 2:
            with r.part(("auf", (x, 3, 1.66), f"{ev}-0.05", "f", 0.36, 6)):
                with r.part(("swing", "y", (x, 3, 1.66), 2.2, 0.5, i)):
                    k = 2.1; r.cyl(x, 3, 1.66, 1.66 + 0.95 * k, 0.36 * k, "#59617F", 0.16 * k, n=24); r.sph(x, 3, 1.66 + 1.2 * k, 0.28 * k, "#6B7396")
                    if i == 0: r.sph(x, 3.12, 1.66 + 1.25 * k, 0.31 * k, "#454C68", 1.05, sy=0.8); r.sph(x, 3.3, 1.66 + 1.55 * k, 0.13 * k, "#454C68"); r.sph(x, 2.86, 1.66 + 1.17 * k, 0.25 * k, "#6B7396")
                    else: r.box(x - 0.16, x + 0.16, 2.2, 2.3, 1.66 + 0.4 * k, 1.66 + 0.82 * k, "#C9D0E4", 0.6)
                    r.text("?", x, 2.2, 1.66 + 1.2 * k, 0.75, WHITE, 0.04, edge=0)
        else:
            for q, (h0, h1) in enumerate(((4.1, 5.2), (3.7, 4.8), (3.2, 4.2), (2.5, 3.6), (1.9, 2.9))):
                X = x - 1.12 + q * 0.56
                with r.part(("auf", (X, 3, h1), f"boerse+{0.02 + 0.1 * q:.2f}", "f", 0.25, 4)): r.cb(X, 3, h0, 0.36, 0.36, h1 - h0, "#E2574C"); r.ln((X, 2.95, h0 - 0.25), (X, 2.95, h1 + 0.25), 2.4)


# ------------------------------------------------------------------------------------------------ 3 Eingefrorenes Geld
@room("eis", top="#9ED4F5", bot="#F4FBFF", gnd="#E3F3FB", tile=0, line="#CFE8F5")
def r3(r):
    X, Y = 1.35, 3.0; r.cyl(X, Y, 0, 0.2, 2.75, WHITE, n=48)
    n = 0
    for l, (a, b) in enumerate(((3, 2), (3, 2), (3, 2), (2, 2), (2, 1), (1, 1))):       # 26 Bündel, sichtbarer Geldberg
        for i in range(a):
            for j in range(b):
                x, y = X + (i - (a - 1) / 2) * 1.12, Y + (j - (b - 1) / 2) * 1.0
                with r.part(("auf", (x, y, 0), f"sept+{-0.15 + 0.026 * n:.3f}", "f", 0.34, 6)): bund(r, x - 0.54, x + 0.54, y - 0.47, y + 0.47, 0.2 + l * 0.5, 0.2 + l * 0.5 + 0.48, n, 0.16)
                n += 1
    with r.part(("auf", (X, Y, 0.2), "koll-0.12", "f", 0.36, 11)):                       # Eisblock mit eingeschlossenen Scheinen
        with r.part(("wackel", (X, Y, 0.2), 0.0, 1.0, "nicht-0.1", "geld+0.5", 11)):
            h, a = 4.0, 1.95; r.box(X - a, X + a, Y - 1.55, Y + 1.5, 0.2, 0.2 + h, "#BFE8FB"); f = Y - 1.57
            for i, (dx, z, k, t) in enumerate(((-1.1, 0.9, 1, 12), (0.25, 0.8, 1.1, -8), (1.25, 1.4, 0.9, 20), (-0.6, 1.9, 1.15, -14), (0.75, 2.4, 1.05, 10), (-1.2, 3.0, 0.9, 6), (0.1, 3.4, 1, -10), (1.3, 3.5, 0.8, 16))):
                with r.part(("tilt", "y", (X + dx, f, z), t)): r.poly([(X + dx - 0.42 * k, f, z - 0.2 * k), (X + dx + 0.42 * k, f, z - 0.2 * k), (X + dx + 0.42 * k, f, z + 0.2 * k), (X + dx - 0.42 * k, f, z + 0.2 * k)], "#A5DFD0", 0.5); r.disc(X + dx, f - 0.01, z, 0.12 * k, "#D6F3F0", n=16, edge=0.4)
            for p in (((-1.7, 3.9), (-1.2, 3.9), (-1.75, 2.7)), ((-1.05, 3.95), (-0.8, 3.95), (-1.75, 1.9), (-1.75, 2.4)), ((1.7, 0.4), (1.75, 1.3), (1.1, 0.4))): r.poly([(X + u, f - 0.02, z) for u, z in p], "#F3FCFF", 0)
            for i in range(9): x = X - 1.75 + i * 0.44; r.cyl(x, Y - 1.62, 4.25 - 0.35 - 0.3 * (i * 5 % 3), 4.28, 0.02, WHITE, 0.17, n=10, edge=0)
            r.box(X - a - 0.1, X + a + 0.1, Y - 1.7, Y + 1.6, 4.2, 4.42, WHITE)
            [r.sph(X - a + 0.3 + i * 0.68, Y - 1.4, 0.25, 0.42, WHITE, 0.55, n=14) for i in range(6)]
    for i, (x, y, c) in enumerate(((-3.3, 5.4, "#FF8A3D"), (-1.9, 6.4, "#3F8CF0"), (-0.6, 7.6, "#35B98A"), (-4.4, 7.4, "#8E6BE8"), (-3.0, 8.6, "#E2574C"), (3.9, 6.9, "#F2B632"), (4.7, 5.6, "#3F8CF0"), (5.5, 8.0, "#FF8A3D"), (0.9, 8.9, "#8E6BE8"), (2.5, 8.4, "#35B98A"), (-1.6, 10, "#F2B632"), (3.6, 10, "#E2574C"))):
        with r.part(("auf", (x, y, 0), f"halbe+{-0.1 + 0.07 * i:.2f}", "s")):
            with r.part(("swing", "y", (x, y, 0), 4, 0.8, i)): peg(r, x, y, 0, c, 1.55)
    for i in range(7): x = -15 + i * 5; r.cyl(x, 26 + i % 2 * 3, -0.5, 5 + i * 3 % 5, 5.5, ["#D5EAF7", "#E4F2FB"][i % 2], 0.2, n=7)
    for x, y, h in ((-6.2, 11, 4.4), (7.0, 12, 4.6), (-8.5, 16, 5), (9.6, 17, 5)): r.cone_tree(x, y, h, "#8CC9B8")
    for i in range(26): x, y = -5 + (i * 3.7) % 10.5, 1 + (i * 2.3) % 9; exec("with r.part(('loop', (0.5, 0, -11), 5.0 + i % 4, i * 0.137 % 1)): r.sph(x, y, 11, 0.07 + 0.02 * (i % 3), WHITE, n=8)")
    for x, y, z, k in ((-7, 32, 17, 1.8), (8, 34, 20, 1.6)): r.cloud(x, y, z, k, 0.6, x)


# ------------------------------------------------------------------------------------------------ 4 Studio mit Hammer (Panda hinter dem Tisch)
@room("studio", top="#CFE7F8", bot="#FFFDFB", gnd="#F0E4DA", tile=1.6, line="#DDCBBB")
def r4(r):
    for s in (-1, 1): r.box(*sorted((s * 4.4, s * 9)), 9, 9.4, 0, 12, "#FBE9E2")
    r.box(-9, 9, 9, 9.4, 0, 1.6, "#FBE9E2"); r.box(-9, 9, 9, 9.4, 10, 12, "#FBE9E2"); [r.box(x - 0.08, x + 0.08, 8.95, 9.1, 1.6, 10, WHITE) for x in (-4.4, -1.47, 1.47, 4.4)]; r.box(-4.5, 4.5, 8.95, 9.1, 5.6, 5.76, WHITE)
    istanbul(r, 48); mosque(r, -6.5, 34, 0, 1.35); mosque(r, 9.5, 42, 0, 1.1, "#FDE9D0", "#9CC5B8", 2); ballon(r, 2.6, 26, 10.6, 0.9, ("#E8505B", WHITE), 1); ballon(r, -3.6, 30, 13.2, 0.9, (GOLD, "#E8505B"), 3)
    for s in (-1, 1): r.cyl(s * 4.9, 6.4, 0, 0.8, 0.45, WHITE, 0.55); r.tree(s * 4.9, 6.4, 2.7, "#4DB884", s); tflag(r, s * 3.95 - (0.9 if s < 0 else 0), 7.4, 3.2, 1.25, 0.1, n=12)
    desk(r); r.cyl(1.4, 0.9, 1.28, 1.42, 0.42, "#8A4B2E", n=32); r.cyl(1.4, 0.9, 1.42, 1.5, 0.34, "#A8633F", n=32)
    r.cb(-1.75, 0.95, 1.28, 0.75, 0.5, 0.07, WHITE); r.cb(-1.72, 0.95, 1.35, 0.72, 0.48, 0.05, "#FFE9C7")


# ------------------------------------------------------------------------------------------------ 5 Ein Tag vor dem Crash: rechte Hälfte stürzt ab, links steht die Figur schon in Sicherheit
def kalender(r, x, y, z, tag, c, k=1.0):
    r.box(x - 1.3 * k, x + 1.3 * k, y, y + 0.25, z, z + 2.7 * k, WHITE); r.box(x - 1.3 * k, x + 1.3 * k, y - 0.03, y + 0.26, z + 1.95 * k, z + 2.7 * k, c); r.text("SEPTEMBER", x, y - 0.06, z + 2.31 * k, 0.38 * k, WHITE, 0.03, edge=0); r.text(tag, x, y - 0.03, z + 1.0 * k, 1.5 * k, INK, 0.04, edge=0)
    for q in (-0.7, 0.7): r.cyl(x + q * k, y + 0.1, z + 2.55 * k, z + 2.95 * k, 0.08 * k, "#5B6178", n=10)


@room("crash", top="#8CCBF2", bot="#FFF3E6", gnd="#FFFFFF", tile=0, line="#FFFFFF", void=1)
def r5(r):
    for j in range(3):                                                             # fester linker Teil
        for i in range(4): r.box(-5.0 + i * 1.25, -3.78 + i * 1.25, 1.6 + j * 1.25, 2.82 + j * 1.25, -1.5 - 0.3 * ((i + j) % 2), 0, ["#F7E3C2", "#F1D3A4"][(i + j) % 2])
    r.cyl(-2.6, 3.5, -9, -1.5, 0.4, "#D9BE8E", 2.3, n=9)
    r.cyl(2.6, 3.5, -12, -4.6, 0.4, "#E3C6B8", 1.6, n=9)
    for j in range(3):                                                             # rechter Teil bricht weg
        for i in range(4):
            n = i * 3 + j
            with r.part(("weg", (0.5 * (i - 1), -0.3, -26), f"crash+{0.05 + 0.055 * n:.2f}", 1.5), ("swing", "x", (0, 3, 0), 0.0, 1, 0)): x = 0.02 + i * 1.25; r.box(x, x + 1.22, 1.6 + j * 1.25, 2.82 + j * 1.25, -1.5 - 0.3 * ((i + j) % 2), 0, ["#F6C6BD", "#EFB0A6"][(i + j) % 2])
    for i, h in enumerate((2.3, 1.9, 2.6)):
        with r.part(("weg", (0.8, -0.6, -26), f"crash+{0.12 + 0.12 * i:.2f}", 1.5)):
            with r.part(("kipp", "y", (1.1 + i * 1.2, 2.6, 0), 34, f"crash+{0.02 + 0.1 * i:.2f}", 3)): r.cb(1.1 + i * 1.2, 2.6, 0.35, 0.62, 0.62, h, ["#35B98A", "#E2574C", "#35B98A"][i]); r.ln((1.1 + i * 1.2, 2.28, 0), (1.1 + i * 1.2, 2.28, h + 0.75), 2.6)
    with r.part(("auf", (-2.3, 5.2, 4.2), "tag-0.12", "s")): kalender(r, -2.25, 5.2, 4.1, "16.", "#35B98A", 1.12)
    with r.part(("auf", (2.3, 5.2, 4.2), "crash-0.12", "s")):
        with r.part(("wackel", (2.25, 5.2, 7.2), 0.0, 5.0, "crash", "crash+0.8", 17)): kalender(r, 2.25, 5.2, 4.1, "17.", "#E2574C", 1.12)
    # Figur (neutral) mit Aktien → Geldkoffer
    with r.part(("bob", (0, 0, 0.05), 0.8, 0)):
        r.cyl(-2.4, 2.6, 0, 2.0, 0.76, "#59617F", 0.34, n=24); r.sph(-2.4, 2.6, 2.5, 0.6, "#6B7396"); r.sph(-2.4, 2.75, 2.62, 0.66, "#454C68", 1.05, sy=0.8); r.sph(-2.4, 2.9, 3.25, 0.27, "#454C68"); r.sph(-2.4, 2.4, 2.46, 0.53, "#6B7396"); r.text("?", -2.4, 1.78, 2.46, 0.72, WHITE, 0.04, edge=0)
    for i, (z, c) in enumerate(((0, "#3F8CF0"), (0.62, "#FF8A3D"), (1.24, "#8E6BE8"))):
        with r.part(("ab", (-0.75, 2.3, 0.3), f"verkauft+{0.06 * (2 - i):.2f}"), ("auf", (-0.75, 2.3, z), f"aktien+{-0.1 + 0.1 * i:.2f}", "f", 0.28, 4)): r.cb(-0.75, 2.3, z, 1.2, 0.8, 0.6, c); r.text("AKTIEN", -0.75, 1.88, z + 0.3, 0.27, WHITE, 0.03, edge=0)
    with r.part(("auf", (-0.75, 2.2, 0), "verkauft+0.25", "s")): r.cb(-0.75, 2.2, 0, 1.25, 0.5, 0.86, "#8A5A3A"); r.torus(-0.75, 2.2, 0.92, 0.2, 0.05, "#5B3A24", n=20, m=6); r.disc(-0.75, 1.93, 0.42, 0.26, GOLD); r.text("$", -0.75, 1.9, 0.42, 0.36, WHITE, 0.02, edge=0)
    # Hausarrest: Haus fällt darüber, Schloss davor
    with r.part(("auf", (-2.4, 2.8, 0), "haus-0.62", "f", 0.4, 13)):
        house(r, -2.4, 2.85, 0.02, 3.7, "#FFE2A8", "#D8434E", 0.62); 
        for q in range(-4, 5): r.ln((-2.4 + q * 0.42, 1.62, 0.05), (-2.4 + q * 0.42, 1.62, 2.25), 4.6, "#5B6178")
        r.ln((-4.25, 1.6, 0.55), (-0.55, 1.6, 0.55), 5, "#5B6178"); r.ln((-4.25, 1.6, 1.85), (-0.55, 1.6, 1.85), 5, "#5B6178")
        r.cb(-2.4, 1.45, 0.75, 0.9, 0.3, 0.72, GOLD); r.torus(-2.4, 1.45, 1.5, 0.3, 0.085, "#C9CEDB", a0=0, a1=math.pi, n=24, m=8); r.disc(-2.4, 1.28, 1.15, 0.11, INK, edge=0)
    for x, y, z, k in ((-7, 24, 7, 2.0), (6.5, 22, 3, 1.8), (1, 30, 13, 2.2), (-4, 18, -6, 1.8), (5, 20, -8, 2)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 6 Notenbank: Koffer mit Lira
@room("koffer", top="#8FCDF0", bot="#F8FCFF", gnd="#E9EDF0", tile=2.0, line="#CDD6DC")
def r6(r):
    y = 13
    with r.part(("auf", (0, y, 0), 0.05, "z")):
        for i in range(4): r.box(-9 + i * 0.5, 9 - i * 0.5, y - 2.2 + i * 0.45, y + 4, i * 0.3, (i + 1) * 0.3, WHITE)
        r.box(-7, 7, y, y + 4, 1.2, 8.2, "#F7F1E6"); r.box(-7.6, 7.6, y - 0.9, y + 4, 8.2, 9.2, WHITE); r.poly([(-7.8, y - 0.95, 9.2), (7.8, y - 0.95, 9.2), (0, y - 0.95, 11.7)], "#F7F1E6"); r.text("NOTENBANK", 0, y - 0.96, 8.68, 0.78, "#B4202B", 0.04, edge=0); r.disc(0, y - 1.0, 10.1, 0.66, RED); paint(r, 0, y - 1.05, 10.1, 0.9)
        r.poly([(-1.3, y - 0.02, 1.2), (1.3, y - 0.02, 1.2), (1.3, y - 0.02, 5), (-1.3, y - 0.02, 5)], "#A8683F")
    for i, x in enumerate((-6, -3.6, 3.6, 6)):
        with r.part(("auf", (x, y - 0.4, 1.2), 0.2 + 0.06 * i, "z")): r.cyl(x, y - 0.4, 1.2, 8.2, 0.42, WHITE, 0.36, ribs=7)
    for s in (-1, 1): tflag(r, s * 4.2 - 1.2, 12.6, 10.6, 1.8, 0.2, n=24)
    X, Y = 1.45, 1.6; r.box(X - 1.5, X + 1.5, Y - 0.7, Y + 0.9, 0, 0.9, WHITE); r.box(X - 1.6, X + 1.6, Y - 0.8, Y + 1.0, 0.9, 1.02, GOLD)
    r.box(X - 1.25, X + 1.25, Y - 0.6, Y + 0.7, 1.02, 1.62, "#3A4160"); [r.cb(X + q, Y - 0.62, 1.42, 0.24, 0.06, 0.2, GOLD) for q in (-0.7, 0.7)]
    for i in range(3):
        for j in range(2): x = X - 0.78 + i * 0.78; r.box(x - 0.36, x + 0.36, Y - 0.5 + j * 0.58, Y + 0.04 + j * 0.58, 1.5, 1.74, "#F5A3A8"); r.box(x - 0.1, x + 0.1, Y - 0.52 + j * 0.58, Y + 0.04 + j * 0.58, 1.5, 1.76, WHITE, 0.5)
    with r.part(("kipp", "x", (X, Y + 0.7, 1.62), -106, "lira-0.1", 4)): r.box(X - 1.25, X + 1.25, Y - 0.6, Y + 0.7, 1.62, 2.06, "#4A5278"); r.torus(X, Y - 0.66, 1.72, 0.26, 0.06, "#8A5A3A", n=20, m=6); r.box(X - 1.1, X + 1.1, Y - 0.45, Y + 0.55, 1.6, 1.64, "#C94A6B", 0.5)
    for i in range(26):
        a = -1 + 2 * ((i * 7) % 26) / 25
        with r.part(("schein", (X + a * 0.6, Y - 0.1, 1.9), (a * 2.6, -1.0 - (i % 4) * 0.5, 5.2 + (i % 5) * 0.55), "lira+0.05", 1.9, i / 26, i * 1.3)): k = 1.1; r.poly([(-0.5 * k, 0, -0.24 * k), (0.5 * k, 0, -0.24 * k), (0.5 * k, 0, 0.24 * k), (-0.5 * k, 0, 0.24 * k)], ["#F5A3A8", "#F7B9A0", "#C9B6F2"][i % 3], 0.8); r.disc(0, -0.01, 0, 0.13 * k, "#FFF1EE", n=16, edge=0.6)
    for x, yy, h, p in ((-5.4, 7, 3.6, 0), (5.8, 7.5, 3.8, 1)): r.tree(x, yy, h, "#5CC08A", p)
    r.cloud(-7, 30, 18, 1.7, 0.6, 1); r.cloud(8, 32, 22, 1.5, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 7 Ausreise-Kontrolle
@room("grenze", top="#A5D6F5", bot="#F9FCFF", gnd="#E8EDF3", tile=1.6, line="#CDD6E2")
def r7(r):
    r.box(-9, 9, 10, 10.4, 0, 1.2, "#DDE6F2"); [r.box(x - 0.1, x + 0.1, 10, 10.3, 0, 10.5, WHITE) for x in (-6, -3, 0, 3, 6)]; r.box(-9, 9, 9.9, 10.4, 10.2, 11, WHITE)
    for i in range(6): x = -20 + i * 8; r.cyl(x, 60, -1, 5 + i % 3 * 2, 7, "#A9D6A2", 0.3, n=8)
    r.box(-30, 30, 22, 30, 0.01, 0.03, "#C3CBD8")
    with r.part(("weg", (15, -3, 13), 0.1, 2.6)):
        with r.part(("tilt", "y", (-7, 27, 2.4), -14)): jet(r, -7, 27, 2.4, 1.0, "#E30A17")
    r.box(-3.2, 3.2, 8.4, 8.7, 7.2, 8.6, "#2F4C8F"); r.text("AUSREISE", 0, 8.36, 7.9, 0.85, WHITE, 0.04, edge=0); [r.cyl(q, 8.55, 8.6, 12, 0.05, "#5B6178", n=8) for q in (-2.6, 2.6)]
    # Schranke rechts
    r.cb(2.95, 2.4, 0, 0.7, 0.7, 1.75, "#F2B632")
    with r.part(("kipp", "y", (2.95, 2.3, 1.5), -78, "nichtaus-0.16", 6)):
        with r.part(("tilt", "y", (2.95, 2.3, 1.5), -80)):
            for i in range(9): r.box(2.95 - 0.7 * (i + 1), 2.95 - 0.7 * i, 2.2, 2.4, 1.38, 1.64, RED if i % 2 == 0 else WHITE)
    r.box(-2.6, 0.9, 0.55, 1.25, 1.16, 1.28, "#CFE0F5"); r.box(-2.45, 0.75, 0.62, 1.2, 0, 1.16, WHITE); r.poly([(-2.45, 0.6, 0.3), (0.75, 0.6, 0.3), (0.75, 0.6, 0.9), (-2.45, 0.6, 0.9)], "#2F4C8F", 0.6); r.text("PASSKONTROLLE", -0.85, 0.56, 0.6, 0.34, WHITE, 0.03, edge=0)
    r.cb(-2.0, 0.95, 1.28, 0.42, 0.3, 0.08, "#B4202B"); r.cb(0.4, 0.95, 1.28, 0.42, 0.42, 0.12, "#5B6178")
    for s in (-1, 1): r.cyl(s * 5.0, 6.4, 0, 0.7, 0.42, WHITE, 0.5); r.tree(s * 5.0, 6.4, 2.5, "#4DB884", s)


def jet(r, x, y, z, k=1.0, c="#3F8CF0"):
    """Privatjet, Nase nach rechts"""
    P = [(-3.6, 0.12), (-2.8, 0.42), (-1.4, 0.62), (1.6, 0.62), (2.7, 0.5), (3.4, 0.24), (3.75, 0.03)]
    for (a, p), (b, q) in zip(P, P[1:]): r.cyl(y, z + (0.1 * k if a < -2 else 0), x + a * k, x + b * k, p * k, WHITE, q * k, axis="x", n=22, edge=0)
    r.poly([(x - 2.9 * k, y - 0.62 * k, z - 0.12 * k), (x + 2.6 * k, y - 0.6 * k, z - 0.12 * k), (x + 2.6 * k, y - 0.6 * k, z - 0.26 * k), (x - 2.9 * k, y - 0.62 * k, z - 0.26 * k)], c, 0)
    for i in range(6): r.disc(x + (-1.2 + i * 0.5) * k, y - 0.64 * k, z + 0.16 * k, 0.13 * k, "#7FC6F0", n=16, edge=0.8)
    r.poly([(x + 2.35 * k, y - 0.56 * k, z + 0.1 * k), (x + 3.0 * k, y - 0.44 * k, z + 0.08 * k), (x + 2.6 * k, y - 0.4 * k, z + 0.4 * k), (x + 2.3 * k, y - 0.45 * k, z + 0.42 * k)], "#3A5B8C", 0.8)
    r.poly([(x + 0.9 * k, y - 0.55 * k, z - 0.3 * k), (x - 0.5 * k, y - 0.55 * k, z - 0.3 * k), (x - 1.8 * k, y - 3.3 * k, z - 0.05 * k), (x - 1.2 * k, y - 3.3 * k, z - 0.05 * k)], "#E9EDF5"); r.poly([(x - 2.3 * k, y, z + 0.5 * k), (x - 3.2 * k, y, z + 0.4 * k), (x - 3.9 * k, y, z + 1.9 * k), (x - 3.3 * k, y, z + 1.9 * k)], c); r.poly([(x - 3.9 * k, y - 1.0 * k, z + 1.9 * k), (x - 3.2 * k, y - 1.0 * k, z + 1.9 * k), (x - 3.2 * k, y + 1.0 * k, z + 1.95 * k), (x - 3.9 * k, y + 1.0 * k, z + 1.95 * k)], "#E9EDF5")
    r.cyl(y - 0.75 * k, z + 0.42 * k, x - 2.6 * k, x - 1.3 * k, 0.28 * k, "#C9CEDB", 0.34 * k, axis="x", n=18)


# ------------------------------------------------------------------------------------------------ 8 Anklage: 678 Figuren, 140 davon rot hinter Gittern
@room("anklage", top="#A9CDEB", bot="#FFFAF4", gnd="#F0E9E0", tile=2.0, line="#DDD2C4")
def r8(r):
    C, S, cols = 22, 0.64, ["#A9B4CC", "#BCC6DA", "#9AA6C2"]
    def mini(x, y, c, h): r.cyl(x, y, 0, 0.62, 0.23, c, 0.11, n=7, edge=0); r.sph(x, y, 0.77, 0.17, h, n=8)
    pts = [(i % C, i // C) for i in range(678)]; red = {(c, q) for c in range(4, 18) for q in range(10)}; X = lambda c: (c - (C - 1) / 2) * S; Y = lambda q: 1.0 + q * S
    for q in range(31):
        with r.part(("auf", (0, Y(q), 0), f"verd+{-0.15 + 0.032 * q:.3f}", "s")): [mini(X(c), Y(q), cols[(c * 5 + q * 3) % 3], "#D9DEEA") for c, z in pts if z == q and (c, z) not in red]
    for q in range(10):
        with r.part(("ab", (0, Y(q), 0), f"u140+{-0.1 + 0.03 * q:.2f}"), ("auf", (0, Y(q), 0), f"verd+{-0.15 + 0.032 * q:.3f}", "s")): [mini(X(c), Y(q), cols[(c * 5 + q * 3) % 3], "#D9DEEA") for c, z in red if z == q]
        with r.part(("auf", (0, Y(q), 0), f"u140+{0.06 + 0.03 * q:.2f}", "s")): [mini(X(c), Y(q), "#E2434F", "#FFD5CF") for c, z in red if z == q]
    x0, x1, y0, y1, h = X(4) - 0.42, X(17) + 0.42, Y(0) - 0.42, Y(9) + 0.32, 1.7
    with r.part(("auf", (0, 3, 0), "u140+0.52", "f", 0.34, 9)):
        for y in (y0, y1):
            for i in range(19): x = x0 + (x1 - x0) * i / 18; r.cyl(x, y, 0, h, 0.045, "#4A5168", n=6, edge=0)
            for z in (0.08, h): r.cyl(y, z, x0, x1, 0.075, "#4A5168", axis="x", n=8, edge=0)
        for x in (x0, x1):
            for i in range(12): r.cyl(x, y0 + (y1 - y0) * i / 11, 0, h, 0.045, "#4A5168", n=6, edge=0)
            r.box(x - 0.07, x + 0.07, y0, y1, h - 0.07, h + 0.07, "#4A5168", 0.4)
    r.box(-9, 9, 24.5, 32, 0, 0.6, WHITE); r.box(-7.5, 7.5, 26, 32, 0.6, 7.2, "#F7EBDD"); r.box(-8.2, 8.2, 25, 32, 7.2, 8.1, WHITE); r.poly([(-8.4, 24.95, 8.1), (8.4, 24.95, 8.1), (0, 24.95, 10.9)], "#F7EBDD"); [r.cyl(x, 25.5, 0.6, 7.2, 0.45, WHITE, 0.4, ribs=6) for x in (-6.5, -4, 4, 6.5)]; r.text("GERICHT", 0, 24.9, 7.65, 0.75, "#5B4A3A", 0.04, edge=0)
    for q in (-1, 1): r.ln((0, 24.85, 10.0), (q * 1.0, 24.85, 9.75), 3); r.disc(q * 1.0, 24.85, 9.0, 0.36, GOLD, a0=math.pi, a1=TAU, n=14)
    for x, y, h_ in ((-10, 20, 4.6), (10, 20, 4.6), (-12, 12, 4.4), (12, 12, 4.4)): r.tree(x, y, h_, "#6CC894", x)


# ------------------------------------------------------------------------------------------------ 9 Marina: abkassiert – dann beschlagnahmt
@room("hafen", top="#7FCBF3", bot="#FFF6E8", gnd="#7FCFE8", tile=0, line="#A7E0F0")
def r9(r):
    r.box(-8, 24, -9, 6.4, 0, 0.12, "#F3E1C2"); r.box(-8, 24, 6.0, 6.5, 0, 0.34, "#D9BE8E"); [r.ln((-8 + i * 2, -9, 0.13), (-8 + i * 2, 6, 0.13), 0.6, "#DCC49A") for i in range(17)]; [r.cyl(x, 5.7, 0.1, 0.75, 0.2, "#5B6178", n=14) for x in range(-7, 24, 3)]
    # links: Geldregen in Tresor-Tonne + Personen/Firmen
    X, Y = 1.5, 3.4
    with r.part(("auf", (X, Y, 0), 0.25, "z")): r.cyl(X, Y, 0.12, 2.3, 1.45, "#5B6FA8", 1.62, n=36); r.torus(X, Y, 2.3, 1.62, 0.11, GOLD, axis="z"); r.disc(X, Y - 1.62, 1.3, 0.62, GOLD); r.text("$", X, Y - 1.68, 1.3, 0.86, WHITE, 0.04, edge=0)
    for i in range(5):
        with r.part(("auf", (X, Y, 2.2), f"mrd38+{0.0 + 0.16 * i:.2f}", "z")): r.cyl(X, Y, 2.1, 2.45 + 0.3 * i, 1.45 - 0.27 * i, "#FFC93C", 1.2 - 0.27 * i, n=28, edge=0.5)
    for i in range(30):
        a = -1 + 2 * ((i * 11) % 30) / 29
        with r.part(("schein", (X + a * 1.3, Y - 0.4, 7.0), (0.1 * a, 0, -2.6), "mrd38-0.2", 0.95, i / 30, i * 1.7)): r.cyl(0, 0, -0.04, 0.04, 0.24, "#FFC93C", axis="y", n=16, cap="#FFDD73")
    for i, (x, y) in enumerate(((-3.4, 5.2), (-2.3, 5.5), (-4.3, 4.6), (3.9, 5.2), (4.9, 4.9), (5.8, 5.4))):
        with r.part(("auf", (x, y, 0.1), f"p214+{0.06 * i:.2f}", "s")):
            if i % 3 == 2: r.box(x - 0.55, x + 0.55, y - 0.3, y + 0.5, 0.1, 2.7, ["#8FB4D9", "#C7B6E8"][i % 2]); r.window_grid(x - 0.45, x + 0.45, y - 0.33, 0.4, 2.5, 3, 5, "#EAF6FF", 0.3, 0.3, 0.4)
            else: peg(r, x, y, 0.1, ["#59617F", "#454C68"][i % 2], 1.45, "#E2574C", "#C9CEDB")
    # rechts (x = 14): Yacht im Wasser, Jet darüber am Kranhaken
    q = 14.0
    with r.part(("bob", (0, 0, 0.1), 0.4, 0), ("swing", "y", (q, 9, 0), 1.0, 0.3, 0)):
        r.poly([(q - 3.6, 8.2, 1.6), (q + 3.9, 8.2, 1.9), (q + 2.7, 8.2, 0.05), (q - 3.2, 8.2, 0.05)], WHITE); r.poly([(q - 3.6, 8.2, 1.6), (q + 3.9, 8.2, 1.9), (q + 2.2, 10.4, 1.85), (q - 3.6, 10.4, 1.6)], "#EBCB9A"); r.poly([(q - 3.45, 8.18, 0.9), (q + 3.2, 8.18, 0.9), (q + 3.0, 8.18, 0.65), (q - 3.4, 8.18, 0.65)], "#2F4C8F", 0)
        r.box(q - 2.7, q + 1.5, 8.6, 10.1, 1.65, 2.6, "#F4F7FC"); r.window_grid(q - 2.5, q + 1.3, 8.57, 1.9, 2.4, 6, 1, "#5B8FC2", 0.2, 0.05); r.box(q - 2.2, q + 0.5, 8.8, 9.9, 2.6, 3.35, "#F4F7FC"); r.window_grid(q - 2.0, q + 0.3, 8.77, 2.8, 3.2, 4, 1, "#5B8FC2", 0.2, 0.05); r.box(q - 2.4, q + 0.8, 8.7, 10, 3.35, 3.47, WHITE); r.cyl(q - 1.2, 9.3, 3.47, 4.5, 0.06, "#5B6178", n=8)
    with r.part(("bob", (0, 0, 0.14), 0.3, 1), ("swing", "y", (q, 10, 14), 1.6, 0.28, 1)): jet(r, q - 0.1, 10.5, 7.0, 1.0, "#3F8CF0"); [r.ln((q - 0.1 + a, 10.4, 7.55), (q, 10.4, 10), 2.4) for a in (-1.6, 1.6)]; r.ln((q, 10.4, 10), (q, 10.4, 24), 3)
    for y, z, W_ in ((8.0, 1.55, 3.9), (9.2, 7.0, 3.7)):                          # Absperrband + Schloss
        with r.part(("auf", (q, y, z), f"beschl{'-0.24' if y < 9 else '-0.36'}", "s")):
            for s in (-1, 1):
                a, b = np.array((q - W_, z - s * 0.95)), np.array((q + W_, z + s * 0.95)); d = (b - a) / 12; n = np.array((-d[1], d[0])); n = n / np.linalg.norm(n) * 0.2
                for i in range(12): p0, p1 = a + d * i, a + d * (i + 1); r.poly([(*(p0 - n)[:1], y, (p0 - n)[1]), ((p1 - n)[0], y, (p1 - n)[1]), ((p1 + n)[0], y, (p1 + n)[1]), ((p0 + n)[0], y, (p0 + n)[1])], RED if i % 2 else WHITE, 0.6)
            r.cb(q, y - 0.25, z - 0.62, 1.15, 0.3, 0.95, GOLD); r.torus(q, y - 0.25, z + 0.36, 0.38, 0.1, "#C9CEDB", a0=0, a1=math.pi, n=24, m=8); r.disc(q, y - 0.42, z - 0.1, 0.15, INK, edge=0)
    for x in (4, 20): mosque(r, x, 44, 0, 1.4, minar=2)
    for i, x in enumerate((-22, -10, 2, 13, 25, 37)): r.cyl(x, 60, -1, 7 + i * 5 % 5, 10, ["#A9D6A2", "#97CB98"][i % 2], 0.3, n=9)
    for i, x in enumerate((-3.2, 6.6, 9.4, 18.6)): r.cyl(x, 5.2 if i != 1 else 2, 0.1, 3.6, 0.13, "#B98A55", 0.09, n=10); exec("with r.part(('swing', 'y', (x, 5.2, 3.6), 3, 0.4, i)):\n  for a in range(7): b = TAU * a / 7; r.poly([(x, 5.2 if i != 1 else 2, 3.6), (x + 0.75 * math.cos(b - .22), (5.2 if i != 1 else 2) + .75 * math.sin(b - .22), 3.95), (x + 1.45 * math.cos(b), (5.2 if i != 1 else 2) + 1.45 * math.sin(b), 3.15), (x + 0.75 * math.cos(b + .22), (5.2 if i != 1 else 2) + .75 * math.sin(b + .22), 3.95)], '#4DB884', .7)")
    for x, y, z, k in ((-6, 40, 20, 2.0), (9, 42, 23, 1.8), (20, 40, 20, 2.0)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 10 Börse: Rutsche von 14.467 auf rund 10.900
@room("rutsche", top="#8FD0F2", bot="#FFF7EF", gnd="#DFF0DA", tile=0, line="#CBE5C4")
def r10(r):
    Z0, Z1 = 5.0, 1.5
    with r.part(("auf", (-2.8, 1.5, 0), 0.1, "z")): r.box(-7, -0.9, 0.5, 2.6, 0, Z0, "#D3EEDF"); r.box(-7.1, -0.8, 0.4, 2.7, Z0 - 0.22, Z0, "#35B98A"); r.text("14.467", -2.3, 0.46, 3.7, 0.92, INK, 0.05, edge=0); r.text("VOR DEM SKANDAL", -2.3, 0.46, 2.95, 0.29, "#4A5168", 0.03, edge=0)
    with r.part(("auf", (3.2, 1.5, 0), 0.3, "z")): r.box(1.9, 7, 0.5, 2.6, 0, Z1, "#FBD9D5"); r.box(1.8, 7.1, 0.4, 2.7, Z1 - 0.2, Z1, "#E2434F")
    with r.part(("auf", (3.0, 1.5, 0), 0.4, "z")): r.text("10.900", 3.02, 0.46, 0.72, 0.6, INK, 0.05, edge=0)
    n = 18; f = lambda i: (-0.9 + 2.8 * i / n, Z0 + (Z1 - Z0) * w2.TAU * 0 + (Z1 - Z0) * (lambda u: u * u * (3 - 2 * u))(i / n))
    with r.part(("auf", (0.5, 1.5, 0), 0.45, "z")):
        for i in range(n): (a, za), (b, zb) = f(i), f(i + 1); r._put(r.flat, [(a, 0.6, za), (b, 0.6, zb), (b, 2.5, zb), (a, 2.5, za)], [(0, 1, 2), (0, 2, 3)], "#E2434F"); r._put(r.flat, [(a, 0.6, za), (b, 0.6, zb), (b, 0.6, max(0, zb - 0.45)), (a, 0.6, max(0, za - 0.45))], [(0, 1, 2), (0, 2, 3)], "#B9283A"); [r.ln((a, y, za), (b, y, zb), 1.2) for y in (0.6, 2.5)]; r.ln((a, 0.6, za - 0.45), (b, 0.6, zb - 0.45), 1)
        for i in (4, 9): x, z = f(i); r.cyl(x, 0.9, 0, z - 0.4, 0.12, "#8A92A8", n=10); r.cyl(x, 2.2, 0, z - 0.4, 0.12, "#8A92A8", n=10)
    r.box(-9, 9, 13, 13.4, 0, 0.6, WHITE)
    with r.part(("auf", (0, 14, 0), 0.15, "z")): r.box(-6.5, 6.5, 14, 20, 0, 9.5, "#F4EADD"); r.box(-7, 7, 13.4, 20, 9.5, 10.3, WHITE); r.text("BÖRSE ISTANBUL", 0, 13.36, 9.92, 0.62, "#B4202B", 0.04, edge=0); r.window_grid(-6.1, 6.1, 13.96, 1.0, 9.0, 6, 5, ["#BFE1F5", "#D4ECF9"], 0.25, 0.25)
    tflag(r, -1.3, 14.5, 11.6, 2.1, 0.22, n=20); r.cyl(-1.35, 14.5, 10.3, 11.8, 0.07, "#E9ECF2", n=10)
    for x, y, h, p in ((-6.4, 8, 4.2, 0), (6.6, 8, 4.2, 1), (-9, 12, 5, 2), (9, 12, 5, 3), (4.9, 5, 2.9, 1.5)): r.tree(x, y, h, "#5CC08A", p)
    for x, y, z, k in ((-7, 32, 19, 1.8), (8, 34, 23, 1.9)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 11 Tresor: 159 Barren, 17 fliegen weg
@room("tresor2", top="#C9D3E6", bot="#FBFCFF", gnd="#E9ECF3", tile=1.6, line="#CDD4E2")
def r11(r):
    r.box(-10, 10, 9, 9.4, 0, 14, "#DDE4F0"); [r.box(x - 0.1, x + 0.1, 8.95, 9, 0, 14, "#C4CEDF", 0.6) for x in range(-9, 10, 3)]
    with r.part(("spin", "y", (0, 8.6, 5.4), 5, 0)): r.cyl(0, 5.4, 8.3, 8.9, 3.9, "#AAB6CC", axis="y", n=56, cap="#C4CEDF"); r.torus(0, 8.3, 5.4, 3.5, 0.16, "#8794B0"); [r.disc(3.0 * math.cos(q * TAU / 12), 8.2, 5.4 + 3.0 * math.sin(q * TAU / 12), 0.2, "#8794B0", n=14) for q in range(12)]; [r.pipe([(0, 8.1, 5.4), (1.7 * math.cos(q * TAU / 5), 8.1, 5.4 + 1.7 * math.sin(q * TAU / 5))], 0.12, "#6B7896") for q in range(5)]; r.torus(0, 8.1, 5.4, 1.7, 0.13, "#6B7896")
    C, bw, bh = 11, 0.62, 0.36; r.box(-3.9, 3.9, 2.3, 4.4, 0, 0.9, "#5B6FA8"); r.text("RESERVEN DER ZENTRALBANK", 0, 2.26, 0.46, 0.4, WHITE, 0.03, edge=0); r.box(-4.0, 4.0, 2.2, 4.5, 0.9, 1.0, GOLD)
    for i in range(159):
        q, c = i // C, i % C; x, z = (c - 5) * bw + (0.0 if q < 14 else 0), 1.0 + q * bh; k = 158 - i
        ops = [("auf", (x, 3.2, z), f"{0.2 + 0.03 * q:.2f}", "f", 0.3, 5)]; ops[0] = ("auf", (x, 3.2, z), round(0.12 + 0.035 * q, 3), "f", 0.3, 5)
        if k < 17: e = round(-0.25 + 0.055 * k, 3); ops += [("ab", (x, 3.2, z), f"mrd17{e + 0.55:+.3f}"), ("weg", (1.2 + 0.32 * (c - 5), -1.5, 3.4 + 0.2 * (k % 4)), f"mrd17{e:+.3f}", 0.75)]
        with r.part(*(ops[2:] + ops[1:2] + ops[:1] if k < 17 else ops)): col = ["#FFC93C", "#FFD35C", "#F6BC2C"][(c + q * 2) % 3]; r.box(x - bw / 2 + 0.02, x + bw / 2 - 0.02, 2.7, 4.0, z + 0.01, z + bh - 0.01, col, 0.75)
    for s in (-1, 1): r.cyl(s * 4.9, 5.5, 0, 0.7, 0.42, WHITE, 0.5); r.tree(s * 4.9, 5.5, 2.5, "#4DB884", s)


# ------------------------------------------------------------------------------------------------ 12 Leitzins-Pult: Hebel klemmt bei 36 %
@room("zins", top="#F7D6CF", bot="#FFFCFA", gnd="#F3E6E0", tile=1.6, line="#E0CCC3")
def r12(r):
    r.box(-9, 9, 8, 8.4, 0, 13, "#FBE9E3"); r.box(-9, 9, 7.9, 8, 0, 1.2, "#EFCFC5")
    X, Z, R = 0, 7.5, 2.55; r.cyl(X, Z, 7.3, 7.9, R * 1.12, "#5B6178", axis="y", n=60, cap="#5B6178"); r.disc(X, 7.26, Z, R, WHITE, n=60)
    for i in range(24): a, b = math.pi * (1.17 - 1.34 * i / 24), math.pi * (1.17 - 1.34 * (i + 1) / 24); c = "#35B98A" if i < 8 else GOLD if i < 15 else "#E2434F"; r.poly([(X + R * k * math.cos(q), 7.22, Z + R * k * math.sin(q)) for k, q in ((0.92, a), (0.92, b), (0.7, b), (0.7, a))], c, 0.3)
    ang = 1.17 - 1.34 * 0.72
    with r.part(("wackel", (X, 7.1, Z), 0.3, 3.0, "bleibt-0.1", "p36", 19)): d = np.array((math.cos(math.pi * ang), math.sin(math.pi * ang))); n = np.array((-d[1], d[0])) * 0.14; T = np.array((X, Z)); r.poly([((T + n)[0], 7.1, (T + n)[1]), ((T + d * 2.0)[0], 7.1, (T + d * 2.0)[1]), ((T - n)[0], 7.1, (T - n)[1])], INK, 0.5)
    r.disc(X, 7.05, Z, 0.3, INK, edge=0); 
    with r.part(("auf", (0, 7.1, Z - 1.35), "p36-0.1", "s")): r.text("36 %", 0, 7.08, Z - 1.2, 1.25, "#E2434F", 0.03, edge=0)
    desk(r, "#E30A17"); r.cb(1.45, 0.92, 1.28, 0.8, 0.5, 0.16, "#5B6178")
    with r.part(("wackel", (1.45, 0.92, 1.4), 0.0, 5.0, "bleibt-0.15", "p36+0.1", 21)): r.cyl(1.45, 0.92, 1.4, 2.5, 0.065, "#C9CEDB", n=12); r.sph(1.45, 0.92, 2.6, 0.2, "#E2434F")
    for q, c in ((-2.0, "#35B98A"), (-1.6, GOLD), (-1.2, "#E2434F")): r.cyl(q, 0.92, 1.28, 1.38, 0.12, c, n=18)
    for s in (-1, 1): r.cyl(s * 4.8, 5.6, 0, 0.7, 0.42, WHITE, 0.5); r.tree(s * 4.8, 5.6, 2.6, "#4DB884", s)


# ------------------------------------------------------------------------------------------------ 13 Die Uhr tickt: Plattform „Emerging Markets“ droht zu kippen
@room("uhr", top="#7FC8F2", bot="#FFF1E0", gnd="#F0E3CC", tile=2.0, line="#DCCBAA")
def r13(r):
    x, y = 0.2, 15.0; r.box(x - 3.4, x + 3.4, y - 1.5, y + 3, 0, 1.0, WHITE); r.box(x - 2.4, x + 2.4, y - 0.6, y + 3, 1.0, 9.0, "#FFF3DF")       # Uhrturm (nach dem Vorbild in Izmir)
    for q in (-1, 1): r.cyl(x + q * 2.9, y - 0.8, 1.0, 5.4, 0.25, WHITE, n=14); r.sph(x + q * 2.9, y - 0.8, 5.6, 0.75, "#8FB4D9", 0.9); 
    r.poly([(x - 1.0, y - 0.63, 1.0), (x + 1.0, y - 0.63, 1.0), (x + 1.0, y - 0.63, 4.0), (x, y - 0.63, 5.2), (x - 1.0, y - 0.63, 4.0)], "#C98B52"); r.box(x - 2.9, x + 2.9, y - 1.0, y + 3, 9.0, 9.6, WHITE); r.box(x - 2.6, x + 2.6, y - 0.8, y + 3, 9.6, 15.0, "#FFF3DF"); r.box(x - 3.0, x + 3.0, y - 1.1, y + 3, 15.0, 15.6, WHITE); r.sph(x, y + 1, 15.6, 2.2, "#8FB4D9", 1.0); r.cyl(x, y + 1, 17.6, 19.4, 0.09, GOLD, n=8); r.sph(x, y + 1, 19.4, 0.22, GOLD, n=12)
    Z, R = 12.3, 2.3; r.cyl(x, Z, y - 1.15, y - 0.8, R * 1.13, "#B4202B", axis="y", n=48); r.disc(x, y - 1.18, Z, R, "#FFFDF4", n=48)
    for i in range(12): a = TAU * i / 12; q = 0.8 if i % 3 else 0.7; r.ln((x + R * q * math.cos(a), y - 1.2, Z + R * q * math.sin(a)), (x + R * 0.9 * math.cos(a), y - 1.2, Z + R * 0.9 * math.sin(a)), 2.4 if i % 3 else 4)
    for L, wd, sp, c in ((0.8, 0.05, 95, INK), (0.5, 0.075, 9, "#B4202B")):
        with r.part(("spin", "y", (x, y - 1.25, Z), sp, 0)): r.poly([(x - wd * R, y - 1.25, Z - 0.12 * R), (x + wd * R, y - 1.25, Z - 0.12 * R), (x + wd * R * 0.6, y - 1.25, Z + L * R), (x - wd * R * 0.6, y - 1.25, Z + L * R)], c, 0.6)
    r.disc(x, y - 1.3, Z, 0.22, "#B4202B")
    # Plattform, Drehpunkt rechts: sinkt links → der Panda stemmt sich dagegen
    PX, PY = 3.3, 3.0; r.box(PX - 0.35, PX + 0.35, PY - 0.35, PY + 0.35, 0, 3.65, "#8794B0"); r.box(PX - 0.9, PX + 0.9, PY - 0.8, PY + 0.8, 0, 0.35, "#6B7896")
    with r.part(("auf", (PX, PY, 3.65), "juni+0.1", "s")):
        with r.part(("kipp", "y", (PX, PY, 3.75), 9, "droht-0.05", 2.4), ("wackel", (PX, PY, 3.75), 0.25, 1.6, "sonst", "herab+0.6", 8)):
            r.box(PX - 4.1, PX + 0.7, PY - 0.9, PY + 0.9, 3.65, 4.4, "#3F8CF0"); r.text("EMERGING MARKETS", PX - 1.7, PY - 0.95, 4.03, 0.44, WHITE, 0.03, edge=0); tflag(r, PX - 2.6, PY, 5.6, 1.75, 0.2, n=20, pole=False); r.cyl(PX - 2.67, PY, 4.4, 7.55, 0.06, "#E9ECF2", n=10); r.sph(PX - 2.67, PY, 7.6, 0.11, GOLD, n=10)
    for a, b, h, p in ((-5.6, 9, 4.2, 0), (6.4, 9, 4.4, 1), (-8, 15, 5, 2), (8.6, 15, 5, 3)): r.tree(a, b, h, "#5CC08A", p)
    for i, a in enumerate((-22, -9, 11, 24)): r.cyl(a, 48, -1, 7 + i * 5 % 4, 10, ["#A9D6A2", "#97CB98"][i % 2], 0.3, n=9)
    mosque(r, -12, 36, 0, 1.2, minar=2); ballon(r, 7.8, 26, 14, 1.0, ("#E8505B", WHITE), 1); ballon(r, -6.8, 24, 17, 0.9, (GOLD, "#E8505B"), 3)
    for a, b, z, k in ((-7, 34, 24, 1.8), (9, 36, 26, 1.9)): r.cloud(a, b, z, k, 0.7, a)


if __name__ == "__main__":
    w.main()
