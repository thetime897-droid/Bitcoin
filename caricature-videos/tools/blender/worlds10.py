"""Story-Orte „Panda investiert Talks: Kuba-Angriff“ (9 Stationen, Kino-Licht) + Bausteine: jet, kubaflagge, seedrohne, tanker, altstadt.

    GEO=/tmp/claude-0/geo/package /tmp/claude-0/bpyenv/bin/python tools/blender/worlds10.py OUTDIR [--only a,b]
Sachlich: Rauch statt Explosion, keine Opferbilder, keine Porträts, Flaggen unbeschädigt. Datentreu: 24 Stundenfelder (20 dunkel), 50 × 50 Fässer (1 rot).
"""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import worlds9 as w9  # noqa: E402

w, w2, w5, w6, w7, w8 = w9.w, w9.w2, w9.w5, w9.w6, w9.w7, w9.w8
w.R.clear()
room, INK, TAU, skyline, rd, fassade = w.room, w.INK, w.TAU, w2.skyline, w8.rd, w5.fassade
WHITE, GOLD, RED, GREEN, BLUE, PASTELL = w6.WHITE, w6.GOLD, w6.RED, w6.GREEN, w6.BLUE, w6.PASTELL
mensch, rrect, blatt, loft, platte, schild, sup, vorn = w6.mensch, w6.rrect, w6.blatt, w6.loft, w7.platte, w7.schild, w8.sup, w6.vorn
GRAU, DUNKEL, LICHT, drohne, busch, stadt = w8.GRAU, w8.DUNKEL, w8.LICHT, w9.drohne, w9.busch, w9.stadt
KUBAN, TUECHER = "#17479E", ["#F6C9A8", "#F9E0A6", "#BFE0D2", "#F3B8B0", "#C9DDF3", "#F7D3DF"]


def jet(r, x, y, z, k, c="#939DAD"):
    """Tarnkappenjet von oben, Nase nach −z, Oberseite nach −y; Länge 2 k. Frei vereinfacht, ohne Hoheitszeichen."""
    d, h = "#7D8798", "#A7B0BE"; X, Z = (lambda v: x + v * k), (lambda v: z + v * k)
    P = lambda L, y0, y1, q: [platte(r, vorn3([(X(s * a), Z(b)) for a, b in L]), y + y0 * k, y + y1 * k, q, 0.7) for s in (-1, 1)]
    P([(0.10, -0.42), (0.17, -0.40), (0.66, 0.16), (0.66, 0.30), (0.12, 0.42)], -0.02, 0.03, c)                              # Flügel
    P([(0.10, 0.52), (0.40, 0.76), (0.40, 0.88), (0.12, 0.86)], -0.01, 0.03, c)                                              # Höhenleitwerk
    loft(r, [(Z(a), b * k, q * k, x, y) for a, b, q in ((-1.0, .004, .004), (-.9, .035, .03), (-.72, .075, .06), (-.5, .115, .085), (-.36, .175, .095), (0, .19, .10), (.45, .175, .095), (.78, .12, .08), (.90, .085, .07))], c, 40)
    r.cyl(x, y, Z(.88), Z(1.0), .085 * k, "#4B5463", .068 * k, n=28, edge=0); r.sph(x, y, Z(.99), .05 * k, "#FFB45E", n=16)
    loft(r, [(Z(a), b * k, q * k, x, y - .045 * k) for a, b, q in ((-.72, .004, .01), (-.62, .045, .07), (-.48, .058, .09), (-.34, .045, .075), (-.18, .004, .02))], "#D9A441", 28)      # Kanzel
    for s in (-1, 1):
        r.poly([(X(s * .13), y - .06 * k, Z(.40)), (X(s * .13), y - .06 * k, Z(.74)), (X(s * .27), y - .32 * k, Z(.80)), (X(s * .27), y - .32 * k, Z(.62))][::s], d, 0.8); r.poly([(X(s * .135), y - .06 * k, Z(.40)), (X(s * .135), y - .06 * k, Z(.74)), (X(s * .275), y - .32 * k, Z(.80)), (X(s * .275), y - .32 * k, Z(.62))][::-s], h, 0)
        r.ln((X(s * .2), y - .025 * k, Z(-.2)), (X(s * .6), y - .025 * k, Z(.22)), 0.7, d)


def vorn3(P): return P if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(P, P[1:] + P[:1])) > 0 else P[::-1]


def kubaflagge(r, x, y, z, b, h, mast=True, amp=0.13):
    """Amtliche Aufteilung (1:2): fünf Streifen, rotes gleichseitiges Dreieck, weißer Stern"""
    if mast: r.cyl(x - 0.06, y, 0, z + h + 0.3, 0.02 * h + 0.04, "#DDE2EA", n=16, edge=0); r.sph(x - 0.06, y, z + h + 0.38, 0.05 * h + 0.05, GOLD, n=16)
    n = 40; Y = lambda u: y + amp * h * math.sin(u * 7.5) * min(1, 4 * u); f = 0.012 * h
    for i in range(n):
        u, v = i / n, (i + 1) / n
        for j in range(5): r.poly([(x + b * u, Y(u), z + h * j / 5), (x + b * v, Y(v), z + h * j / 5), (x + b * v, Y(v), z + h * (j + 1) / 5), (x + b * u, Y(u), z + h * (j + 1) / 5)], KUBAN if j % 2 == 0 else WHITE, 0)
        T = 0.866 * h / b
        if u < T: a, q = 0.5 * u / T, 0.5 * min(1, v / T); v = min(v, T); r.poly([(x + b * u, Y(u) - f, z + h * a), (x + b * v, Y(v) - f, z + h * q), (x + b * v, Y(v) - f, z + h * (1 - q)), (x + b * u, Y(u) - f, z + h * (1 - a))], "#CB1F2E", 0)
    cx = 0.289 * h; S = [(cx + h * R * math.sin(i * math.pi / 5), h * (0.5 + R * math.cos(i * math.pi / 5))) for i in range(10) for R in (0.165 if i % 2 == 0 else 0.063,)]; M = (cx, 0.5 * h)
    for p, q in zip(S, S[1:] + S[:1]): r.poly(vorn([(x + a, Y(a / b) - 2 * f, z + c) for a, c in (M, p, q)]), WHITE, 0)


