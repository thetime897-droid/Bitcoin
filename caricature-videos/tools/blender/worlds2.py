"""Story-Orte „Kipp-Turm“ (12 Stationen) – gleicher Look wie worlds.py, aber Orte bauen sich auf und reagieren auf Wort-Ereignisse.

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds2.py OUTDIR [--only a,b]     → OUTDIR/<raum>.npz, worlds.json, phys.npz (Einsturz)
Bewegungen siehe tools/storyrender.py (auf, ab, domino, weg, hinher, wackel, stempel, schein, blas, phys …). Zeiten = Sekunden seit Ankunft
oder Ereignis-Name („stein+0.2“) aus dem Plan.
"""
import math
import sys
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import worlds as w  # noqa: E402

w.R.clear()
room, INK, TAU = w.room, w.INK, w.TAU
WOOD = ["#EBC793", "#E3B87C", "#F1D3A4"]
L, D, H = 3.0, 1.0, 0.62                      # Turm-Stein
LAB = {2: ("JOBS", "#FF8A3D"), 4: ("AKTIEN", "#8E6BE8"), 6: ("HYPOTHEK", "#E2574C"), 8: ("AAA", "#F2B632"), 10: ("RENTE", "#35B98A"), 12: ("VERTRAUEN", "#3F8CF0")}


def stones(n, miss=()):
    """→ (Ebene, Nr, Mitte, Maße); gerade Ebene: Steine längs x (vorn = Nr 0), ungerade: längs y"""
    for l in range(n):
        for k in range(3):
            if (l, k) in miss: continue
            yield l, k, ((k - 1) * D, 0, H * (l + 0.5)) if l % 2 else (0, (k - 1) * D, H * (l + 0.5)), (D, L, H) if l % 2 else (L, D, H)


def stone(r, X, Y, l, k, c, d, lab=True):
    g = 0.025; col = LAB[l][1] if lab and l in LAB and k == 0 else WOOD[(l * 5 + k * 7) % 3]
    r.box(X + c[0] - d[0] / 2 + g, X + c[0] + d[0] / 2 - g, Y + c[1] - d[1] / 2 + g, Y + c[1] + d[1] / 2 - g, c[2] - d[2] / 2 + 0.012, c[2] + d[2] / 2 - 0.012, col)
    if lab and l in LAB and k == 0: r.text(LAB[l][0], X, Y - D * 1.5 - 0.02, c[2], 0.40, "#FFFFFF", 0.03, edge=0)
    elif l % 2 == 0 and k == 0:                                                   # Maserung
        for q in (-0.12, 0.1): r.ln((X - 1.25, Y - 1.5 + g - 0.01, c[2] + q), (X + (0.7 if q > 0 else 1.2), Y - 1.5 + g - 0.01, c[2] + q), 0.5, "#C99A5B")


def tower(r, X, Y, n=16, miss=(), ops=None, skip=()):
    for l, k, c, d in stones(n, miss):
        if (l, k) in skip: continue
        o = ops(l, k) if ops else None
        if o:
            with r.part(*o): stone(r, X, Y, l, k, c, d)
        else: stone(r, X, Y, l, k, c, d)


def peg(r, x, y, z, c, k=1.0, tie="#2A2E45", skin="#F6CFA8"):
    """Spielfigur im Büro-Look"""
    r.cyl(x, y, z, z + 0.95 * k, 0.34 * k, c, 0.17 * k, n=20); r.sph(x, y, z + 1.18 * k, 0.27 * k, skin); r.poly([(x - 0.07 * k, y - 0.27 * k, z + 0.86 * k), (x + 0.07 * k, y - 0.27 * k, z + 0.86 * k), (x, y - 0.33 * k, z + 0.42 * k)], tie, 0.5)
    for q in (-1, 1): r.disc(x + q * 0.09 * k, y - 0.265 * k, z + 1.2 * k, 0.035 * k, INK, n=10, edge=0)


def bot(r, x, y, z, k=1.0, c="#BFD4F5", eye="#22B6E8", ph=0.0):
    r.cb(x, y, z, 0.62 * k, 0.5 * k, 0.62 * k, c); r.cb(x, y, z + 0.7 * k, 0.74 * k, 0.56 * k, 0.54 * k, "#E6EEFB"); r.poly([(x - 0.29 * k, y - 0.3 * k, z + 0.8 * k), (x + 0.29 * k, y - 0.3 * k, z + 0.8 * k), (x + 0.29 * k, y - 0.3 * k, z + 1.14 * k), (x - 0.29 * k, y - 0.3 * k, z + 1.14 * k)], "#2F3B6B", 0.6)
    for q in (-1, 1):
        with r.part(("blink", (x + q * 0.13 * k, y - 0.31 * k, z + 0.97 * k), 0.33, ph + 2)): r.disc(x + q * 0.13 * k, y - 0.32 * k, z + 0.97 * k, 0.065 * k, eye, n=14, edge=0)
    r.cyl(x, y, z + 1.24 * k, z + 1.42 * k, 0.03 * k, INK, n=8, edge=0); r.sph(x, y, z + 1.47 * k, 0.07 * k, "#E2574C", n=10)
    for q in (-1, 1):
        with r.part(("swing", "x", (x + q * 0.4 * k, y, z + 0.5 * k), 22, 2.2, ph + q)): r.cb(x + q * 0.41 * k, y - 0.16 * k, z + 0.18 * k, 0.14 * k, 0.44 * k, 0.14 * k, c)


def desk(r, x, y, z, c="#F7E3C2", mon="#3A4A7C", scr="#8FE0C2"):
    r.cb(x, y, z + 0.62, 1.5, 0.75, 0.08, c); [r.cb(x + q * 0.66, y, z, 0.07, 0.6, 0.62, "#C9CEDB", 0.7) for q in (-1, 1)]
    r.cb(x + 0.36, y - 0.08, z + 0.72, 0.62, 0.05, 0.42, mon); r.poly([(x + 0.09, y - 0.12, z + 0.77), (x + 0.63, y - 0.12, z + 0.77), (x + 0.63, y - 0.12, z + 1.09), (x + 0.09, y - 0.12, z + 1.09)], scr, 0.4)


