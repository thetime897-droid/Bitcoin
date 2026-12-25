"""Story-Orte „Panda investiert Talks: Super-KI“ (7 Stationen) + Bausteine: sup (Superellipsoid), robo (Roboter mit Visier), telefon, usflagge, zug.

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds8.py OUTDIR [--only a,b]
Roter Faden: derselbe Roboter in jedem Ort. Keine Logos, keine Porträts; Schach steht nur als Bild für „klüger“, es zeigt keinen Testwert.
"""
import math
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import worlds as w  # noqa: E402
import worlds2 as w2  # noqa: E402
import worlds4 as w4  # noqa: E402
import worlds5 as w5  # noqa: E402
import worlds6 as w6  # noqa: E402
import worlds7 as w7  # noqa: E402

w.R.clear()
room, INK, TAU, skyline, rd, fassade = w.room, w.INK, w.TAU, w2.skyline, w4.rd, w5.fassade
WHITE, GOLD, RED, GREEN, BLUE, GLAS, PASTELL = w6.WHITE, w6.GOLD, w6.RED, w6.GREEN, w6.BLUE, w6.GLAS, w6.PASTELL
mensch, vorn, rrect, blatt, loft, glatt, platte, schild = w6.mensch, w6.vorn, w6.rrect, w6.blatt, w6.loft, w6.glatt, w7.platte, w7.schild
SCHALE, GRAU, DUNKEL, LICHT = "#F6F8FC", "#AEB8CB", "#1B2233", "#58D3FF"


def sup(r, x, y, z, a, b, c, col, e=0.45, f=0.45, n=40):
    """Superellipsoid: weich gerundeter Kasten (e = senkrecht, f = waagerecht; 1 = Kugel, 0,3 = fast Kasten)"""
    P = lambda v, p: math.copysign(abs(v) ** p, v); V, N, m = [], [], n // 2
    for i in range(m + 1):
        u = -math.pi / 2 + math.pi * i / m; cu, su = math.cos(u), math.sin(u)
        for j in range(n):
            t = TAU * j / n; ct, st = math.cos(t), math.sin(t); V.append((x + a * P(cu, e) * P(ct, f), y + b * P(cu, e) * P(st, f), z + c * P(su, e)))
            q = np.array((P(cu, 2 - e) * P(ct, 2 - f) / a, P(cu, 2 - e) * P(st, 2 - f) / b, P(su, 2 - e) / c)); N.append(tuple(q / max(1e-9, np.linalg.norm(q))))
    glatt(r, V, N, [t for i in range(m) for j in range(n) for t in ((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))], col)


def kopf(r, x, y, z, k, blick=(0, 0), an=None, art="offen", auf=None):
    """Roboterkopf (Mitte x, y, z; Breite 1,24 k): Schale, Visier, leuchtende Augen, Ohrscheiben, Antenne"""
    r.cyl(x, y + 0.04 * k, z + 0.44 * k, z + 0.68 * k, 0.028 * k, GRAU, n=14, edge=0); r.sph(x, y + 0.04 * k, z + 0.73 * k, 0.07 * k, LICHT, n=20)
    for s in (-1, 1): r.cyl(y, z, *sorted((x + s * 0.54 * k, x + s * 0.70 * k)), 0.19 * k, GRAU, axis="x", n=32, edge=0); r.cyl(y, z, *sorted((x + s * 0.70 * k, x + s * 0.735 * k)), 0.12 * k, LICHT, axis="x", n=28, edge=0)
    sup(r, x, y, z, 0.62 * k, 0.50 * k, 0.48 * k, SCHALE, 0.55, 0.55, 56); sup(r, x, y - 0.12 * k, z - 0.01 * k, 0.50 * k, 0.44 * k, 0.345 * k, DUNKEL, 0.42, 0.42, 56)
    f = y - 0.568 * k; ops = [("an", an)] if an else [("auge", (x, y - 0.568 * k, z + 0.03 * k), auf)] if auf else []
    with r.part(*ops, ("blinkzu", (x, f, z), 3.1, 1.6 if auf else x)):
        for s in (-1, 1):
            X, Z = x + (s * 0.205 + blick[0]) * k, z + (0.03 + blick[1]) * k
            if art == "froh": r.path([(X + 0.10 * k * math.cos(math.pi * i / 10), f, Z - 0.03 * k + 0.09 * k * math.sin(math.pi * i / 10)) for i in range(11)], 3.0 * k, LICHT)
            else: blatt(r, f, rrect(X, Z, 0.155 * k, (0.24 if art == "offen" else 0.15) * k, 0.07 * k), "#2C7FB3"); blatt(r, f - 0.004 * k, rrect(X, Z, 0.125 * k, (0.21 if art == "offen" else 0.12) * k, 0.06 * k), LICHT); blatt(r, f - 0.008 * k, rrect(X - 0.022 * k, Z + 0.045 * k, 0.04 * k, 0.05 * k, 0.018 * k), WHITE)
        r.path([(x + (blick[0] + 0.075 * q) * k, f, z - (0.165 + 0.02 * (1 - q * q)) * k) for q in (-1, -0.5, 0, 0.5, 1)], 1.5 * k, LICHT)
    if k < 3: r.path([(x - 0.30 * k, y - 0.452 * k, z + 0.31 * k), (x - 0.08 * k, y - 0.452 * k, z + 0.335 * k)], 1.4 * k, "#5D6B8A")          # Spiegelung im Visier