def seedrohne(r, x, y, z, k):
    """Unbemanntes Boot auf Anhänger, Bug nach links"""
    r.sph(x, y, z, 1.0 * k, "#6F7B8C", sx=1.9, sy=0.42, sz=0.34, n=40); r.sph(x + 0.25 * k, y, z + 0.26 * k, 0.6 * k, "#566274", sx=1.3, sy=0.45, sz=0.36, n=30); r.cyl(x + 0.5 * k, y, z + 0.3 * k, z + 0.95 * k, 0.035 * k, DUNKEL, n=10, edge=0); r.sph(x + 0.5 * k, y, z + 1.0 * k, 0.10 * k, LICHT, n=16)
    r.box(x - 1.5 * k, x + 1.6 * k, y - 0.32 * k, y + 0.32 * k, z - 0.52 * k, z - 0.40 * k, "#C9CEDB")
    for a in (-0.7, 0.8): [r.cyl(x + a * k, z - 0.66 * k, y + s * 0.42 * k - 0.07, y + s * 0.42 * k + 0.07, 0.24 * k, DUNKEL, axis="y", n=26, edge=0) for s in (-1, 1)]; r.box(x + (a - 0.12) * k, x + (a + 0.12) * k, y - 0.3 * k, y + 0.3 * k, z - 0.42 * k, z - 0.22 * k, "#AEB6C6")


def tanker(r, x, y, z, k):
    """Öltanker von der Seite, Bug nach rechts, Länge rund 9 k"""
    X, Z = (lambda v: x + v * k), (lambda v: z + v * k)
    platte(r, vorn3([(X(-4.2), Z(0)), (X(3.6), Z(0)), (X(4.7), Z(1.25)), (X(-4.5), Z(1.25))]), y, y + 1.7 * k, "#B7413A", 0.8); platte(r, vorn3([(X(-4.45), Z(0.55)), (X(4.1), Z(0.55)), (X(4.72), Z(1.3)), (X(-4.52), Z(1.3))]), y - 0.02, y + 1.7 * k, "#34425F", 0.8); r.box(X(-4.4), X(4.5), y, y + 1.6 * k, Z(1.3), Z(1.38), "#D7DCE6")
    r.box(X(-4.2), X(-2.7), y + 0.2 * k, y + 1.4 * k, Z(1.38), Z(3.0), WHITE); [rd(r, X(-4.0 + 0.32 * i), X(-3.8 + 0.32 * i), y + 0.19 * k, Z(1.62 + 0.5 * j), Z(1.86 + 0.5 * j), "#7FB4D6", 0.5) for i in range(4) for j in range(3)]; r.box(X(-4.35), X(-2.5), y + 0.1 * k, y + 1.5 * k, Z(3.0), Z(3.12), "#C9D2E0"); r.cyl(X(-3.9), y + 0.9 * k, Z(3.1), Z(3.9), 0.25 * k, "#E2574C", n=22)
    for i in range(5): r.cyl(X(-1.7 + 1.15 * i), y + 0.8 * k, Z(1.38), Z(1.75), 0.44 * k, "#E8ECF3", n=30, edge=0.6); r.sph(X(-1.7 + 1.15 * i), y + 0.8 * k, Z(1.75), 0.44 * k, "#F6F8FC", sz=0.35, n=26)
    r.pipe([(X(-2.4), y + 0.25 * k, Z(1.6)), (X(3.7), y + 0.25 * k, Z(1.6))], 0.05 * k, GOLD, n=10)


def meer(r, y0=-9, y1=70, c="#5FB6D6"):
    r.poly([(-60, y0, 0.03), (60, y0, 0.03), (60, y1, 0.03), (-60, y1, 0.03)], c, 0); g = random.Random(4)
    for i in range(90): a, b = g.uniform(-16, 16), y0 + (y1 - y0) * g.random() ** 1.5; q = g.uniform(0.3, 1.0) * (1 + b / 25); r.poly([(a - q, b, 0.05), (a, b - 0.05 - b * 0.003, 0.05), (a + q, b, 0.05), (a, b + 0.05 + b * 0.003, 0.05)], "#A5DCEC", 0)


def palme(r, x, y, h, ph=0.0):
    P = [(x + 0.10 * h * math.sin(q * 1.4 + ph), y, h * q) for q in (0, 0.2, 0.4, 0.6, 0.8, 1.0)]; r.pipe(P, 0.028 * h, "#A17C55", n=12); X, _, Z = P[-1]
    with r.part(("swing", "y", (X, y, Z), 2.0, 0.35, ph)):
        for i in range(9):
            a = TAU * i / 9 + ph; Q = [(X + 0.42 * h * u * math.cos(a), y + 0.42 * h * u * math.sin(a), Z + h * (0.16 * u - 0.36 * u * u)) for u in (0, 0.25, 0.5, 0.75, 1.0)]; v = (-math.sin(a), math.cos(a))
            for j, (p, q) in enumerate(zip(Q, Q[1:])): b0, b1 = [0.055 * h * math.sin(math.pi * (0.12 + 0.86 * u)) for u in (j / 4, (j + 1) / 4)]; F = [(p[0] - v[0] * b0, p[1] - v[1] * b0, p[2]), (q[0] - v[0] * b1, q[1] - v[1] * b1, q[2]), (q[0] + v[0] * b1, q[1] + v[1] * b1, q[2]), (p[0] + v[0] * b0, p[1] + v[1] * b0, p[2])]; r.poly(F, "#4FA36B", 0); r.poly(F[::-1], "#3F8F5C", 0)