def house(r, x, y, z, k=1.0, c="#FFD27A", roof="#E2574C", d=1.0):
    a, h = 0.5 * k, 0.62 * k; r.box(x - a, x + a, y - d * a, y + d * a, z, z + h, c); y0, y1, o = y - d * a - 0.06 * k, y + d * a, 0.08 * k
    for P in ([(x - a - o, y0, z + h), (x + a + o, y0, z + h), (x, y0, z + h + 0.42 * k)], [(x - a - o, y0, z + h), (x, y0, z + h + 0.42 * k), (x, y1, z + h + 0.42 * k), (x - a - o, y1, z + h)], [(x + a + o, y0, z + h), (x, y0, z + h + 0.42 * k), (x, y1, z + h + 0.42 * k), (x + a + o, y1, z + h)]): r.poly(P, roof)
    f = y - d * a - 0.015
    r.poly([(x - 0.12 * k, f, z), (x + 0.12 * k, f, z), (x + 0.12 * k, f, z + 0.36 * k), (x - 0.12 * k, f, z + 0.36 * k)], "#8A5A3A", 0.6)
    for q in (-0.32, 0.32): r.poly([(x + (q - 0.1) * k, f, z + 0.2 * k), (x + (q + 0.1) * k, f, z + 0.2 * k), (x + (q + 0.1) * k, f, z + 0.42 * k), (x + (q - 0.1) * k, f, z + 0.42 * k)], "#BFE6FF", 0.6)


def skyline(r, y, cols, hs, x0=-24, st=4.0, win="#FFFFFF", base=0.0, grow=True):
    for i, h in enumerate(hs):
        x = x0 + i * st; c = cols[i % len(cols)]; f = (lambda: (r.box(x, x + st * 0.86, y, y + 3, base, base + h, c), r.window_grid(x + 0.25, x + st * 0.86 - 0.25, y - 0.03, base + 0.9, base + h - 0.5, 3, max(2, int(h / 1.7)), win, 0.35, 0.4, 0.5)))
        if grow:
            with r.part(("auf", (x + st / 2, y, base), 0.15 + 0.05 * (i * 5 % 9), "z")): f()
        else: f()


def bench(r, x, y):
    r.cb(x, y, 0.45, 1.7, 0.5, 0.1, "#C98B52"); r.cb(x, y + 0.24, 0.75, 1.7, 0.08, 0.35, "#C98B52"); [r.cb(x + q, y, 0, 0.1, 0.45, 0.45, "#5B6178") for q in (-0.7, 0.7)]


def lamp(r, x, y, h=4.2):
    r.cyl(x, y, 0, h, 0.07, "#5B6178", n=10); r.sph(x, y, h + 0.18, 0.26, "#FFF1B8"); r.cyl(x, y, 0, 0.25, 0.2, "#5B6178", n=14)


# ------------------------------------------------------------------------------------------------ 1 Turm-Platz
@room("turm", top="#8FD3F4", bot="#F3FBFF", gnd="#EAF1E4", tile=2.0, line="#CFDCC6")
def turm(r):
    r.cyl(0.95, 2.4, 0, 0.16, 3.2, "#F7F3E8", n=56); r.cyl(0.95, 2.4, 0.16, 0.24, 2.9, "#FFFFFF", n=56)
    with r.part(("wackel", (0.95, 2.4, 0.2), 0.35, 3.1, "kippen-0.55", "ki+0.7", 5.2)):
        with r.part(("bob", (0, 0, 0), 0.1, 0)):
            pass
        r2 = r; X, Y = 0.95, 2.4
        for l, k, c, d in stones(16, {(5, 0), (9, 2), (11, 0)}):
            c = (c[0], c[1], c[2] + 0.24)
            if l in LAB and k == 0:
                with r.part(("pulse", (X, Y - 1.4, c[2]), 0.0, 1, 0)): stone(r2, X, Y, l, k, c, d)
            else: stone(r2, X, Y, l, k, c, d)
    skyline(r, 34, ["#BCD8F2", "#CFE3F5", "#C7D2F0", "#D8E9F7"], [9, 14, 11, 18, 8, 12, 20, 10, 15, 9, 13, 17, 8], x0=-27, grow=False)
    for x, y, h, p in ((-3.6, 6, 3.6, 0), (4.9, 7, 4.2, 1), (-5.6, 11, 4.6, 2), (6.8, 13, 4.4, 3), (-8.6, 17, 5, 1.4)): r.tree(x, y, h, "#5CC08A" if p != 2 else "#74CC8E", p)
    bench(r, -3.6, 4.0); lamp(r, -2.9, 8.4, 4.8); lamp(r, 5.6, 5.0, 4.4); r.flag(-6.3, 14, 5.2, 2.2, 1.3, ["#3F8CF0", "#FFFFFF", "#35B98A"])
    for x, y, z, k in ((-6, 30, 17, 1.6), (6, 28, 20, 1.4), (0, 40, 27, 2.0)): r.cloud(x, y, z, k, 0.6, x)
    for i, (x, y) in enumerate(((-3.0, 2.6), (4.6, 3.2), (-4.6, 7.6))):          # Tauben
        with r.part(("bob", (0.25, 0, 0), 0.4, i)): r.sph(x, y, 0.2, 0.16, "#AEB7CC", sx=1.4); r.sph(x + 0.2, y, 0.38, 0.09, "#8792AD", n=12)