def hand(r, x, y, z, k, s=1): sup(r, x, y, z, 0.115 * k, 0.095 * k, 0.115 * k, DUNKEL, 0.7, 0.7, 24); [r.sph(x + (q - 1) * 0.075 * k, y - 0.07 * k, z - 0.10 * k, 0.045 * k, SCHALE, sz=1.5, n=12) for q in range(3)]


def robo(r, x, y, z=0.0, k=1.0, l=(0.62, -0.15, 0.95), rr=(-0.62, -0.15, 0.95), blick=(0, 0), beine=True, art="offen", brust=None, schritt=0.0):
    """Ganzer Roboter, Höhe rund 2,75 k; l/rr = Handziel (dx, dy, z) in k"""
    H = lambda v: z + v * k
    if beine:
        for s in (-1, 1): d = s * schritt * k; X = x + s * 0.20 * k; loft(r, [(H(0.12), 0.115 * k, 0.12 * k, X, y - d), (H(0.45), 0.105 * k, 0.11 * k, X, y - d * 0.5), (H(0.82), 0.13 * k, 0.13 * k, X, y)], GRAU, 24); sup(r, X, y - 0.06 * k - d, H(0.10), 0.165 * k, 0.25 * k, 0.10 * k, SCHALE, 0.6, 0.6, 28)
    sup(r, x, y, H(1.22), 0.43 * k, 0.31 * k, 0.46 * k, SCHALE, 0.62, 0.62, 48); r.torus(x, y, H(0.90), 0.325 * k, 0.035 * k, GRAU, axis="z", n=44, m=10)
    f = y - 0.318 * k; r.cyl(x, H(1.30), f, f + 0.06 * k, 0.125 * k, DUNKEL, axis="y", n=36, edge=0); r.disc(x, f - 0.01 * k, H(1.30), 0.092 * k, LICHT, n=32, edge=0)
    if brust: r.text(brust, x, f - 0.02 * k, H(1.30), 0.13 * k, DUNKEL, 0.005, edge=0)
    r.cyl(x, y, H(1.64), H(1.80), 0.12 * k, GRAU, n=24, edge=0)
    for s, h in ((1, l), (-1, rr)):
        S = np.array((x + s * 0.43 * k, y, H(1.45))); T = np.array((x + h[0] * k, y + h[1] * k, H(h[2]))); M = (S + T) / 2 + np.array((s * 0.13 * k, 0.03 * k, -0.13 * k)); r.sph(*S, 0.125 * k, GRAU, n=20); r.pipe([tuple(S), tuple(M)], 0.07 * k, SCHALE, n=18); r.sph(*M, 0.085 * k, GRAU, n=18); r.pipe([tuple(M), tuple(T)], 0.065 * k, SCHALE, n=18); hand(r, *T, k)
    kopf(r, x, y - 0.02 * k, H(2.22), k, blick, None, art)


def usflagge(r, x, y, z, b, h):
    r.cyl(x, y, 0, z + h + 0.3, 0.07, "#C9CEDB", n=12, edge=0); r.sph(x, y, z + h + 0.38, 0.13, GOLD, n=14); n = 16; Y = lambda u: y + 0.13 * math.sin(u * 7.0)
    for j in range(13):
        for i in range(n): u, v = i / n, (i + 1) / n; r.poly([(x + b * u, Y(u), z + h * (12 - j) / 13), (x + b * v, Y(v), z + h * (12 - j) / 13), (x + b * v, Y(v), z + h * (13 - j) / 13), (x + b * u, Y(u), z + h * (13 - j) / 13)], [RED, WHITE][j % 2], 0)
    for i in range(7): u, v = 0.4 * i / 7, 0.4 * (i + 1) / 7; r.poly([(x + b * u, Y(u) - 0.012, z + h * 6 / 13), (x + b * v, Y(v) - 0.012, z + h * 6 / 13), (x + b * v, Y(v) - 0.012, z + h), (x + b * u, Y(u) - 0.012, z + h)], "#2C4A86", 0)
    for j in range(4):
        for i in range(5): u = 0.045 + 0.077 * i; r.disc(x + b * u, Y(u) - 0.03, z + h * (0.53 + 0.125 * j), 0.028 * h, WHITE, n=8, edge=0)


def telefon(r, x, y, z, b, h):
    """Smartphone ohne Logo → (X, Z, Vorderseite)"""
    C = z + h / 2; sup(r, x, y + 0.09 * b, C, b / 2, 0.055 * b, h / 2, "#A8A39B", 0.12, 0.3, 64); f = y + 0.03 * b; blatt(r, f, rrect(x, C, b * 0.975, h * 0.987, 0.13 * b, 12), "#0B0C10"); blatt(r, f - 0.01, rrect(x, C, b * 0.93, h * 0.963, 0.11 * b, 12), "#FFFFFF"); blatt(r, f - 0.02, rrect(x, z + 0.955 * h, 0.26 * b, 0.06 * b, 0.03 * b), "#0B0C10")
    return (lambda u: x - b / 2 + u * b), (lambda v: z + v * h), f - 0.03


