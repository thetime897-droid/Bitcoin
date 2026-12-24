"""Story-Orte „Panda investiert Talks: Mehrwertsteuer“ (6 Stationen) + Bausteine: platte (Stein, bricht), kanzleramt, reichstag, mauer (Haushalt mit Lücken), spindelpresse, anzeige, tuer.

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds7.py OUTDIR [--only a,b]
Datentreu: 12 Monate × 30 € = 360 € (1.800 € im Monat, 19 → 21 %: 21.600 € / 1,19 × 0,02 = 363 €). Keine Porträts, keine Logos.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import worlds as w  # noqa: E402
import worlds2 as w2  # noqa: E402
import worlds3 as w3  # noqa: E402
import worlds4 as w4  # noqa: E402
import worlds5 as w5  # noqa: E402
import worlds6 as w6  # noqa: E402

w.R.clear()
room, INK, TAU, skyline, rd, fassade, bund = w.room, w.INK, w.TAU, w2.skyline, w4.rd, w5.fassade, w3.bund
WHITE, GOLD, RED, GREEN, BLUE, GLAS, PASTELL, FEST = w6.WHITE, w6.GOLD, w6.RED, w6.GREEN, w6.BLUE, w6.GLAS, w6.PASTELL, w6.FEST
mensch, vorn, rrect, blatt, schein, euro, loft = w6.mensch, w6.vorn, w6.rrect, w6.blatt, w6.schein, w6.euro, w6.loft


def platte(r, P, y0, y1, c, edge=1.0):
    """Beliebiges Vieleck (x, z) mit Tiefe"""
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    T = tessellate_polygon([[Vector((a, b, 0)) for a, b in P]]); m = len(P)
    r._put(r.flat, [(a, y0, b) for a, b in P], T, c); r._put(r.flat, [(a, y0, b) for a, b in P] + [(a, y1, b) for a, b in P], [t for i in range(m) for t in ((i, (i + 1) % m, m + (i + 1) % m), (i, m + (i + 1) % m, m + i))], tuple(0.86 * q for q in w.rgb(c)))
    if edge: r.path([(a, y0 - 0.004, b) for a, b in P], edge, close=True)


def pfeil(r, x, y, z, k, c=RED): platte(r, [(x - 0.28 * k, z), (x + 0.28 * k, z), (x + 0.28 * k, z + 1.1 * k), (x + 0.72 * k, z + 1.1 * k), (x, z + 2.0 * k), (x - 0.72 * k, z + 1.1 * k), (x - 0.28 * k, z + 1.1 * k)], y, y + 0.16 * k, c)


def schild(r, x, y, z, b, h, t, s, c=WHITE, tc=INK, fuss=None):
    if fuss is not None: [r.pipe([(x + q * b * 0.32, y + 0.12, fuss), (x + q * b * 0.32, y + 0.12, z)], 0.07, "#6B7288") for q in (-1, 1)]
    r.box(x - b / 2, x + b / 2, y, y + 0.22, z, z + h, c); r.text(t, x, y - 0.03, z + h / 2, s, tc, 0.02, edge=0)


def blase(r, x, y, z, k, t, c, ev):
    """Sprechblase als Körper"""
    with r.part(("auf", (x, y, z), ev, "s"), ("bob", (0, 0, 0.05), 0.7, x)):
        platte(r, [(x + a, z + 0.62 * k + b) for a, b in rrect(0, 0, 1.75 * k, 0.95 * k, 0.3 * k)], y, y + 0.12, c); r.poly(vorn([(x - 0.18 * k, y, z + 0.17 * k), (x + 0.2 * k, y, z + 0.17 * k), (x, y, z - 0.18 * k)]), c, 0); r.text(t, x, y - 0.03, z + 0.63 * k, 0.6 * k, WHITE, 0.02, edge=0)


def kanzleramt(r, x, y, z, k=1.0):
    """Bundeskanzleramt, frei vereinfacht: weißer Würfel mit großen Rundbögen aus Glas, Stelen, Seitenflügel"""
    W, S, G = "#FBFAF6", "#E2E0DA", "#A9D3EA"
    for s in (-1, 1):
        a0, a1 = sorted((x + s * 4.6 * k, x + s * 13.5 * k)); r.box(a0, a1, y + 1.5 * k, y + 6 * k, z, z + 4.4 * k, W); r.box(a0, a1, y + 1.3 * k, y + 6 * k, z + 4.4 * k, z + 4.7 * k, S)
        for i in range(6):
            for j in range(3): X = x + s * (5.5 + 1.4 * i) * k; rd(r, X - 0.5 * k, X + 0.5 * k, y + 1.47 * k, z + (0.5 + 1.3 * j) * k, z + (1.4 + 1.3 * j) * k, GLAS[(i + j) % 3], 0.6)
    r.box(x - 4.8 * k, x + 4.8 * k, y, y + 7 * k, z, z + 9.4 * k, W); r.box(x - 5.0 * k, x + 5.0 * k, y - 0.25 * k, y + 7 * k, z + 9.4 * k, z + 9.75 * k, S)
    for cx, R in ((-2.35, 2.05), (2.35, 2.05)):                                          # zwei große Glasbögen oben
        C = [(x + (cx + R * math.cos(math.pi * i / 24)) * k, y - 0.03, z + (5.3 + 1.75 * R * math.sin(math.pi * i / 24)) * k) for i in range(25)]; r.poly(vorn(C), G, 1.2)
        for q in (-0.5, 0, 0.5): X = cx + q * R; r.ln((x + X * k, y - 0.06, z + 5.3 * k), (x + X * k, y - 0.06, z + (5.3 + 1.75 * math.sqrt(max(0, R * R - (q * R) ** 2))) * k), 1.6, WHITE)
        for h in (1.2, 2.4): q = math.sqrt(max(0, R * R - (h / 1.75) ** 2)); r.ln((x + (cx - q) * k, y - 0.06, z + (5.3 + h) * k), (x + (cx + q) * k, y - 0.06, z + (5.3 + h) * k), 1.6, WHITE)
        r.poly([(x + (cx - 1.1) * k, y - 0.05, z + 5.5 * k), (x + (cx - 0.7) * k, y - 0.05, z + 5.5 * k), (x + (cx + 0.5) * k, y - 0.05, z + 8.2 * k), (x + (cx + 0.1) * k, y - 0.05, z + 8.2 * k)], "#D8EEF9", 0)
    rd(r, x - 4.2 * k, x + 4.2 * k, y - 0.03, z + 0.3 * k, z + 4.3 * k, "#8FC0DE"); [r.ln((x + (-4.2 + 1.2 * i) * k, y - 0.05, z + 0.3 * k), (x + (-4.2 + 1.2 * i) * k, y - 0.05, z + 4.3 * k), 1.4, WHITE) for i in range(1, 7)]; r.ln((x - 4.2 * k, y - 0.05, z + 2.3 * k), (x + 4.2 * k, y - 0.05, z + 2.3 * k), 1.4, WHITE)
    for q in (-3.9, -1.9, 1.9, 3.9): r.box(x + (q - 0.18) * k, x + (q + 0.18) * k, y - 1.7 * k, y - 0.9 * k, z, z + 5.0 * k, S); r.sph(x + q * k, y - 1.3 * k, z + 5.35 * k, 0.55 * k, "#6CC08A", n=16)


def reichstag(r, x, y, z, k=1.0):
    C, D = "#EFE2C6", "#DCCBA6"
    r.box(x - 8 * k, x + 8 * k, y, y + 5 * k, z, z + 4.6 * k, C); r.box(x - 8.2 * k, x + 8.2 * k, y - 0.2 * k, y + 5 * k, z + 4.6 * k, z + 5.0 * k, D)
    for s in (-1, 1):
        r.box(*sorted((x + s * 6.4 * k, x + s * 8.6 * k)), y - 0.4 * k, y + 2 * k, z, z + 6.3 * k, C); r.box(*sorted((x + s * 6.25 * k, x + s * 8.75 * k)), y - 0.55 * k, y + 2.1 * k, z + 6.3 * k, z + 6.6 * k, D); r.flag(x + s * 7.5 * k, y + 0.6 * k, z + 8.0 * k, 1.8 * k, 1.1 * k, ["#1E1E22", "#D8262E", "#F6C32C"])
        for i in range(3): X = x + s * (3.2 + 1.15 * i) * k; rd(r, X - 0.32 * k, X + 0.32 * k, y - 0.03, z + 1.2 * k, z + 3.6 * k, GLAS[i % 3], 0.6)
    r.box(x - 2.7 * k, x + 2.7 * k, y - 1.2 * k, y, z + 4.2 * k, z + 4.9 * k, C); r.poly([(x - 2.9 * k, y - 1.3 * k, z + 4.9 * k), (x + 2.9 * k, y - 1.3 * k, z + 4.9 * k), (x, y - 1.3 * k, z + 6.2 * k)], C); [r.cyl(x + (i - 2.5) * 0.94 * k, y - 0.8 * k, z, z + 4.2 * k, 0.24 * k, "#F7EDD6", n=16) for i in range(6)]
    r.cyl(x, y + 2.5 * k, z + 5.0 * k, z + 5.8 * k, 2.5 * k, D, n=40); r.sph(x, y + 2.5 * k, z + 5.8 * k, 2.35 * k, "#BFE0F2", sz=1.1, n=36)
    for i in range(4): a = math.radians(6 + 21 * i); r.torus(x, y + 2.5 * k, z + 5.8 * k + 2.6 * k * math.sin(a), 2.37 * k * math.cos(a), 0.045 * k, WHITE, axis="z", n=44, m=6)
    for i in range(7): a = math.pi * (0.08 + 0.84 * i / 6); r.path([(x + 2.4 * k * math.cos(a) * math.cos(q), y + 2.5 * k - 2.4 * k * math.sin(a) * math.cos(q), z + 5.8 * k + 2.64 * k * math.sin(q)) for q in [math.pi / 2 * j / 8 for j in range(9)]], 1.1, WHITE)


# ------------------------------------------------------------------------------------------------ 1 Einstieg: Versprechen in Stein, bricht; dahinter fährt der Kassenbon hoch
@room("start", top="#78C6F2", bot="#FFF1E2", gnd="#E9EDF6", tile=2.2, line="#D3DAE8")
def c1(r):
    r.box(-3.4, 3.4, 13.2, 15.6, 0, 2.0, "#3F6FC4"); r.box(-3.6, 3.6, 13.0, 15.8, 2.0, 2.35, "#2C4F96"); r.box(-2.75, 2.75, 13.1, 13.6, 2.35, 2.6, "#23345F")           # Riesenkasse
    for i in range(12): x = -2.6 + 0.58 * (i % 6); r.box(x, x + 0.42, 13.1, 13.2, 0.45 + 0.7 * (i // 6), 0.9 + 0.7 * (i // 6), [WHITE, "#FFD35C", "#CFE0F9"][i % 3], 0.6)
    r.box(1.3, 2.9, 13.05, 13.2, 0.4, 1.65, "#CFE6F5"); r.text("€", 2.1, 13.0, 1.02, 0.9, BLUE, 0.02, edge=0)
    with r.part(("auf", (0, 14.2, 2.4), "naechst-0.1", "r")):                        # Kassenbon
        z0, z1, y = 2.4, 11.7, 14.2; Z = [(-2.35 + 4.7 * i / 16, z1 + (0.17 if i % 2 else 0)) for i in range(17)]; platte(r, [(-2.35, z0), (2.35, z0)] + Z[::-1], y, y + 0.06, "#FFFEFA"); f = y - 0.02
        r.text("KASSENBON", 0, f, 10.85, 0.62, INK, 0.01, edge=0)
        for i, (a, b) in enumerate((("Schuhe", "89,95"), ("Jacke", "129,00"), ("Fernseher", "499,00"))): r.text(a, -2.0, f, 9.95 - 0.62 * i, 0.46, "#4A5064", 0.01, edge=0, align="LEFT"); r.text(b, 2.0, f, 9.95 - 0.62 * i, 0.46, "#4A5064", 0.01, edge=0, align="RIGHT")
        [r.ln((-2.0 + 0.42 * i, f, 8.25), (-1.78 + 0.42 * i, f, 8.25), 1.6, "#8A90A0") for i in range(10)]; r.text("MEHRWERTSTEUER", 0, f, 7.75, 0.47, INK, 0.01, edge=0)
        with r.part(("ab", (0, f, 6.5), "hoehere-0.12")): r.text("19 %", 0, f, 6.5, 1.75, BLUE, 0.02, edge=0)
        with r.part(("auf", (0, f, 6.5), "hoehere+0.08", "s")): rd(r, -2.15, 2.15, f - 0.01, 5.5, 7.35, "#FFE27A", 0); r.text("?? %", 0, f - 0.04, 6.45, 1.75, RED, 0.02, edge=0)
        [rd(r, -1.9 + 0.2 * i, -1.9 + 0.2 * i + 0.05 + 0.03 * (i * 7 % 4), f, 3.5, 4.7, INK, 0) for i in range(19)]
    with r.part(("auf", (3.55, 13.0, 5.2), "hoehere-0.02", "z"), ("bob", (0, 0, 0.14), 1.1, 0)): pfeil(r, 3.5, 13.0, 5.3, 1.35)
    x, y, z = -3.7, 12.4, 6.0                                                            # Jahreszahl springt um
    with r.part(("auf", (x, y, z), "naechst-0.3", "s"), ("swing", "y", (x, y, z + 1.6), 2.5, 0.5, 1)):
        r.box(x - 1.05, x + 1.05, y, y + 0.2, z, z + 1.7, WHITE); r.box(x - 1.05, x + 1.05, y - 0.03, y + 0.21, z + 1.25, z + 1.7, RED); r.text("2026", x, y - 0.03, z + 0.62, 0.78, "#8A90A0", 0.02, edge=0)
        with r.part(("auf", (x, y - 0.05, z + 1.2), "jahr-0.02", "s")): rd(r, x - 1.02, x + 1.02, y - 0.06, z + 0.03, z + 1.22, WHITE, 0); r.text("2027", x, y - 0.09, z + 0.62, 0.78, RED, 0.02, edge=0)
    b, y0, y1, S = 4.2, 11.0, 11.7, "#D9D6CE"; q1, q2 = [(-b, 9.75), (-2.6, 9.45), (-1.2, 9.95), (0.3, 9.5), (1.7, 9.9), (3.1, 9.45), (b, 9.7)], [(-b, 7.35), (-3.0, 7.75), (-1.5, 7.3), (0.0, 7.75), (1.4, 7.25), (2.9, 7.7), (b, 7.3)]        # Versprechen
    oben = [(b, 11.3), (b - 0.5, 11.75), (-b + 0.5, 11.75), (-b, 11.3)]; T = (("VERSPROCHEN:", 10.75, 0.95, "#6B6A66"), ("KEINE HÖHERE", 8.62, 1.02, "#33343A"), ("MEHRWERTSTEUER", 6.3, 0.86, "#33343A")); E = "brechen"
    for i, (P, mv, ax, a) in enumerate(((q1 + oben, (-5.4, -1.0, -8.6), "y", 80), (q2 + q1[::-1], (5.6, -1.4, -7.4), "y", -85), ([(-b, 0), (b, 0)] + q2[::-1], (0, 0.4, -9.2), "x", 7))):
        c = (sum(p[0] for p in P) / len(P), y0, sum(p[1] for p in P) / len(P)); e = f"{E}{0.06 + 0.07 * i:+.2f}"
        with r.part(("ab", c, f"{E}+0.86"), ("weg", mv, e, 0.9), ("dreh", ax, c, a, e, 0.9)): 
            platte(r, P, y0, y1, S, 0); r.text(T[i][0], 0, y0 - 0.03, T[i][1], T[i][2], T[i][3], 0.03, edge=0)          # Naht erst nach dem Bruch sichtbar
            if i == 0: r.path([(a, y0 - 0.004, h) for a, h in [q1[-1]] + oben + [q1[0]]], 1.0)
            if i == 1: [r.ln((s * b, y0 - 0.004, 7.33), (s * b, y0 - 0.004, 9.72), 1.0) for s in (-1, 1)]
            if i == 2: r.path([(a, y0 - 0.004, h) for a, h in [q2[0], (-b, 0), (b, 0), q2[-1]]], 1.0)
            with r.part(("an", f"{E}+0.06")): r.path([(a, y0 - 0.006, h) for a, h in P], 1.0, close=True)
    for i, q in enumerate((q1, q2)):                                                     # erst Risse, dann Bruch
        with r.part(("blas", (0.6, y0, q[3][1]), 0.0001, 0.985, f"{E}{-0.36 + 0.1 * i:+.2f}", 0.3), ("ab", (0, y0, 8.5), f"{E}+0.02")): r.path([(a, y0 - 0.05, h) for a, h in q], 4.5, "#3A3B42"); r.path([(q[2][0], y0 - 0.05, q[2][1]), (q[2][0] + 0.4, y0 - 0.05, q[2][1] - 0.9), (q[2][0] + 0.1, y0 - 0.05, q[2][1] - 1.5)], 3, "#3A3B42")
    for i in range(12):                                                                  # Splitter und Staub
        a = i * 2.4; s = (2.8 * math.cos(a), y0 - 0.6, 8.2 + 1.6 * math.sin(a)); v = (3.2 * math.cos(a), -2.4 - 0.2 * i, -8.2 - 1.6 * math.sin(a) + 0.2)
        with r.part(("auf", s, f"{E}+0.05", "s"), ("ab", (s[0] + v[0], s[1] + v[1], 0.3), f"{E}+{1.0 + 0.04 * i:.2f}"), ("weg", v, f"{E}+0.08", 0.8)): r.cb(s[0], s[1], s[2], 0.3 + 0.12 * (i % 3), 0.3, 0.25 + 0.1 * (i % 2), S)
    for i in range(8):                                                                   # Leute schauen vom Boden hoch
        q = i % 4; x = (q - 1.5) * 1.75 + (0.4 if i > 3 else -0.2); y = 9.4 - 1.4 * (i // 4)
        with r.part(("auf", (x, y, 0), f"naechst{0.05 + 0.05 * i:+.2f}", "s")): mensch(r, x, y, 0, i + 2, 1.05 + 0.07 * math.sin(i * 1.9), 14 * math.sin(i * 2.1), handy=False)
    fassade(r, -9.6, -5.2, 15, 0, 4, 3, "#FBE3B8", d=3.4, dach="#C9663F", laden="#3F8CF0"); fassade(r, 5.4, 9.8, 15, 0, 4, 3, "#F5C6BC", d=3.4, dach="#8C5A4A", laden="#35B98A"); w5.fernsehturm(r, -7.6, 36, 0, 1.35)
    skyline(r, 40, PASTELL, [9, 13, 8, 12, 11, 9, 13, 10, 12, 8, 13, 10], -25, 4.3, grow=False); w5.schneefall(r, 16, 6.5, (2, 12), 13); [r.tree(s * 6.2, 12.0, 3.0, "#5CC08A", s) for s in (-1, 1)]
    for x, y, z, k in ((-10, 46, 27, 2.2), (11, 48, 24, 2.3)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 2 Kanzleramt: Zeiger kippt von NEIN auf OFFEN, Pakete mit Fragezeichen fallen
@room("kanzler", top="#7CC9F4", bot="#FFF6E8", gnd="#DDEBD0", tile=0, line="#C6DDB8")
def c2(r):
    kanzleramt(r, 0, 19, 0, 1.0); r.box(-30, 30, 13.5, 18.5, 0.0, 0.03, "#EFE7DA", 0.6); r.poly([(-2.6, -8, 0.02), (4.4, -8, 0.02), (3.0, 14, 0.02), (-1.2, 14, 0.02)], "#F3ECDF", 0.6)
    for x in (-5.6, 6.3): r.flag(x, 15.5, 5.0, 2.3, 1.45, ["#1E1E22", "#D8262E", "#F6C32C"])
    cx, cy, cz, R = 1.05, 7.2, 3.9, 2.75; r.cyl(cx, cy + 0.3, 0, 0.25, 1.5, WHITE, n=44); r.cyl(cx, cy + 0.3, 0.25, 0.45, 1.2, "#DCE6F6", n=44); r.box(cx - 0.32, cx + 0.32, cy + 0.1, cy + 0.6, 0.45, 2.6, "#5B6FA8")
    P = lambda q, a: (cx + q * math.cos(math.radians(a)), cz + q * math.sin(math.radians(a)))
    platte(r, [P(R + 0.28, 180 * i / 40) for i in range(41)] + [(cx - R - 0.28, cz - 1.4), (cx + R + 0.28, cz - 1.4)], cy, cy + 0.5, WHITE)
    for a0, a1, c in ((0, 60, GREEN), (60, 120, "#FFC93C"), (120, 180, RED)): platte(r, [P(R, a0 + (a1 - a0) * i / 14) for i in range(15)] + [P(R * 0.42, a1 - (a1 - a0) * i / 14) for i in range(15)], cy - 0.04, cy, c, 0.7)
    for t, a, s in (("NEIN", 29, 0.62), ("JA", 151, 0.74), ("OFFEN", 90, 0.5)): x, z = P(R * 0.76, a); r.text(t, x, cy - 0.07, z, s, INK if a == 90 else WHITE, 0.02, edge=0)
    r.text("HÖHERE", cx, cy - 0.03, cz - 0.6, 0.44, INK, 0.02, edge=0); r.text("MEHRWERTSTEUER?", cx, cy - 0.03, cz - 1.07, 0.44, INK, 0.02, edge=0)
    with r.part(("dreh", "y", (cx, cy, cz), 66, "nicht-0.05", 0.75), ("swing", "y", (cx, cy, cz), 5, 0.75, 0), ("tilt", "y", (cx, cy, cz), -22)): r.poly(vorn([(cx, cy - 0.14, cz - 0.15), (cx + R * 0.62, cy - 0.14, cz), (cx, cy - 0.14, cz + 0.15)]), INK, 0.8)
    r.cyl(cx, cz, cy - 0.22, cy, 0.3, "#3B4250", axis="y", n=26)
    for i, (x, y, k) in enumerate(((-0.4, 4.7, 0.95), (3.35, 4.6, 1.05), (0.75, 3.7, 0.9), (2.3, 3.6, 0.8), (3.0, 4.8, 0.8), (-0.1, 4.9, 0.7))):      # was noch alles kommt
        z = 1.07 if i == 4 else 0.96 if i == 5 else 0
        with r.part(("auf", (x, y, z), f"was{-0.3 + 0.12 * i:+.2f}", "f", 0.6, 10), ("tilt", "z", (x, y, 0), 14 * math.sin(i * 2.2))): r.cb(x, y, z, k, k, k, ["#D9A066", "#C98B52"][i % 2]); r.box(x - 0.1 * k, x + 0.1 * k, y - k / 2 - 0.01, y + k / 2 + 0.01, z, z + k + 0.01, "#F0D2A2", 0.5); r.text("?", x, y - k / 2 - 0.04, z + k * 0.5, 0.8 * k, RED, 0.03, edge=0)
    for i, (x, y, g) in enumerate(((4.7, 10.2, -18), (5.4, 10.8, -26), (-3.4, 11.4, 20))): mensch(r, x, y, 0, i + 6, 1.15, g, handy=i == 1)
    for s in (-1, 1): r.tree(s * 6.4, 11.8, 3.8, "#5CC08A", s); [r.sph(s * (3.6 + 0.62 * i), 13.0, 0.32, 0.42, "#6CC08A", n=14) for i in range(7)]
    r.cloud(-9, 44, 25, 2, 0.6, 1); r.cloud(9, 44, 30, 2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 3 Haushalt: Mauer aus Geld bekommt Lücken → Kamera fährt weiter zur Steuerschraube
def geldboerse(r, x, y, z, b=2.3, d=1.3, h=1.9):
    L, D = "#A5683C", "#7E4A28"; r.box(x - b / 2, x + b / 2, y - d / 2, y + d / 2, z, z + h, L); r.box(x - b / 2 - 0.05, x + b / 2 + 0.05, y - d / 2 - 0.06, y + d / 2, z + h * 0.62, z + h + 0.03, D); r.path([(x - b / 2 + 0.12, y - d / 2 - 0.02, z + h * 0.56), (x - b / 2 + 0.12, y - d / 2 - 0.02, z + 0.12), (x + b / 2 - 0.12, y - d / 2 - 0.02, z + 0.12), (x + b / 2 - 0.12, y - d / 2 - 0.02, z + h * 0.56)], 1.2, "#E7C08F")
    r.disc(x, y - d / 2 - 0.1, z + h * 0.66, 0.15, GOLD, n=22); r.text("DEIN GELD", x, y - d / 2 - 0.04, z + h * 0.32, 0.36, WHITE, 0.02, edge=0)


@room("haushalt", top="#8CCDF3", bot="#FFF6E8", gnd="#EAE4D8", tile=1.8, line="#D8CFBE")
def c3(r):
    reichstag(r, 0, 25, 0, 1.25); y = 9.0
    r.box(-4.3, 4.3, y - 0.3, y + 1.1, 0, 0.5, "#8C93A8"); r.box(-4.0, 4.0, y + 0.62, y + 0.72, 0.5, 6.1, "#B9313C"); r.box(-4.3, 4.3, y - 0.2, y + 1.0, 6.1, 7.25, WHITE); r.text("BUNDESHAUSHALT", 0, y - 0.23, 6.68, 0.78, INK, 0.03, edge=0)
    L = {(2, 1), (3, 1), (5, 2), (1, 3), (2, 3), (4, 4), (5, 4), (6, 4), (3, 6), (6, 6), (1, 6), (6, 1), (0, 5), (4, 7), (7, 3)}; n = 0
    for j in range(9):
        for i in range(8):
            x0, z0 = -4.0 + i, 0.5 + 0.622 * j; k = (i * 3 + j * 5)
            if (i, j) in L:
                n += 1; e = f"grosse{-0.28 + 0.045 * n:+.3f}"; c = (x0 + 0.5, y, z0 + 0.3)
                with r.part(("ab", (c[0] * 1.15, y - 3.2, 0.35), f"grosse+{0.75 + 0.03 * n:.2f}"), ("weg", (c[0] * 0.15, -3.2, 0.35 - c[2]), e, 0.75), ("dreh", "x", c, 150 + 40 * (n % 3), e, 0.75)): bund(r, x0 + 0.02, x0 + 0.98, y, y + 0.6, z0, z0 + 0.6, k, 0.16)
            else: bund(r, x0 + 0.02, x0 + 0.98, y, y + 0.6, z0, z0 + 0.6, k, 0.16)
    for x, yy, h in ((-6.4, 10, 4.2), (5.4, 13, 3.8)): r.tree(x, yy, h, "#5CC08A", x)
    X = 12.1                                                                             # Mittelstand und Industrie melden sich
    fassade(r, X - 7.4, X - 2.6, 15, 0, 5, 3, "#FBE3B8", d=3.4, dach=None, laden="#3F8CF0"); r.box(X + 2.0, X + 7.6, 15, 19, 0, 6.6, "#C8D3E4")
    for i in range(4): a = X + 2.0 + 1.4 * i; platte(r, [(a, 6.6), (a + 1.4, 6.6), (a + 1.4, 7.7)], 15, 19, "#9FB0CB"); rd(r, a + 0.2, a + 1.2, 14.97, 4.4, 5.8, GLAS[i % 3], 0.7); rd(r, a + 0.2, a + 1.2, 14.97, 2.2, 3.6, GLAS[(i + 1) % 3], 0.7)
    for q in (6.3, 7.1):
        r.cyl(X + q, 17, 6, 10.4 + q * 0.2, 0.34, "#D8604F", 0.27, n=18)
        for i in range(4):
            with r.part(("puff", (0.8, 0, 2.6), 3.2, i / 4, (X + q, 17, 10.7 + q * 0.2), 0.3, 1.0)): r.sph(X + q, 17, 10.7 + q * 0.2, 0.55, "#F1F3F7", n=12)
    for x, t, ev in ((X - 5.0, "MITTELSTAND", "mittel"), (X + 4.55, "INDUSTRIE", "industrie")):
        with r.part(("auf", (x, 15.4, 7.8), f"{ev}-0.05", "z")): schild(r, x, 15.4, 10.9, 5.2, 1.5, t, 0.78, BLUE if ev == "mittel" else "#E8773C", WHITE, 7.0)
        for i in range(3):
            s = 1 if ev == "mittel" else -1
            with r.part(("auf", (x + s * 2.7, 15.2, 11.6), f"{ev}{0.25 + 0.1 * i:+.2f}", "s"), ("pulse", (x + s * 2.7, 15.2, 11.6), 0.06, 1.6, -i * 1.2)): r.torus(x + s * 2.6, 15.2, 11.6, 0.4 + 0.34 * i, 0.07, GOLD, axis="y", a0=(-0.22 if s > 0 else 0.78) * math.pi, a1=(0.22 if s > 0 else 1.22) * math.pi, n=18, m=8)
    x, y = X, 6.4; r.box(x - 2.3, x + 2.3, y - 1.1, y + 1.1, 0, 0.85, "#5B6FA8"); r.box(x - 2.45, x + 2.45, y - 1.25, y + 1.25, 0.85, 1.05, "#7F93C9")                                  # Spindelpresse
    for s in (-1, 1): r.box(x + s * 2.0 - 0.2, x + s * 2.0 + 0.2, y - 0.3, y + 0.3, 1.05, 5.2, "#5B6FA8")
    r.box(x - 2.4, x + 2.4, y - 0.55, y + 0.55, 5.2, 6.15, "#5B6FA8"); r.text("STEUERSCHRAUBE", x, y - 0.58, 5.68, 0.5, WHITE, 0.03, edge=0)
    D1, D2 = ("schraube-0.12", 1.0), ("drehen-0.45", 1.0); W = (("weg", (0, 0, -0.55), *D1), ("weg", (0, 0, -0.5), *D2))
    with r.part(*W): r.box(x - 1.45, x + 1.45, y - 0.8, y + 0.8, 3.0, 3.3, "#8794B0"); r.cyl(x, y, 3.3, 3.6, 0.6, "#8794B0", n=26)
    with r.part(*W, ("dreh", "z", (x, y, 0), -300, *D1), ("dreh", "z", (x, y, 0), -300, *D2)):
        r.cyl(x, y, 3.5, 7.7, 0.36, "#C9D0DE", n=24); r.pipe([(x + 0.38 * math.cos(q * 0.5), y + 0.38 * math.sin(q * 0.5), 3.65 + 0.031 * q) for q in range(116)], 0.055, "#7C879E", n=6); r.cyl(x, y, 7.45, 7.95, 0.52, "#8794B0", n=24)
        r.pipe([(x - 2.0, y, 7.7), (x + 2.0, y, 7.7)], 0.13, "#C9D0DE", n=14); [r.sph(x + s * 2.0, y, 7.7, 0.3, RED, n=20) for s in (-1, 1)]
    with r.part(("druck", (x, y, 1.05), 0.72, *D1), ("druck", (x, y, 1.05), 0.64, *D2)): geldboerse(r, x, y, 1.05)
    for i in range(12):                                                                  # Münzen springen heraus und bleiben liegen
        s = (-1) ** i; px, py = x + s * (1.55 + 0.3 * (i % 3)), y - 0.5 - 0.35 * (i // 3); on = py > y - 1.2 and abs(px - x) < 2.3; z = 1.05 if on else 0.0; e = f"schraube{0.25 + 0.09 * i:+.2f}" if i < 6 else f"drehen{-0.2 + 0.09 * (i - 6):+.2f}"
        with r.part(("bogen", (x + s * 0.9 - px, y - 0.4 - py, 2.4 - z), 1.0, e, 0.55)): r.cyl(px, py, z, z + 0.09, 0.27, "#FFCB3D", n=24, cap="#FFD965"); r.text("€", px, py - 0.285, z + 0.045, 0.001, INK, 0.001, edge=0)
    r.cloud(-7, 46, 27, 2, 0.6, 1); r.cloud(9, 46, 25, 2, 0.6, 2); r.cloud(24, 46, 29, 2, 0.6, 3)


# ------------------------------------------------------------------------------------------------ 4 Kasse: Anzeige springt von 19 auf 21 %, Familie am Laufband
def teddy(r, x, y, z, k=1.0):
    B = "#C98B52"; r.sph(x, y, z + 0.32 * k, 0.32 * k, B, n=20); r.sph(x, y - 0.02, z + 0.8 * k, 0.27 * k, B, n=20)
    for s in (-1, 1): r.sph(x + s * 0.22 * k, y, z + 1.0 * k, 0.1 * k, B, n=12); r.sph(x + s * 0.22 * k, y - 0.2 * k, z + 0.12 * k, 0.14 * k, B, n=12); r.sph(x + s * 0.32 * k, y - 0.08 * k, z + 0.42 * k, 0.11 * k, B, n=12); r.sph(x + s * 0.1 * k, y - 0.26 * k, z + 0.85 * k, 0.03 * k, INK, n=8)
    r.sph(x, y - 0.24 * k, z + 0.74 * k, 0.1 * k, "#F3DDBE", n=12)


def waren(r, i, x, y, z):
    if i == 0: r.box(x - 0.75, x + 0.75, y - 0.06, y + 0.06, z + 0.14, z + 1.08, "#23262F"); rd(r, x - 0.68, x + 0.68, y - 0.08, z + 0.21, z + 1.01, "#6FB4EE", 0); r.poly([(x - 0.5, y - 0.09, z + 0.21), (x - 0.2, y - 0.09, z + 0.21), (x + 0.3, y - 0.09, z + 1.01), (x, y - 0.09, z + 1.01)], "#A9D5F7", 0); r.box(x - 0.3, x + 0.3, y - 0.18, y + 0.18, z, z + 0.05, "#23262F", 0.6); r.box(x - 0.05, x + 0.05, y - 0.03, y + 0.05, z, z + 0.16, "#23262F", 0.4)
    if i == 1: r.box(x - 0.5, x + 0.5, y - 0.3, y + 0.3, z, z + 0.42, "#F3E3C6"); r.box(x - 0.53, x + 0.53, y - 0.33, y + 0.33, z + 0.34, z + 0.52, RED); r.text("SCHUHE", x, y - 0.32, z + 0.17, 0.2, INK, 0.01, edge=0)
    if i == 2: r.box(x - 0.45, x + 0.45, y - 0.4, y + 0.4, z, z + 1.05, WHITE); r.disc(x, y - 0.42, z + 0.45, 0.31, "#C9D0DE", n=30); r.disc(x, y - 0.44, z + 0.45, 0.22, "#7FB6E8", n=28); r.box(x - 0.36, x - 0.05, y - 0.42, y - 0.4, z + 0.86, z + 0.97, "#8FA3C8", 0.4); r.disc(x + 0.25, y - 0.42, z + 0.91, 0.06, INK, n=12, edge=0)
    if i == 3: teddy(r, x, y, z, 0.95)
    if i == 4: r.box(x - 0.42, x + 0.42, y - 0.2, y + 0.2, z, z + 0.7, "#35B98A"); r.torus(x, y, z + 0.7, 0.2, 0.035, "#23262F", a0=0, a1=math.pi, n=18, m=8); r.disc(x, y - 0.22, z + 0.36, 0.17, WHITE, n=20, edge=0.6)


def regal(r, x0, x1, y, h, n, s=0):
    r.box(x0, x1, y, y + 0.7, 0, h, "#F7F3EA"); C = ["#F3A33B", "#5AA9F0", "#E8615A", "#35B98A", "#8E6BE8", "#FFD35C", "#F5C6BC"]
    for j in range(n):
        z = 0.35 + j * (h - 0.4) / n; r.box(x0 + 0.08, x1 - 0.08, y - 0.12, y, z - 0.12, z, "#C98B52", 0.7); X = x0 + 0.2; i = 0
        while X < x1 - 0.55: b = 0.34 + 0.1 * ((i * 5 + j * 3 + s) % 4); g = 0.45 + 0.09 * ((i * 7 + j + s) % 5); r.box(X, X + b, y - 0.1, y - 0.01, z, z + g, C[(i * 3 + j * 2 + s) % 7], 0.6); X += b + 0.06; i += 1


@room("kasse", top="#CFE7F8", bot="#FFFDFB", gnd="#EFE7DC", tile=1.6, line="#DDD2C2")
def c4(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#FBF4E9"); r.box(-14, 14, 8.9, 9, 4.9, 5.1, "#E8773C", 0.6); [regal(r, -8.4 + 3.4 * i, -5.3 + 3.4 * i, 8.1, 4.5, 4, i) for i in range(5)]
    x, y, z = 0.55, 7.9, 5.5          # Anzeigetafel
    r.box(x - 3.0, x + 3.0, y, y + 0.45, z, z + 3.45, "#2C3754"); r.text("MEHRWERTSTEUER", x, y - 0.03, z + 2.98, 0.56, WHITE, 0.02, edge=0)
    for a, b in ((-2.7, -0.95), (-0.8, 0.95), (1.1, 2.7)): r.box(x + a, x + b, y - 0.05, y, z + 0.25, z + 2.55, "#1B2338", 0.7)
    r.text("%", x + 1.9, y - 0.09, z + 1.4, 1.6, WHITE, 0.02, edge=0); [r.text(t, x + q, y - 0.09, z + 1.4, 2.0, "#FF6B6F", 0.02, edge=0) for t, q in (("2", -1.82), ("1", 0.07))]
    for t, a, b, d in (("1", -2.7, -0.95, 0.0), ("9", -0.8, 0.95, 0.09)):              # alte Ziffern klappen weg
        with r.part(("ab", (x, y - 0.5, z + 0.25), f"einund{0.18 + d:+.2f}"), ("dreh", "x", (x, y - 0.1, z + 0.22), 88, f"einund{-0.16 + d:+.2f}", 0.36)): r.box(x + a, x + b, y - 0.17, y - 0.11, z + 0.25, z + 2.55, "#34415F", 0.7); r.text(t, x + (a + b) / 2, y - 0.2, z + 1.4, 2.0, WHITE, 0.02, edge=0)
    r.box(-0.2, 7.5, 3.4, 4.7, 0, 1.0, "#5B8FD0"); r.box(-0.3, 7.6, 3.3, 4.8, 1.0, 1.12, "#C9D0DE"); r.box(0.9, 7.5, 3.5, 4.6, 1.12, 1.16, "#2F3546"); [r.box(-0.05 + 1.5 * i, 1.3 + 1.5 * i, 3.36, 3.4, 0.15, 0.85, "#78A7E0", 0.6) for i in range(5)]    # Laufband
    for i, (q, v) in enumerate(((4.3, 0), (5.95, 1), (7.3, 2), (8.5, 3), (9.7, 4), (11.2, 0))):
        with r.part(("weg", (q, 0, 0), FEST, 0.1), ("band", (-0.52, 0, 0), "dinge+0.4")): waren(r, v, 0, 4.0, 1.16)
    x = 0.25; r.box(x - 0.5, x + 0.5, 3.6, 4.4, 1.12, 1.65, "#3E4860"); [r.box(x - 0.4 + 0.2 * (i % 4), x - 0.25 + 0.2 * (i % 4), 3.55, 3.6, 1.2 + 0.14 * (i // 4), 1.29 + 0.14 * (i // 4), [WHITE, "#FFD35C"][i % 2], 0.3) for i in range(12)]; r.pipe([(x, 4.1, 1.65), (x, 4.1, 2.7)], 0.06, "#6B7288")
    r.box(x - 1.05, x + 1.05, 3.95, 4.2, 2.65, 3.6, "#23262F"); rd(r, x - 0.95, x + 0.95, 3.93, 2.75, 3.5, "#173B2E", 0)
    with r.part(("ab", (x, 3.9, 3.1), "tausend-0.1")): r.text("0,00 €", x, 3.9, 3.12, 0.5, "#6FE3B0", 0.01, edge=0)
    with r.part(("auf", (x, 3.9, 3.1), "tausend+0.02", "s")): r.text("1.800 €", x, 3.9, 3.12, 0.56, "#8CFFCB", 0.01, edge=0)
    for i, (a, b, k, j) in enumerate(((1.75, 5.7, 1.72, 3), (3.05, 5.8, 1.82, 8), (2.4, 5.25, 1.34, 2), (3.65, 5.3, 1.18, 5))):
        with r.part(("auf", (a, b, 0), f"familie{-0.25 + 0.09 * i:+.2f}", "s")): mensch(r, a, b, 0, j, k, -10 + 6 * i, handy=False)


# ------------------------------------------------------------------------------------------------ 5 Aufs Jahr: 12 Monate × 30 €, beim Händler gehen die Preisschilder hoch
@room("jahr", top="#D9E6F8", bot="#FFFDF8", gnd="#E9DDCB", tile=1.6, line="#D6C6AE")
def c5(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#EEF4FB"); r.box(-9, 9, 8.88, 9, 0, 1.0, WHITE); y, x0, z0 = 6.2, -1.75, 3.3
    r.box(x0 - 0.25, x0 + 5.45, y, y + 0.25, z0 - 0.25, z0 + 4.75, "#C98B52"); r.box(x0 - 0.1, x0 + 5.3, y - 0.03, y, z0 - 0.1, z0 + 4.6, "#F7F3EA", 0.6)
    for i, m in enumerate("JAN FEB MÄR APR MAI JUN JUL AUG SEP OKT NOV DEZ".split()):
        x, z = x0 + 1.3 * (i % 4), z0 + 1.5 * (2 - i // 4); X = x + 0.65; r.box(x + 0.06, x + 1.24, y - 0.1, y - 0.03, z + 0.06, z + 1.42, WHITE, 0.8); r.box(x + 0.06, x + 1.24, y - 0.12, y - 0.03, z + 1.0, z + 1.42, BLUE, 0.6); r.text(m, X, y - 0.14, z + 1.21, 0.31, WHITE, 0.01, edge=0)
        with r.part(("auf", (X, y - 0.15, z + 0.52), f"rund{-0.02 + 0.075 * i:+.3f}", "s")): rd(r, x + 0.1, x + 1.2, y - 0.13, z + 0.1, z + 0.97, "#FFE9E6", 0); r.text("+30 €", X, y - 0.16, z + 0.54, 0.39, RED, 0.02, edge=0)
    r.box(-0.1, 4.2, 3.2, 4.4, 0, 1.0, "#35B98A"); r.box(-0.25, 4.35, 3.05, 4.55, 1.0, 1.15, "#F7E3C2"); [r.box(0.05 + 1.05 * i, 0.95 + 1.05 * i, 3.16, 3.2, 0.15, 0.85, "#5CCBA2", 0.6) for i in range(4)]; mensch(r, 1.35, 5.2, 0, 4, 1.32, -4, handy=False)
    for i, (x, v) in enumerate(((0.45, 1), (2.15, 3), (3.4, 4))):                       # Waren mit Preisschild
        waren(r, v, x, 3.9, 1.15)
        with r.part(("heb", 0.3, "haendler-0.05", 0.5), ("swing", "y", (x + 0.3, 3.3, 1.95), 5, 0.8, i)): platte(r, [(x + 0.02, 1.35), (x + 0.75, 1.35), (x + 0.75, 1.75), (x + 0.38, 2.0), (x + 0.02, 1.75)], 3.28, 3.32, "#FFE27A", 0.8); r.text("€", x + 0.38, 3.25, 1.58, 0.36, INK, 0.01, edge=0)
        with r.part(("auf", (x + 0.38, 3.25, 2.3), f"haendler{0.12 + 0.12 * i:+.2f}", "s"), ("bob", (0, 0, 0.06), 1.3, i)): pfeil(r, x + 0.38, 3.22, 2.4, 0.36)
    w6.weihnachtsbaum(r, 5.2, 7.8, 4.8)


# ------------------------------------------------------------------------------------------------ 6 Die Tür ist nicht zu: Spalt, Licht, 21 % dahinter; Leute antworten
@room("tuer", top="#F3E3D0", bot="#FFFDF9", gnd="#E7D6BE", tile=1.8, line="#D3BF9F")
def c6(r):
    a, b, h, Y = -1.0, 2.9, 7.6, 9.0; W = "#F6EFE4"; r.box(-14, a, Y, Y + 0.5, 0, 24, W, 0); r.box(b, 14, Y, Y + 0.5, 0, 24, W, 0); r.box(a, b, Y, Y + 0.5, h, 24, W, 0); [r.box(p, q, Y - 0.12, Y, 0, 1.1, "#E3D3BC") for p, q in ((-14, a - 0.4), (b + 0.4, 14))]
    r.box(a - 0.4, a, Y - 0.2, Y + 0.6, 0, h + 0.4, "#B9783F"); r.box(b, b + 0.4, Y - 0.2, Y + 0.6, 0, h + 0.4, "#B9783F"); r.box(a, b, Y - 0.2, Y + 0.6, h, h + 0.4, "#B9783F")
    r.box(-5, 8, 14, 14.2, 0, 14, "#FFE793"); r.poly([(-5, Y + 0.5, 0.01), (8, Y + 0.5, 0.01), (8, 14, 0.01), (-5, 14, 0.01)], "#FFF0B8", 0); r.text("21 %", 0.55, 13.6, 5.5, 2.0, RED, 0.25, edge=0.8)
    A = ("tuer-0.2", 1.0); B = ("wuerdest-0.1", 1.1)
    with r.part(("dreh", "z", (b, Y, 0), -50, *A), ("dreh", "z", (b, Y, 0), -28, *B), ("swing", "z", (b, Y, 0), 1.6, 0.45, 0)):
        r.box(a + 0.03, b, Y - 0.12, Y + 0.12, 0.05, h - 0.03, "#C98B52"); [r.box(p, q, Y - 0.17, Y + 0.17, u, v, "#D9A066", 0.8) for p, q in ((a + 0.4, a + 1.75), (b - 1.75, b - 0.4)) for u, v in ((0.5, 3.0), (5.9, 7.1))]
        r.sph(a + 0.35, Y - 0.32, 3.5, 0.2, GOLD, n=20); r.cyl(a + 0.35, 3.5, Y - 0.3, Y - 0.1, 0.08, GOLD, axis="y", n=14)
        with r.part(("auf", (0.95, Y - 0.2, 5.6), "nichts-0.15", "s"), ("swing", "y", (0.95, Y - 0.2, 5.7), 3, 0.6, 0)): r.box(-0.65, 2.55, Y - 0.32, Y - 0.2, 3.35, 5.4, WHITE); r.path([(0.1, Y - 0.26, 5.4), (0.95, Y - 0.2, 6.0), (1.8, Y - 0.26, 5.4)], 2.4, "#6B7288"); r.text("NOCH NICHT", 0.95, Y - 0.35, 4.8, 0.48, INK, 0.02, edge=0); r.text("BESCHLOSSEN", 0.95, Y - 0.35, 4.0, 0.43, RED, 0.02, edge=0)
    for i, (x, y, k, t, c) in enumerate(((0.15, 6.5, 1.22, "NEIN", RED), (1.42, 6.0, 1.26, "JA", BLUE), (2.72, 6.4, 1.2, "?", "#6B7288"), (3.95, 6.0, 1.24, "NEIN", RED))):
        mensch(r, x, y, 0, i + 1, k, 10 - 6 * i); blase(r, x, y, 2.0 * k + (0.2 if i % 2 else 0.6), 0.62, t, c, f"mitmachen{0.15 + 0.17 * i:+.2f}")
    for s, x in ((-1, -4.3), (1, 5.6)): r.cyl(x, 8.0, 0, 0.8, 0.5, "#D98A5A", 0.6); r.tree(x, 8.0, 3.4, "#4DB884", s)


if __name__ == "__main__":
    w.main()
