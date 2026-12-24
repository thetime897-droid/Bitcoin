"""Story-Orte „Panda investiert Talks: Bargeld“ (9 Stationen) + Bausteine: bankapp (Handy, geht aus), bank, tram, europakarte (Natural Earth), kasten.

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


def bankapp(r, x, y, z, b, h, aus=None):
    """Riesen-Handy mit neutraler Banking-App; zum Ereignis fällt das Bild in sich zusammen, dahinter „OFFLINE“"""
    r.box(x - b / 2 - 0.16, x + b / 2 + 0.16, y, y + 0.4, z, z + h, "#2F3546"); s0, s1 = z + 0.18, z + h - 0.18; X0, X1 = x - b / 2, x + b / 2; H = s1 - s0
    rd(r, X0, X1, y - 0.02, s0, s1, "#47506A")
    if aus:
        with r.part(("auf", (x, y, s0 + H * 0.6), f"{aus}+0.12", "s")): kreuz(r, x, y - 0.05, s0 + H * 0.6, b * 0.3)
        with r.part(("auf", (x, y, s0 + H * 0.3), f"{aus}+0.22", "s")): r.text("OFFLINE", x, y - 0.06, s0 + H * 0.3, b * 0.2, WHITE, 0.02, edge=0)
    with r.part(*([("ab", (x, y - 0.1, s0 + H * 0.5), aus)] if aus else [])):
        f = y - 0.08; rd(r, X0, X1, f, s0, s1, "#F5F8FF"); rd(r, X0, X1, f - 0.01, s0 + H * 0.74, s1, BLUE, 0.6); r.text("MEINE BANK", x, f - 0.03, s0 + H * 0.9, b * 0.12, WHITE, 0.02, edge=0); r.text("KONTO", x, f - 0.03, s0 + H * 0.81, b * 0.15, "#CFE0FF", 0.02, edge=0)
        for i, c in enumerate((GREEN, "#FFB03B", "#8E6BE8")): r.disc(x + (i - 1) * b * 0.29, f - 0.02, s0 + H * 0.63, b * 0.105, c, n=26); r.ln((x + (i - 1) * b * 0.29 - b * 0.05, f - 0.04, s0 + H * 0.63), (x + (i - 1) * b * 0.29 + b * 0.05, f - 0.04, s0 + H * 0.63), 2.6, WHITE)
        for i in range(3): Z = s0 + H * (0.48 - 0.09 * i); r.disc(X0 + b * 0.13, f - 0.02, Z, b * 0.05, ["#BFD4F5", "#F9DFC4", "#CDEBDD"][i], n=16, edge=0.5); r.ln((X0 + b * 0.24, f - 0.02, Z), (X0 + b * (0.62 - 0.08 * (i % 2)), f - 0.02, Z), 2.6, "#B8C2D6"); r.ln((X1 - b * 0.24, f - 0.02, Z), (X1 - b * 0.08, f - 0.02, Z), 2.6, GREEN if i % 2 else "#8A93A8")
        r.box(X0 + b * 0.1, X1 - b * 0.1, f - 0.06, f, s0 + H * 0.07, s0 + H * 0.19, GREEN, 0.8); r.text("ÜBERWEISEN", x, f - 0.08, s0 + H * 0.13, b * 0.105, WHITE, 0.02, edge=0)
    r.box(x - b * 0.12, x + b * 0.12, y - 0.13, y - 0.1, s1 - 0.2, s1 - 0.06, "#2F3546", 0.5)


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


# ------------------------------------------------------------------------------------------------ 1 Einstieg: Haus voller Scheine, Riesen-Handy, Weihnachtsbaum, Panda davor
@room("start", top="#78C6F2", bot="#FFF1E2", gnd="#EFF4FB", tile=0, line="#DCE7F4")
def b1(r):
    r.cyl(0, 14, 0, 0.35, 3.6, WHITE, n=56); r.cyl(0, 14, 0.35, 0.6, 3.1, "#DCE6F6", n=56); r.box(-1.1, 1.1, -9, 10, 0.004, 0.03, "#D8434F", 0.6); bankapp(r, 0, 14, 0.6, 4.7, 9.4, "ploetz+0.05")
    fassade(r, -7.6, -3.4, 13, 0, 3, 3, "#FBE3B8", d=3.4, dach="#C9663F", laden="#3F8CF0"); r.box(-5.0, -4.3, 13.6, 14.4, 5.4, 6.9, "#B9603F")
    for i in range(6): r.sph(-7.3 + i * 0.75, 12.8, 5.35, 0.3, WHITE, 0.5, n=12)
    for i in range(7):                                                                   # Scheine steigen aus dem Schornstein
        with r.part(("puff", (0.9 * (-1) ** i, -0.6, 4.2), 2.6, i / 7, (-4.65, 13.7, 7.0), 0.5, 1.1)):
            with r.part(("weg", (-4.65, 13.7, 7.0), FEST, 0.1), ("swing", "y", (0, 0, 0), 26, 0.7, i)): schein(r, 1.35)
    weihnachtsbaum(r, 5.1, 13, 7.6)
    for i, (x, y, c) in enumerate(((4.0, 11.2, RED), (4.9, 10.8, BLUE), (5.9, 11.3, GOLD))): r.cb(x, y, 0, 0.8, 0.7, 0.62 + 0.1 * i, c); r.box(x - 0.08, x + 0.08, y - 0.37, y + 0.36, 0, 0.63 + 0.1 * i, WHITE, 0.6)
    for i in range(18):                                                                  # Menschenmenge vor dem Handy, danach rote Fragezeichen
        q = i % 9; x = (q - 4) * 0.98 + (0.45 if i > 8 else 0); y = 9.6 - 1.2 * (i // 9) - 0.12 * abs(q - 4); c = ["#FF8A3D", "#3F8CF0", GREEN, "#8E6BE8", GOLD, "#F07F9A"][i * 5 % 6]
        with r.part(("auf", (x, y, 0), f"mio{-0.35 + 0.045 * i:+.3f}", "s"), ("swing", "y", (x, y, 0), 4, 0.8, i)):
            peg(r, x, y, 0, c, 1.15); r.box(x + 0.22, x + 0.44, y - 0.5, y - 0.45, 0.75, 1.12, "#2F3546", 0.6)
            with r.part(("auf", (x + 0.33, y - 0.5, 1.0), f"ploetz{0.12 + 0.02 * i:+.2f}", "s")): kreuz(r, x + 0.33, y - 0.55, 1.95, 0.24)
    skyline(r, 34, PASTELL, [9, 13, 8, 12, 11, 9, 13, 10, 12, 8, 13, 10], -25, 4.3, grow=False); w5.schneefall(r, 46, 6.5, (0, 12), 13)
    for x, y, z, k in ((-10, 46, 27, 2.2), (11, 48, 24, 2.3)): r.cloud(x, y, z, k, 0.7, x)
    w4.segel(r, 14, (1.7, 3.7), (0.4, 6.0), 6.4, 1.0)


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


def kaefer(r, k=1.0, c=RED):
    r.sph(0, 0, 0, 0.42 * k, c, 0.8, sx=1.25, n=18); r.sph(0.56 * k, 0, 0.02 * k, 0.23 * k, "#3A2A3C", n=14); r.ln((-0.5 * k, -0.02, 0.34 * k), (0.42 * k, -0.02, 0.3 * k), 1.6)
    for q in (-0.28, 0.02, 0.3): r.path([(q * k, -0.36 * k, -0.1 * k), ((q + 0.05) * k, -0.62 * k, 0.05 * k), ((q + 0.1) * k, -0.72 * k, -0.34 * k)], 2.2, "#3A2A3C")
    [r.sph((0.7) * k, s * 0.12 * k, 0.1 * k, 0.055 * k, "#FFF3B0", n=8) for s in (-1, 1)]; [r.sph(q * k, -0.33 * k, 0.12 * k, 0.075 * k, "#3A2A3C", n=8) for q in (-0.22, 0.14)]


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
    for i, (a, v, h, T, p) in enumerate((((-7.5, 11, 2.0), (6.2, 2.6, 1.4), 1.0, 1.5, 0.35), ((-8, 10, 5.5), (6.4, 3.6, -1.0), 0.8, 1.7, 0.8), ((-6.5, 9, 0.8), (4.6, 3.6, 1.0), 0.5, 1.6, 0.1), ((7.5, 11, 2.4), (-6.2, 2.6, 1.0), 1.0, 1.6, 0.55), ((8, 10, 6.0), (-6.4, 3.6, -1.4), 0.8, 1.5, 0.05), ((6.5, 9, 0.8), (-4.6, 3.6, 1.2), 0.5, 1.7, 0.75), ((-5, 9, 7.6), (3.8, 4.4, -2.6), 0.6, 1.8, 0.5), ((5, 9, 7.8), (-3.8, 4.4, -2.6), 0.6, 1.8, 0.2))):
        with r.part(("ab", (0, Y, 3), "gehoert+0.0"), ("flug", a, v, h, T, p, 0.0)): kaefer(r, 1.15 + 0.15 * (i % 3))
    with r.part(("auf", (0, Y + 1.0, 7.6), "staat-0.3", "z")): fahne_pt(r, 0, Y + 1.0, 9.0, 3.2, 2.1)
    for x0, b, f, c, Y2, d in ((-12.6, 3.9, 4, "#F9D9A8", 13.5, "#C9663F"), (-16.5, 3.8, 5, "#BFD9F2", 15, "#B9573A"), (8.8, 3.9, 4, "#F5C6BC", 13.5, "#C9663F"), (12.9, 3.8, 5, "#FBEFC6", 15, "#B9573A")): fassade(r, x0, x0 + b, Y2, 0, f, 3, c, dach=d)
    r.box(-30, 30, 7.0, 9.4, 0, 0.02, "#B9BFCC", 0.6); [r.box(-30, 30, q, q + 0.08, 0.02, 0.05, "#8791A5", 0) for q in (7.7, 8.7)]
    with r.part(("weg", (-7.4, 0, 0), "gehoert-0.25", 1.6)): tram(r, 13.0, 7.5, 0.03, 0.95)
    for s in (-1, 1): r.cyl(s * 3.7, 11.2, 0, 0.6, 0.42, "#D98A5A", 0.5); r.tree(s * 3.7, 11.2, 2.6, "#4DB884", s); w2.lamp(r, s * 5.4, 10.4, 4.0)
    r.cloud(-9, 44, 25, 2, 0.6, 1); r.cloud(9, 44, 29, 2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 3 App tot: Schein prallt am Handy ab, vier Tage klappen auf
@room("app", top="#F3E3D0", bot="#FFFDF9", gnd="#D9AE7E", tile=1.2, line="#C99A68")
def b3(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#FFF3E2"); r.box(-9, 9, 8.88, 9, 0, 1.0, WHITE); r.box(-3.9, -0.7, 8.8, 9, 2.6, 7.4, WHITE); rd(r, -3.7, -0.9, 8.78, 2.8, 7.2, "#BFE0F3"); r.poly([(-3.4, 8.77, 4.2), (-1.8, 8.77, 7.1), (-1.3, 8.77, 7.1), (-2.9, 8.77, 4.2)], "#E3F3FB", 0); r.ln((-2.3, 8.76, 2.8), (-2.3, 8.76, 7.2), 3, WHITE); r.ln((-3.7, 8.76, 5.0), (-0.9, 8.76, 5.0), 3, WHITE)
    [r.cyl(-2.3 + s * 1.95, 8.65, 2.0, 7.8, 0.24, "#D8604F", n=12, edge=0.5) for s in (-1, 1)]; r.box(-5.4, -1.4, 6.3, 8.2, 0, 1.0, "#5B8FD0"); r.box(-5.4, -1.4, 7.7, 8.3, 1.0, 2.2, "#4A7CBC"); [r.box(q - 0.9, q + 0.9, 6.2, 7.7, 1.0, 1.3, "#78A7E0") for q in (-4.4, -2.45)]
    weihnachtsbaum(r, 4.1, 7.2, 5.6); r.cyl(1.05, 3.6, 0, 0.18, 1.95, WHITE, n=50); r.cyl(1.05, 3.6, 0.18, 0.3, 1.7, "#7FB6E8", n=46); bankapp(r, 1.05, 3.5, 0.3, 2.75, 5.5, "tot-0.12")
    with r.part(("weg", (-1.0, -0.9, -7.5), "keine-0.02", 0.6), ("bogen", (-1.7, -1.2, -0.7), 0.35, "ueber-0.05", 0.62), ("weg", (0.75, 2.6, 3.0), FEST, 0.1)):
        with r.part(("spinab", "y", (0, 0, 0), -330, "keine-0.02")): schein(r, 1.5)
    for i in range(4):
        x, z = 1.05 + (-0.72 if i % 2 == 0 else 0.72), 3.35 - 1.55 * (i // 2)
        with r.part(("auf", (x, 3.0, z), f"tagelang{-0.1 + 0.13 * i:+.2f}", "s")): r.box(x - 0.62, x + 0.62, 2.95, 3.12, z - 0.65, z + 0.65, WHITE); r.box(x - 0.62, x + 0.62, 2.92, 3.13, z + 0.25, z + 0.65, RED); r.text("TAG", x, 2.9, z + 0.44, 0.28, WHITE, 0.02, edge=0); r.text(str(i + 1), x, 2.92, z - 0.2, 0.72, INK, 0.02, edge=0)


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