# ------------------------------------------------------------------------------------------------ 1 Einstieg: riesiger Roboter schaut über die Stadt, Augen gehen an
@room("start", top="#78C6F2", bot="#FFF1E2", gnd="#E9EDF6", tile=2.2, line="#D3DAE8")
def d1(r):
    k = 7.0; y = 21.0
    with r.part(("dreh", "x", (0, y, 7.5), 7, "super-0.10", 0.45), ("dreh", "y", (0, y, 7.5), -5, "super-0.05", 0.6), ("dreh", "y", (0, y, 7.5), 9, "erreicht+0.1", 0.9), ("bob", (0, 0, 0.12), 0.45, 0)):
        kopf(r, 0, y, 11.3, k, (0, -0.02), None, "offen", 0.07)
    r.cyl(0, y, 6.4, 8.6, 0.9, GRAU, n=30, edge=0); sup(r, 0, y + 0.6, 5.6, 4.6, 2.2, 2.4, SCHALE, 0.7, 0.7, 56)
    for s in (-1, 1):                                                                     # Hände greifen über die Dachkante
        with r.part(("weg", (0, 0, 5.0), -9.0, 0.01), ("weg", (0, -1.2, -1.9), f"super{-0.10 + 0.34 * (s > 0):+.2f}", 0.20)):
            X = s * 5.0; r.pipe([(X + s * 0.8, y - 0.5, 1.2), (X, y - 2.4, 3.6)], 0.70, SCHALE, n=26); sup(r, X, y - 3.2, 4.0, 1.25, 0.8, 0.62, SCHALE, 0.7, 0.7, 36); [(sup(r, X + (q - 1.5) * 0.66, y - 4.15, 3.75, 0.25, 0.34, 0.50, GRAU, 0.85, 0.85, 24), sup(r, X + (q - 1.5) * 0.66, y - 4.45, 3.15, 0.23, 0.26, 0.42, SCHALE, 0.85, 0.85, 24)) for q in range(4)]
    for x0, x1, fl, c, d, l in ((-9.4, -5.9, 5, "#FBE3B8", "#C9663F", "#3F8CF0"), (-5.7, -2.3, 3, "#F5C6BC", "#8C5A4A", "#35B98A"), (-2.1, 2.1, 2, "#FFF4DE", "#B4553F", "#E8773C"), (2.3, 5.7, 3, "#CFE3F7", "#6B7DA3", "#E2574C"), (5.9, 9.4, 5, "#DDEBC9", "#7C9A62", "#F2B632")): fassade(r, x0, x1, 15.2, 0, fl, 3, c, d=2.6, dach=d, laden=l)
    for i, (x, yy) in enumerate(((-2.9, 9.4), (-1.4, 10.4), (0.2, 9.2), (1.7, 10.2), (3.1, 9.0), (4.2, 10.6))): mensch(r, x, yy, 0, i + 1, 1.15, 180 if i % 2 else 160, handy=False)
    for s in (-1, 1): r.tree(s * 6.0, 11.6, 3.2, "#5CC08A", s); r.cyl(s * 4.6, 12.4, 0, 3.6, 0.07, "#4A5470", n=12, edge=0); r.sph(s * 4.6, 12.4, 3.8, 0.27, "#FFE9A8", n=18)
    skyline(r, 42, PASTELL, [9, 13, 8, 12, 11, 9, 13, 10, 12, 8, 13, 10], -25, 4.3, grow=False); r.cloud(-10, 48, 27, 2.2, 0.7, 1); r.cloud(11, 50, 24, 2.3, 0.7, 2)


# ------------------------------------------------------------------------------------------------ 2 Schach: Roboter zieht, der König fällt
def figur(r, x, y, z, k, art, c):
    if art == "turm": R = [(0, .30), (.10, .30), (.16, .22), (.55, .17), (.62, .24), (.86, .24)]
    elif art == "bauer": R = [(0, .26), (.08, .26), (.15, .17), (.42, .10), (.47, .17), (.50, .10)]
    else: R = [(0, .32), (.10, .32), (.17, .23), (.75, .13), (.84, .24), (.90, .15), (1.16, .23), (1.22, .20)]
    loft(r, [(z + a * k, 0.001 + b * k, 0.001 + b * k, x, y) for a, b in [(0, 0)] + R + [(R[-1][0] + 0.005, 0)]], c, 30)
    if art == "bauer": r.sph(x, y, z + 0.62 * k, 0.17 * k, c, n=22)
    if art == "koenig": r.box(x - 0.04 * k, x + 0.04 * k, y - 0.04 * k, y + 0.04 * k, z + 1.2 * k, z + 1.52 * k, c, 0.4); r.box(x - 0.13 * k, x + 0.13 * k, y - 0.04 * k, y + 0.04 * k, z + 1.33 * k, z + 1.42 * k, c, 0.4)
    if art == "dame": [r.sph(x + 0.2 * k * math.cos(TAU * i / 7), y + 0.2 * k * math.sin(TAU * i / 7), z + 1.24 * k, 0.05 * k, c, n=12) for i in range(7)]; r.sph(x, y, z + 1.3 * k, 0.09 * k, c, n=14)