# ------------------------------------------------------------------------------------------------ 2 + 12 Büro (KI ersetzt die Hälfte / alle noch da)
SEAT = [(x, y, z) for y, z in ((5.6, 0.7), (8.4, 1.9), (11.2, 3.1)) for x in (-3.05, -1.02, 1.02, 3.05)]
def office(r, ersetzt):
    for y, z in ((5.6, 0.7), (8.4, 1.9), (11.2, 3.1)): r.box(-9, 9, y - 1.2, y + 1.6, 0, z, "#F3EDE2" if z < 1 else "#EAE2D3" if z < 2 else "#E1D8C6")
    r.box(-9, 9, 13.4, 13.7, 0, 9.5, "#DCEBFA")
    for i in range(6): x = -8.4 + i * 2.85; r.poly([(x, 13.36, 5.0), (x + 2.4, 13.36, 5.0), (x + 2.4, 13.36, 8.8), (x, 13.36, 8.8)], "#A9DCF7", 1); r.ln((x + 1.2, 13.33, 5.0), (x + 1.2, 13.33, 8.8), 1.6, "#FFFFFF"); r.poly([(x + 0.2, 13.34, 5.0), (x + 0.9, 13.34, 5.0), (x + 0.9, 13.34, 6.2 + (i * 7 % 5) * 0.35), (x + 0.2, 13.34, 6.2 + (i * 7 % 5) * 0.35)], "#8FC3E8", 0.5)
    col = ["#FF8A3D", "#3F8CF0", "#35B98A", "#E2574C", "#8E6BE8", "#F2B632"]; weg = {1, 3, 4, 6, 9, 11}
    for i, (x, y, z) in enumerate(SEAT):
        with r.part(("auf", (x, y, z), 0.12 + 0.045 * i, "z")): desk(r, x, y - 0.55, z)
        op = [("auf", (x, y, z), 0.3 + 0.05 * i, "s")]
        if ersetzt and i in weg:
            e = f"haelfte+{0.02 + 0.13 * sorted(weg).index(i):.2f}"
            with r.part(*op, ("ab", (x, y + 0.3, z + 0.6), e)):
                with r.part(("swing", "y", (x, y, z), 3, 0.6, i)): peg(r, x, y + 0.25, z + 0.35, col[i % 6])
            with r.part(("auf", (x, y + 0.3, z + 0.4), e + "" if False else f"haelfte+{0.2 + 0.13 * sorted(weg).index(i):.2f}", "s")): bot(r, x, y + 0.25, z + 0.35, ph=i)
        else:
            with r.part(*op):
                with r.part(("swing", "y", (x, y, z), 3, 0.6, i)): peg(r, x, y + 0.25, z + 0.35, col[i % 6])
    for s in (-1, 1):
        x = s * 5.0; r.cyl(x, 4.0, 0, 0.7, 0.42, "#F2F4F8", 0.5); r.tree(x, 4.0, 2.4, "#4DB884", s)
        if not ersetzt: bot(r, s * 2.0, 2.35, 0.62, 1.15, ph=s)
    # Tisch vorn: der Panda steht dahinter (Bild wird an der Tischkante abgeschnitten)
    r.box(-2.6, 2.6, 0.55, 1.25, 1.16, 1.28, "#F7E3C2"); r.box(-2.45, 2.45, 0.62, 1.2, 0, 1.16, "#FFFFFF"); r.poly([(-2.45, 0.6, 0.86), (2.45, 0.6, 0.86), (2.45, 0.6, 0.98), (-2.45, 0.6, 0.98)], "#12A66E", 0.6)
    r.cb(-1.95, 0.95, 1.28, 0.62, 0.36, 0.08, "#FFFFFF"); r.cb(-1.95, 0.95, 1.36, 0.6, 0.34, 0.05, "#DDE7FF"); r.cyl(2.05, 0.95, 1.28, 1.6, 0.15, "#F2B632", n=18)
    for q in (-1, 0, 1): r.ln((2.05 + q * 0.06, 0.95, 1.6), (2.05 + q * 0.13, 0.92, 1.92), 2.5, ["#E2574C", "#3F8CF0", "#35B98A"][q + 1])


@room("buero", top="#CFE7F8", bot="#FBFDFF", gnd="#EFE7DA", tile=1.6, line="#DACDB9")
def buero(r): office(r, True)
@room("buero2", top="#CFE7F8", bot="#FBFDFF", gnd="#EFE7DA", tile=1.6, line="#DACDB9")
def buero2(r): office(r, False)


# ------------------------------------------------------------------------------------------------ 3 Domino-Straße (ohne Panda)
DOM = [(0, "JOB", "WEG", "#FF8A3D", "job"), (9, "AKTIEN", "VERKAUFT", "#8E6BE8", "aktien"), (18, "ERSPARTES", "WEG", "#35B98A", "erspart"), (27, "HYPOTHEK", "GEPLATZT", "#E2574C", "hypo")]
@room("domino", top="#9ED8F5", bot="#FFF3E8", gnd="#F6D9C8", tile=3.0, line="#E9C3AE")
def domino(r):
    r.box(-2.6, 2.6, -8, 32.6, 0, 0.12, "#FFF6EC")
    def one(y, wd, h, d, col, ev, la=None):
        nx = 1.8 * 0.93
        with r.part(("domino", (0, y + d, 0.12), ev, math.degrees(math.asin(min(0.95, (1.8 - d) / h))) if la is None else 82, 0.2 if la is None else 0.42, 78 if la is None else 84)):
            r.box(-wd / 2, wd / 2, y, y + d, 0.12, 0.12 + h, col)
            if la:
                r.disc(-wd / 2 + 0.72, y - 0.02, h - 0.62, 0.44, "#FFFFFF"); r.text(la[2], -wd / 2 + 0.72, y - 0.05, h - 0.62, 0.62, col, 0.03, edge=0)
                s0 = min(0.98, 0.98 * 5.4 / max(5.4, len(la[0]))); s1 = min(0.86, 0.86 * 6 / max(6, len(la[1]))); r.text(la[0], 0, y - 0.03, h * 0.55, s0, "#FFFFFF", 0.03, edge=0); r.text(la[1], 0, y - 0.03, h * 0.55 - 1.05, s1, "#FFFFFF", 0.03, edge=0)
            else:
                for q in range(1 + int(y * 7) % 3): r.disc((q - (int(y * 7) % 3) / 2) * 0.6, y - 0.02, 0.12 + h * 0.62, 0.17, "#FFFFFF")
                r.ln((-wd / 2 + 0.2, y - 0.01, 0.12 + h * 0.4), (wd / 2 - 0.2, y - 0.01, 0.12 + h * 0.4), 1.2)
    small = ["#FFD27A", "#8FD3F4", "#F7A8C4", "#A7E3C2"]
    for i, (y, a, b, c, e) in enumerate(DOM):
        one(y, 4.3, 4.4, 0.55, c, e, (a, b, str(i + 1)))
        if i < 3:
            for q in range(1, 5): one(y + q * 1.8, 2.5, 2.7, 0.36, small[(i + q) % 4], f"{e}+{0.07 + 0.105 * q:.2f}")
    with r.part(("kipp", "x", (0, 32.4, 0), 13, "haus", 3.2)):
        with r.part(("wackel", (0, 33, 0), 0.0, 1.3, "haus", "haus+0.9", 26)): house(r, 0, 34.6, 0.1, 5.4, "#FFE2A8", "#C94A41", 0.8)
    for i in range(9):
        for s in (-1, 1):
            y = -1 + i * 4.4
            with r.part(("auf", (s * 6, y, 0), 0.15 + 0.07 * i, "z")):
                if (i + (s > 0)) % 2: house(r, s * (5.2 + (i % 3) * 0.7), y, 0, 2.3, ["#FFE9C7", "#E3F1FF", "#FFE0E6", "#E4F6EA"][(i + (s > 0)) % 4], ["#E2574C", "#3F8CF0", "#8E6BE8", "#35B98A"][(i * 3 + (s > 0)) % 4])
                else: r.tree(s * 4.6, y, 3.2, "#6CC894", i)
    for x, y, z, k in ((-9, 44, 15, 1.8), (8, 46, 18, 1.6), (0, 60, 24, 2.4)): r.cloud(x, y, z, k, 0.6, x)