def werft(r, x, y, k, ev="getroffen"):
    """Vier Hallen; ab dem Ereignis fehlt Dachfläche und Rauch steigt auf"""
    for i in range(4):
        a = x + (i - 1.5) * 2.05 * k; b = 0.92 * k; r.box(a - b, a + b, y, y + 4 * k, 0, 1.7 * k, ["#DDE3EC", "#CFD8E5"][i % 2]); platte(r, vorn3([(a - b, 1.7 * k), (a + b, 1.7 * k), (a, 2.45 * k)]), y, y + 0.1, "#C2CCDB", 0.7); rd(r, a - 0.5 * k, a + 0.5 * k, y - 0.03, 0.02, 1.25 * k, "#5E6B82", 0.7)
        for s in (-1, 1): r.poly([(a, y - 0.1, 2.47 * k), (a + s * 1.02 * b, y - 0.1, 1.66 * k), (a + s * 1.02 * b, y + 4 * k, 1.66 * k), (a, y + 4 * k, 2.47 * k)][::s], "#7F8FA8", 0.7); r.poly([(a, y - 0.1, 2.46 * k), (a + s * 1.02 * b, y - 0.1, 1.65 * k), (a + s * 1.02 * b, y + 4 * k, 1.65 * k), (a, y + 4 * k, 2.46 * k)][::-s], "#7F8FA8", 0)
        with r.part(("an", ev)):
            r.poly(vorn([(a + c * b, y - 0.04, h * k) for c, h in ((-0.62, 1.42), (-0.2, 1.6), (0.1, 1.38), (0.5, 1.66), (0.66, 1.95), (0.12, 2.36), (-0.25, 2.2), (-0.7, 1.92))]), "#3C4454", 0)
        for j in range(4):
            with r.part(("an", ev), ("puff", (0.7 * k, 0, 3.6 * k), 3.4, j / 4 + 0.13 * i, (a, y + 0.6, 2.1 * k), 0.45, 1.6)): r.sph(a, y + 0.6, 2.1 * k, 0.52 * k, ["#9AA1AF", "#ADB3BF"][j % 2], n=14)
        for j in range(5):
            g = random.Random(9 * i + j)
            with r.part(("staub", (a, y - 0.3, 1.2 * k), (g.uniform(-1.4, 1.4) * k, -0.5, g.uniform(0.2, 1.5) * k), ev, g.uniform(0.9, 1.5), 0.55 * k)): r.sph(0, 0, 0, 1, "#C9C5C0", n=14)


def leuchtturm(r, x, y, k):
    """Festung mit Leuchtturm an der Hafeneinfahrt, frei vereinfacht"""
    platte(r, vorn3([(x - 2.6 * k, 0), (x + 2.4 * k, 0), (x + 2.0 * k, 1.5 * k), (x - 2.1 * k, 1.5 * k)]), y, y + 2.5 * k, "#D8C3A0", 0.8); [r.box(x + (-2.0 + 0.5 * i) * k, x + (-1.72 + 0.5 * i) * k, y - 0.03, y + 0.3, 1.5 * k, 1.74 * k, "#CDB591", 0.6) for i in range(9)]; r.cyl(x, y + 0.9 * k, 1.5 * k, 5.0 * k, 0.55 * k, "#F1E6D0", 0.40 * k, n=34, edge=0); r.cyl(x, y + 0.9 * k, 5.0 * k, 5.15 * k, 0.56 * k, "#B9A27E", n=34, edge=0); r.cyl(x, y + 0.9 * k, 5.15 * k, 5.75 * k, 0.32 * k, "#FFE9A8", n=26, edge=0); r.sph(x, y + 0.9 * k, 5.75 * k, 0.36 * k, "#5A6786", n=22)


# ------------------------------------------------------------------------------------------------ 1 Einstieg: der Jet fliegt über die Karte von Florida nach Havanna
KX = lambda lon, lat: ((lon + 80.3) * 0.70 + 0.35, (lat - 22.0) * 0.76 + 5.3)


