"""Story-Orte „Tagesnews“ (12 Stationen) + SAMMLUNG wiederverwendbarer, realistischerer Bausteine für den News-Kanal.

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds5.py OUTDIR [--only a,b]     → OUTDIR/<raum>.npz, worlds.json
Sammlung: fassade, kirche, kapitol, brandenburger, fernsehturm, saloon, taxi, kanone, regiestuhl, hut, taube, handy, schneefall, rakete.
Datentreu: 4 Trophäen = 4 Oscars, 100 Figuren = 100 % (81 grün). Keine Porträts, keine Logos; Krieg ohne Explosionen oder Opferbilder.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import worlds as w  # noqa: E402
import worlds2 as w2  # noqa: E402
import worlds4 as w4  # noqa: E402

w.R.clear()
room, INK, TAU, peg, skyline, chip, rd = w.room, w.INK, w.TAU, w2.peg, w2.skyline, w4.chip, w4.rd
WHITE, GOLD, RED, GREEN = "#FFFFFF", "#F2B632", "#E2434F", "#35B98A"
GLAS, PASTELL = ["#A9D3EC", "#BFE0F3", "#9CC8E6"], ["#CFE0F5", "#F9DFC4", "#D9D3F5", "#CDEBDD", "#FAD4D0"]


# ================================================================================================ Sammlung
def fassade(r, x0, x1, y, z, fl, nx, c="#F4E2C8", d=3.0, fh=1.5, dach="#8C5A4A", laden=None, tuer=True, trim=WHITE):
    """Haus mit Tiefe: Sockel, Fensterrahmen, Sims, Glas mit Spiegelung, Tür, Gesims, Dach"""
    H = fl * fh + 0.5; b = (x1 - x0) / nx; r.box(x0 - 0.06, x1 + 0.06, y - 0.08, y + d, z, z + 0.4, "#B9BECC"); r.box(x0, x1, y, y + d, z + 0.4, z + H, c)
    for j in range(fl):
        for i in range(nx):
            X, Z = x0 + (i + 0.5) * b, z + 0.72 + j * fh; q, h = b * 0.27, fh * 0.6
            if j == 0 and tuer and i == nx // 2:
                r.box(X - q - 0.1, X + q + 0.1, y - 0.12, y, z, z + 0.4 + fh * 0.85, trim); rd(r, X - q, X + q, y - 0.13, z + 0.05, z + 0.3 + fh * 0.85, "#7A4A34"); rd(r, X - q * 0.7, X + q * 0.7, y - 0.14, z + 0.4 + fh * 0.35, z + 0.2 + fh * 0.85, GLAS[1], 0.5); r.sph(X + q * 0.65, y - 0.16, z + 0.62, 0.05, GOLD, n=8); continue
            r.box(X - q - 0.09, X + q + 0.09, y - 0.09, y, Z - 0.09, Z + h + 0.09, trim, 0.7); rd(r, X - q, X + q, y - 0.1, Z, Z + h, GLAS[(i + j) % 3], 0.6)
            r.poly([(X - q * 0.75, y - 0.105, Z + h * 0.25), (X - q * 0.1, y - 0.105, Z + h), (X + q * 0.45, y - 0.105, Z + h), (X - q * 0.75, y - 0.105, Z + h * 0.02)], "#E3F3FB", 0); r.ln((X, y - 0.115, Z), (X, y - 0.115, Z + h), 1.6, trim); r.box(X - q - 0.16, X + q + 0.16, y - 0.2, y, Z - 0.17, Z - 0.09, trim, 0.6)
        if j: r.box(x0 - 0.04, x1 + 0.04, y - 0.07, y, z + 0.44 + j * fh - 0.06, z + 0.44 + j * fh + 0.04, trim, 0.5)
    r.box(x0 - 0.2, x1 + 0.2, y - 0.24, y + d, z + H, z + H + 0.22, trim)
    if laden: r.box(x0 + 0.1, x1 - 0.1, y - 0.5, y, z + 0.4 + fh * 0.88, z + 0.4 + fh * 1.08, laden)
    if dach: Z = z + H + 0.22; r.poly([(x0 - 0.15, y - 0.18, Z), (x1 + 0.15, y - 0.18, Z), (x1 - 0.3, y + d * 0.35, Z + 0.95), (x0 + 0.3, y + d * 0.35, Z + 0.95)], dach); [r.box(x0 + (i + 0.5) * b - 0.2, x0 + (i + 0.5) * b + 0.2, y - 0.05, y + d * 0.3, Z + 0.15, Z + 0.7, trim, 0.6) for i in range(0, nx, 2)]


def zwiebel(r, x, y, z, k, c=GOLD):
    r.cyl(x, y, z, z + 0.9 * k, 0.62 * k, WHITE, n=20); [rd(r, x + q * 0.3 * k - 0.07 * k, x + q * 0.3 * k + 0.07 * k, y - 0.62 * k, z + 0.2 * k, z + 0.72 * k, "#8FB4D9", 0.4) for q in (-1, 0, 1)]
    r.cyl(x, y, z + 0.9 * k, z + 1.0 * k, 0.72 * k, "#3E9C78", n=20); r.sph(x, y, z + 1.5 * k, 0.74 * k, c, 0.86, n=26); r.cyl(x, y, z + 1.95 * k, z + 2.55 * k, 0.36 * k, c, 0.03 * k, n=18, edge=0); r.ln((x, y, z + 2.5 * k), (x, y, z + 3.05 * k), 2.6, "#C98A12"); r.ln((x - 0.15 * k, y, z + 2.82 * k), (x + 0.15 * k, y, z + 2.82 * k), 2.6, "#C98A12")


def kirche(r, x, y, z, k=1.0):
    """Kiewer Kathedrale: weiß, grüne Dächer, goldene Kuppeln, Glockenturm"""
    r.box(x - 3 * k, x + 3 * k, y - 1.2 * k, y + 2.4 * k, z, z + 2.6 * k, "#FDFBF4"); r.box(x - 3.15 * k, x + 3.15 * k, y - 1.35 * k, y + 2.4 * k, z + 2.6 * k, z + 2.85 * k, "#3E9C78")
    for i in range(7):
        a = x + (i - 3) * 0.82 * k; f = y - 1.22 * k; r.box(a - 0.4 * k, a - 0.33 * k, f - 0.08 * k, f, z, z + 2.6 * k, "#E8E2D2", 0.5)
        if i != 3: rd(r, a - 0.2 * k, a + 0.2 * k, f, z + 0.9 * k, z + 1.9 * k, "#8FB4D9", 0.6); r.disc(a, f, z + 1.9 * k, 0.2 * k, "#8FB4D9", a1=math.pi, n=12, edge=0.6)
    r.box(x - 0.42 * k, x + 0.42 * k, y - 1.3 * k, y - 1.2 * k, z, z + 1.5 * k, "#8A5A3A")
    for q, h, s in ((-2.2, 0, 0.85), (2.2, 0, 0.85), (-1.15, 0.35, 0.95), (1.15, 0.35, 0.95), (0, 0.9, 1.35)): r.cyl(x + q * k, y + 0.5 * k, z + 2.85 * k, z + (2.85 + h) * k + 0.01, 0.75 * k * s, "#FDFBF4", n=18, edge=0); zwiebel(r, x + q * k, y + 0.5 * k, z + (2.85 + h) * k, k * s)


def kapitol(r, x, y, z, k=1.0):
    W = "#FCFCFA"; S = "#DDE3EC"
    for i in range(6): r.box(x - 3.4 * k + i * 0.05 * k, x + 3.4 * k - i * 0.05 * k, y - 3.6 * k + i * 0.34 * k, y, z + i * 0.2 * k, z + (i + 1) * 0.2 * k, W, 0.7)
    b = z + 1.2 * k
    for s in (-1, 1): r.box(*sorted((x + s * 3.2 * k, x + s * 9 * k)), y - 0.4 * k, y + 3 * k, z, b + 3.0 * k, W); [r.box(*sorted((x + s * (3.4 + i * 0.93) * k, x + s * (3.72 + i * 0.93) * k)), y - 0.62 * k, y - 0.4 * k, b, b + 2.7 * k, S, 0.7) for i in range(6)]; [rd(r, *sorted((x + s * (3.82 + i * 0.93) * k, x + s * (4.22 + i * 0.93) * k)), y - 0.43 * k, b + h * k, b + (h + 0.8) * k, GLAS[i % 3], 0.6) for i in range(5) for h in (0.3, 1.6)]; r.box(*sorted((x + s * 3.1 * k, x + s * 9.2 * k)), y - 0.75 * k, y + 3 * k, b + 2.75 * k, b + 3.1 * k, W)
    r.box(x - 3.2 * k, x + 3.2 * k, y - 0.6 * k, y + 3 * k, b, b + 3.1 * k, "#F1F3F7")
    for i in range(8): X = x + (i - 3.5) * 0.82 * k; r.cyl(X, y - 1.35 * k, b, b + 2.75 * k, 0.19 * k, W, 0.16 * k, n=16, ribs=8); r.cb(X, y - 1.35 * k, b + 2.75 * k, 0.5 * k, 0.5 * k, 0.12 * k, W, 0.6)
    [rd(r, x + (i - 3) * 0.82 * k - 0.2 * k, x + (i - 3) * 0.82 * k + 0.2 * k, y - 0.62 * k, b + 0.1 * k, b + (2.2 if i == 3 else 1.7) * k, "#8A5A3A" if i == 3 else GLAS[i % 3], 0.6) for i in range(7)]
    r.box(x - 3.4 * k, x + 3.4 * k, y - 1.7 * k, y + 3 * k, b + 2.87 * k, b + 3.3 * k, W); r.poly([(x - 3.3 * k, y - 1.72 * k, b + 3.3 * k), (x + 3.3 * k, y - 1.72 * k, b + 3.3 * k), (x, y - 1.72 * k, b + 4.4 * k)], W); r.poly([(x - 2.4 * k, y - 1.74 * k, b + 3.42 * k), (x + 2.4 * k, y - 1.74 * k, b + 3.42 * k), (x, y - 1.74 * k, b + 4.2 * k)], S, 0.6)
    t, Y = b + 3.3 * k, y + 1.4 * k; r.cyl(x, Y, t, t + 1.1 * k, 2.5 * k, W, n=40)
    for i in range(20): a = TAU * i / 20; r.cyl(x + 2.15 * k * math.cos(a), Y + 2.15 * k * math.sin(a), t + 1.1 * k, t + 2.9 * k, 0.12 * k, W, n=10, edge=0.6)
    r.cyl(x, Y, t + 1.1 * k, t + 2.9 * k, 1.8 * k, "#C9DCEC", n=36); r.cyl(x, Y, t + 2.9 * k, t + 3.2 * k, 2.4 * k, W, n=40); r.sph(x, Y, t + 3.2 * k, 2.0 * k, W, 1.2, n=36)
    for i in range(12): a = TAU * i / 12; r.path([(x + 2.02 * k * math.cos(a) * math.cos(q), Y + 2.02 * k * math.sin(a) * math.cos(q), t + 3.2 * k + 2.43 * k * math.sin(q)) for q in (0.05, 0.3, 0.6, 0.9, 1.2)], 0.9, "#B8C3D2")
    r.cyl(x, Y, t + 5.4 * k, t + 6.3 * k, 0.5 * k, W, n=20, ribs=10); r.cyl(x, Y, t + 6.3 * k, t + 6.8 * k, 0.5 * k, S, 0.1 * k, n=20); r.cyl(x, Y, t + 6.8 * k, t + 7.7 * k, 0.12 * k, "#8AA59A", 0.06 * k, n=10)


def brandenburger(r, x, y, z, k=1.0):
    c, d = "#EBD7AE", "#D9C08E"
    for i in range(6):
        X = x + (i - 2.5) * 1.55 * k; r.box(X - 0.34 * k, X + 0.34 * k, y, y + 2.6 * k, z, z + 0.4 * k, d); r.cyl(X, y + 0.35 * k, z + 0.4 * k, z + 4.6 * k, 0.33 * k, c, 0.28 * k, n=20, ribs=10); r.box(X - 0.2 * k, X + 0.2 * k, y + 0.7 * k, y + 2.6 * k, z + 0.4 * k, z + 4.6 * k, d); r.cb(X, y + 0.35 * k, z + 4.6 * k, 0.85 * k, 0.85 * k, 0.22 * k, c)
    r.box(x - 4.6 * k, x + 4.6 * k, y - 0.15 * k, y + 2.7 * k, z + 4.82 * k, z + 5.5 * k, c); [r.box(x + (i - 7) * 0.62 * k - 0.1 * k, x + (i - 7) * 0.62 * k + 0.1 * k, y - 0.2 * k, y - 0.15 * k, z + 4.95 * k, z + 5.4 * k, d, 0.5) for i in range(15)]
    r.box(x - 4.8 * k, x + 4.8 * k, y - 0.35 * k, y + 2.8 * k, z + 5.5 * k, z + 5.75 * k, c); r.box(x - 3.3 * k, x + 3.3 * k, y, y + 2.6 * k, z + 5.75 * k, z + 6.6 * k, c); r.box(x - 1.5 * k, x + 1.5 * k, y + 0.2 * k, y + 2.4 * k, z + 6.6 * k, z + 6.95 * k, d)
    g, Z, Y = "#5FA38C", z + 6.95 * k, y + 0.8 * k                                       # Quadriga
    for i in range(4): X = x + (i - 1.5) * 0.55 * k; r.box(X - 0.14 * k, X + 0.14 * k, Y - 0.4 * k, Y + 0.5 * k, Z + 0.5 * k, Z + 0.95 * k, g, 0.7); [r.box(X + a * k - 0.05 * k, X + a * k + 0.05 * k, Y - 0.4 * k, Y - 0.3 * k, Z, Z + 0.5 * k, g, 0.5) for a in (-0.09, 0.09)]; r.box(X - 0.1 * k, X + 0.1 * k, Y - 0.62 * k, Y - 0.35 * k, Z + 0.85 * k, Z + 1.4 * k, g, 0.7)
    r.cyl(x, Y + 0.9 * k, Z + 0.5 * k, Z + 1.7 * k, 0.3 * k, g, 0.16 * k, n=14); r.sph(x, Y + 0.9 * k, Z + 1.9 * k, 0.2 * k, g, n=12); r.ln((x + 0.3 * k, Y + 0.9 * k, Z + 0.7 * k), (x + 0.3 * k, Y + 0.9 * k, Z + 2.5 * k), 2.6, g); r.torus(x + 0.3 * k, Y + 0.9 * k, Z + 2.5 * k, 0.17 * k, 0.05 * k, g, n=18, m=6)


def fernsehturm(r, x, y, z, k=1.0):
    r.cyl(x, y, z, z + 11 * k, 0.62 * k, "#E4E8EF", 0.34 * k, n=22); r.sph(x, y, z + 11.6 * k, 1.35 * k, "#C6D4E4", n=30); r.torus(x, y, z + 11.6 * k, 1.35 * k, 0.09 * k, "#7C8EA8", axis="z", n=36, m=8); r.torus(x, y, z + 12.0 * k, 1.29 * k, 0.05 * k, WHITE, axis="z", n=36, m=6)
    for i in range(4): r.cyl(x, y, z + (12.8 + i * 1.1) * k, z + (13.9 + i * 1.1) * k, (0.2 - 0.035 * i) * k, [RED, WHITE][i % 2], n=12)


def rakete(r, a, v, h, T, ph, k=1.0, c="#5B6178", rauch="#F3B08A", ab=0.0):
    """Geschoss mit Rauchspur auf einer Bogenbahn von a um v versetzt (Spur endet spitz, keine Explosion)"""
    with r.part(("flug", a, v, h, T, ph, ab)):
        r.cyl(0, 0, -0.55 * k, 0.35 * k, 0.11 * k, c, axis="x", n=12); r.cyl(0, 0, 0.35 * k, 0.7 * k, 0.11 * k, RED, 0.02, axis="x", n=12)
        for s in (-1, 1): r.poly([(-0.55 * k, 0, 0), (-0.25 * k, 0, 0), (-0.62 * k, 0, s * 0.27 * k)], c, 0.7)
        r.cyl(0, 0, -1.25 * k, -0.55 * k, 0.01, "#FFB03B", 0.1 * k, axis="x", n=12, edge=0)
        for i in range(9): r.sph((-1.15 - 0.36 * i) * k, 0.03 * (-1) ** i, 0.05 * k * math.sin(i * 2.1), (0.1 + 0.024 * i) * k, ["#F4F5F8", "#E9ECF2", "#FFFFFF"][i % 3], n=10)


def rauchsaeule(r, x, y, z, n=6, k=1.0, c="#B9BECB"):
    for i in range(n):
        with r.part(("puff", (0.9 * k, 0, 5.0 * k), 3.2, i / n, (x, y, z), 0.5, 1.7)): r.sph(x, y, z, 0.62 * k, c, n=14)


def schneefall(r, n=46, x=6.0, y=(0, 12), h=11):
    for i in range(n):
        X = -x + 2 * x * ((i * 37) % n) / n; Y = y[0] + (y[1] - y[0]) * ((i * 17) % n) / n
        with r.part(("loop", (0.6 * (-1) ** i, 0, -h), 5.0 + i % 4, i * 0.618 % 1)): r.sph(X, Y, h, 0.055 + 0.03 * (i % 3), WHITE, n=8)


def kanone(r, x, y, z, k=1.0, ev="waffen", c="#6E7F9C"):
    """Haubitze: das Rohr senkt sich zum Ereignis"""
    r.pipe([(x + 0.2 * k, y + 0.3 * k, z + 0.75 * k), (x - 1.7 * k, y + 0.3 * k, z + 0.1 * k)], 0.11 * k, c)
    with r.part(("kipp", "y", (x, y, z + 1.05 * k), -52, f"{ev}-0.15", 4)):              # von 46° hoch auf leicht gesenkt
        with r.part(("tilt", "y", (x, y, z + 1.05 * k), -46)): r.cyl(y, z + 1.05 * k, x - 0.5 * k, x + 2.7 * k, 0.2 * k, c, 0.14 * k, axis="x", n=20); r.cyl(y, z + 1.05 * k, x + 2.6 * k, x + 2.95 * k, 0.22 * k, "#52607A", axis="x", n=20); r.box(x - 0.7 * k, x + 0.3 * k, y - 0.26 * k, y + 0.26 * k, z + 0.78 * k, z + 1.3 * k, "#52607A")
    r.box(x - 0.12 * k, x + 0.02 * k, y - 0.75 * k, y + 0.75 * k, z + 0.5 * k, z + 1.75 * k, "#8291AD")
    for s in (-1, 1): r.cyl(x + 0.1 * k, z + 0.62 * k, y + s * 0.85 * k - 0.1 * k, y + s * 0.85 * k + 0.1 * k, 0.62 * k, "#3E4860", axis="y", n=30); r.disc(x + 0.1 * k, y + s * 0.85 * k - 0.12 * k, z + 0.62 * k, 0.4 * k, "#A9B5CB", n=26); [r.ln((x + 0.1 * k, y + s * 0.85 * k - 0.14 * k, z + 0.62 * k), (x + 0.1 * k + 0.38 * k * math.cos(TAU * i / 6), y + s * 0.85 * k - 0.14 * k, z + 0.62 * k + 0.38 * k * math.sin(TAU * i / 6)), 2.2, "#52607A") for i in range(6)]


def taube(r, x, y, z, k=1.0, hz=2.2):
    r.sph(x, y, z, 0.3 * k, WHITE, 0.72, sx=1.5, n=20); r.sph(x - 0.46 * k, y, z + 0.24 * k, 0.17 * k, WHITE, n=16); r.cyl(y, z + 0.22 * k, x - 0.74 * k, x - 0.6 * k, 0.005, "#F0A21C", 0.05 * k, axis="x", n=8, edge=0); r.sph(x - 0.52 * k, y - 0.15 * k, z + 0.29 * k, 0.028 * k, INK, n=8)
    r.poly([(x + 0.35 * k, y, z + 0.05 * k), (x + 0.9 * k, y, z + 0.24 * k), (x + 0.92 * k, y, z), (x + 0.86 * k, y, z - 0.16 * k)], WHITE); r.path([(x - 0.6 * k, y - 0.05, z + 0.14 * k), (x - 0.86 * k, y - 0.05, z + 0.05 * k)], 2.2, "#4FA065"); [r.disc(x - (0.68 + 0.09 * i) * k, y - 0.06, z + (0.16 - 0.08 * i) * k, 0.06 * k, "#5CC08A", n=10, edge=0.4) for i in range(3)]
    for s in (-1, 1):
        with r.part(("swing", "x", (x, y, z + 0.1 * k), 24 * s, hz, 0)): r.poly([(x - 0.22 * k, y, z + 0.12 * k), (x + 0.3 * k, y, z + 0.12 * k), (x + 0.55 * k, y + s * 0.62 * k, z + 0.75 * k), (x + 0.12 * k, y + s * 0.62 * k, z + 0.85 * k)], "#F4F7FC")


def hut(r, x, y, z, k=1.0, c="#B9824F"):
    r.cyl(x, y, z, z + 0.05 * k, 0.62 * k, c, n=34); [r.sph(x + s * 0.55 * k, y, z + 0.1 * k, 0.2 * k, c, 0.5, n=14, sy=1.9) for s in (-1, 1)]; r.cyl(x, y, z + 0.05 * k, z + 0.42 * k, 0.33 * k, c, 0.27 * k, n=28); r.sph(x - 0.12 * k, y, z + 0.42 * k, 0.17 * k, c, 0.7, n=14); r.sph(x + 0.12 * k, y, z + 0.42 * k, 0.17 * k, c, 0.7, n=14); r.cyl(x, y, z + 0.06 * k, z + 0.14 * k, 0.345 * k, "#6B4226", 0.335 * k, n=28)


def regiestuhl(r, x, y, z, k=1.0, t="REGIE"):
    h = "#9A6236"
    for yy in (y - 0.35 * k, y + 0.35 * k): [r.pipe([(x - s * 0.55 * k, yy, z), (x + s * 0.55 * k, yy, z + 1.0 * k)], 0.045 * k, h) for s in (-1, 1)]
    for s in (-1, 1): r.pipe([(x + s * 0.6 * k, y + 0.35 * k, z + 0.9 * k), (x + s * 0.6 * k, y + 0.35 * k, z + 2.2 * k)], 0.05 * k, h); r.box(x + s * 0.6 * k - 0.07 * k, x + s * 0.6 * k + 0.07 * k, y - 0.42 * k, y + 0.42 * k, z + 1.4 * k, z + 1.48 * k, h); r.pipe([(x + s * 0.6 * k, y - 0.35 * k, z + 0.95 * k), (x + s * 0.6 * k, y - 0.35 * k, z + 1.4 * k)], 0.04 * k, h)
    r.box(x - 0.6 * k, x + 0.6 * k, y - 0.38 * k, y + 0.38 * k, z + 0.98 * k, z + 1.06 * k, "#2F3B5C"); r.box(x - 0.62 * k, x + 0.62 * k, y + 0.32 * k, y + 0.38 * k, z + 1.62 * k, z + 2.15 * k, "#2F3B5C"); r.text(t, x, y + 0.3 * k, z + 1.89 * k, 0.3 * k, "#F6E6C8", 0.02, edge=0)


def taxi(r, x, y, z, k=1.0, c="#FDF6E3", fahrt=None, t="ROBOTAXI"):
    """Robotaxi von der Seite (fährt nach links); Räder rollen passend zu fahrt=(Weg, Ereignis, Dauer)"""
    P = [(-2.0, 0.42), (-2.05, 0.85), (-1.45, 1.02), (-0.95, 1.62), (1.05, 1.68), (1.75, 1.1), (2.05, 1.0), (2.05, 0.42)]; y0, y1 = y - 0.75 * k, y + 0.75 * k
    q = [(x + a * k, z + b * k) for a, b in P]; r.poly([(a, y0, b) for a, b in q][::-1], c); r.poly([(a, y1, b) for a, b in q], c)
    for (a, b), (e, f) in zip(q, q[1:] + q[:1]): r.poly([(a, y0, b), (e, y0, f), (e, y1, f), (a, y1, b)], c, 0.7)
    r.poly([(x + a * k, y0 - 0.012, z + b * k) for a, b in ((-1.32, 1.04), (-0.88, 1.52), (0.0, 1.55), (0.0, 1.04))], "#8FC3E2"); r.poly([(x + a * k, y0 - 0.012, z + b * k) for a, b in ((0.1, 1.04), (0.1, 1.55), (1.0, 1.57), (1.5, 1.1), (1.45, 1.04))], "#8FC3E2"); r.poly([(x + a * k, y0 - 0.02, z + b * k) for a, b in ((-0.75, 1.1), (-0.45, 1.5), (-0.25, 1.5), (-0.55, 1.1))], "#D6ECF7", 0)
    r.box(x - 1.95 * k, x + 1.95 * k, y0 - 0.02, y0, z + 0.62 * k, z + 0.86 * k, "#22A7B8", 0.6); r.text(t, x + 0.05 * k, y0 - 0.04, z + 0.74 * k, 0.26 * k, WHITE, 0.02, edge=0); r.ln((x + 0.05 * k, y0 - 0.02, z + 0.46 * k), (x + 0.05 * k, y0 - 0.02, z + 1.55 * k), 1.0)
    r.sph(x - 1.98 * k, y0 + 0.18 * k, z + 0.74 * k, 0.13 * k, "#FFF1A8", n=12); r.box(x + 1.98 * k, x + 2.08 * k, y0 + 0.05 * k, y0 + 0.4 * k, z + 0.7 * k, z + 0.9 * k, RED, 0.6)
    r.box(x - 0.3 * k, x + 0.5 * k, y - 0.35 * k, y + 0.35 * k, z + 1.64 * k, z + 1.76 * k, "#5B6178")
    with r.part(("spin", "z", (x + 0.1 * k, y, z), 260, 0)): r.cyl(x + 0.1 * k, y, z + 1.76 * k, z + 2.06 * k, 0.2 * k, "#3E4860", n=20); r.box(x + 0.1 * k - 0.07 * k, x + 0.1 * k + 0.07 * k, y - 0.215 * k, y - 0.17 * k, z + 1.82 * k, z + 2.0 * k, "#7DE3F0", 0.4)
    for a in (-1.2, 1.25):
        X, Z = x + a * k, z + 0.4 * k; ops = (("rollen", (X, y, Z), -fahrt[0] / (0.4 * k) * 57.3, fahrt[1], fahrt[2]),) if fahrt else ()
        with r.part(*ops): r.cyl(X, Z, y0 - 0.06, y0 + 0.22 * k, 0.4 * k, "#2F3546", axis="y", n=30); r.disc(X, y0 - 0.075, Z, 0.24 * k, "#D5DCE8", n=24); [r.ln((X, y0 - 0.09, Z), (X + 0.22 * k * math.cos(TAU * i / 5), y0 - 0.09, Z + 0.22 * k * math.sin(TAU * i / 5)), 2.4, "#7C8AA3") for i in range(5)]


def herz(r, x, y, z, k, c=RED): r.poly([(x + k * 0.0315 * 16 * math.sin(a) ** 3, y, z + k * 0.0315 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in [TAU * i / 40 + 0.001 for i in range(40)]], c)


def handy(r, x, y, z, b=3.4, h=6.6):
    """Riesiges Smartphone mit neutraler Video-App"""
    r.box(x - b / 2 - 0.16, x + b / 2 + 0.16, y, y + 0.4, z, z + h, "#2F3546"); rd(r, x - b / 2, x + b / 2, y - 0.02, z + 0.18, z + h - 0.18, "#BFE3FA"); r.box(x - 0.42, x + 0.42, y - 0.05, y - 0.02, z + h - 0.48, z + h - 0.3, "#2F3546", 0.5)
    r.poly([(x - b / 2, y - 0.03, z + 0.18), (x + b / 2, y - 0.03, z + 0.18), (x + b / 2, y - 0.03, z + 1.7), (x + 0.4, y - 0.03, z + 2.5), (x - b / 2, y - 0.03, z + 1.5)], "#8FD3A8", 0.7); r.disc(x - 0.85, y - 0.03, z + h - 1.5, 0.42, "#FFD35C", n=26); r.disc(x, y - 0.05, z + h * 0.52, 0.62, WHITE, n=34); r.poly([(x - 0.2, y - 0.07, z + h * 0.52 - 0.32), (x + 0.36, y - 0.07, z + h * 0.52), (x - 0.2, y - 0.07, z + h * 0.52 + 0.32)], RED, 0.7)
    for i, c in enumerate((RED, "#3F8CF0", GOLD)):
        Z = z + 1.5 + i * 0.95; r.disc(x + b / 2 - 0.45, y - 0.05, Z, 0.32, WHITE, n=22)
        if i == 2: herz(r, x + b / 2 - 0.45, y - 0.07, Z, 0.36)
        elif i: r.box(x + b / 2 - 0.62, x + b / 2 - 0.28, y - 0.09, y - 0.06, Z - 0.08, Z + 0.14, c, 0.5)
        else: r.poly([(x + b / 2 - 0.62, y - 0.07, Z - 0.13), (x + b / 2 - 0.25, y - 0.07, Z), (x + b / 2 - 0.62, y - 0.07, Z + 0.13)], GREEN, 0.5)


def insel(r, x, y, z, R, c="#8FD3A8"): r.cyl(x, y, z - 0.35, z, R, c, n=44); r.cyl(x, y, z - 1.6, z - 0.35, R * 0.25, "#C99A6B", R * 0.94, n=30); r.cyl(x, y, z, z + 0.04, R * 0.93, "#F3F6F1", n=40, edge=0.5)


# ================================================================================================ 1 Einstieg: Weltkugel + drei Nachrichten-Inseln, Panda davor
@room("heute", top="#78C6F2", bot="#FFF3E2", gnd="#E9EDF6", tile=2.2, line="#CFD7E8")
def n1(r):
    r.cyl(0, 14, 0, 0.35, 8.2, WHITE, n=60); r.cyl(0, 14, 0.35, 0.7, 7.2, "#DCE6F6", n=60); r.box(-1.1, 1.1, -9, 7, 0.004, 0.03, "#2F6FDB", 0.6)
    G = (0, 16.5, 12.2); r.cyl(0, 16.5, 0.7, 8.6, 0.6, "#C9D3E4", 0.35, n=24)
    with r.part(("spin", "z", G, 16, 0)):
        r.sph(*G, 3.3, "#5DB3E8", n=44)
        for i in range(18): a, b = i * 2.4, math.sin(i * 1.7) * 0.95; r.sph(G[0] + 3.02 * math.cos(a) * math.cos(b), G[1] + 3.02 * math.sin(a) * math.cos(b), G[2] + 3.02 * math.sin(b), 0.66 + 0.26 * (i % 3), "#7CCB8E", n=14)
    r.torus(*G, 3.75, 0.07, GOLD, n=80, m=8)
    with r.part(("bob", (0, 0, 0.18), 0.3, 0)):                                         # links: Kiew
        x, y, z = -4.55, 13, 7.6; insel(r, x, y, z, 2.15, "#BFD9C6"); kirche(r, x, y, z + 0.04, 0.55); rauchsaeule(r, x + 1.5, y + 0.6, z + 0.5, 4, 0.34)
    rakete(r, (-9.6, 12.5, 11.2), (6.4, 0, 0.6), 1.6, 2.4, 0.42, 0.95); rakete(r, (-9.4, 12.4, 13.4), (6.2, 0, -1.4), 1.0, 2.8, 0.85, 0.8); rakete(r, (-1.9, 12.4, 10.6), (-7.0, 0, 2.4), 1.6, 2.7, 0.2, 0.8, "#3F6FD0")
    with r.part(("bob", (0, 0, 0.14), 0.34, 2)):                                        # Mitte: Regiestuhl mit Hut
        x, y, z = 0, 11.2, 6.3; insel(r, x, y, z, 1.75, "#E9C58E"); regiestuhl(r, x, y, z + 0.04, 0.92); hut(r, x, y - 0.1, z + 1.06, 0.8)
        for s in (-1, 1): r.cyl(x + s * 1.25, y + 0.4, z, z + 0.7, 0.13, "#5DA86B", n=12); r.pipe([(x + s * 1.25, y + 0.4, z + 0.3), (x + s * 1.5, y + 0.4, z + 0.3), (x + s * 1.5, y + 0.4, z + 0.6)], 0.08, "#5DA86B")
    with r.part(("bob", (0, 0, 0.18), 0.28, 4)):                                        # rechts: wackelnder Chip
        x, y, z = 4.55, 13, 7.6; insel(r, x, y, z, 2.15, "#CBD5F2")
        with r.part(("wackel", (x, y, z), 3.0, 15, "ki", "heute", 15)): chip(r, x, y, z + 1.9, 2.5, core="#3FA7D6", name="KI")
        for i in range(6): a = TAU * i / 6; r.cyl(x + 1.75 * math.cos(a), y + 1.75 * math.sin(a), z, z + 0.22, 0.12, "#8E9FC8", n=10)
    skyline(r, 34, PASTELL, [9, 13, 8, 15, 11, 9, 14, 10, 12, 8, 13, 10], -25, 4.3, grow=False)
    for x, y, z, k in ((-10, 46, 27, 2.2), (11, 48, 24, 2.3), (-7.5, 24, 17.5, 1.1), (7.6, 25, 18, 1.2)): r.cloud(x, y, z, k, 0.7, x)
    for i in range(14):                                                                 # Meldungen segeln schon im ersten Bild
        x = (-1) ** i * (1.7 + (i * 7 % 14) / 14 * 2.4)
        with r.part(("schein", (x, 0.6 + (i * 5 % 14) * 0.45, 6.4), (0, 0, 0.2), -6.0, 3.4, i / 14, i * 1.7)): rd(r, -0.42, 0.42, 0, -0.3, 0.3, WHITE, 0.8); rd(r, -0.32, 0.0, -0.01, -0.02, 0.2, [RED, "#3F8CF0", GOLD][i % 3], 0.4); [r.ln((0.06 if q else -0.32, -0.01, 0.16 - q * 0.0 - 0.3 * (1 - q)), (0.32, -0.01, 0.16 - 0.3 * (1 - q)), 0.8) for q in (0, 1)]


# ------------------------------------------------------------------------------------------------ 2 Kiew: Bögen in beide Richtungen, dann Kerzen
@room("kiew", top="#8FB8DC", bot="#FBE9DD", gnd="#E8EDF2", tile=0, line="#D2DAE4")
def n2(r):
    kirche(r, -0.4, 17, 0.5, 1.35); r.box(-6, 6, 13.6, 22, 0, 0.5, "#DDE3EA")
    x, y = 5.6, 18; r.box(x - 0.9, x + 0.9, y - 0.9, y + 0.9, 0, 4.4, "#FDFBF4"); r.box(x - 1.05, x + 1.05, y - 1.05, y + 1.05, 4.4, 4.65, "#3E9C78"); r.box(x - 0.7, x + 0.7, y - 0.7, y + 0.7, 4.65, 6.8, "#FDFBF4"); [rd(r, x - 0.28, x + 0.28, y - 0.92 + 0.2 * i, 1.3 + 3.8 * i, 2.9 + 3.6 * i, "#8FB4D9") for i in (0, 1)]; zwiebel(r, x, y, 6.8, 1.0)
    for i, (x0, b, f, n, c, Y) in enumerate(((-11, 4.2, 5, 4, "#E9DCC8", 20), (-15.5, 4, 6, 4, "#D5DDE9", 24), (8.4, 4.2, 5, 4, "#E6D8D2", 22), (13, 4.4, 6, 4, "#D8E0E6", 26), (-7.0, 3.2, 7, 3, "#DAD9E8", 29), (3.6, 3.4, 8, 3, "#E2DDD0", 31))): fassade(r, x0, x0 + b, Y, 0, f, n, c, dach="#8F8AA0" if i % 2 else None, tuer=False)
    r.flag(-8.4, 15, 4.0, 2.2, 1.4, ["#3F7FD8", "#F7D24A"])
    for a, v, h, T, p, c in (((-15, 14, 13), (24, 0, -3.5), 3.5, 3.0, 0.45, "#5B6178"), ((-16, 15, 17), (24, 0, -5), 3.0, 3.4, 0.05, "#5B6178"), ((-14, 13, 10), (22, 0, 1), 4.0, 3.2, 0.75, "#5B6178"), ((9, 13, 10), (-24, 0, 4), 3.6, 3.1, 0.25, "#3F6FD0"), ((10, 14, 13), (-24, 0, 2), 3.6, 3.5, 0.65, "#3F6FD0"), ((8, 12.5, 8), (-22, 0, 5), 4.2, 3.3, 0.95, "#3F6FD0")): rakete(r, a, v, h, T, p, 1.25, c)
    rauchsaeule(r, -9, 25, 6, 6, 1.3); rauchsaeule(r, 10.6, 27, 6, 6, 1.5)
    r.box(-3.6, 3.6, 0.9, 2.4, 0, 0.3, "#CFD6E1"); r.box(-3.3, 3.3, 1.3, 2.4, 0.3, 0.6, "#DFE4EC")                                                       # Gedenkstufe: Kerzen + Blumen
    for i in range(13):
        x, q = -0.35 + (i % 7) * 0.5, i // 7; y, z, h = 1.08 + q * 0.6, 0.3 + q * 0.3, 0.42 + 0.16 * ((i * 5) % 3); r.cyl(x, y, z, z + h, 0.12, [WHITE, "#FBE3E0", "#FFF3D6"][i % 3], n=16)
        with r.part(("auf", (x, y, z + h), f"kiew2{-0.35 + 0.05 * i:+.2f}", "s"), ("pulse", (x, y, z + h), 0.12, 2.6, i)): r.sph(x, y, z + h + 0.14, 0.085, "#FFB52E", 1.7, n=12); r.sph(x, y - 0.03, z + h + 0.11, 0.045, "#FFF3B0", 1.6, n=10)
    for i in range(6): x = 0.0 + i * 0.52; r.ln((x, 0.95, 0.02), (x + 0.1, 0.72, 0.42), 2.4, "#4FA065"); r.sph(x + 0.1, 0.7, 0.48, 0.12, [RED, WHITE, GOLD][i % 3], 0.8, n=12)
    schneefall(r, 40, 7, (1, 12), 12)


# ------------------------------------------------------------------------------------------------ 3 Waffenruhe: Rohr senkt sich, Taube landet, Uhr läuft
@room("ruhe", top="#A9D6F2", bot="#FDFEFF", gnd="#F2F7FC", tile=0, line="#DCE8F3")
def n3(r):
    r.cyl(0.4, 9, 0, 0.5, 2.0, WHITE, 1.8, n=40); r.cyl(0.4, 9, 0.5, 3.4, 0.45, "#C9D3E4", n=20)
    with r.part(("auf", (0.4, 9, 3.2), 0.1, "z")): r.clock(0.4, 8.6, 5.9, 2.35, "#2F6FDB", mode="zeit", k=1.0)
    with r.part(("pulse", (1.0, 3.2, 0), 0.0, 1, 0)): kanone(r, 0.35, 3.2, 0, 0.98, "waffen")
    with r.part(("weg", (-3.2, 0.2, -4.4), "waffen-0.35", 1.0), ("bob", (0, 0, 0.05), 0.8, 0)): taube(r, 5.15, 3.0, 5.62, 1.15)
    for x, y, h in ((-5.6, 9, 4.6), (-4.4, 12, 5.2), (5.8, 10, 4.8), (7.2, 13, 5.6), (-8, 14, 6), (4.6, 14, 5)):
        r.cone_tree(x, y, h, "#6FB296"); [r.cyl(x, y, (a + 0.2) * h, (a + 0.39) * h, b * h * 0.56, WHITE, 0.02, n=18, edge=0) for a, b in ((0.16, 0.3), (0.4, 0.24), (0.62, 0.17))]
    for x in (-22, -8, 7, 21): r.cyl(x, 42, -1, 6 + x % 3, 11, "#E3EEF8", 0.3, n=10)
    for i in range(9): r.sph(-4 + i * 1.05, 6.4 + (i % 3) * 0.6, 0, 0.55 + 0.2 * (i % 3), WHITE, 0.4, n=14)
    schneefall(r, 54, 5.5, (0, 9), 10); r.cloud(-7, 32, 18, 1.8, 0.6, 1); r.cloud(8, 32, 21, 1.7, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 4 Westernstadt: leerer Regiestuhl mit Hut
def saloon(r, x0, x1, y, h, c, name, s):
    r.box(x0, x1, y, y + 3, 0.3, h, c); n = int((x1 - x0) / 0.32); [r.ln((x0 + i * 0.32, y - 0.01, 0.3), (x0 + i * 0.32, y - 0.01, h), 0.5, "#A97B4E") for i in range(1, n + 1)]
    r.box(x0 - 0.15, x1 + 0.15, y - 0.1, y + 0.2, h, h + 1.3, c); r.box(x0 - 0.3, x1 + 0.3, y - 0.22, y + 0.25, h + 1.3, h + 1.5, "#8A5230"); r.box(x0 + 0.25, x1 - 0.25, y - 0.2, y - 0.08, h + 0.2, h + 1.12, "#FFF3DC"); r.text(name, (x0 + x1) / 2, y - 0.23, h + 0.66, s, "#8A3B2A", 0.03, edge=0)
    r.box(x0 - 0.1, x1 + 0.1, y - 1.7, y, 0, 0.3, "#C2905C"); r.poly([(x0 - 0.2, y - 1.8, 2.75), (x1 + 0.2, y - 1.8, 2.75), (x1 + 0.2, y, 3.15), (x0 - 0.2, y, 3.15)], "#9A6236"); m = max(2, int((x1 - x0) / 1.5))
    for i in range(m + 1): X = x0 + 0.05 + (x1 - x0 - 0.1) * i / m; r.box(X - 0.07, X + 0.07, y - 1.7, y - 1.56, 0.3, 2.76, "#8A5230", 0.7)
    X = (x0 + x1) / 2; rd(r, X - 0.62, X + 0.62, y - 0.03, 0.3, 2.5, "#5E3A24"); [rd(r, *sorted((X + s2 * 0.04, X + s2 * 0.6)), y - 0.06, 1.0, 2.0, "#C98B52") for s2 in (-1, 1)]
    for q in ((x0 + X - 0.62) / 2, (x1 + X + 0.62) / 2): r.box(q - 0.42, q + 0.42, y - 0.08, y, 1.1, 2.4, WHITE, 0.7); rd(r, q - 0.34, q + 0.34, y - 0.09, 1.18, 2.32, "#FFE1A0", 0.5); r.ln((q, y - 0.1, 1.18), (q, y - 0.1, 2.32), 1.4, WHITE); r.box(q - 0.42, q + 0.42, y - 0.08, y, 3.6, 4.7, WHITE, 0.7) if h > 5 else None; rd(r, q - 0.34, q + 0.34, y - 0.09, 3.68, 4.62, GLAS[1], 0.5) if h > 5 else None


@room("western", top="#FFC98F", bot="#FFF4DE", gnd="#F0D3A2", tile=0, line="#DDB981")
def n4(r):
    r.disc(1.2, 58, 14, 7.5, "#FFE9B0", n=60, edge=0); r.disc(1.2, 57.8, 14, 5.8, "#FFDD8A", n=60, edge=0)
    saloon(r, -8.2, -3.3, 10, 5.4, "#D9A66C", "SALOON", 0.85); saloon(r, -13.4, -8.9, 13, 4.0, "#C99561", "HOTEL", 0.7); saloon(r, 4.4, 8.6, 11, 4.0, "#CFA172", "KINO", 0.8)
    x, y = 3.2, 17; [r.pipe([(x + a * 0.9, y + b * 0.9, 0), (x + a * 0.5, y + b * 0.5, 5.4)], 0.1, "#8A5230") for a in (-1, 1) for b in (-1, 1)]; r.cyl(x, y, 5.4, 7.6, 1.25, "#C98B52", n=26, ribs=13); r.cyl(x, y, 7.6, 8.6, 1.45, "#8A3B2A", 0.05, n=26)
    for x, y, a, h, c in ((-20, 46, 6, 11, "#E3A06F"), (-9, 50, 4, 8, "#EBB083"), (15, 48, 6, 12, "#E3A06F"), (25, 52, 5, 9, "#EBB083")): r.cyl(x, y, -1, h, a, c, a * 0.78, n=11); r.cyl(x, y, h * 0.55, h * 0.62, a * 0.9, "#D58E5C", a * 0.88, n=11, edge=0)
    for x, y, k in ((-2.6, 13, 1.0), (6.6, 8, 1.15), (-5.4, 7.4, 0.8)): r.cyl(x, y, 0, 2.4 * k, 0.24 * k, "#5DA86B", n=14, ribs=7); r.sph(x, y, 2.4 * k, 0.24 * k, "#5DA86B", n=14); [r.pipe([(x, y, (1.0 + 0.3 * (s > 0)) * k), (x + s * 0.62 * k, y, (1.0 + 0.3 * (s > 0)) * k), (x + s * 0.62 * k, y, (1.75 + 0.3 * (s > 0)) * k)], 0.15 * k, "#5DA86B") for s in (-1, 1)]
    r.cyl(1.25, 2.6, 0, 0.16, 1.45, "#E2B878", n=44); r.cyl(1.25, 2.6, 0.16, 0.3, 1.25, "#F6DFB4", n=40); regiestuhl(r, 1.25, 2.6, 0.3, 1.2); hut(r, 1.25, 2.5, 1.58, 1.05)
    with r.part(("loop", (16, 0, 0), 5.0, 0.1), ("spin", "y", (-8, 5.2, 0.5), 230, 0)): [r.torus(-8, 5.2, 0.5, 0.42 - 0.05 * i, 0.03, "#B98A4E", axis=a, n=20, m=5) for i, a in enumerate("yzxyz")]
    for x in (-3.4, -2.2): r.pipe([(x, 5.6, 0), (x, 5.6, 1.1)], 0.06, "#8A5230")
    r.pipe([(-3.6, 5.6, 0.95), (-2.0, 5.6, 0.95)], 0.06, "#8A5230"); r.cloud(-9, 44, 21, 1.7, 0.6, 1, "#FFF6E8"); r.cloud(9, 44, 25, 1.7, 0.6, 2, "#FFF6E8")


# ------------------------------------------------------------------------------------------------ 5 Kino: vier Trophäen, Leinwand, Vorhang schließt
@room("kino", top="#F7D9C4", bot="#FFF8EE", gnd="#C98B62", tile=1.2, line="#B87A52")
def n5(r):
    r.box(-14, 14, 12, 12.4, 0, 24, "#FBE6D6"); r.box(-5.4, 5.4, 10.6, 11.0, 2.0, 8.9, "#8A5230"); rd(r, -5.1, 5.1, 10.57, 2.3, 8.6, "#FFE9BF"); r.disc(0, 10.54, 5.3, 1.75, "#FFC766", n=50, edge=0.6)
    r.poly([(-5.1, 10.52, 2.3), (5.1, 10.52, 2.3), (5.1, 10.52, 3.6), (2.6, 10.52, 3.4), (2.3, 10.52, 4.5), (1.3, 10.52, 4.5), (1.0, 10.52, 3.2), (-2.4, 10.52, 3.3), (-2.8, 10.52, 5.0), (-4.2, 10.52, 5.0), (-4.5, 10.52, 3.5), (-5.1, 10.52, 3.4)], "#C9744A")
    r.sph(0, 10.4, 3.35, 0.34, "#5E3A24", 1.0, n=16, sy=0.2, sx=1.3); r.sph(0, 10.4, 3.85, 0.17, "#5E3A24", n=14, sy=0.3); r.cyl(0, 10.4, 3.95, 3.99, 0.42, "#5E3A24", n=22); r.cyl(0, 10.4, 3.98, 4.22, 0.2, "#5E3A24", 0.15, n=18)
    with r.part(("auf", (0, 10.3, 6.9), "aera-0.1", "s")): r.text("THE END", 0, 10.45, 7.2, 1.25, "#8A3B2A", 0.05, edge=0.5)
    r.box(-7.6, 7.6, 8.4, 9.2, 9.0, 10.4, "#B3303C"); [r.disc(-6.9 + i * 1.72, 8.38, 9.05, 0.86, "#C93A46", a0=math.pi, a1=TAU, n=18) for i in range(9)]; r.box(-7.6, 7.6, 8.3, 9.2, 10.2, 10.5, GOLD)
    for s in (-1, 1):                                                                   # Vorhang
        for i in range(12):
            with r.part(("weg", (-s * (0.05 + 0.465 * i), 0, 0), "ende-0.32", 0.5)): r.cyl(s * (7.5 - i * 0.18), 8.9, 0.2, 9.6, 0.34, ["#D8434F", "#C93A46"][i % 2], n=14, edge=0.7)
    r.box(-8, 8, 6.6, 9.4, 0, 0.2, "#A9683F")
    for i in range(4):                                                                  # 4 Trophäen (neutrale Sterne) = 4 Oscars
        x = -2.55 + i * 1.7; r.box(x - 0.68, x + 0.68, 2.9, 4.1, 0, 0.95 + 0.0 * i, WHITE); r.box(x - 0.74, x + 0.74, 2.84, 4.1, 0.95, 1.07, "#E8D9C6")
        with r.part(("auf", (x, 3.5, 1.07), f"vier{-0.12 + 0.13 * i:+.2f}", "s")):
            with r.part(("swing", "z", (x, 3.5, 0), 16, 0.5, i)): r.cyl(x, 3.5, 1.07, 1.35, 0.42, "#5B4636", n=26); r.cyl(x, 3.5, 1.35, 1.95, 0.2, GOLD, 0.1, n=18); r.poly([(x + (0.6 if q % 2 == 0 else 0.27) * math.sin(TAU * q / 10), 3.42, 2.5 + (0.6 if q % 2 == 0 else 0.27) * math.cos(TAU * q / 10)) for q in range(10)], "#FFCB3D"); r.poly([(x + (0.6 if q % 2 == 0 else 0.27) * math.sin(TAU * q / 10), 3.56, 2.5 + (0.6 if q % 2 == 0 else 0.27) * math.cos(TAU * q / 10)) for q in range(10)][::-1], "#E2A21F")
    for s in (-1, 1):                                                                   # Filmrollen
        with r.part(("spin", "y", (s * 4.5, 5.4, 2.0), 80 * s, 0)): r.cyl(s * 4.5, 2.0, 5.3, 5.6, 1.15, "#5B6178", axis="y", n=40); r.disc(s * 4.5, 5.28, 2.0, 0.98, "#C9D3E4", n=36); [r.disc(s * 4.5 + 0.6 * math.cos(TAU * i / 5), 5.26, 2.0 + 0.6 * math.sin(TAU * i / 5), 0.23, "#5B6178", n=18, edge=0.6) for i in range(5)]; r.disc(s * 4.5, 5.25, 2.0, 0.16, "#5B6178", n=14)
        r.box(s * 4.5 - 0.8, s * 4.5 + 0.8, 5.1, 5.9, 0, 0.75, WHITE)


# ------------------------------------------------------------------------------------------------ 6 Roboter: Chip raus → KI aus
@room("robo", top="#BFE0F6", bot="#F9FDFF", gnd="#E6EEF7", tile=1.8, line="#CBD8E8")
def n6(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#E9F2FA"); r.box(-9, 9, 8.9, 9, 0, 1.0, "#C3D7EA"); [r.box(s * 5.0 - 1.1, s * 5.0 + 1.1, 7.4, 8.9, 0, 5.4, "#5B6FA8") for s in (-1, 1)]
    for s in (-1, 1):
        for q in range(7): rd(r, s * 5.0 - 0.95, s * 5.0 + 0.95, 7.38, 0.35 + q * 0.72, 0.9 + q * 0.72, "#43558C", 0.5); [r.disc(s * 5.0 - 0.7 + i * 0.28, 7.36, 0.62 + q * 0.72, 0.07, ["#8FE0C2", "#BFE1F5", "#FFD35C"][(i + q) % 3], n=8, edge=0) for i in range(4)]
    X, Y, c = 1.35, 3.2, "#F4F7FC"; r.cyl(X, Y, 0, 0.22, 1.5, WHITE, n=44); r.cyl(X, Y, 0.22, 0.34, 1.3, "#7FB6E8", n=40)
    with r.part(("schwing", "y", (X, Y, 0.34), 4, 1.6, 0, "keine")):
        for s in (-1, 1): r.cyl(X + s * 0.42, Y, 0.34, 1.0, 0.2, "#5B6178", n=16); r.cb(X + s * 0.42, Y - 0.12, 0.34, 0.5, 0.8, 0.24, "#8E9FC8")
        with r.part(("kipp", "x", (X, Y, 1.0), 13, "keine-0.02", 4)):
            r.box(X - 0.95, X + 0.95, Y - 0.55, Y + 0.55, 1.0, 3.0, c); r.box(X - 0.62, X + 0.62, Y - 0.6, Y - 0.55, 1.42, 2.66, "#2F3B5C")
            with r.part(("ab", (X, Y - 0.6, 2.04), "ohne-0.02")): chip(r, X, Y - 0.62, 2.04, 0.92, core="#3FA7D6")
            r.cyl(X, Y, 3.0, 3.2, 0.22, "#5B6178", n=16)
            for s in (-1, 1):
                with r.part(("kipp", "x", (X + s * 1.1, Y, 2.8), 14, "keine", 4), ("schwing", "x", (X + s * 1.1, Y, 2.8), 34, 1.6, s, "keine"), ("kippvon", "y", (X + s * 1.1, Y, 2.8), s * 34, "keine", 4)): r.sph(X + s * 1.1, Y, 2.75, 0.28, "#8E9FC8", n=16); r.cyl(X + s * 1.16, Y, 1.55, 2.7, 0.17, c, n=16); r.sph(X + s * 1.16, Y, 1.42, 0.25, "#5B6178", n=16)
            with r.part(("kipp", "x", (X, Y, 3.2), 24, "keine", 4)):
                r.box(X - 0.8, X + 0.8, Y - 0.55, Y + 0.5, 3.2, 4.45, c); rd(r, X - 0.64, X + 0.64, Y - 0.57, 3.36, 4.26, "#2F3B5C"); r.cyl(X, Y, 4.45, 4.85, 0.04, INK, n=8, edge=0)
                with r.part(("blink", (X, Y, 4.95), 1.4, 0)): r.sph(X, Y, 4.95, 0.13, RED, n=12)
                for s in (-1, 1): r.ln((X + s * 0.3 - 0.13, Y - 0.585, 3.86), (X + s * 0.3 + 0.13, Y - 0.585, 3.86), 3.4, "#7C8AA3")
                with r.part(("ab", (X, Y - 0.6, 3.8), "keine-0.05")): rd(r, X - 0.62, X + 0.62, Y - 0.59, 3.38, 4.24, "#2F3B5C", 0); [r.disc(X + s * 0.3, Y - 0.61, 3.92, 0.15, "#6FE3F2", n=18, edge=0) for s in (-1, 1)]; r.path([(X - 0.2, Y - 0.61, 3.62), (X, Y - 0.61, 3.53), (X + 0.2, Y - 0.61, 3.62)], 3.2, "#6FE3F2")


# ------------------------------------------------------------------------------------------------ 7 Kapitol: Förderband mit Chips nach China, Schranke fällt
@room("kongress", top="#8CC7F0", bot="#FAFDFF", gnd="#CDE8BE", tile=0, line="#B6D9A4")
def n7(r):
    kapitol(r, 0, 25, 0, 1.0); r.box(-2.6, 2.6, 6.4, 21.4, 0.0, 0.05, "#F1EBDD"); r.cyl(0, 13.5, 0, 0.45, 1.9, WHITE, n=36); r.cyl(0, 13.5, 0.45, 0.5, 1.6, "#8FD3EE", n=36)
    for s in (-1, 1): [r.tree(s * (4.0 + 0.7 * (i % 2)), 9.5 + i * 3.4, 3.6 + 0.3 * i, "#5CC08A", i) for i in range(4)]; r.tree(s * 11, 22, 5, "#4DB884", s)
    r.box(-9, 9, 2.6, 4.2, 0.55, 0.8, "#5B6178"); r.box(-9, 9, 2.5, 2.6, 0.45, 0.9, "#8794B0"); [r.cyl(-7.5 + i * 1.05, 0.67, 2.4, 2.5, 0.13, WHITE, axis="y", n=14) for i in range(15)]; [r.box(x - 0.1, x + 0.1, 2.7, 2.9, 0, 0.5, "#8794B0") for x in (-6, -3, 0, 3, 6)]
    for i in range(8):
        with r.part(("band", (0.95, 0, 0), "verbieten-0.02")): chip(r, -7.2 + i * 1.28, 3.3, 1.53, 1.0, core="#3FA7D6", name="KI")
    x0 = 1.95; r.box(x0, x0 + 5, 2.2, 4.8, 0, 3.9, "#D8434F"); [r.box(x0 + 0.35 + i * 0.6, x0 + 0.55 + i * 0.6, 2.14, 2.2, 0.15, 3.75, "#C23541", 0.5) for i in range(8)]; r.box(x0 - 0.12, x0, 2.2, 4.8, 0, 3.9, "#A92C37"); r.box(x0 - 0.3, x0 + 2.1, 2.0, 2.14, 4.0, 4.85, "#D8434F"); r.text("CHINA", x0 + 0.9, 1.97, 4.43, 0.6, "#FFE169", 0.03, edge=0)
    with r.part(("auf", (0.55, 2.2, 0), "verbieten-0.2", "f", 0.26, 5)):                # Stoppschild + Balken fallen vor das Band
        for q in (-0.75, 1.55): r.box(q - 0.1, q + 0.1, 2.0, 2.25, 0, 2.05, "#F2F4F8")
        for q in range(8): r.box(-0.95 + q * 0.34, -0.61 + q * 0.34, 1.9, 2.0, 1.3, 1.62, [RED, WHITE][q % 2], 0.7)
        O = lambda R, y: [(0.4 + R * math.cos(TAU * (q + 0.5) / 8), y, 1.75 + R * math.sin(TAU * (q + 0.5) / 8)) for q in range(8)]; r.poly(O(1.02, 1.86), WHITE); r.poly(O(0.9, 1.84), RED, 0.6); r.text("STOPP", 0.4, 1.81, 1.75, 0.52, WHITE, 0.03, edge=0)
    r.cloud(-9, 44, 25, 2, 0.6, 1); r.cloud(9, 44, 29, 2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 8 Kurse rutschen → Gesetz ohne Unterschrift
@room("unterschrift", top="#F4E3C6", bot="#FFFDF8", gnd="#E3C79B", tile=1.4, line="#D0B080")
def n8(r):
    r.box(-22, 14, 9, 9.4, 0, 24, "#FFF6E4"); r.box(-22, 9, 8.85, 9, 0, 1.1, WHITE); r.box(-22, 9, 8.8, 9, 7.9, 8.2, WHITE)
    for x in (-1.9, 1.3, 4.5):                                                          # hohe Fenster mit Vorhang
        r.box(x - 1.05, x + 1.05, 8.8, 9, 1.6, 7.2, WHITE); rd(r, x - 0.88, x + 0.88, 8.78, 1.75, 7.05, "#BFE0F3"); r.poly([(x - 0.7, 8.77, 3.0), (x + 0.5, 8.77, 6.9), (x + 0.8, 8.77, 6.9), (x - 0.4, 8.77, 2.6)], "#E3F3FB", 0); r.ln((x, 8.76, 1.75), (x, 8.76, 7.05), 3, WHITE); [r.ln((x - 0.88, 8.76, z), (x + 0.88, 8.76, z), 3, WHITE) for z in (3.5, 5.3)]; [r.cyl(x + s * (1.0 + 0.16 * q), 8.7, 0.9, 7.5, 0.13, "#E9B94E", n=10, edge=0.5) for s in (-1, 1) for q in (0, 1)]
    X = -10.2; r.box(X - 4.1, X + 4.1, 6.0, 6.2, 1.0, 8.2, WHITE); [r.ln((X - 3.8, 5.97, 1.8 + 1.1 * i), (X + 3.8, 5.97, 1.8 + 1.1 * i), 0.9, "#D8DEE8") for i in range(6)]; [r.pipe([(X + s * 3.4, 6.4, 0), (X + s * 3.4, 6.4, 1.2)], 0.12, "#8794B0") for s in (-1, 1)]
    P = [(-3.6, 6.5), (-2.7, 6.9), (-1.7, 5.9), (-0.9, 6.2), (0.2, 4.6), (1.1, 4.9), (2.3, 2.9), (3.3, 2.3)]
    for i, ((a, b), (c, d)) in enumerate(zip(P, P[1:])):
        with r.part(("auf", (X + a, 5.8, b), f"rutschen{-0.62 + 0.09 * i:+.2f}", "s")): r.pipe([(X + a, 5.8, b), (X + c, 5.8, d)], 0.13, RED); r.sph(X + c, 5.8, d, 0.16, RED, n=14)
    with r.part(("auf", (X + 3.3, 5.7, 2.3), "rutschen+0.05", "s")): r.poly([(X + 2.9, 5.6, 2.85), (X + 3.95, 5.6, 2.6), (X + 3.5, 5.6, 1.6)], RED)
    for i, x in enumerate((-3.0, 0.4, 2.0)):                                            # Chips rutschen die Kurve hinunter
        with r.part(("weg", (2.9, -0.2 * i, -2.8 + 0.3 * i), f"aktien{-0.1 + 0.12 * i:+.2f}", 1.1), ("swing", "y", (X + x, 5.2, 6.9 - 1.0 * i), 9, 1.2, i)): chip(r, X + x, 5.2, 7.35 - 1.05 * i, 0.85, core="#6DBB2E")
    r.box(-3.4, 4.2, 4.3, 6.3, 0, 1.6, "#9A6236"); r.box(-3.6, 4.4, 4.15, 6.4, 1.6, 1.8, "#B9783F"); [r.box(-3.1 + i * 1.8, -1.6 + i * 1.8, 4.24, 4.3, 0.25, 1.4, "#8A5230", 0.7) for i in range(4)]
    with r.part(("auf", (1.35, 3.4, 0), "trump-0.45", "z")):                            # Gesetz auf Staffelei
        [r.pipe([(1.35 + s * 1.15, 3.6, 0), (1.35 + s * 0.8, 3.75, 4.9)], 0.07, "#8A5230") for s in (-1, 1)]; r.box(0.1, 2.6, 3.4, 3.5, 0.95, 4.75, "#FFFDF4"); r.text("GESETZ", 1.35, 3.37, 4.3, 0.55, INK, 0.02, edge=0); r.text("KI-CHIP-EXPORT", 1.35, 3.37, 3.87, 0.25, "#6B7080", 0.02, edge=0)
        for i in range(5): r.ln((0.4, 3.38, 3.5 - i * 0.22), (2.3 - 0.35 * (i % 2), 3.38, 3.5 - i * 0.22), 1.6, "#A7AEBD")
        r.ln((0.95, 3.38, 1.62), (2.35, 3.38, 1.62), 2.4); r.text("X", 0.62, 3.37, 1.78, 0.42, RED, 0.02, edge=0); r.text("UNTERSCHRIFT", 1.65, 3.37, 1.36, 0.17, "#6B7080", 0.02, edge=0)
        with r.part(("bob", (0.12, 0, 0.16), 0.9, 0), ("tilt", "y", (1.6, 3.0, 1.9), 38)): r.cyl(3.0, 1.9, 1.95, 3.3, 0.1, "#2F6FDB", axis="x", n=16); r.cyl(3.0, 1.9, 1.62, 1.95, 0.01, GOLD, 0.1, axis="x", n=16); r.cyl(3.0, 1.9, 3.3, 3.45, 0.115, GOLD, axis="x", n=16)


# ------------------------------------------------------------------------------------------------ 9 Berlin: Robotaxi fährt vor
@room("berlin", top="#86C9F2", bot="#FFF9EE", gnd="#D9DEE7", tile=0, line="#C3CAD6")
def n9(r):
    r.box(-30, 30, 1.9, 6.2, 0.0, 0.02, "#8D96A8", 0.8); [r.box(-20 + i * 2.2, -18.9 + i * 2.2, 4.4, 4.56, 0.02, 0.03, WHITE, 0) for i in range(20)]; r.box(-30, 30, 6.2, 6.5, 0, 0.14, "#EDF0F5"); r.box(-30, 30, 1.6, 1.9, 0, 0.12, "#EDF0F5")
    brandenburger(r, 0, 19, 0, 0.95); fernsehturm(r, 8.4, 46, 0, 1.45)
    for x0, b, f, n, c, Y, d in ((-11.2, 4.6, 5, 4, "#F6DDB4", 14, "#B0594A"), (-16, 4.4, 5, 4, "#D8E3F2", 15, "#6E7F9C"), (6.6, 4.6, 5, 4, "#F3CFC4", 14, "#8C5A4A"), (11.6, 4.4, 6, 4, "#DDEBD8", 15, "#6E7F9C")): fassade(r, x0, x0 + b, Y, 0, f, n, c, dach=d, laden=RED if x0 < 0 else "#3F8CF0")
    for s in (-1, 1): r.tree(s * 5.6, 9.2, 4.0, "#5CC08A", s); w2.lamp(r, s * 3.6, 7.2, 4.6); r.tree(s * 9.4, 8.6, 4.2, "#6CC894", s * 2)
    fa = (7.2, "robotaxis-0.35", 1.35)
    with r.part(("weg", (-7.2, 0, 0), fa[1], fa[2])): taxi(r, 8.35, 3.1, 0.02, 1.0, fahrt=(-7.2, fa[1], fa[2]))
    with r.part(("auf", (1.25, 2.2, 0), "testfahrten-0.15", "s")): r.pipe([(2.75, 1.75, 0), (2.75, 1.75, 2.5)], 0.06, "#5B6178"); r.box(2.05, 3.45, 1.66, 1.74, 2.4, 3.3, WHITE); r.text("TEST", 2.75, 1.63, 2.86, 0.5, RED, 0.02, edge=0)
    r.cloud(-8, 38, 20, 1.8, 0.6, 1); r.cloud(2, 44, 28, 1.7, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 10 Fahrt ohne Fahrer: Lenkrad dreht sich allein, Berlin zieht vorbei
@room("fahrt", top="#8CCDF3", bot="#FFFDF4", gnd="#CFE6C0", tile=0, line="#BBD8AA")
def n10(r):
    r.box(-3.6, 3.6, -12, 70, 0.0, 0.02, "#8D96A8", 0.8); [r.box(s * 3.6 - 0.16, s * 3.6 + 0.16, -12, 70, 0, 0.14, "#EDF0F5") for s in (-1, 1)]
    for i in range(12):
        with r.part(("loop", (0, 6.0, 0), 0.6, 0)): r.box(-0.09, 0.09, -8 + i * 6, -5.2 + i * 6, 0.02, 0.03, WHITE, 0)
    n = 7
    for i in range(n):                                                                  # Häuser/Bäume ziehen nach hinten weg
        for s in (-1, 1):
            with r.part(("zieh", (0, 49, 0), 4.9, i / n)):
                y = 1; X = s * 7.4; c = ["#F6DDB4", "#D8E3F2", "#F3CFC4", "#DDEBD8", "#E8DDF3", "#FBE7B9", "#CFE6EE"][(i * 2 + (s > 0)) % 7]; fassade(r, X - 2.4, X + 2.4, y, 0, 3 + (i + (s > 0)) % 3, 3, c, d=4.2, dach=["#B0594A", "#6E7F9C"][i % 2], laden=[RED, "#3F8CF0", GREEN][i % 3])
                r.tree(s * 4.5, y - 1.5, 3.4, "#5CC08A", i)
    fernsehturm(r, 2.6, 62, 0, 1.7)
    with r.part(("bob", (0.02, 0, 0.035), 1.7, 0)):                                     # offener Wagen von vorn
        c = "#FDF6E3"; r.box(-1.95, 1.95, 1.0, 4.3, 0.42, 1.22, c); r.box(-1.75, 1.75, -0.15, 1.05, 0.42, 1.02, c); r.poly([(-1.75, -0.15, 1.02), (1.75, -0.15, 1.02), (1.95, 1.0, 1.22), (-1.95, 1.0, 1.22)], c); r.box(-1.8, 1.8, -0.24, -0.15, 0.34, 0.62, "#5B6178"); r.box(-0.95, 0.95, -0.27, -0.24, 0.66, 0.92, "#22A7B8", 0.7); r.text("ROBOTAXI", 0, -0.29, 0.79, 0.24, WHITE, 0.02, edge=0)
        for s in (-1, 1): r.disc(s * 1.38, -0.2, 0.8, 0.2, "#FFF1A8", n=22); r.cyl(s * 1.72, 0.36, 0.1, 0.55, 0.0001, "#2F3546", axis="y", n=8, edge=0); r.box(s * 1.75 - 0.2, s * 1.75 + 0.2, 0.05, 0.75, 0.0, 0.5, "#2F3546"); r.box(*sorted((s * 1.95, s * 2.3)), 1.1, 1.35, 1.2, 1.45, c)
        r.box(-1.85, 1.85, 3.6, 4.2, 1.2, 2.2, "#D98A4E"); [r.pipe([(s * 1.85, 4.0, 1.2), (s * 1.6, 3.8, 4.4)], 0.08, "#5B6178") for s in (-1, 1)]; r.pipe([(-1.6, 3.8, 4.4), (1.6, 3.8, 4.4)], 0.09, "#5B6178")
        with r.part(("spin", "z", (0, 3.8, 0), 260, 0)): r.cyl(0, 3.8, 4.5, 4.95, 0.3, "#3E4860", n=22); r.box(-0.1, 0.1, 3.47, 3.55, 4.6, 4.86, "#7DE3F0", 0.4)
        with r.part(("swing", "y", (1.02, 1.15, 1.85), 38, 0.55, 0)): r.torus(1.02, 1.15, 1.85, 0.52, 0.07, "#2F3546", n=40, m=10); r.disc(1.02, 1.12, 1.85, 0.16, "#5B6178", n=18); [r.pipe([(1.02, 1.16, 1.85), (1.02 + 0.5 * math.cos(a), 1.16, 1.85 + 0.5 * math.sin(a))], 0.05, "#2F3546") for a in (0.2, math.pi - 0.2, -math.pi / 2)]
        r.pipe([(1.02, 1.2, 1.85), (1.02, 1.5, 1.2)], 0.07, "#5B6178"); r.box(0.5, 1.55, 2.5, 2.8, 1.2, 2.9, "#D98A4E")


# ------------------------------------------------------------------------------------------------ 11 Handy: erst ab 13
@room("handy", top="#D7CEF6", bot="#FCFBFF", gnd="#ECE7F8", tile=1.8, line="#D3CAE9")
def n11(r):
    r.box(-14, 14, 10, 10.4, 0, 24, "#EFEAFC"); r.box(-9, 9, 9.9, 10, 0, 1.1, "#D3C9F2"); r.cyl(1.15, 5, 0, 0.3, 2.7, WHITE, n=50); handy(r, 1.15, 5, 0.3, 3.4, 6.7)
    for i in range(9):
        with r.part(("puff", (0.7 * (-1) ** i, -1.6, 4.4), 2.6, i / 9, (1.9, 4.6, 3.6), 0.5, 1.0)): herz(r, 1.9, 4.6, 3.6, 0.8, [RED, "#F78FB3", "#8E6BE8"][i % 3])
    with r.part(("auf", (1.15, 4.2, 3.6), "dreizehn-0.12", "f", 0.26, 4)): r.cyl(1.15, 3.7, 3.9, 4.2, 1.62, RED, axis="y", n=56); r.disc(1.15, 3.88, 3.7, 1.32, WHITE, n=50); r.text("13+", 1.15, 3.84, 3.72, 1.15, RED, 0.04, edge=0)
    for i, (x, y, c, k) in enumerate(((2.75, 2.7, "#FF8A3D", 1.25), (2.05, 2.1, "#3F8CF0", 1.05), (2.8, 1.8, GREEN, 0.95))):
        with r.part(("weg", (0.5, -0.1, 0), "dreizehn-0.02", 0.4), ("swing", "y", (x, y, 0), 5, 1.0, i)): peg(r, x, y, 0, c, k)


# ------------------------------------------------------------------------------------------------ 12 Umfrage: 100 Figuren, 81 werden grün
@room("umfrage", top="#A8DCF0", bot="#FCFFFC", gnd="#E8F3EC", tile=0, line="#D3E6DA")
def n12(r):
    X, Y = (lambda c: -0.72 + c * 0.47), (lambda q: 3.6 + q * 0.86); r.box(-1.25, 4.05, 3.0, 12.0, 0, 0.12, WHITE)
    for n in range(100):
        c, q = n % 10, n // 10; x, y = X(c), Y(q)
        with r.part(("auf", (x, y, 0.12), 0.12 + 0.012 * (c + q * 2), "s")): peg(r, x, y, 0.12, "#B9C3D3", 0.66, "#8E9AAF", "#D5DCE8")
        if n < 81:
            with r.part(("auf", (x, y, 0.12), f"einund{-0.15 + 0.0085 * n:+.3f}", "s"), ("bob", (0, 0, 0.05), 1.6, (c + q) * 0.6)): peg(r, x, y - 0.02, 0.13, GREEN, 0.71, "#1E7A58", "#A5E8C4")
    for x, y, h, p in ((-5.4, 11, 4.0, 0), (-3.6, 15, 4.4, 1), (6.4, 12, 4.2, 2), (2.0, 17, 4.6, 3), (7.6, 17, 5, 4)): r.tree(x, y, h, "#5CC08A", p)
    skyline(r, 30, PASTELL, [9, 12, 8, 13, 10, 12, 9, 11, 13, 9], -21, 4.3, grow=False); r.cloud(-7, 26, 16, 1.6, 0.6, 1)


if __name__ == "__main__":
    w.main()