# ------------------------------------------------------------------------------------------------ 4 Bankhalle „AAA“
@room("halle", top="#D9D3F5", bot="#FCFAFF", gnd="#ECE8F7", tile=1.8, line="#D2CBE8")
def halle(r):
    r.box(-10, 10, 13, 13.4, 0, 12, "#E9E3FA")
    for i, x in enumerate((-7.4, -4.4, 4.4, 7.4)):
        with r.part(("auf", (x, 11, 0), 0.15 + 0.08 * i, "z")): r.cyl(x, 11, 0.4, 8.4, 0.55, "#FFFFFF", 0.48, ribs=8); r.cb(x, 11, 0, 1.5, 1.5, 0.4, "#D8D0EE"); r.cb(x, 11, 8.4, 1.6, 1.6, 0.4, "#D8D0EE")
    r.box(-9, 9, 10.3, 12, 8.8, 9.7, "#F7F4FF")
    r.box(-4.0, 4.0, 5.2, 6.8, 0, 0.5, "#CFC5EC"); r.box(-3.7, 3.7, 5.5, 6.6, 0.5, 3.55, "#BDB0E4"); r.box(-3.9, 3.9, 5.3, 6.7, 3.55, 3.8, "#F2B632")
    for i in range(3):
        x = -2.45 + i * 2.45
        with r.part(("auf", (x, 6, 3.8), f"aaa+{0.02 + 0.17 * i:.2f}", "f", 0.4, 9)):
            with r.part(("bob", (0, 0, 0.05), 0.5, i)): r.text("A", x, 6.0, 5.35, 4.1, "#FFC22E", 0.7, edge=0)
    for i, (x, y, c) in enumerate(((-2.75, 4.0, "#3F8CF0"), (2.75, 4.0, "#35B98A"), (-3.75, 7.4, "#E2574C"), (3.75, 7.4, "#FF8A3D"))):
        with r.part(("auf", (x, y, 0), f"mensch+{0.05 + 0.14 * i:.2f}", "s")):
            with r.part(("swing", "y", (x, y, 0), 3, 0.55, i)): peg(r, x, y, 0, c, 1.75); r.cb(x + 0.62, y - 0.3, 0.35, 0.5, 0.2, 0.38, "#A8703F"); r.torus(x + 0.62, y - 0.3, 0.78, 0.1, 0.03, "#7A4E28", n=14, m=6)
        with r.part(("auf", (x, y - 0.4, 3.0), f"schuldner+{0.05 + 0.11 * i:.2f}", "s")): r.cyl(x, 3.05, y - 0.5, y - 0.38, 0.42, "#12A66E", axis="y", n=26); r.path([(x - 0.2, y - 0.56, 3.05), (x - 0.05, y - 0.56, 2.88), (x + 0.22, y - 0.56, 3.24)], 4, "#FFFFFF")
    for s in (-1, 1):
        with r.part(("swing", "y", (s * 5.6, 8, 9), 2, 0.3, s)): r.poly([(s * 5.6 - 0.8, 8, 9), (s * 5.6 + 0.8, 8, 9), (s * 5.6 + 0.8, 8, 4.6), (s * 5.6, 8, 3.9), (s * 5.6 - 0.8, 8, 4.6)], "#8E6BE8"); r.disc(s * 5.6, 7.96, 6.6, 0.5, "#F2B632")
    r.box(-1.7, 1.7, -7, 5.2, 0.005, 0.02, "#C94A6B", 0.6)