@room("schach", top="#BFD9F2", bot="#FFFBF4", gnd="#E9DDCB", tile=1.8, line="#D9C9B2", dunst=0)
def d2(r):
    X, Y, Z, q = 1.1, 6.6, 1.95, 0.62; H, D = "#F7EEDC", "#5A6E9C"
    robo(r, X, Y + 3.3, 0.55, 2.35, l=(0.62, -0.75, 0.98), rr=(-0.36, -1.02, 1.02), blick=(-0.02, -0.07)); r.box(X - 2.9, X + 2.9, Y - 2.0, Y + 2.0, Z - 0.34, Z - 0.12, "#A8703F"); [r.box(X + a - 0.16, X + a + 0.16, Y + b - 0.16, Y + b + 0.16, 0, Z - 0.34, "#8C5A34") for a in (-2.6, 2.6) for b in (-1.7, 1.7)]
    r.box(X - 4 * q - 0.12, X + 4 * q + 0.12, Y - 3 * q - 0.1, Y + 3 * q + 0.1, Z - 0.12, Z - 0.01, "#3E4C70")
    for i in range(8):
        for j in range(6): a, b = X + (i - 4) * q, Y + (j - 3) * q; r.poly([(a, b, Z), (a + q, b, Z), (a + q, b + q, Z), (a, b + q, Z)], [H, D][(i + j) % 2], 0)
    F = lambda i, j: (X + (i - 3.5) * q, Y + (j - 2.5) * q, Z)
    for i, j, a, c in ((1, 0, "bauer", H), (2, 1, "bauer", H), (7, 0, "turm", H), (0, 1, "turm", H), (6, 1, "bauer", H), (6, 4, "bauer", DUNKEL), (1, 4, "bauer", DUNKEL), (7, 5, "turm", DUNKEL), (0, 5, "turm", DUNKEL), (5, 5, "koenig", DUNKEL), (3, 4, "bauer", DUNKEL)): figur(r, *F(i, j), 1.05 if a != "bauer" else 0.95, a, c)
    x, y, z = F(4, 1)
    with r.part(("kipp", "y", (x + 0.36, y, z + 0.02), -88, "klueger+0.04", 5)): figur(r, x, y, z, 1.3, "koenig", "#FFFDF6"); r.torus(x, y, z + 0.2, 0.30, 0.035, GOLD, axis="z", n=28, m=8)
    x2, y2, z2 = F(3, 1)
    with r.part(("weg", (0, -2.0 * q, 0), "klueger-0.35", 0.42), ("hinher", (0, 0, 0.5), "klueger-0.42", 0.2, "klueger-0.12", 0.18)): figur(r, x2, y2 + 2.0 * q, z2, 1.25, "dame", "#24427E"); r.torus(x2, y2 + 2.0 * q, z2 + 0.2, 0.29, 0.035, LICHT, axis="z", n=28, m=8)
    for x in (-5.4, 5.9): r.box(x - 1.5, x + 1.5, 13.5, 14.3, 0, 7.6, "#C9986A"); [r.box(x - 1.35 + 0.32 * i, x - 1.09 + 0.32 * i, 13.35, 13.6, 0.4 + 1.8 * j, 1.5 + 1.8 * j + 0.12 * ((i * 5 + j) % 3), [BLUE, RED, GOLD, GREEN, "#8FB6E8", "#F5C6BC"][(i * 3 + j) % 6], 0.5) for j in range(4) for i in range(8)]
    rd(r, -26, 26, 14.4, 0, 26, "#F4EADB", 0); r.box(-26, 26, 14.2, 14.4, 0, 0.35, WHITE, 0); r.box(-2.6, 3.6, 14.1, 14.3, 5.2, 11.6, "#FFFFFF"); rd(r, -2.4, 3.4, 14.05, 5.4, 11.4, "#A9D6F2"); r.ln((0.5, 14.0, 5.4), (0.5, 14.0, 11.4), 3, WHITE); r.ln((-2.4, 14.0, 8.4), (3.4, 14.0, 8.4), 3, WHITE)
    for i, (x, g) in enumerate(((4.35, -30), (5.25, -40))): mensch(r, x, 7.4 + 0.8 * i, 0, i + 3, 1.55, g, handy=False)