@room("karte", top="#7CC4EE", bot="#FFF3E4", gnd="#E6ECF5", tile=2.2, line="#D0D9E7", boden=0.3, strahl=0.5)
def k1(r):
    y = 9.0; N = {"Cuba": (RED, 0.75), "United States of America": ("#F3E3B8", 0.45), "Bahamas": ("#E9E0C8", 0.35), "Jamaica": ("#E9E0C8", 0.35), "Haiti": ("#E9E0C8", 0.35), "Mexico": ("#E9E0C8", 0.35), "Dominican Rep.": ("#E9E0C8", 0.35), "Cayman Is.": ("#E9E0C8", 0.3)}
    x0, x1, z0, z1 = -5.4, 6.1, 1.5, 11.6; r.box(x0 - 0.25, x1 + 0.25, y + 0.05, y + 0.5, z0 - 0.25, z1 + 0.25, "#6B4E3A"); rd(r, x0, x1, y + 0.03, z0, z1, "#57AFD3", 0.8); [r.pipe([(q, y + 0.6, 0), (q, y + 0.6, z0)], 0.16, "#6B4E3A", n=14) for q in (-4, 4.7)]
    for i in range(1, 6): r.ln((x0, y + 0.02, z0 + 1.7 * i), (x1, y + 0.02, z0 + 1.7 * i), 0.6, "#7CC4E2"); r.ln((x0 + 1.9 * i, y + 0.02, z0), (x0 + 1.9 * i, y + 0.02, z1), 0.6, "#7CC4E2")
    for n, RR in sorted(w6.ringe().items()):
        if n not in N: continue
        c, H = N[n]
        with r.part(*([("bob", (0, -0.06, 0), 0.9, 0)] if n == "Cuba" else [])):
            for R in RR:
                P = [(a, b) for a, b in w6.clip([KX(*p) for p in R], x0 + .05, x1 - .05, z0 + .05, z1 - .05)]; Q = []
                for p in P:
                    if not Q or math.dist(p, Q[-1]) > 0.03: Q.append(p)
                if len(Q) < 5 or max(p[0] for p in Q) - min(p[0] for p in Q) < 0.08: continue
                platte(r, vorn3(Q), y - H, y, c, 0.6)
    r.text("KUBA", 1.35, y - 0.80, KX(0, 21.95)[1], 0.62, WHITE, 0.02, edge=0); r.text("FLORIDA", KX(-81.45, 0)[0] - 0.1, y - 0.5, KX(0, 28.3)[1], 0.40, "#8A7443", 0.02, edge=0)
    hx, hz = KX(-82.37, 23.13)
    with r.part(("auf", (hx, y - 0.8, hz), "angriff-0.1", "s")): r.sph(hx, y - 1.0, hz, 0.24, WHITE, n=24); r.sph(hx, y - 1.1, hz, 0.17, KUBAN, n=22)
    for i in range(3):
        with r.part(("an", "angriff-0.1"), ("puff", (0, 0, 0), 1.5, i / 3, (hx, y - 0.9, hz), 0.3, 3.4)): r.torus(hx, y - 0.9, hz, 0.42, 0.045, WHITE, n=50, m=8)
    k = 1.55; sx, sz = KX(-80.6, 26.8); W = math.degrees(math.atan2(sx - hx, sz - hz)); zx, zz = hx + 1.05, hz + 2.05                         # Jet: Start über Florida, Halt kurz vor Havanna
    with r.part(("weg", (sx - zx + 0.6, 0, sz - zz + 1.0), -9.0, 0.01), ("weg", (zx - sx - 0.6, 0, zz - sz - 1.0), 0.05, 1.45), ("bob", (0.05, -0.05, 0.05), 0.8, 0), ("tilt", "y", (zx, y - 2.6, zz), W)):
        with r.part(("schwing", "z", (zx, y - 2.6, zz), 9, 0.55, 0.4, "ende")): jet(r, zx, y - 2.6, zz, k)
    skyline(r, 40, PASTELL, [9, 13, 8, 12, 11, 9, 13, 10, 12, 8, 13, 10], -25, 4.3, grow=False); r.cloud(-9, 44, 25, 2.2, 0.6, 1); r.cloud(9, 46, 28, 2.2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 2 Börse: die Kurslinie läuft fast gerade durch, zuckt einmal kurz
@room("boerse", top="#C9DDF2", bot="#FFFFFF", gnd="#DFE6F0", tile=1.8, line="#C6D0DF", boden=0.55, strahl=0.4)
def k2(r):
    rd(r, -26, 26, 15, 0, 26, "#EDF2F9", 0); [r.box(q - 0.35, q + 0.35, 14.2, 15, 0, 22, "#DCE4F0", 0.6) for q in (-9, -4.6, 6.2, 10.6)]; x, y, z = 0.9, 8.0, 7.5; b, h = 8.0, 3.9
    r.box(x - b / 2 - .2, x + b / 2 + .2, y, y + 0.4, z - h / 2 - .2, z + h / 2 + .2, DUNKEL, 0.6); rd(r, x - b / 2, x + b / 2, y - 0.02, z - h / 2, z + h / 2, "#102A43", 0); [r.ln((x - b / 2, y - 0.03, z - h / 2 + h * q / 5), (x + b / 2, y - 0.03, z - h / 2 + h * q / 5), 0.7, "#2C4F72") for q in range(1, 5)]
    n = 60; F = lambda u: 0.07 * math.sin(u * 23) + 0.05 * math.sin(u * 51 + 1) + (0.62 * math.exp(-((u - .60) / .012) ** 2) - 0.5 * math.exp(-((u - .635) / .014) ** 2)); T = lambda u: f"zuckt{(u - .60) * 1.9:+.2f}"
    for i in range(n):
        u, v = i / n, (i + 1) / n
        with r.part(("an", T(u))): r.pipe([(x + b * (u - .5) * .95, y - 0.12, z + F(u)), (x + b * (v - .5) * .95, y - 0.12, z + F(v))], 0.055, "#5BE3A7", n=10); r.sph(x + b * (v - .5) * .95, y - 0.12, z + F(v), 0.055, "#5BE3A7", n=10)
        with r.part(("an", T(u), T(v))): r.sph(x + b * (v - .5) * .95, y - 0.16, z + F(v), 0.15, WHITE, n=18)
    for X, B, ev, t, v, c in ((x - 1.75, 3.7, "dax-0.1", "DAX", "+0,3 %", "#139A66"), (x + 2.15, 3.7, "leicht-0.25", "US-FUTURES", "−0,6 %", RED)):
        with r.part(("auf", (X, y - 0.6, 4.2), ev, "s")): r.box(X - B / 2, X + B / 2, y - 0.6, y - 0.35, 3.35, 5.15, WHITE, 0.6); r.text(t, X, y - 0.64, 4.72, 0.42, INK, 0.02, edge=0); r.text(v, X, y - 0.64, 3.93, 0.80, c, 0.02, edge=0)
    for i, (a, q) in enumerate(((2.5, 6.0), (4.3, 6.6), (-3.6, 10.5))): mensch(r, a, q, 0, i + 1, 1.55, 158 - 18 * i if i < 2 else 30, handy=False)


# ------------------------------------------------------------------------------------------------ 3 Hafen von Havanna: Werft mit vier Hallen, danach Rauch
@room("hafen", top="#F2A777", bot="#FFF0D8", gnd="#5FB6D6", tile=0, line="#8FD0E4", boden=0, strahl=0.9, dunst=0.08)
def k3(r):
    meer(r); k = 1.5; r.box(-20, 30, 13.0, 30, 0.0, 0.5, "#CFC6B8", 0.6); r.box(-20, 30, 12.9, 13.0, 0, 0.55, "#A99F92", 0.6); r.box(-12, 0.6, -4, 4.4, 0.0, 0.10, "#DDD2C2", 0.6)
    with r.part(("weg", (0, 0, 0.5), -9.0, 0.01)): werft(r, 1.5, 14.5, k, "getroffen-0.15")
    for a, h in ((-6.6, 9.5), (9.0, 10.5)): [r.pipe([(a + s * 0.8, 14, 0.5), (a + s * 0.25, 14, h)], 0.12, "#E8A33A", n=12) for s in (-1, 1)]; r.pipe([(a - 1.6 * (1 if a < 0 else -1), 14, h), (a + 4.0 * (1 if a < 0 else -1), 14, h + 0.4)], 0.14, "#E8A33A", n=12); r.pipe([(a, 14, h), (a, 14, h + 1.3)], 0.10, "#E8A33A", n=12)
    leuchtturm(r, 6.3, 10.6, 0.72); [r.cyl(a, 12.6, 0, 0.9, 0.16, "#5B6178", n=16, edge=0) for a in range(-8, 5, 2)]
    for i, a in enumerate(range(-24, 25, 4)): fassade(r, a, a + 3.8, 30, 0, 4 + i * 7 % 3, 3, TUECHER[i % 6], d=2.5, dach=None)
    for i, (a, b, s) in enumerate(((-1.4, 8.2, 1.0), (3.3, 9.0, 0.9))):                     # Fischerboote im Vordergrund
        with r.part(("bob", (0, 0, 0.08), 0.6, i)): platte(r, vorn3([(a - 0.9 * s, 0.05), (a + 0.8 * s, 0.05), (a + 1.2 * s, 0.6 * s), (a - 1.1 * s, 0.6 * s)]), b, b + 0.7, [WHITE, "#3F8CF0"][i], 0.7); r.box(a - 0.6 * s, a + 0.1 * s, b + 0.1, b + 0.6, 0.6 * s, 1.15 * s, ["#3F8CF0", WHITE][i], 0.6)
    for i in range(2):                                                                      # zwei Jets fliegen hoch über den Hafen, von rechts nach links
        with r.part(("weg", (16, 0, 1.5), -9.0, 0.01), ("weg", (-34, 0, 0.5), f"jets{-0.25 + 0.18 * i:+.2f}", 1.7)):
            with r.part(("tilt", "y", (2.4 * i, 12 + i, 8.6 + 1.3 * i), 90), ("tilt", "x", (2.4 * i, 12 + i, 8.6 + 1.3 * i), 0)): jet(r, 2.4 * i, 12 + i, 8.6 + 1.3 * i, 1.7)


# ------------------------------------------------------------------------------------------------ 4 Beweis: links die behaupteten Drohnen, rechts eine leere Kiste
@room("beweis", top="#D3E2F4", bot="#FFFFFF", gnd="#E3E9F2", tile=1.8, line="#CDD6E4", boden=0.45, strahl=0.5)
def k4(r):
    rd(r, -26, 26, 15, 0, 26, "#EEF2F9", 0); [r.box(-26, 26, 14.8, 15, q, q + 0.12, "#D6DEEA", 0) for q in (4, 8, 12)]; [r.box(q - 0.2, q + 0.2, 14.4, 15, 0, 20, "#C9D4E4", 0.5) for q in range(-12, 13, 4)]
    seedrohne(r, 1.7, 9.6, 1.75, 1.75)
    with r.part(("bob", (0.08, 0, 0.14), 0.7, 0)): drohne(r, 1.8, 9.8, 6.9, 1.7, c="#8793A6")
    x, y = 1.55, 5.6                                                                        # Beweiskiste: Deckel klappt auf, sie ist leer
    with r.part(("auf", (x, y, 0), "unabh-0.25", "f", 0.45, 9)):
        q, h, d = 1.65, 1.75, 1.3
        for a in ((x - q, x - q + 0.12, y - d, y + d), (x + q - 0.12, x + q, y - d, y + d), (x - q, x + q, y + d - 0.12, y + d), (x - q, x + q, y - d, y - d + 0.12)): r.box(*a, 0.05, h, "#C99A63", 0.8)
        r.box(x - q, x + q, y - d, y + d, 0.02, 0.10, "#8A6336", 0); [r.box(x - q - 0.04, x + q + 0.04, y - d - 0.05, y - d, v, v + 0.16, "#A97C48", 0.5) for v in (0.1, h - 0.24)]; blatt(r, y - d - 0.07, rrect(x, 0.92, 2.75, 0.74, 0.08), WHITE); r.text("BEWEISE", x, y - d - 0.10, 0.92, 0.52, INK, 0.02, edge=0)
        with r.part(("dreh", "x", (x, y + d, h), -112, "bestaetigt-0.15", 0.45)): r.box(x - q - 0.05, x + q + 0.05, y - d - 0.05, y + d, h, h + 0.14, "#D6A871", 0.8)
    for i in range(3):
        with r.part(("auf", (x + (i - 1) * 1.0, y, 3.0 + 0.4 * (i == 1)), f"bisher{-0.2 + 0.05 * i:+.2f}", "s"), ("bob", (0, 0, 0.1), 0.8, i * 2)): r.text("?", x + (i - 1) * 1.0, y, 3.0 + 0.4 * (i == 1), 1.25 if i == 1 else 0.95, [BLUE, RED, BLUE][i], 0.16, edge=0)


# ------------------------------------------------------------------------------------------------ 5 Kuba antwortet: Flagge, Völkerrechtsbuch mit Riss, Opferzahl offen
@room("antwort", top="#8CCBF0", bot="#FFF4E2", gnd="#E7DECF", tile=2.0, line="#D6CAB6", boden=0.3, strahl=0.8)
def k5(r):
    kubaflagge(r, -1.9, 10.5, 6.3, 6.6, 3.3); x, y, z, b, h, d = 1.55, 6.6, 1.05, 2.9, 3.9, 0.85
    r.box(x - 1.9, x + 1.9, y - 0.5, y + 1.5, 0, 0.9, "#F4EEE2", 0.7); r.box(x - 2.1, x + 2.1, y - 0.6, y + 1.6, 0.9, 1.05, "#D9CDB8", 0.7)
    with r.part(("ab", (x, y, z), "opfer-0.3")):
        r.box(x - b / 2 + 0.08, x + b / 2 - 0.04, y + 0.1, y + d - 0.1, z + 0.08, z + h - 0.08, "#FBF6E8", 0.5); r.box(x - b / 2, x + b / 2, y, y + 0.12, z, z + h, "#24427C", 0.8); r.box(x - b / 2, x + b / 2, y + d - 0.12, y + d, z, z + h, "#24427C", 0.8); r.box(x - b / 2 - 0.05, x - b / 2 + 0.1, y, y + d, z, z + h, "#1B3463", 0.6)
        r.text("§", x + 0.03, y - 0.03, z + 2.4, 2.1, GOLD, 0.03, edge=0); r.text("VÖLKERRECHT", x + 0.03, y - 0.03, z + 0.62, 0.335, WHITE, 0.02, edge=0)
        with r.part(("an", "bruch+0.05")): Z = [(-0.10, 3.9), (0.28, 3.3), (-0.05, 2.75), (0.42, 2.05), (0.08, 1.45), (0.5, 1.05)]; L = [(a + 0.05 + 0.02 * i, c) for i, (a, c) in enumerate(Z)]; [r.poly(vorn([(x + p[0], y - 0.05, z + p[1]), (x + q[0], y - 0.05, z + q[1]), (x + q[0] + 0.16 * (1 - (j + 1) / 5), y - 0.05, z + q[1]), (x + p[0] + 0.16 * (1 - j / 5), y - 0.05, z + p[1])]), "#0E1C38", 0) for j, (p, q) in enumerate(zip(L, L[1:]))]
    with r.part(("auf", (x, y, z), "opfer-0.12", "s")):
        platte(r, vorn3([(x + a, z + 2.0 + c) for a, c in rrect(0, 0, 3.2, 4.0, 0.2)]), y, y + 0.16, "#B98A5A", 0.8); blatt(r, y - 0.02, rrect(x, z + 1.85, 2.8, 3.4, 0.08), WHITE); r.box(x - 0.6, x + 0.6, y - 0.12, y + 0.05, z + 3.72, z + 4.12, "#8F99AE", 0.6); r.text("OPFER", x, y - 0.05, z + 2.95, 0.66, INK, 0.02, edge=0)
        with r.part(("auf", (x, y, z + 1.5), "noch-0.25", "s")): r.text("?", x, y - 0.08, z + 1.45, 2.3, RED, 0.06, edge=0)
    for i, a in enumerate((-9.2, -5.0, 4.6, 8.8)): fassade(r, a - 2, a + 2, 19 + i % 2, 0, 3 + i % 2, 3, TUECHER[i], d=3, dach=None)
    palme(r, -5.2, 12.5, 6.4, 0.3); palme(r, 5.4, 11.5, 7.0, 1.2); skyline(r, 42, PASTELL, [7, 10, 6, 9, 8, 7, 10, 8, 9, 6, 10, 7], -25, 4.3, grow=False); r.cloud(-9, 44, 22, 2.2, 0.6, 1); r.cloud(10, 46, 26, 2.2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 6 Blockade: der Tanker kommt nicht durch, die Tankanzeige fällt auf null
@room("blockade", top="#7CC4EE", bot="#FFF6E8", gnd="#5FB6D6", tile=0, line="#8FD0E4", boden=0, strahl=0.8, dunst=0.06)
def k6(r):
    meer(r); r.box(-12, 0.5, -4, 4.2, 0, 0.10, "#DDD2C2", 0.6)
    with r.part(("weg", (-7.5, 0, 0), -9.0, 0.01), ("weg", (7.5, 0, 0), "druck-0.2", 2.3), ("bob", (0, 0, 0.07), 0.45, 0)): tanker(r, -1.3, 13.5, -0.2, 0.98)
    for i in range(7):                                                                      # Sperrkette aus Bojen steigt zum Wort „blockieren“ hoch
        a, b = 3.9 + 0.12 * i, 8.4 + 1.6 * i
        with r.part(("weg", (0, 0, -2.6), -9.0, 0.01), ("weg", (0, 0, 2.6), f"blockieren{-0.3 + 0.05 * i:+.2f}", 0.35), ("bob", (0, 0, 0.09), 0.6, i)): r.cyl(a, b, 0, 0.5, 0.52, RED, n=26, edge=0); r.cyl(a, b, 0.5, 1.7, 0.36, WHITE, 0.2, n=26, edge=0); r.cyl(a, b, 0.95, 1.3, 0.31, RED, 0.255, n=26, edge=0); r.sph(a, b, 1.85, 0.17, "#FFD24A", n=16)
    with r.part(("auf", (3.6, 12.6, 3.4), "blockieren", "s")): r.cyl(3.6, 3.9, 12.5, 12.7, 1.15, RED, axis="y", n=50, edge=0); r.disc(3.6, 12.47, 3.9, 0.92, WHITE, n=46, edge=0); rd(r, 2.95, 4.25, 12.45, 3.72, 4.08, RED, 0)
    x, y, z = 1.55, 7.2, 4.9                                                                 # Tankanzeige
    with r.part(("auf", (x, y, z), "im-0.1", "s")):
        r.cyl(x, z, y, y + 0.35, 2.15, "#2B3550", axis="y", n=64, edge=0); r.disc(x, y - 0.02, z, 1.95, WHITE, n=60, edge=0); [r.pipe([(x + q * math.cos(a), y - 0.05, z - 0.45 + q * math.sin(a)) for q in (1.42, 1.66)], 0.045, RED if i < 2 else INK, n=8) for i in range(9) for a in (math.pi * (1 - i / 8),)]
        r.text("0", x - 1.12, y - 0.05, z - 0.45, 0.46, RED, 0.02, edge=0); r.text("VOLL", x + 1.02, y - 0.05, z - 0.45, 0.33, INK, 0.02, edge=0); r.text("ÖL + DIESEL", x, y - 0.05, z - 1.15, 0.36, INK, 0.02, edge=0)
        with r.part(("dreh", "y", (x, y, z - 0.45), 128, "waren-0.1", 1.3)): r.pipe([(x, y - 0.12, z - 0.45), (x + 1.35 * math.cos(math.radians(52)), y - 0.12, z - 0.45 + 1.35 * math.sin(math.radians(52)))], 0.06, RED, n=12)
        r.sph(x, y - 0.12, z - 0.45, 0.16, INK, n=20)
    for i, a in enumerate(range(6, 27, 4)): fassade(r, a, a + 3.8, 27, 0, 4 + i % 3, 3, TUECHER[i % 6], d=2.5, dach=None)
    r.cloud(-7, 44, 20, 2.4, 0.7, 1); r.cloud(6, 46, 26, 2.2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 7 Strom weg: 24 Stundenfelder, 20 gehen aus, die Fenster dahinter auch
@room("strom", top="#5D6FA8", bot="#F7C29B", gnd="#C7B8AE", tile=2.0, line="#B3A399", boden=0.35, strahl=0.4, dunst=0.05)
def k7(r):
    x, y, z = 1.05, 8.2, 6.0; r.cyl(x, z, y, y + 0.4, 2.75, "#26304A", axis="y", n=80, edge=0); r.disc(x, y - 0.02, z, 2.6, "#33405F", n=76, edge=0); r.pipe([(x, y + 0.2, 0), (x, y + 0.2, z - 2.7)], 0.17, "#26304A", n=16)
    def feld(i, c, f):
        a0, a1 = [math.pi / 2 - TAU * (i + q) / 24 for q in (0.07, 0.93)]; A = [a0 + (a1 - a0) * j / 5 for j in range(6)]; r.poly(vorn([(x + 2.45 * math.cos(a), f, z + 2.45 * math.sin(a)) for a in A] + [(x + 1.62 * math.cos(a), f, z + 1.62 * math.sin(a)) for a in A[::-1]]), c, 0)
    for i in range(24):
        ev = f"bis{-0.05 + 0.045 * i:+.2f}"; feld(i, "#56607C", y - 0.04)
        with r.part(*([("an", -9.0, ev)] if i < 20 else [])): feld(i, "#FFD35A", y - 0.06)
    r.text("20 VON 24", x, y - 0.08, z + 0.28, 0.50, WHITE, 0.02, edge=0); r.text("STUNDEN", x, y - 0.08, z - 0.38, 0.46, "#FFD35A", 0.02, edge=0)
    n = 0
    for i, (a, b, fl, Y) in enumerate(((-9.4, -5.2, 5, 15.5), (-5.0, -1.4, 4, 16), (-1.2, 2.6, 5, 16.5), (2.8, 6.2, 4, 16), (6.4, 10.4, 5, 15.5))):
        fassade(r, a, b, Y, 0, fl, 3, TUECHER[(i + 1) % 6], d=3, dach=None, laden=["#3F8CF0", None, "#35B98A", None, "#E2574C"][i]); B = (b - a) / 3
        for f in range(fl):
            for j in range(3):
                X, Z, q, h = a + (j + .5) * B, 0.72 + f * 1.5, B * 0.27, 0.9; n += 1; rd(r, X - q, X + q, Y - 0.14, Z, Z + h, "#46516E", 0.4) if f else None
                with r.part(("an", -9.0, f"strom{0.1 + 0.055 * (n * 7 % 19):+.2f}")): (rd(r, X - q, X + q, Y - 0.16, Z, Z + h, "#FFDF86", 0) if f else None)
    for s, X in ((0, -3.4), (1, 4.9)):
        r.cyl(X, 9.5, 0, 4.6, 0.09, "#2B3550", n=14, edge=0); r.sph(X, 9.5, 4.85, 0.36, "#7A849C", n=22)
        with r.part(("an", -9.0, "strom+0.1")): r.sph(X, 9.5, 4.85, 0.38, "#FFE59A", n=22)
    for i, (a, b, d) in enumerate(((3.7, 6.6, -30), (-2.9, 11.0, 24))): mensch(r, a, b, 0, i + 2, 1.55, d, handy=False, schal=False)
    palme(r, -5.4, 12.0, 6.2, 0.4)


# ------------------------------------------------------------------------------------------------ 8 Ein Fass von 2.500: genau 50 × 50 Fässer, eines ist rot
@room("fass", top="#CFE2F5", bot="#FFFFFF", gnd="#E3E9F2", tile=2.0, line="#CDD6E4", boden=0.5, strahl=0.4)
def k8(r):
    y, b, h, x0 = 14.0, 0.222, 0.262, 0.35 - 25 * 0.222; ri, rj = 31, 12                       # rotes Fass: Spalte, Reihe
    def fass(x, z, c, n, R=0.098): r.cyl(x, y, z, z + 0.235, R, c, n=n, edge=0)
    for j in range(50):
        for i in range(50):
            X, Z = x0 + (i + .5) * b, 0.55 + j * h
            if (i, j) == (ri, rj): continue
            fass(X, Z, ["#4E6C98", "#5876A3", "#46638D"][(i * 3 + j * 5) % 3], 8)
        r.box(x0, x0 + 50 * b, y - 0.11, y + 0.14, 0.55 + j * h - 0.025, 0.55 + j * h, "#B8C2D3", 0)
    r.box(x0 - 0.25, x0, y - 0.2, y + 0.3, 0, 0.6 + 50 * h, "#8794AC", 0.6); r.box(x0 + 50 * b, x0 + 50 * b + 0.25, y - 0.2, y + 0.3, 0, 0.6 + 50 * h, "#8794AC", 0.6); r.box(x0 - 0.25, x0 + 50 * b + 0.25, y + 0.2, y + 0.3, 0, 0.6 + 50 * h, "#DCE4F0", 0)
    X, Z = x0 + (ri + .5) * b, 0.55 + rj * h
    with r.part(("weg", (0, -0.25, 0), "nurK-0.1", 0.4), ("pulse", (X, y, Z + .12), 0.10, 1.3, 0)): fass(X, Z, RED, 40, 0.104); [r.cyl(X, y, Z + q, Z + q + 0.012, 0.109, "#B32C37", n=40, edge=0) for q in (0.0, 0.075, 0.15, 0.223)]
    for i in range(2):
        with r.part(("an", "welt+0.4"), ("puff", (0, 0, 0), 1.4, i / 2, (X, y - 0.5, Z + .12), 0.3, 3.2)): r.torus(X, y - 0.5, Z + .12, 0.36, 0.04, RED, n=44, m=8)


# ------------------------------------------------------------------------------------------------ 9 Waage: reden oder nochmal angreifen
WAAGE = ((-13, "nichtG-0.2", 0.6), (28, "zurueck-0.15", 0.55), (-15, "was-0.1", 0.9), (-9, "geredet-0.15", 0.4), (18, "knallt-0.15", 0.4))


@room("waage", top="#8CCBF0", bot="#FFF4E8", gnd="#E8EBF3", tile=2.0, line="#D4DAE6", boden=0.35, strahl=0.7)
def k9(r):
    x, y, z = 0.9, 8.2, 6.6; L = 2.55; r.cyl(x, y + 0.4, 0, 0.35, 1.5, "#E9C46A", n=60, edge=0); r.cyl(x, y + 0.4, 0.35, 0.6, 1.0, GOLD, 0.45, n=50, edge=0); r.cyl(x, y + 0.4, 0.6, z + 0.2, 0.16, GOLD, n=26, edge=0); r.sph(x, y + 0.4, z + 0.45, 0.32, "#E9C46A", n=26)
    W = WAAGE      # negativ = links (Reden) sinkt
    with r.part(*[("dreh", "y", (x, y, z), -a, e, d) for a, e, d in W]): r.pipe([(x - L, y + 0.25, z), (x, y + 0.25, z + 0.18), (x + L, y + 0.25, z)], 0.11, GOLD, n=16); r.sph(x, y + 0.2, z + 0.14, 0.24, "#E9C46A", n=22)
    for s in (-1, 1):
        X = x + s * L; H = [("weg", (0, 0, -s * L * math.sin(math.radians(a))), e, d) for a, e, d in W]
        with r.part(*H):
            [r.pipe([(X, y + 0.2, z), (X + q * 1.15, y + 0.2 + (0.0 if q else 0.9), z - 2.6)], 0.028, "#B98A2E", n=8) for q in (-1, 0, 1)]; r.cyl(X, y + 0.1, z - 2.72, z - 2.6, 1.25, GOLD, 1.35, n=56, edge=0); f = z - 2.6
            if s < 0:                                                                       # Telefon = reden
                sup(r, X, y - 0.1, f + 0.32, 0.80, 0.62, 0.34, RED, 0.5, 0.35, 40); r.cyl(X, f + 0.42, y - 0.76, y - 0.70, 0.30, WHITE, axis="y", n=36, edge=0); [r.disc(X + 0.19 * math.cos(a), y - 0.775, f + 0.42 + 0.19 * math.sin(a), 0.045, INK, n=14, edge=0) for a in [TAU * i / 10 for i in range(10)]]
                with r.part(("swing", "y", (X, y, f + 0.9), 5, 2.2, 0)): r.pipe([(X - 0.55, y - 0.1, f + 0.98), (X + 0.55, y - 0.1, f + 0.98)], 0.13, "#C92F3C", n=18); [sup(r, X + q * 0.62, y - 0.1, f + 0.84, 0.24, 0.24, 0.20, "#C92F3C", 0.8, 0.7, 26) for q in (-1, 1)]
            else:
                with r.part(("tilt", "y", (X, y - 0.1, f + 0.95), 48), ("tilt", "x", (X, y - 0.1, f + 0.95), 0)): jet(r, X, y - 0.1, f + 0.95, 0.95)
            r.box(X - 1.2, X + 1.2, y - 1.32, y - 1.24, f - 0.78, f - 0.06, WHITE, 0.6); r.text("REDEN" if s < 0 else "ANGRIFF", X, y - 1.35, f - 0.42, 0.52, BLUE if s < 0 else RED, 0.02, edge=0)
    kubaflagge(r, 3.3, 13.5, 9.0, 3.8, 1.9); w8.usflagge(r, -5.0, 13.5, 9.0, 3.6, 1.9); [palme(r, a, 15.5, 6.0, a) for a in (-6.6, 7.6)]; stadt(r)


if __name__ == "__main__": w.main()