# ------------------------------------------------------------------------------------------------ 5 Hypotheken-Berg (ohne Panda): 1 Haus = 0,5 Bio. $
@room("berg", top="#8ED0F2", bot="#F2FBFF", gnd="#CFEBC2", tile=0, line="#BCDFAE")
def berg(r):
    RC = ["#E2574C", "#3F8CF0", "#8E6BE8", "#35B98A", "#FF8A3D"]; HC = ["#FFE9C7", "#FFF6E8", "#E8F3FF", "#FFE6EA"]
    def pile(x0, y, rows, ev, dt, roofs, k=1.18):
        i = 0; z = 0.55
        for q, n in enumerate(rows):
            for j in range(n):
                x = x0 + (j - (n - 1) / 2) * k * 1.02
                with r.part(("auf", (x, y, z), f"{ev}+{dt * i:.3f}", "f", 0.42, 8)): house(r, x, y, z, k * 0.93, HC[(i * 3) % 4], roofs[(i * 7 + q) % len(roofs)], 1.0)
                i += 1
            z += k * 0.93 * 0.98
    r.box(-0.5, 8.4, 6.9, 9.6, 0, 0.55, "#A9D79A"); pile(4.0, 8.2, (7, 6, 5, 4, 3, 2), "berg", 0.075, RC)
    r.box(-9.6, -1.5, 6.9, 9.6, 0, 0.55, "#D9DEE8"); pile(-5.5, 8.2, (6, 5, 4, 3, 1), "mehr-0.35", 0.032, ["#AEB7CC", "#9AA5BF", "#BCC4D6"])
    with r.part(("auf", (-0.9, 9.5, 0), "usa", "z")):
        r.flag(-1.0, 11.4, 2.6, 2.3, 1.45, ["#E2574C", "#FFFFFF"] * 3 + ["#E2574C"]); 
    for i, x in enumerate((-20, -12, -3, 7, 16, 25)): r.cyl(x, 42 + i % 2 * 4, -1, 11 + (i * 5 % 7), 11, ["#9FD39B", "#8CC98F", "#B0DDA6"][i % 3], 0.3, n=7)
    for x, y, h, p in ((-11, 13, 4, 0), (10.6, 12, 4.4, 1), (-13, 18, 5, 2), (13, 19, 5, 3), (9.6, 6.4, 2.6, 2), (-10.4, 6, 2.6, 1)): r.tree(x, y, h, "#4DB884", p)
    for x, y, z, k in ((-8, 30, 15, 1.7), (9, 32, 18, 1.9), (1, 40, 22, 1.6)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 6 Paket-Fabrik (Kredite werden gebündelt)
@room("paket", top="#FFE0B8", bot="#FFFBF3", gnd="#F1E6D6", tile=1.8, line="#DECDB4")
def paket(r):
    r.box(-10, 10, 12.4, 12.8, 0, 11, "#FFEBCB")
    for x in (-6.4, -3.2, 3.2, 6.4): r.poly([(x - 1.1, 12.36, 5.2), (x + 1.1, 12.36, 5.2), (x + 1.1, 12.36, 9.2), (x - 1.1, 12.36, 9.2)], "#BFE6FF", 1); r.ln((x, 12.33, 5.2), (x, 12.33, 9.2), 1.5, "#FFFFFF")
    for x, z, R, c, sp in ((-3.9, 6.2, 1.15, "#F2B632", 50), (-2.35, 7.35, 0.8, "#E2574C", -72), (4.0, 7.2, 0.95, "#3F8CF0", 60)):
        with r.part(("spin", "y", (x, 11.6, z), sp, 0)): r.gear(x, 11.5, z, R, c, 11)
    # Sammelhaus rechts hinten: Pensionsfonds (auf Sockel, über der Presse sichtbar)
    with r.part(("auf", (2.5, 7.6, 0), "fonds-0.55", "z")):
        r.box(0.5, 4.5, 7.0, 9.4, 0, 2.6, "#CFC5EC"); r.box(0.9, 4.1, 7.4, 9.2, 2.6, 5.1, "#FFFFFF"); [r.cyl(x, 7.2, 2.6, 5.1, 0.17, "#E9E3FA", n=16) for x in (1.05, 2.02, 2.98, 3.95)]
        r.box(0.6, 4.4, 6.9, 9.4, 5.1, 5.8, "#8E6BE8"); r.text("PENSIONSFONDS", 2.5, 6.86, 5.45, 0.4, "#FFFFFF", 0.03, edge=0); r.poly([(0.45, 6.9, 5.8), (4.55, 6.9, 5.8), (2.5, 6.9, 6.8)], "#F2B632")
    # Förderband hinten: Kredit-Blätter → Presse → Pakete
    r.box(-7, 7, 4.2, 5.4, 1.0, 1.25, "#5B6178"); [r.cb(x, 4.8, 0, 0.2, 0.9, 1.0, "#8A92A8") for x in (-5.5, -2.6, 0.4, 3.4, 6)]
    for i in range(6):
        with r.part(("loop", (6.0, 0, 0), 2.6, i / 6)): x = -7.2; r.cb(x, 4.8, 1.27, 0.72, 0.86, 0.05, "#FFFFFF"); r.ln((x - 0.2, 4.36, 1.34), (x + 0.2, 4.36, 1.34), 1, "#E2574C")
    r.box(-0.75, 1.45, 3.9, 5.7, 2.3, 4.2, "#35B98A"); r.box(-0.9, 1.6, 3.8, 5.8, 4.2, 4.5, "#2A8F6B"); r.text("BÜNDELN", 0.35, 3.86, 3.3, 0.42, "#FFFFFF", 0.03, edge=0)
    with r.part(("bob", (0, 0, 0.42), 1.1, 0)): r.box(-0.35, 1.05, 4.2, 5.4, 1.75, 2.3, "#F2B632")
    for i in range(5):
        with r.part(("loop", (7.0, 0, 0), 2.6, i / 5)): x = 0.4; r.cb(x, 4.8, 1.27, 0.95, 0.9, 0.72, "#E3B87C"); r.box(x - 0.1, x + 0.1, 4.33, 5.27, 1.26, 2.0, "#E2574C", 0.6)
    for x, y, ph in ((-3.6, 9.6, 0), (0.9, 9.8, 1.4)):
        r.cyl(x, y, 0, 6.6, 0.42, "#F7A8C4", 0.34); 
        with r.part(("puff", (0.3, 0, 2.6), 2.6, ph / 3, (x, y, 6.8), 0.35, 1.5)): r.sph(x, y, 6.9, 0.55, "#FFFFFF")
    # Tisch vorn mit Paket, an dem der Panda stempelt
    r.box(-3.2, 3.2, 0.35, 1.35, 1.1, 1.24, "#C98B52"); r.box(-3.0, 3.0, 0.45, 1.3, 0, 1.1, "#FFFFFF"); [r.poly([(x, 0.43, 0.2), (x + 0.45, 0.43, 0.2), (x + 0.9, 0.43, 0.95), (x + 0.45, 0.43, 0.95)], "#F2B632", 0.6) for x in (-2.9, -1.9, -0.9, 0.1, 1.1, 2.0)]


# ------------------------------------------------------------------------------------------------ 7 Turm nah: der Panda zieht einen Stein
@room("garten", top="#FFD9B0", bot="#FFF9F0", gnd="#DDEFD0", tile=0, line="#CBE3BB")
def garten(r):
    X, Y = 1.35, 2.6; r.cyl(X, Y, 0, 0.2, 2.9, "#FFFFFF", n=56)
    with r.part(("wackel", (X, Y, 0.2), 0.3, 2.6, "stein+0.1", "staat+0.5", 6.5)):
        def ops(l, k): return (("weg", (-1.35, -0.1, 0), "stein-0.1", 0.8),) if (l, k) == (2, 0) else None
        for l, k, c, d in stones(14, {(2, 1), (5, 0), (7, 2), (9, 0), (11, 2)}):
            c = (c[0], c[1], c[2] + 0.2); o = ops(l, k)
            if o:
                with r.part(*o): stone(r, X, Y, l, k, c, d)
            else: stone(r, X, Y, l, k, c, d)
    for i in range(15): x = -10 + i * 1.45; r.box(x, x + 1.1, 9.4, 9.55, 0, 1.7, "#FFFFFF"); r.poly([(x, 9.4, 1.7), (x + 1.1, 9.4, 1.7), (x + 0.55, 9.4, 2.15)], "#FFFFFF")
    r.box(-10, 11.5, 9.56, 9.64, 0.6, 0.85, "#E9E3D8")
    for x, y, h, p in ((-4.4, 7.4, 3.8, 0), (5.2, 8, 4.2, 1), (-7.4, 13, 5, 2), (7.6, 14, 5, 3), (-1.5, 15, 5.4, 1.2)): r.tree(x, y, h, ["#6CC894", "#F7A8C4", "#5CC08A"][int(p) % 3], p)
    for i in range(12): x, y = -4.6 + (i * 2.9) % 9.6, 3.6 + (i * 1.7) % 4.6; r.sph(x, y, 0.22, 0.13, ["#E2574C", "#F2B632", "#8E6BE8", "#FFFFFF"][i % 4], n=10) if abs(x - X) > 3 or y > 6 else None
    for x, y, z, k in ((-7, 30, 15, 1.6), (8, 32, 18, 1.9), (0, 42, 25, 1.8)): r.cloud(x, y, z, k, 0.7, x)
    r.sph(-9, 60, 24, 4.5, "#FFC98A")


# ------------------------------------------------------------------------------------------------ 8 Notenbank mit Geldpresse
NOTE = "#7ED6A8"
def note(r, k=1.0):
    a, b = 0.5 * k, 0.24 * k; r.poly([(-a, 0, -b), (a, 0, -b), (a, 0, b), (-a, 0, b)], NOTE, 0.8); r.disc(0, -0.01, 0, 0.13 * k, "#E8FBF1", n=16, edge=0.6); r.disc(0, 0.01, 0, 0.13 * k, "#E8FBF1", n=16, edge=0.6)


@room("notenbank", top="#A8D8F0", bot="#F6FCFF", gnd="#E6EEF0", tile=2.0, line="#C9D8DC")
def notenbank(r):
    y = 13
    with r.part(("auf", (0, y, 0), 0.12, "z")):
        for i in range(4): r.box(-9 + i * 0.5, 9 - i * 0.5, y - 2.2 + i * 0.45, y + 4, i * 0.3, (i + 1) * 0.3, "#FFFFFF")
        r.box(-7, 7, y, y + 4, 1.2, 8.2, "#F4F1E6"); r.box(-7.6, 7.6, y - 0.9, y + 4, 8.2, 9.2, "#FFFFFF"); r.poly([(-7.8, y - 0.95, 9.2), (7.8, y - 0.95, 9.2), (0, y - 0.95, 11.7)], "#F4F1E6"); r.text("NOTENBANK", 0, y - 0.96, 8.68, 0.78, "#2F6F5A", 0.04, edge=0); r.disc(0, y - 1.0, 10.1, 0.62, "#F2B632"); r.text("$", 0, y - 1.05, 10.1, 0.86, "#FFFFFF", 0.03, edge=0)
    for i, x in enumerate((-6, -3.6, 3.6, 6)):
        with r.part(("auf", (x, y - 0.4, 1.2), 0.3 + 0.07 * i, "z")): r.cyl(x, y - 0.4, 1.2, 8.2, 0.42, "#FFFFFF", 0.36, ribs=7)
    r.flag(-7.6, 11, 7.4, 2.4, 1.5, ["#E2574C", "#FFFFFF"] * 3 + ["#E2574C"])
    # roter Knopf vorn
    r.cyl(1.25, 0.1, 0, 1.25, 0.42, "#FFFFFF", 0.36, n=28); r.cyl(1.25, 0.1, 1.25, 1.38, 0.5, "#F2B632", n=32)
    with r.part(("stempel", 0.15, ["drucken"])): r.cyl(1.25, 0.1, 1.38, 1.62, 0.36, "#E2574C", 0.33, n=30)
    # Presse
    with r.part(("auf", (0, 5.4, 0), 0.45, "f", 0.5, 8)):
        r.box(-2.9, 2.9, 4.6, 6.6, 0, 3.5, "#3F8CF0"); r.box(-3.1, 3.1, 4.5, 6.7, 3.5, 3.8, "#2C6CC4"); r.box(-2.5, 2.5, 4.55, 4.62, 0.4, 1.4, "#DDEBFF"); [r.disc(x, 4.52, 0.9, 0.2, c) for x, c in ((-2.0, "#35B98A"), (-1.4, "#F2B632"), (2.0, "#E2574C"))]
        for x, sp, c in ((-1.25, 1, "#F2B632"), (1.25, -1, "#F2B632")):
            with r.part(("spinab", "y", (x, 5, 4.75), 430 * sp, "drucken")): r.cyl(x, 4.75, 4.3, 6.5, 0.95, c, axis="y", n=36, cap="#FFD95A"); [r.disc(x + 0.55 * math.cos(q * TAU / 5), 4.26, 4.75 + 0.55 * math.sin(q * TAU / 5), 0.13, INK, edge=0, n=14) for q in range(5)]
        for x in (-2.75, 2.75):
            with r.part(("blinkab", (x, 4.6, 4.2), "drucken")): r.sph(x, 4.7, 4.05, 0.26, "#E2574C")
    for i in range(36):
        a = -1.35 + 2.7 * ((i * 7) % 36) / 35
        with r.part(("schein", (a * 0.3, 4.2 - (i % 3) * 0.4, 5.5), (a * 3.4, -1.1 - (i % 4) * 0.5, 5.4 + (i % 5) * 0.5), "drucken+0.08", 1.7, i / 36, i * 1.3)): note(r, 1.15)
    for s in (-1, 1):
        for i in range(7):
            with r.part(("auf", (s * 3.5, 3.8, i * 0.3), f"drucken+{0.35 + 0.18 * i:.2f}", "f", 0.3, 5)): x = s * (3.45 + 0.08 * (i % 2)); r.cb(x, 3.8, i * 0.3, 1.15, 0.62, 0.28, "#8FDDB2"); r.box(x - 0.16, x + 0.16, 3.48, 4.12, i * 0.3 + 0.005, i * 0.3 + 0.29, "#FFFFFF", 0.6)
    r.cloud(-7, 30, 17, 1.7, 0.6, 1); r.cloud(8, 32, 20, 1.5, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 9 Bilanz-Türme (ohne Panda): 1 Bio. $ = 1,6 m
@room("bilanz", top="#7CC4F0", bot="#F0FAFF", gnd="#D6EDDF", tile=2.4, line="#BFDDCB")
def bilanz(r):
    def bundle(x, y, z, w_, h, i): c = ["#7ED6A8", "#8FDDB2", "#74CC9F"][i % 3]; o = 0.05 * math.sin(i * 2.1); r.box(x - w_ / 2 + o, x + w_ / 2 + o, y - 0.75, y + 0.75, z, z + h - 0.02, c); r.box(x - 0.28 + o, x + 0.28 + o, y - 0.78, y + 0.78, z + 0.005, z + h - 0.015, "#FFFFFF", 0.7)
    r.cyl(-2.0, 7, 0, 0.3, 1.9, "#FFFFFF", n=48); r.cyl(2.0, 7, 0, 0.3, 1.9, "#FFFFFF", n=48)
    for i in range(3):
        with r.part(("auf", (-2, 7, 0), f"einer+{-0.55 + 0.09 * i:.2f}", "f", 0.34, 6)): bundle(-2.0, 7, 0.3 + i * 0.48, 2.5, 0.48, i)
    for i in range(30):
        with r.part(("auf", (2, 7, 0), f"auf+{0.0 + 0.036 * i:.3f}", "f", 0.3, 5)): bundle(2.0, 7, 0.3 + i * 0.48, 2.5, 0.48, i)
    skyline(r, 40, ["#BCD8F2", "#CFE3F5", "#C7D2F0"], [8, 12, 9, 14, 7, 11, 13, 8, 12, 9, 10, 12, 7], x0=-27, grow=False)
    for x, y, z, k in ((-4.6, 15, 6.4, 1.0), (5.4, 13, 9.4, 1.1), (-3.6, 14, 12.6, 1.2), (5.2, 17, 15.6, 1.3), (-6.0, 20, 19, 1.5)): r.cloud(x, y, z, k, 0.6, x + z)
    for x, y, h, p in ((-5, 10, 3.6, 0), (5.6, 10.5, 3.8, 1), (-7, 15, 4.6, 2), (8, 16, 4.6, 3)): r.tree(x, y, h, "#4DB884", p)
    r.flag(-4.6, 12, 4.6, 2.0, 1.2, ["#E2574C", "#FFFFFF"] * 3 + ["#E2574C"])


# ------------------------------------------------------------------------------------------------ 10 Markt: Inflation, Schulden, jeder fünfte Dollar
@room("markt", top="#8FD6EE", bot="#FFF8EA", gnd="#F7E7C6", tile=2.0, line="#E6D0A4")
def markt(r):
    for i, (x, c, wa) in enumerate(((-3.45, "#E2574C", "BROT"), (3.45, "#35B98A", "MIETE"))):
        s = -1 if x < 0 else 1
        with r.part(("auf", (x, 7, 0), 0.12 + 0.1 * i, "z")):
            r.box(x - 1.5, x + 1.5, 6.0, 7.4, 0, 1.2, "#C98B52"); [r.cyl(x + q, 6.1, 1.2, 3.7, 0.06, "#FFFFFF", n=8) for q in (-1.4, 1.4)]
            for q in range(6): a = x - 1.6 + q * 0.533; r.poly([(a, 5.6, 3.35), (a + 0.533, 5.6, 3.35), (a + 0.533, 7.5, 4.3), (a, 7.5, 4.3)], c if q % 2 else "#FFFFFF")
            [r.sph(x - 1.1 + q * 0.44, 6.4, 1.38, 0.2, ["#F2B632", "#E2574C", "#FF8A3D"][q % 3], n=12) for q in range(6)]
        with r.part(("swing", "y", (x, 5.5, 3.3), 5, 0.7, i)): r.box(x - 0.85, x + 0.85, 5.46, 5.5, 2.15, 2.95, "#FFFFFF"); r.text(wa, x, 5.44, 2.7, 0.36, INK, 0.02, edge=0)
        with r.part(("heb", 0.0, "inflation", 0.4)):
            for q in range(3):
                with r.part(("auf", (x + 0.0, 5.42, 2.36), f"inflation+{0.1 + 0.2 * q:.2f}", "s")): r.poly([(x - 0.5 + q * 0.42, 5.42, 2.24), (x - 0.18 + q * 0.42, 5.42, 2.24), (x - 0.34 + q * 0.42, 5.42, 2.5)], "#E2574C", 0.6)
    # Balken mit 5 großen Dollar-Münzen
    for s in (-1, 1): r.cyl(s * 3.6, 9.4, 0, 6.3, 0.16, "#A8703F", n=14)
    r.box(-3.9, 3.9, 9.1, 9.7, 6.3, 6.55, "#A8703F")
    for i in range(5):
        x = -2.9 + i * 1.45; o = [("auf", (x, 9.4, 6.55), f"zinsen+{-0.6 + 0.1 * i:.2f}", "s")]
        if i == 4: o.append(("weg", (0.0, -1.0, 7.5), "fuenfte+0.12", 0.75))
        with r.part(*o):
            c = "#FFC22E" if i < 4 else "#FF9A3D"; r.cyl(x, 7.26, 9.28, 9.52, 0.68, c, axis="y", n=40, cap=c); r.cyl(x, 7.26, 9.24, 9.29, 0.53, "#FFDD73", axis="y", n=36, cap="#FFDD73"); r.text("$", x, 9.21, 7.26, 0.86, "#B97707", 0.03, edge=0)
            if i == 4: r.ln((x, 9.3, 7.94), (x, 9.3, 16), 2.5); r.torus(x, 9.3, 8.1, 0.17, 0.05, "#5B6178", n=18, m=6)
    with r.part(("auf", (0, 14, 0), 0.2, "z")): skyline(r, 20, ["#FFE2A8", "#FFD0B8", "#D9E8C8", "#CFE3F5", "#F3D3E4"], [6, 8, 7, 9, 6.5, 8, 7, 9, 6], x0=-18, grow=False, win="#FFFDF4")
    for x, y, h, p in ((-6.6, 10, 4, 0), (6.8, 10, 4, 1)): r.tree(x, y, h, "#5CC08A", p)
    for x, y, z, k in ((-7, 32, 16, 1.7), (8, 34, 19, 1.6)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 11 Der Turm kippt (Physik), hält an und spult zurück
KX, KY, KN = 0.35, 3.4, 14
KM = {(1, 0), (2, 0), (3, 2), (5, 0), (7, 2)}           # fehlende Steine unten
KP = ("zug+0.12", "stopp", "zurueck", "heil", 2.28)
def kippblocks():
    B = [(l, k, (c[0] + KX, c[1] + KY, c[2] + 0.2), d) for l, k, c, d in stones(KN, KM) if (l, k) != (2, 1)]; z = 0.2 + KN * H
    return B + [("I", 0, (KX, KY, z + 0.5), (3.5, 3.2, 1.0)), ("S", 0, (KX + 0.1, KY - 0.05, z + 1.55), (3.9, 3.3, 1.1))]


@room("kipp", top="#A7C4E6", bot="#FFF2E6", gnd="#E8E6EE", tile=2.0, line="#D0CDDC")
def kipp(r):
    r.cyl(KX, KY, 0, 0.2, 3.3, "#FFFFFF", n=56)
    with r.part(("wackel", (KX, KY, 0.2), 0.25, 1.5, "schwerer", "zug-0.1", 5.0)):
        for i, (l, k, c, d) in enumerate(kippblocks()):
            if l in ("I", "S"):
                t, col, ev = ("INFLATION", "#E2574C", "schwerer-0.95") if l == "I" else ("SCHULDEN", "#3A4A7C", "schwerer-0.1")
                with r.part(("ab", c, "heil-0.45"), ("phys", i, *KP), ("auf", c, ev, "f", 0.42, 8)): r.box(c[0] - d[0] / 2, c[0] + d[0] / 2, c[1] - d[1] / 2, c[1] + d[1] / 2, c[2] - d[2] / 2, c[2] + d[2] / 2, col); r.text(t, c[0], c[1] - d[1] / 2 - 0.02, c[2], 0.52, "#FFFFFF", 0.03, edge=0)
            else:
                with r.part(("phys", i, *KP)): stone(r, KX, KY, l, k, (c[0] - KX, c[1] - KY, c[2]), d)
        for l, k, c, d in stones(KN):
            if (l, k) == (2, 1):                                                  # der eine Stein
                with r.part(("hinher", (-1.7, -0.6, 0), "zug", 0.3, "zurueck+0.15", 0.7)): r.box(KX - 1.475, KX + 1.475, KY - 0.475, KY + 0.475, c[2] + 0.2 - 0.3, c[2] + 0.2 + 0.3, "#FFC22E")
            elif (l, k) in KM:
                with r.part(("auf", (KX + c[0], KY + c[1], c[2] + 0.2), "heil-0.35", "s")): stone(r, KX, KY, l, k, (c[0], c[1], c[2] + 0.2), d)
    skyline(r, 32, ["#C9D6EE", "#D6E1F3", "#CFCFEA", "#E0E9F6"], [9, 13, 10, 16, 8, 12, 18, 10, 14, 9, 12, 15, 8], x0=-27, grow=False)
    for x, y, h, p in ((-5.4, 8, 4, 0), (5.6, 8.6, 4.2, 1), (-7.6, 14, 5, 2), (8, 15, 5, 3)): r.tree(x, y, h, "#6CB894", p)
    lamp(r, -4.2, 6.2, 4.6); lamp(r, 4.8, 5.2, 4.6)
    for x, y, z, k in ((-6, 26, 16, 2.0), (6, 28, 18, 2.2), (0, 36, 26, 2.4)): r.cloud(x, y, z, k, 0.8, x, "#EEF2FA")


def simulate(out):
    """Echter Einsturz (Blender/Bullet): letzter vorderer Halt ist weg → der Turm fällt zur Kamera."""
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    def body(c, d, kind, m=1.0):
        x, y, z = [q / 2 - (0.004 if kind == "ACTIVE" else 0) for q in d]; me = bpy.data.meshes.new("m"); me.from_pydata([(a * x, b * y, e * z) for e in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        o = bpy.data.objects.new("b", me); o.location = c; sc.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=kind); q = o.rigid_body; q.mass = m; q.collision_shape = "BOX"; q.friction = 0.55; q.restitution = 0.12; q.use_margin = True; q.collision_margin = 0.003; o.select_set(False); return o
    bpy.ops.rigidbody.world_add(); W = sc.rigidbody_world; W.substeps_per_frame = 14; W.solver_iterations = 24; sc.render.fps = 30
    body((KX, KY, -0.4), (80, 80, 1.2), "PASSIVE"); B = kippblocks(); o = [body(c, d, "ACTIVE", 1 if isinstance(l, int) else 5) for l, k, c, d in B]; N = 130; W.point_cache.frame_start = 1; W.point_cache.frame_end = N; M = []
    for f in range(1, N + 1): sc.frame_set(f); M.append([np.array(x.matrix_world) for x in o])
    M = np.array(M).transpose(1, 0, 2, 3); R0 = np.linalg.inv(M[:, :1]); M = M @ R0; top = M[-1, :, :3, 3]; print("Kopf-Weg", [[round(float(v), 1) for v in top[k]] for k in (15, 30, 45, 60, 80, 129)])
    k0 = int(np.argmax(np.linalg.norm(top - top[0], axis=1) > 0.35)); np.savez_compressed(Path(out) / "phys.npz", M=np.concatenate([M[:, :1], M[:, max(1, k0 - 6):]], 1).astype("f4")); print("Start-Bild", k0)


if __name__ == "__main__":
    w.main()
    if "--only" not in sys.argv or "kipp" in sys.argv[sys.argv.index("--only") + 1].split(","): simulate(sys.argv[1])