# ------------------------------------------------------------------------------------------------ 3 Beitrag: Kalender 23., das Telefon mit dem Beitrag, Warnlicht
@room("post", top="#8CCBF2", bot="#FFF7EC", gnd="#EFF4FB", tile=0, line="#DCE7F4", dunst=0.32)
def d3(r):
    x, y, b, h = 1.15, 6.0, 3.9, 7.5
    with r.part(("swing", "y", (x, y, 0), 0.6, 0.35, 0), ("weg", (-0.25, -0.9, 0), "wichtiges-0.35", 0.8)):
        X, Z, f = telefon(r, x, y, 0.15, b, h); T = lambda t, u, v, g, c, a="LEFT": r.text(t, X(u), f - 0.02, Z(v), g * b, c, 0.006, edge=0, align=a)
        with r.part(("auf", (X(0.17), f, Z(0.855)), "sam-0.08", "s")): r.cyl(X(0.17), Z(0.855), f - 0.02, f, 0.085 * b, DUNKEL, axis="y", n=36, edge=0); r.text("SA", X(0.17), f - 0.04, Z(0.855), 0.075 * b, WHITE, 0.006, edge=0)
        with r.part(("auf", (X(0.45), f, Z(0.855)), "sam+0.10", "s")): T("Sam Altman", 0.29, 0.872, 0.074, INK); T("23. Dezember 2026", 0.29, 0.834, 0.05, "#7A8296")
        with r.part(("auf", (x, f, Z(0.68)), "geschr-0.55", "s")): T("This is an", 0.08, 0.762, 0.118, INK)
        with r.part(("auf", (x, f, Z(0.68)), "geschr-0.40", "s")): T("urgent moment", 0.08, 0.696, 0.118, RED); r.ln((X(0.08), f - 0.03, Z(0.664)), (X(0.92), f - 0.03, Z(0.664)), 2.8, RED)
        with r.part(("auf", (x, f, Z(0.62)), "geschr-0.25", "s")): T("for AI.", 0.08, 0.626, 0.118, INK)
        blatt(r, f - 0.01, rrect(x, Z(0.445), 0.83 * b, 0.27 * h, 0.05 * b), "#DDEBFA")
        with r.part(("auf", (x, f, Z(0.36)), "wichtiges-0.15", "s"), ("bob", (0, 0, 0.05), 0.8, 0)): kopf(r, x, f - 0.42, Z(0.44), 1.75, (0, 0), None, "eng")
        [rd(r, X(0.09), X(u), f - 0.02, Z(v) - 0.04, Z(v) + 0.04, "#D3D9E6", 0) for u, v in ((0.88, 0.265), (0.70, 0.235))]
        for i, u in enumerate((0.16, 0.39, 0.62, 0.85)): r.torus(X(u), f - 0.02, Z(0.16), 0.034 * b, 0.007 * b, "#8A93A8", n=24, m=8); rd(r, X(u) + 0.055 * b, X(u) + 0.10 * b, f - 0.02, Z(0.16) - 0.012 * b, Z(0.16) + 0.012 * b, "#C3CADA", 0) if u < 0.8 else None
    with r.part(("weg", (-0.25, -0.9, 0), "wichtiges-0.35", 0.8), ("auf", (x, y, h + 0.2), "dringend-0.10", "s")):                         # Warnlicht auf dem Telefon
        r.cyl(x, y + 0.35, h + 0.12, h + 0.42, 0.62, "#4A5470", n=36, edge=0); loft(r, [(h + 0.42, 0.52, 0.52, x, y + 0.35), (h + 1.0, 0.50, 0.50, x, y + 0.35), (h + 1.28, 0.36, 0.36, x, y + 0.35), (h + 1.40, 0.01, 0.01, x, y + 0.35)], "#F0404E", 36); r.sph(x - 0.17, y - 0.12, h + 0.95, 0.10, "#FFC9CC", sz=1.7, n=14)
        for i in range(5): a = math.radians(24 + 33 * i); r.pipe([(x + 1.0 * math.cos(a), y + 0.3, h + 0.75 + 1.0 * math.sin(a)), (x + 1.55 * math.cos(a), y + 0.3, h + 0.75 + 1.55 * math.sin(a))], 0.07, "#F0404E", n=12)
    cx, cy, cz = -2.35, 8.6, 4.6                                                          # Kalender: noch ein Tag bis Heiligabend
    with r.part(("swing", "y", (cx, cy, cz + 2.7), 1.8, 0.5, 1)):
        sup(r, cx, cy + 0.12, cz + 1.25, 1.35, 0.12, 1.45, WHITE, 0.12, 0.3, 40); r.box(cx - 1.35, cx + 1.35, cy - 0.04, cy + 0.26, cz + 1.95, cz + 2.7, RED, 0.6); r.text("DEZEMBER", cx, cy - 0.07, cz + 2.3, 0.42, WHITE, 0.02, edge=0); r.text("23", cx, cy - 0.04, cz + 0.95, 1.55, INK, 0.02, edge=0)
    r.pipe([(cx, cy + 0.2, 0), (cx, cy + 0.2, cz)], 0.09, "#6B7288"); w6.weihnachtsbaum(r, 5.2, 10.6, 5.4); w6.weihnachtsbaum(r, -5.6, 13.5, 6.2)
    fassade(r, -9.5, -4.2, 18, 0, 4, 3, "#FBE3B8", d=3, dach="#C9663F", laden="#3F8CF0"); fassade(r, 4.4, 9.8, 18, 0, 4, 3, "#CFE3F7", d=3, dach="#6B7DA3", laden="#E2574C"); skyline(r, 42, PASTELL, [9, 12, 8, 11, 10, 9, 12, 9, 11, 8, 12, 10], -25, 4.3, grow=False); w5.schneefall(r, 9, 6.5, (9, 14), 13); r.cloud(-8, 46, 25, 2.1, 0.7, 1); r.cloud(10, 46, 22, 2.0, 0.7, 2)


# ------------------------------------------------------------------------------------------------ 4 Bremse: der KI-Zug kommt auf uns zu und bremst, Panda zieht den Hebel
@room("bremse", top="#86C9F2", bot="#FFF9EE", gnd="#DCE8CE", tile=0, line="#C9DAB8", dunst=0.32)
def d4(r):
    X = 1.2; r.poly([(X - 2.5, -9, 0.02), (X + 2.5, -9, 0.02), (X + 2.5, 80, 0.02), (X - 2.5, 80, 0.02)], "#CFC8BC", 0)
    for i in range(46): r.box(X - 2.0, X + 2.0, -7 + 1.35 * i, -6.55 + 1.35 * i, 0.03, 0.16, "#8C6B4F", 0.5)
    for s in (-1, 1): r.box(X + s * 1.35 - 0.07, X + s * 1.35 + 0.07, -9, 75, 0.16, 0.34, "#7E8798", 0.6); r.box(X + s * 1.35 - 0.10, X + s * 1.35 + 0.10, -9, 75, 0.33, 0.37, "#D5DBE6", 0)
    y = 7.6
    with r.part(("weg", (0, 30, 0), -9.0, 0.01), ("weg", (0, -30, 0), "firma-0.55", 2.95)):
        S = [(-0.1, 0.55, 0.45, 1.35), (0.35, 1.05, 0.95, 1.55), (1.1, 1.5, 1.42, 1.85), (2.2, 1.78, 1.75, 2.12), (3.8, 1.9, 1.95, 2.3), (22.0, 1.9, 1.95, 2.3)]; n = 48; V, N = [], []       # Nase läuft rund zu (y, halbe Breite, halbe Höhe, Mitte)
        P = lambda v, p: math.copysign(abs(v) ** p, v)
        for j, (d, a, h, m) in enumerate(S):
            u, v = S[max(0, j - 1)], S[min(len(S) - 1, j + 1)]; st = (v[1] - u[1]) / max(1e-6, v[0] - u[0])
            for i in range(n): t = TAU * i / n; c, s_ = math.cos(t), math.sin(t); V.append((X + a * P(c, 0.6), y + d, m + h * P(s_, 0.6))); l = math.sqrt(1 + st * st); N.append((P(c, 1.4) / l, -st / l, P(s_, 1.4) / l))
        glatt(r, V, N, [t for j in range(len(S) - 1) for i in range(n) for t in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n), (j * n + i, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))], SCHALE)
        sup(r, X, y + 0.1, 1.35, 0.62, 0.35, 0.5, SCHALE, 0.7, 0.7, 40); sup(r, X, y + 1.35, 2.72, 1.18, 0.95, 0.66, DUNKEL, 0.5, 0.6, 48)
        for s in (-1, 1): blatt(r, y + 0.36, rrect(X + s * 0.42, 2.72, 0.30, 0.46, 0.13), LICHT); blatt(r, y + 0.35, rrect(X + s * 0.42 - 0.05, 2.82, 0.08, 0.10, 0.04), WHITE); sup(r, X + s * 0.98, y + 0.62, 1.25, 0.24, 0.16, 0.15, "#FFF3C4", 0.7, 0.7, 24)
        r.box(X - 1.3, X + 1.3, y + 2.6, y + 2.8, 4.25, 4.95, BLUE); r.text("KI-MODELLE", X, y + 2.57, 4.6, 0.46, WHITE, 0.02, edge=0)
        for s in (-1, 1):
            for i in range(26):
                g = random.Random(i + 40 * s); v = (s * g.uniform(0.5, 1.6), -g.uniform(0.6, 2.0), g.uniform(0.5, 1.6))
                with r.part(("strom", (X + s * 1.4, y + 1.0, 0.4), v, 0.12, 0.32 + 0.1 * g.random(), g.random(), "modelle-0.4", "gebremst+0.35")): r.sph(0, 0, 0, g.uniform(0.05, 0.12), ["#FFC93C", "#FF9F2E", "#FFF1B0"][i % 3], n=8)
    hx, hy = -0.32, 2.3; r.box(hx - 0.36, hx + 0.36, hy - 0.3, hy + 0.3, 0, 0.72, "#4A5470"); r.box(hx - 0.42, hx + 0.42, hy - 0.36, hy + 0.36, 0.72, 0.84, "#6B7898")                    # Bremshebel
    with r.part(("dreh", "y", (hx, hy, 0.8), -6, "deutlich-0.62", 0.22), ("dreh", "y", (hx, hy, 0.8), 29, "deutlich-0.36", 0.5), ("tilt", "y", (hx, hy, 0.8), 20)): r.pipe([(hx, hy, 0.8), (hx, hy, 2.35)], 0.065, "#C9CEDB", n=16); r.sph(hx, hy, 2.45, 0.19, RED, n=22)
    sx, sy = 4.35, 7.8; r.pipe([(sx, sy, 0), (sx, sy, 5.0)], 0.10, "#4A5470", n=16); sup(r, sx, sy - 0.05, 5.7, 0.55, 0.28, 1.0, DUNKEL, 0.35, 0.35, 36)                              # Signal springt auf Rot
    for z, c, ev in ((6.15, "#F0404E", "deutlich-0.2"), (5.25, "#3EDC8C", None)):
        r.cyl(sx, z, sy - 0.40, sy - 0.30, 0.31, "#3B4560", axis="y", n=30, edge=0)
        with r.part(("an", ev) if ev else ("an", -9.0, "deutlich-0.2")): r.disc(sx, sy - 0.42, z, 0.27, c, n=30, edge=0)
    for i, (x, yy, h) in enumerate(((-4.8, 9, 4.0), (-6.4, 14, 4.6), (-4.4, 19, 4.4), (6.2, 13, 4.4), (7.4, 19, 4.8), (-8, 24, 5))): r.tree(x, yy, h, ["#5CC08A", "#4DB884"][i % 2], i)
    skyline(r, 60, PASTELL, [9, 14, 10, 13, 12, 9, 15, 10, 12, 9, 14, 11], -26, 4.6, grow=False); r.cloud(-9, 50, 27, 2.2, 0.6, 1); r.cloud(9, 50, 31, 2.2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 5 Behörde: Kapitol, Roboter wächst bis an die Grenze, ein Mensch hält den Hebel
@room("behoerde", top="#8CC7F0", bot="#FAFDFF", gnd="#D3EAC6", tile=0, line="#BEDCAE", dunst=0.28)
def d5(r):
    w5.kapitol(r, 0, 26, 0, 1.12); r.poly([(-3.4, -9, 0.02), (4.6, -9, 0.02), (3.2, 23, 0.02), (-2.0, 23, 0.02)], "#F1EBDD", 0); usflagge(r, -4.7, 13.5, 5.6, 2.6, 1.55); usflagge(r, 4.2, 14.5, 6.0, 2.6, 1.55)
    x, y, z = 1.35, 7.4, 6.55
    r.cyl(x, y, 0, 0.18, 1.55, WHITE, n=48); r.cyl(x, y, 0.18, 0.30, 1.35, "#DCE6F6", n=48)
    with r.part(("blas", (x, y, 0.3), 0.55, 1.0, "neue-0.2", 1.75), ("hinher", (0, 0, -0.10), "grenzen+0.02", 0.12, "grenzen+0.2", 0.3)): robo(r, x, y, 0.3, 2.13, l=(0.66, -0.1, 0.85), rr=(-0.66, -0.1, 0.85), blick=(0, 0.05), art="eng")
    for s in (-1, 1): r.box(x + s * 2.15 - 0.13, x + s * 2.15 + 0.13, y - 0.13, y + 0.13, 0, z + 0.7, "#4A5470", 0.6)
    with r.part(("auf", (x, y, z), "grenzen-0.3", "f", 0.36, 2.2)):
        r.box(x - 2.45, x + 2.45, y - 0.28, y + 0.28, z, z + 0.75, WHITE); [platte(r, [(x - 2.45 + 0.7 * i, z + 0.02), (x - 2.10 + 0.7 * i, z + 0.02), (x - 1.92 + 0.7 * i, z + 0.73), (x - 2.27 + 0.7 * i, z + 0.73)], y - 0.31, y - 0.29, RED, 0) for i in (0, 6)]; r.text("GRENZE", x, y - 0.33, z + 0.36, 0.62, INK, 0.02, edge=0)
    r.box(3.35, 3.55, y - 0.2, y, 0.0, 6.2, WHITE, 0.6); [r.ln((3.35, y - 0.22, 0.5 * i), (3.35 + (0.2 if i % 2 == 0 else 0.12), y - 0.22, 0.5 * i), 1.6, INK) for i in range(1, 12)]
    with r.part(("auf", (-3.05, 9.4, 0), "neue-0.05", "z")): schild(r, -3.05, 9.4, 4.75, 3.0, 1.25, "KI-BEHÖRDE", 0.50, "#2C4A86", WHITE, 0)
    cx, cy = 3.05, 3.7                                                                    # Schaltpult: der Mensch hat die Hand am Hebel
    with r.part(("auf", (cx, cy, 0), "menschen-0.45", "z")):
        sup(r, cx, cy, 0.55, 0.62, 0.36, 0.55, "#4A5470", 0.25, 0.3, 32); r.box(cx - 0.6, cx + 0.6, cy - 0.35, cy + 0.35, 1.1, 1.18, "#7F93C9", 0.6); [r.sph(cx + q, cy - 0.2, 1.2, 0.07, c, n=12) for q, c in ((-0.42, GREEN), (-0.22, GOLD))]; mensch(r, cx + 0.05, cy + 0.85, 0.0, 6, 1.42, 6, handy=False)
        with r.part(("dreh", "y", (cx + 0.25, cy - 0.05, 1.18), -44, "kontrolle-0.1", 0.5), ("tilt", "y", (cx + 0.25, cy - 0.05, 1.18), 24)): r.pipe([(cx + 0.25, cy - 0.05, 1.18), (cx + 0.25, cy - 0.05, 1.85)], 0.04, "#DCE3EE", n=12); r.sph(cx + 0.25, cy - 0.05, 1.93, 0.12, RED, n=18)
    for s in (-1, 1): [r.tree(s * (6.4 + 0.7 * (i % 2)), 12 + i * 3.6, 3.9 + 0.3 * i, "#5CC08A", i) for i in range(3)]
    r.cloud(-9, 46, 25, 2, 0.6, 1); r.cloud(9, 46, 29, 2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 6 2027: Treppe, der Roboter überholt den Forscher
@room("treppe", top="#8FC8F2", bot="#FFF9F0", gnd="#E8EEF8", tile=2.0, line="#D0DAEA", dunst=0.12)
def d6(r):
    n, s0, st, y = 8, -3.5, 1.06, 7.0
    for i in range(n): x = s0 + st * i; r.box(x, x + st if i < n - 1 else x + 1.9, y - 1.5, y + 1.7, 0, 0.62 * (i + 1), ["#FBFCFF", "#EEF3FB"][i % 2], 0.8); r.box(x - 0.03, x + st, y - 1.56, y - 1.5, 0.62 * (i + 1) - 0.1, 0.62 * (i + 1) + 0.02, BLUE, 0) if i < n - 1 else None
    top = 0.62 * n
    for i, c in enumerate("2027"):
        with r.part(("auf", (-3.0 + 2.05 * i, 11.2, 10.5), f"jahr27{-0.12 + 0.2 * i:+.2f}", "f", 0.4, 2.6)): r.text(c, -3.0 + 2.05 * i, 11.2, 10.5, 3.9, [BLUE, BLUE, BLUE, RED][i], 0.30, edge=0.8)
    r.box(-4.3, 4.5, 11.1, 11.8, 8.6, 8.8, "#5B6FA8"); [r.box(q - 0.12, q + 0.12, 11.3, 11.6, 0, 8.6, "#5B6FA8") for q in (-3.9, 4.1)]
    old = w6.JACKE[:]; w6.JACKE[:] = ["#FDFEFF"] * 8                                       # Laborkittel
    for i, (stufe, d) in enumerate(((3, 0.75), (2, -0.55))):
        a = s0 + st * (stufe + 0.5); hop = [("weg", (st, 0, 0.62), f"besten{-0.9 + 0.35 * i:+.2f}", 0.5)] if i == 0 else [("bob", (0, 0, 0.02), 1.3, i)]
        with r.part(*hop): mensch(r, a, y + d, 0.62 * (stufe + 1), i + 1, 1.25, -26, handy=False, schal=False); r.box(a - 0.10, a + 0.32, y + d - 0.30, y + d - 0.26, 0.62 * (stufe + 1) + 1.0, 0.62 * (stufe + 1) + 1.5, "#C98B52", 0.5); rd(r, a - 0.07, a + 0.29, y + d - 0.31, 0.62 * (stufe + 1) + 1.03, 0.62 * (stufe + 1) + 1.45, WHITE, 0.4)
    w6.JACKE[:] = old
    a = s0 + st * 0.5; T = ["forscher+0.55", "wahrsch+0.05"] + [f"dann{-0.10 + 0.6 * i:+.2f}" for i in range(4)]; W = [("weg", (st, 0, 0.62), e, 0.26) for e in T] + [("hinher", (0, 0, 0.20), e, 0.13, e + "+0.13", 0.13) for e in T]      # sechs Hüpfer, der letzte bei „übertrifft“
    with r.part(*W): robo(r, a, y - 0.35, 0.62, 1.35, l=(0.62, -0.38, 1.35), rr=(-0.58, 0.1, 1.0), blick=(0.03, 0.02), art="froh", schritt=0.12)
    bx = 4.1; r.box(bx - 0.2, bx + 0.2, y - 1.75, y - 1.35, 0, 1.5, "#4A5470")                                # Schranke bleibt offen: niemand bremst
    with r.part(("dreh", "y", (bx, y - 1.62, 1.35), 8, "niemand-0.1", 0.5), ("tilt", "y", (bx, y - 1.62, 1.35), 68)): [r.box(bx - 0.62 * (i + 1), bx - 0.62 * i, y - 1.72, y - 1.56, 1.24, 1.46, [RED, WHITE][i % 2], 0.5) for i in range(5)]
    skyline(r, 34, PASTELL, [7, 10, 8, 11, 9, 7, 11, 8, 10, 7, 11, 9], -25, 4.3, grow=False); [r.tree(q, 13.5, 3.6, "#5CC08A", q) for q in (-6.4, 6.6)]; r.cloud(-9, 42, 25, 2.1, 0.7, 1); r.cloud(9, 42, 27, 2.1, 0.7, 2)


# ------------------------------------------------------------------------------------------------ 7 Schluss: der Roboter steht neben dem Panda, die Leute sind geteilter Meinung
@room("frage", top="#8FD0F2", bot="#FFF6EE", gnd="#F3F7FC", tile=0, line="#E0E9F4", dunst=0.38)
def d7(r):
    with r.part(("bob", (0, 0, 0.03), 0.5, 0), ("dreh", "z", (1.55, 3.4, 0), -10, "sorgen-0.3", 0.5)): robo(r, 1.55, 3.4, 0, 1.45, l=(0.78, -0.35, 1.62), rr=(-0.6, -0.3, 1.0), blick=(-0.05, -0.02), art="froh")
    for i, (x, y, k, t, c) in enumerate(((-3.75, 9.4, 1.55, "JA", RED), (-1.75, 9.8, 1.5, "NEIN", GREEN), (0.25, 9.5, 1.55, "?", "#6B7288"), (4.15, 9.4, 1.55, "NEIN", GREEN))): mensch(r, x, y, 0, i + 1, k, 12 - 6 * i); w7.blase(r, x, y, 1.98 * k + (0.95 if i == 1 else 1.45), 1.05, t, c, f"zweifeln{-0.15 + 0.13 * i:+.2f}")
    w6.weihnachtsbaum(r, -5.0, 13.0, 6.6); w6.weihnachtsbaum(r, 5.8, 13.4, 6.0); fassade(r, -9.5, -4.4, 19, 0, 4, 3, "#F5C6BC", d=3, dach="#8C5A4A", laden="#35B98A"); fassade(r, -3.2, 3.4, 20, 0, 3, 4, "#FFF4DE", d=3, dach="#B4553F", laden="#E8773C"); fassade(r, 4.6, 9.8, 19, 0, 4, 3, "#CFE3F7", d=3, dach="#6B7DA3", laden="#E2574C")
    skyline(r, 42, PASTELL, [9, 12, 8, 11, 10, 9, 12, 9, 11, 8, 12, 10], -25, 4.3, grow=False); w5.schneefall(r, 9, 6.5, (9, 14), 13); r.cloud(-8, 46, 25, 2.1, 0.7, 1); r.cloud(10, 46, 22, 2.0, 0.7, 2)


if __name__ == "__main__": w.main()
