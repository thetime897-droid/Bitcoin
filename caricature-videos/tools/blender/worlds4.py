"""Story-Orte „KI-Geldkreislauf“ (15 Stationen) – gleicher Look + gleiche Bewegungen wie worlds3.py.

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds4.py OUTDIR [--only a,b]     → OUTDIR/<raum>.npz, worlds.json
Datentreu gebaut: 30 Geldbündel = 30 Mrd. $, 300 Serverschränke = 300 Mrd. $, 100 Würfel = MSCI World (5 davon Nvidia).
Firmen nur als Name in eigener Schrift, keine Logos.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import worlds as w  # noqa: E402
import worlds2 as w2  # noqa: E402
import worlds3 as w3  # noqa: E402

w.R.clear()
room, INK, TAU, peg, skyline, bund = w.room, w.INK, w.TAU, w2.peg, w2.skyline, w3.bund
WHITE, GOLD, RED = "#FFFFFF", "#F2B632", "#E2434F"
NV, OA, OR, AM = "#6DBB2E", "#17A98B", "#E5533D", "#F0812F"            # Farben je Firma (im ganzen Video gleich)
PASTELL = ["#CFE0F5", "#F9DFC4", "#D9D3F5", "#CDEBDD", "#FAD4D0"]


def rd(r, x0, x1, y, z0, z1, c, edge=1.0): r.poly([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], c, edge)


def firma(r, x, y, z, b, h, name, c, d=2.4, s=None, nx=4, nz=None):
    """Firmengebäude: Glasfront, farbiges Namensschild auf dem Dach"""
    r.box(x - b / 2 - 0.15, x + b / 2 + 0.15, y - 0.15, y + d, z, z + 0.25, WHITE); r.box(x - b / 2, x + b / 2, y, y + d, z + 0.25, z + h, "#F6F8FC")
    r.window_grid(x - b / 2 + 0.15, x + b / 2 - 0.15, y - 0.03, z + 0.55, z + h - 0.3, nx, nz or max(2, int(h / 1.0)), ["#BFE1F5", "#D4ECF9"], 0.22, 0.25, 0.6)
    q = s or b / (len(name) * 0.78); H = q * 1.75; r.box(x - b / 2 - 0.25, x + b / 2 + 0.25, y - 0.3, y + 0.3, z + h, z + h + H, c); r.text(name, x, y - 0.34, z + h + H / 2, q, WHITE, 0.05, edge=0)


def chip(r, x, y, z, k=1.0, c="#2F3B5C", core=NV, name=None):
    """Chip aufrecht (Blick von vorn)"""
    for i in range(6):
        a = (i - 2.5) * 0.17 * k
        for s in (-1, 1): r.box(x + a - 0.035 * k, x + a + 0.035 * k, y, y + 0.06 * k, z + s * 0.56 * k - 0.08 * k, z + s * 0.56 * k + 0.08 * k, GOLD, 0.4); r.box(x + s * 0.56 * k - 0.08 * k, x + s * 0.56 * k + 0.08 * k, y, y + 0.06 * k, z + a - 0.035 * k, z + a + 0.035 * k, GOLD, 0.4)
    r.box(x - 0.52 * k, x + 0.52 * k, y - 0.06 * k, y + 0.12 * k, z - 0.52 * k, z + 0.52 * k, c); r.box(x - 0.31 * k, x + 0.31 * k, y - 0.1 * k, y - 0.06 * k, z - 0.31 * k, z + 0.31 * k, core, 0.8)
    if name: r.text(name, x, y - 0.12 * k, z, 0.17 * k, WHITE, 0.02, edge=0)


def schein(r, k=1.0, c="#7ED6A8"): rd(r, -0.5 * k, 0.5 * k, 0, -0.24 * k, 0.24 * k, c, 0.8); r.disc(0, -0.01, 0, 0.14 * k, WHITE, n=16, edge=0.6)


def segel(r, n, xs, ys, z=6.4, k=0.95):
    """Scheine schweben von Anfang an durchs Bild"""
    for i in range(n):
        x = (-1) ** i * (xs[0] + (i * 7 % n) / n * (xs[1] - xs[0]))
        with r.part(("schein", (x, ys[0] + (i * 5 % n) / n * (ys[1] - ys[0]), z), (0, 0, 0.2), -6.0, 3.2, i / n, i * 1.7)): schein(r, k)


def deko(r, y=7.0, x=4.9):
    for s in (-1, 1): r.cyl(s * x, y, 0, 0.75, 0.42, WHITE, 0.52); r.tree(s * x, y, 2.6, "#4DB884", s)


# ------------------------------------------------------------------------------------------------ 1 Einstieg: riesiges Geld-Rad, Panda davor, Kamera fliegt über ihn hinweg mitten hinein
@room("rad", top="#6FC3F2", bot="#FFF1DE", gnd="#F1E4CC", tile=2.2, line="#DECBA6")
def a1(r):
    Y, Z, Rr = 14, 8.8, 4.6; r.box(-1.1, 1.1, -9, 11.5, 0.004, 0.03, "#D81F2A", 0.6)
    for s in (-1, 1):
        for y in (Y - 0.9, Y + 1.0): r.pipe([(s * 3.6, y, 0), (s * 0.55 + s * 2.2, y, Z - 3.6)], 0.17, "#8794B0")
        r.box(s * 3.6 - 0.9, s * 3.6 + 0.9, Y - 1.6, Y + 1.6, 0, 0.5, WHITE)
    r.torus(0, Y, Z, Rr + 0.62, 0.17, GOLD, n=90); r.torus(0, Y, Z, Rr - 0.62, 0.17, GOLD, n=80)
    with r.part(("spin", "y", (0, Y, Z), -34, 0)):                                      # 24 Bündel laufen im Kreis
        for i in range(24):
            a = TAU * i / 24; x, z = Rr * math.cos(a), Z + Rr * math.sin(a)
            with r.part(("tilt", "y", (x, Y, z), math.degrees(a) + 90)): bund(r, x - 0.46, x + 0.46, Y - 0.42, Y + 0.42, z - 0.27, z + 0.27, i, 0.14)
    for a, n, c, b in ((90, "NVIDIA", NV, 3.7), (212, "OPENAI", OA, 3.4), (328, "ORACLE", OR, 3.4)):   # drei Firmen am Rad
        x, z = (Rr + 0.15) * math.cos(math.radians(a)), Z + (Rr + 0.15) * math.sin(math.radians(a)); r.box(x - b / 2, x + b / 2, Y - 1.05, Y - 0.75, z - 0.58, z + 0.58, c); r.box(x - b / 2 + 0.1, x + b / 2 - 0.1, Y - 1.08, Y - 1.05, z - 0.48, z + 0.48, c, 0.5); r.text(n, x, Y - 1.12, z, 0.78, WHITE, 0.05, edge=0)
    with r.part(("auf", (0, Y, Z), "etf-0.16", "f", 0.34, 9)):                          # der ETF-Korb hängt mit drin
        with r.part(("swing", "y", (0, Y, Z + 3.9), 5, 0.5, 0)):
            for s in (-1, 1): r.ln((s * 1.1, Y, Z + 0.55), (s * 0.15, Y, Z + 3.85), 3.4, "#5B6178")
            r.cyl(0, Y, Z - 1.15, Z + 0.35, 1.15, "#D79B5B", 1.45, n=36, ribs=14); r.torus(0, Y, Z + 0.35, 1.45, 0.12, "#B9783F", axis="z", n=36, m=8); r.box(-1.25, 1.25, Y - 1.62, Y - 1.5, Z - 0.75, Z + 0.1, WHITE); r.text("DEIN ETF", 0, Y - 1.66, Z - 0.32, 0.5, INK, 0.03, edge=0)
            for i, (x, y, c) in enumerate(((-0.7, 0, NV), (0.05, -0.35, "#3F8CF0"), (0.72, 0, OR), (-0.3, 0.5, GOLD), (0.4, 0.5, "#8E6BE8"))): r.cb(x, Y + y, Z + 0.1, 0.62, 0.62, 0.85 + 0.12 * (i % 3), c)
    segel(r, 18, (1.6, 4.4), (0.5, 7.5), 6.8)
    skyline(r, 34, PASTELL, [9, 13, 8, 15, 11, 9, 14, 10, 12, 8, 13, 10], -25, 4.3, grow=False)
    for x, y, h, p in ((-5.2, 8, 4.0, 0), (5.3, 8.4, 4.1, 1), (-7.6, 13, 4.6, 2), (7.8, 13, 4.6, 3)): r.tree(x, y, h, "#5CC08A", p)
    for x, y, z, k in ((-9, 50, 27, 2.2), (10, 52, 31, 2.3)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 2 Limo-Stand: ich gebe dir 100 €, du kaufst bei mir
@room("limo", top="#9BD8F5", bot="#FFF8E8", gnd="#CFEBC2", tile=0, line="#BCDFAE")
def a2(r):
    r.box(-1.95, 1.95, 0.55, 1.25, 1.16, 1.28, "#FFE9C7"); r.box(-1.85, 1.85, 0.62, 1.2, 0, 1.16, "#FFD75E")
    for i in range(6): x = -1.85 + i * 0.617; rd(r, x, x + 0.308, 0.6, 0.02, 1.14, WHITE, 0.4)
    for s in (-1, 1): r.cyl(s * 1.85, 2.3, 0, 4.9, 0.07, "#C98B52", n=10); r.cyl(s * 1.85, 0.7, 1.28, 4.7, 0.07, "#C98B52", n=10)
    for i in range(8): x = -2.2 + i * 0.55; r.poly([(x, 0.2, 4.55), (x + 0.55, 0.2, 4.55), (x + 0.55, 2.6, 5.5), (x, 2.6, 5.5)], [RED, WHITE][i % 2]); r.disc(x + 0.275, 0.19, 4.55, 0.275, [RED, WHITE][i % 2], a0=math.pi, a1=TAU, n=12)
    rd(r, -1.35, 1.35, 0.1, 4.72, 5.42, "#FFFDF4"); r.text("LIMO 100 €", 0, 0.07, 5.07, 0.42, INK, 0.03, edge=0)
    # Kunde „DU“ rechts vor dem Stand
    with r.part(("auf", (2.15, 0.1, 0), "dir-0.2", "s")): peg(r, 2.15, 0.1, 0, "#3F8CF0", 1.75, "#FFFFFF"); r.box(1.75, 2.55, -0.62, -0.55, 0.5, 0.95, WHITE); r.text("DU", 2.15, -0.65, 0.73, 0.34, INK, 0.02, edge=0)
    # der Hunderter wandert hin und wieder zurück
    with r.part(("auf", (1.05, 0.1, 2.35), "gebe-0.15", "s"), ("hinher", (0.72, -0.9, -0.95), "hundert-0.1", 0.42, "limo-0.1", 0.45)):
        with r.part(("swing", "y", (1.05, 0.1, 2.35), 6, 1.4, 0)): rd(r, 0.4, 1.7, 0.1, 2.02, 2.68, "#7ED6A8"); r.text("100 €", 1.05, 0.07, 2.35, 0.36, WHITE, 0.03, edge=0)
    with r.part(("auf", (1.45, 0.75, 1.28), "zwar-0.1", "f", 0.3, 4)): r.cyl(1.45, 0.75, 1.28, 1.88, 0.17, "#FFE169", 0.21, n=18); r.cyl(1.5, 0.75, 1.6, 2.15, 0.025, RED, n=8, edge=0); r.disc(1.62, 0.6, 1.9, 0.13, GOLD, n=16)
    # Kasse
    r.box(-1.75, -0.95, 0.65, 1.15, 1.28, 1.72, "#5B6FA8"); rd(r, -1.62, -1.08, 0.63, 1.44, 1.62, "#DFF6EA", 0.6)
    with r.part(("auf", (-1.55, 0.9, 1.72), "umsatz-0.55", "s")): r.cyl(-1.55, 0.9, 1.72, 2.1, 0.04, "#5B6178", n=8); r.box(-2.2, -0.95, 0.84, 0.94, 2.05, 2.62, "#35B98A"); r.text("+100 €", -1.57, 0.81, 2.33, 0.3, WHITE, 0.03, edge=0)
    for i in range(3): r.cyl(-0.45 + i * 0.32, 1.0, 1.28, 1.66, 0.1, "#FFE169", 0.12, n=14)
    for x, y, h, p in ((-4.4, 6, 3.6, 0), (4.6, 6.5, 3.8, 1), (-6.4, 11, 4.6, 2), (6.8, 11, 4.6, 3)): r.tree(x, y, h, "#5CC08A", p)
    w2.house(r, -4.6, 17, 0, 4.6, "#FFE2A8", RED); w2.house(r, 4.8, 18, 0, 4.8, "#CFE0F5", "#3F8CF0"); w2.house(r, 0.2, 21, 0, 5, "#FAD4D0", "#8E6BE8")
    for x in (-24, -10, 8, 23): r.cyl(x, 46, -1, 7 + x % 3, 10, "#A9D6A2", 0.3, n=9)
    for x, y, z, k in ((-7, 34, 17, 1.8), (8, 36, 20, 1.8)): r.cloud(x, y, z, k, 0.7, x)


# ------------------------------------------------------------------------------------------------ 3 Nvidia → OpenAI: 30 Bündel fliegen hinüber
@room("wurf", top="#8FCDF0", bot="#F8FCFF", gnd="#E4EFE0", tile=2.0, line="#CADCC4")
def a3(r):
    with r.part(("auf", (-3.3, 8, 0), 0.05, "z")): firma(r, -3.3, 8, 0, 4.4, 6.2, "NVIDIA", NV, s=0.95)
    with r.part(("auf", (3.3, 8, 0), 0.2, "z")): firma(r, 3.3, 8, 0, 4.4, 6.2, "OPENAI", OA, s=0.95)
    r.box(0.75, 3.35, 1.9, 4.0, 0, 0.35, WHITE); r.box(0.7, 3.4, 1.85, 4.05, 0.35, 0.42, OA)
    for i in range(30):                                                                 # 5 × 2 × 3 = 30 Mrd. $
        a, b, c = i % 5, i // 5 % 2, i // 10; x, y, z = 1.06 + a * 0.495, 3.45 - b * 0.95, 0.42 + c * 0.42; e = f"dreissig{-0.42 + 0.045 * i:+.3f}"
        with r.part(("bogen", (-2.0 - a * 0.495 + 0.35, -2.2 + b * 0.95, 1.6 - c * 0.42), 1.7, e, 0.5)): bund(r, x - 0.235, x + 0.235, y - 0.44, y + 0.44, z, z + 0.4, i, 0.07)
    skyline(r, 26, PASTELL, [8, 11, 9, 13, 10, 12, 8, 11, 9, 12], -21, 4.3)
    r.tree(-5.6, 5.6, 3.6, "#5CC08A", 0); r.tree(5.7, 5.8, 3.6, "#5CC08A", 1); r.cloud(-7, 36, 22, 1.8, 0.6, 1); r.cloud(8, 36, 25, 1.7, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 4 Rechenzentrum Oracle: 300 Schränke = 300 Mrd. $
@room("server", top="#A9CDEB", bot="#F7FBFF", gnd="#E6ECF6", tile=2.0, line="#CBD6E8")
def a4(r):
    X, Y = (lambda c: (c - 9.5) * 0.64), (lambda q: 1.0 + q * 0.98)
    for q in range(15):
        with r.part(("auf", (0, Y(q), 0), f"rechen{-0.1 + 0.075 * q:+.3f}", "f", 0.32, 5)):
            for c in range(20):
                x, y = X(c), Y(q); r.box(x - 0.25, x + 0.25, y - 0.25, y + 0.25, 0, 1.0, ["#5B6FA8", "#4E6198", "#6A7DB5"][(c * 7 + q * 3) % 3], 0.7)
                for k in range(3): rd(r, x - 0.18, x + 0.18, y - 0.262, 0.2 + k * 0.26, 0.33 + k * 0.26, ["#8FE0C2", "#BFE1F5", "#FFD35C"][(c + k + q) % 3], 0)
    with r.part(("auf", (0, 18.5, 0), 0.1, "z")): r.box(-7.4, 7.4, 18.2, 22, 0, 5.4, "#F6F8FC"); r.window_grid(-7.1, 7.1, 18.17, 0.6, 5.0, 10, 3, ["#BFE1F5", "#D4ECF9"], 0.2, 0.25); r.box(-5.2, 5.2, 17.8, 18.4, 5.4, 8.4, OR); r.text("ORACLE", 0, 17.76, 6.9, 2.2, WHITE, 0.06, edge=0)
    for x, y in ((-9.6, 15), (9.6, 15), (-10.6, 9), (10.6, 9)): r.tree(x, y, 4.4, "#6CC894", x)
    skyline(r, 34, PASTELL, [9, 12, 8, 13, 10, 14, 9, 12, 10, 8, 12], -25, 4.6); r.cloud(-9, 40, 20, 2, 0.6, 1); r.cloud(9, 40, 23, 2, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 5 Chip-Laden: Bei wem? Das Fragezeichen klappt weg → Nvidia
@room("laden", top="#B9DDF6", bot="#FFFBF2", gnd="#EFE4D6", tile=1.8, line="#DBCBB6")
def a5(r):
    r.box(-4.6, 4.6, 6.2, 10, 0, 7.6, "#FFF3DF"); r.box(-4.9, 4.9, 5.9, 10, 7.6, 8.2, WHITE)
    rd(r, -4.0, 4.0, 6.17, 0.9, 4.5, "#CFE9F7"); [r.box(x - 0.07, x + 0.07, 6.05, 6.18, 0.9, 4.5, WHITE) for x in (-4, -1.33, 1.33, 4)]; r.box(-4.1, 4.1, 5.6, 6.2, 0.7, 0.95, "#C98B52"); r.box(-4.05, 4.05, 5.95, 6.2, 2.7, 2.8, "#C98B52")
    n = 0
    for z in (1.5, 3.3):
        for i in range(6):
            with r.part(("auf", (-3.35 + i * 1.34, 5.9, z), f"chips{-0.2 + 0.05 * n:+.2f}", "s")): chip(r, -3.35 + i * 1.34, 5.9, z, 0.92)
            n += 1
    r.box(-3.5, 3.5, 5.75, 5.95, 5.0, 7.2, NV); r.text("NVIDIA", 0, 5.7, 6.1, 1.6, WHITE, 0.06, edge=0)
    for i in range(18):
        x = -3.3 + (i % 9) * 0.825; z = 4.95 if i < 9 else 7.25
        with r.part(("blink", (x, 5.7, z), 1.6, i * 1.9)): r.sph(x, 5.7, z, 0.11, "#FFE169", n=10)
    with r.part(("weg", (0, -1.5, -9), "nvidia-0.16", 0.6), ("kipp", "x", (0, 5.5, 5.0), 80, "nvidia-0.2", 5)): r.box(-3.6, 3.6, 5.45, 5.6, 4.85, 7.35, "#5B6178"); r.text("?", 0, 5.4, 6.1, 2.2, "#FFD35C", 0.06, edge=0)
    for i in range(26):
        a = -1 + 2 * ((i * 7) % 26) / 25
        with r.part(("schein", (a * 3, 5.2, 6.4), (a * 2.0, -4.0 - (i % 4), 3.6 + (i % 5) * 0.4), "nvidia-0.05", 1.9, i / 40, i * 1.3)): schein(r, 1.0, ["#7ED6A8", "#FFD35C", "#9AD26B"][i % 3])
    # Einkaufswagen voll Geld (Oracle)
    with r.part(("auf", (1.75, 1.9, 0), "kauft-0.25", "s")):
        X, Y = 1.75, 1.9; [r.cyl(X + a, 0.16, Y + b - 0.05, Y + b + 0.05, 0.16, "#5B6178", axis="y", n=16) for a in (-0.55, 0.55) for b in (-0.4, 0.4)]; r.box(X - 0.85, X + 0.85, Y - 0.5, Y + 0.5, 0.42, 1.25, OR); r.text("ORACLE", X, Y - 0.54, 0.84, 0.36, WHITE, 0.03, edge=0)
        for i in range(6): bund(r, X - 0.78 + (i % 3) * 0.52, X - 0.3 + (i % 3) * 0.52, Y - 0.42, Y + 0.42, 1.25 + (i // 3) * 0.26, 1.5 + (i // 3) * 0.26, i, 0.07)
        r.pipe([(X - 0.85, Y - 0.45, 1.25), (X - 1.2, Y - 0.45, 1.75), (X - 1.2, Y + 0.45, 1.75), (X - 0.85, Y + 0.45, 1.25)], 0.05, "#5B6178")
    deko(r, 5.2, 5.4); skyline(r, 24, PASTELL, [10, 13, 9, 12, 14, 9, 13, 11, 9], -19, 4.3, grow=False); r.cloud(-7, 34, 21, 1.7, 0.6, 1); r.cloud(8, 34, 24, 1.6, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 6 Der Kreis von oben: drei Firmen, Geld fährt im Kreis
@room("kreis", top="#8FCDF0", bot="#FFFDF6", gnd="#D8EFD0", tile=0, line="#C2E2B8")
def a6(r):
    Y, Rr = 9, 5.0; r.cyl(0, Y, 0, 0.12, Rr + 1.05, "#5B6178", n=80); r.cyl(0, Y, 0.12, 0.16, Rr - 1.0, "#C9EBC0", n=70); [r.cyl(0, Y, 0.0, 0.05, Rr + 1.35, WHITE, n=80)]
    for i in range(36): a = TAU * i / 36; r.poly([(Rr * math.cos(a + q) * k / Rr, Y + Rr * math.sin(a + q) * k / Rr, 0.135) for q, k in ((0, Rr - 0.05), (0.08, Rr - 0.05), (0.08, Rr + 0.05), (0, Rr + 0.05))], WHITE, 0)
    with r.part(("spin", "z", (0, Y, 0), -62, 0)):
        for i in range(18):
            a = TAU * i / 18; x, y = Rr * math.cos(a), Y + Rr * math.sin(a)
            with r.part(("tilt", "z", (x, y, 0), math.degrees(a) + 90)): bund(r, x - 0.55, x + 0.55, y - 0.34, y + 0.34, 0.2, 0.68, i, 0.16)
    for i, (a, n, c) in enumerate(((90, "NVIDIA", NV), (212, "OPENAI", OA), (328, "ORACLE", OR))):
        x, y = (Rr + 0.1) * math.cos(math.radians(a)), Y + (Rr + 0.1) * math.sin(math.radians(a))
        with r.part(("auf", (x, y, 0), f"kreis{-0.25 + 0.12 * i:+.2f}", "f", 0.32, 9)): r.box(x - 1.6, x + 1.6, y - 1.0, y + 1.0, 0, 2.3, "#F6F8FC"); rd(r, x - 1.45, x + 1.45, y - 1.02, 0.15, 0.95, "#BFE1F5"); r.box(x - 1.75, x + 1.75, y - 1.15, y + 1.1, 2.3, 2.5, c); r.box(x - 1.75, x + 1.75, y - 1.2, y - 1.0, 1.15, 2.3, c); r.text(n, x, y - 1.24, 1.74, 0.76, WHITE, 0.05, edge=0)
    with r.part(("auf", (0, Y, 0.1), 0.2, "z")): r.cyl(0, Y, 0.16, 0.8, 1.7, WHITE, 1.6, n=40); r.cyl(0, Y, 0.8, 1.2, 1.25, "#FFC93C", 1.2, n=36); r.cyl(0, Y, 1.2, 1.6, 1.0, "#FFD35C", 0.95, n=32); r.cyl(0, Y, 1.6, 2.0, 0.7, "#FFC93C", 0.6, n=28)
    for i in range(11): a = TAU * i / 11 + 0.3; r.tree(8.2 * math.cos(a), Y + 8.0 * math.sin(a), 2.6 + i % 3 * 0.4, "#5CC08A", i)


# ------------------------------------------------------------------------------------------------ 7 Aktien-Automat: ein Cent das Stück
@room("automat", top="#FFD9B8", bot="#FFFBF4", gnd="#F6E3D2", tile=1.8, line="#E3C8B0")
def a7(r):
    X, Y = 1.35, 3.0; r.box(-14, 14, 9, 9.4, 0, 24, "#FFEBD9"); r.box(-9, 9, 8.9, 9, 0, 1.2, "#F6CBA8")
    r.box(X - 1.75, X + 1.75, Y, Y + 1.8, 0, 5.4, AM); r.box(X - 1.9, X + 1.9, Y - 0.1, Y + 1.9, 5.4, 6.7, INK); r.text("AMD-AKTIEN", X, Y - 0.14, 6.05, 0.5, WHITE, 0.03, edge=0)
    rd(r, X - 0.75, X + 1.5, Y - 0.02, 1.6, 5.1, "#DFF1FB")
    for i in range(12): x, z = X - 0.35 + (i % 3) * 0.72, 2.0 + (i // 3) * 0.82; rd(r, x - 0.27, x + 0.27, Y - 0.05, z - 0.3, z + 0.32, WHITE, 0.7); r.disc(x, Y - 0.07, z + 0.07, 0.13, AM, n=14, edge=0.4); r.ln((x - 0.17, Y - 0.07, z - 0.17), (x + 0.17, Y - 0.07, z - 0.17), 0.7)
    rd(r, X - 1.6, X - 0.92, Y - 0.03, 3.1, 4.9, WHITE); r.text("1", X - 1.26, Y - 0.06, 4.35, 0.8, INK, 0.03, edge=0); r.text("CENT", X - 1.26, Y - 0.06, 3.55, 0.26, INK, 0.02, edge=0); r.box(X - 1.32, X - 1.2, Y - 0.08, Y, 2.3, 2.8, INK)
    rd(r, X - 1.3, X + 1.3, Y - 0.03, 0.35, 1.2, "#7A3E12")
    with r.part(("auf", (X, Y, 0), "ei-0.1", "s")): r.box(X - 1.55, X + 1.55, Y - 0.35, Y - 0.25, 7.0, 7.75, OA); r.text("NUR FÜR OPENAI", X, Y - 0.38, 7.37, 0.34, WHITE, 0.03, edge=0)
    with r.part(("weg", (0, 0, 0), "cent", 1), ("auf", (X - 1.26, Y - 0.5, 2.55), "cent-0.45", "s"), ("weg", (0, 0.7, 0), "cent-0.15", 0.25)): r.cyl(X - 1.26, 2.55, Y - 0.62, Y - 0.54, 0.24, "#D98A4E", axis="y", n=24, cap="#E7A56C"); r.text("1", X - 1.26, Y - 0.66, 2.55, 0.28, "#7A3E12", 0.02, edge=0)
    for i in range(40):                                                                 # Aktien schießen aus dem Schacht
        a = -1 + 2 * ((i * 17) % 40) / 39
        with r.part(("schein", (X + a * 0.8, Y - 0.3, 0.9), (a * 2.8, -2.0 - (i % 5) * 0.7, 4.6 + (i % 6) * 0.6), "cent+0.1", 1.9, i / 48, i * 1.3)): rd(r, -0.3, 0.3, 0, -0.38, 0.38, WHITE, 0.8); r.disc(0, -0.01, 0.12, 0.14, AM, n=14, edge=0.4); r.ln((-0.18, -0.01, -0.12), (0.18, -0.01, -0.12), 0.8); r.ln((-0.18, -0.01, -0.22), (0.1, -0.01, -0.22), 0.8)
    deko(r, 6.4, 4.9)


# ------------------------------------------------------------------------------------------------ 8 Tausch: Geld hin (OpenAI → AMD), Chips zurück (zwei Förderbänder)
@room("tausch", top="#A5D6F5", bot="#FFFDF6", gnd="#E3EDF6", tile=2.0, line="#C9D8E8")
def a8(r):
    for s, n, c in ((-1, "AMD", AM), (1, "OPENAI", OA)):
        with r.part(("auf", (s * 3.0, 4.2, 0), 0.05 + 0.1 * (s > 0), "z")): r.box(s * 3.0 - 1.35, s * 3.0 + 1.35, 3.4, 6, 0, 6.6, "#F6F8FC"); r.box(s * 3.0 - 1.45, s * 3.0 + 1.45, 3.2, 6.1, 6.6, 7.9, c); r.text(n, s * 3.0, 3.16, 7.25, 0.62 if s > 0 else 0.95, WHITE, 0.05, edge=0); rd(r, s * 3.0 - 1.0, s * 3.0 + 1.0, 3.37, 4.0, 5.7, "#5B6178"); rd(r, s * 3.0 - 1.0, s * 3.0 + 1.0, 3.37, 1.1, 2.8, "#5B6178")
    for z in (4.0, 1.1):
        r.box(-2.6, 2.6, 2.6, 3.5, z - 0.3, z, "#8794B0"); [r.cyl(x, z - 0.15, 2.52, 2.6, 0.13, WHITE, axis="y", n=14) for x in (-2.2, -1.1, 0, 1.1, 2.2)]
    for x in (-1.6, 1.6): r.box(x - 0.08, x + 0.08, 2.9, 3.2, 0, 3.7, "#8794B0")
    for i in range(4):
        with r.part(("loop", (-4.4, 0, 0), 1.8, i / 4)): bund(r, 1.75, 2.65, 2.45, 3.4, 4.02, 4.5, i, 0.13)
        with r.part(("auf", (0, 2.9, 1.1), "chips2-0.2", "z"), ("loop", (4.4, 0, 0), 1.6, i / 4)): chip(r, -2.2, 2.8, 1.72, 0.86, core=AM)
    skyline(r, 22, PASTELL, [9, 12, 10, 13, 9, 12, 14, 10, 12], -19, 4.3); r.cloud(-7, 34, 20, 1.7, 0.6, 1); r.cloud(8, 34, 23, 1.6, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 9 Kurssprung: die Kerze hebt den Panda hoch
@room("kurs", top="#8FD6EE", bot="#FBFFF6", gnd="#DDF1DC", tile=2.0, line="#C1E0C0")
def a9(r):
    r.box(-12, 12, 9, 9.3, 0, 26, "#FFFFFF"); [r.ln((-12, 8.98, z), (12, 8.98, z), 0.9, "#C9DDE8") for z in range(2, 26, 2)]; [r.ln((x, 8.98, 0), (x, 8.98, 26), 0.9, "#C9DDE8") for x in range(-10, 12, 2)]
    for i, (x, a, b, c) in enumerate(((-4.4, 0.7, 1.7, "#E2574C"), (-3.4, 0.4, 1.3, "#E2574C"), (-2.4, 0.5, 1.4, "#35B98A"), (-1.6, 0.8, 1.6, "#E2574C"))):
        with r.part(("auf", (x, 3.4, 0), 0.1 + 0.07 * i, "z")): r.cb(x, 3.4, a, 0.62, 0.62, b, c); r.ln((x, 3.08, a - 0.35), (x, 3.08, a + b + 0.4), 2.6)
    r.box(-1.15, 1.15, 0.5, 2.6, 0, 0.24, WHITE)
    with r.part(("auf", (0, 1.55, 0.24), "springt-0.12", "z")): r.box(-1.0, 1.0, 0.7, 2.4, 0.24, 3.84, "#35B98A"); r.text("AMD", 0, 0.66, 2.4, 0.8, WHITE, 0.04, edge=0)
    for i in range(14):
        a = TAU * i / 14
        with r.part(("schein", (1.8 * math.cos(a), 1.5, 2.6), (2.2 * math.cos(a), -1.4, 4.4 + i % 3 * 0.6), "springt", 1.7, i / 30, i * 1.7)): schein(r, 0.9, ["#7ED6A8", "#FFD35C"][i % 2])
    deko(r, 6.0, 4.6); r.cloud(-8, 26, 17, 1.6, 0.6, 1); r.cloud(8, 28, 19, 1.6, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 10 Hamsterrad: dasselbe Geld im Kreis
@room("hamster", top="#D9D3F5", bot="#FCFAFF", gnd="#ECE8F7", tile=1.8, line="#D2CBE8")
def a10(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#EDE8FB"); r.box(-9, 9, 8.9, 9, 0, 1.2, "#CFC5F0")
    Y, Z, Rr = 1.5, 3.0, 2.72; r.disc(0, 2.4, Z, Rr, "#FBF7FF", n=60, edge=0)
    with r.part(("spin", "y", (0, Y, Z), 118, 0)):
        for y in (0.9, 2.3): r.torus(0, y, Z, Rr, 0.12, "#8E6BE8", n=70)
        for i in range(20): a = TAU * i / 20; x, z = Rr * math.cos(a), Z + Rr * math.sin(a); r.pipe([(x, 0.9, z), (x, 2.3, z)], 0.055, "#B9A7F0")
        for i in range(10):
            a = TAU * i / 10; x, z = (Rr - 0.42) * math.cos(a), Z + (Rr - 0.42) * math.sin(a)
            with r.part(("tilt", "y", (x, 2.25, z), math.degrees(a) + 90)): rd(r, x - 0.52, x + 0.52, 2.25, z - 0.25, z + 0.25, "#7ED6A8"); r.disc(x, 2.23, z, 0.15, WHITE, n=16, edge=0.6)
    for s in (-1, 1): r.pipe([(s * 2.5, 2.6, 0), (s * 0.2, 2.6, Z)], 0.13, "#8794B0"); r.box(s * 2.5 - 0.5, s * 2.5 + 0.5, 0.7, 2.9, 0, 0.2, WHITE)
    deko(r, 6.0, 4.7)


# ------------------------------------------------------------------------------------------------ 11 Wenn einer kippt, wackeln alle (Panda stützt den letzten)
@room("steine", top="#9ED8F5", bot="#FFF3E8", gnd="#F6D9C8", tile=2.4, line="#E9C3AE")
def a11(r):
    r.box(-4.6, 4.4, 1.9, 4.1, 0, 0.2, WHITE)
    for i, (n, c) in enumerate((("KI", OA), ("CLOUD", OR), ("CHIPS", NV), ("BÖRSE", "#3F8CF0"))):
        x = -3.35 + i * 1.32
        with r.part(("auf", (x, 3, 0.2), 0.1 + 0.08 * i, "f", 0.34, 7)):
            with r.part(("wackel", (x + 0.42, 3, 0.2), 0.0, 1.5, "zahlen", 99, 13), ("kipp", "y", (x + 0.42, 3, 0.2), -15 + 1.2 * i, f"{'kann' if i == 0 else 'wackeln'}{-0.1 + 0.12 * i:+.2f}", 5)): r.box(x - 0.42, x + 0.42, 2.2, 3.8, 0.2, 4.0, c); rd(r, x - 0.32, x + 0.32, 2.17, 0.35, 3.85, c, 0.6); [r.text(q, x, 2.14, 3.4 - k * 0.62, 0.52, WHITE, 0.03, edge=0) for k, q in enumerate(n)]
    for x in (-24, -12, 1, 13, 25): r.cyl(x, 44, -1, 6 + x % 4, 10, ["#F3C7A8", "#EFB795"][x % 2], 0.3, n=9)
    for x, y, h, p in ((-6, 9, 4, 0), (6.2, 9, 4.2, 1)): r.tree(x, y, h, "#5CC08A", p)
    r.cloud(-6, 28, 15, 1.7, 0.6, 1); r.cloud(7, 30, 18, 1.7, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 12 Fairerweise: der Chip ist echt, echtes Geld kommt rein
@room("echt", top="#BDE7D3", bot="#FBFFFC", gnd="#E3F3EA", tile=1.8, line="#C8E3D5")
def a12(r):
    r.box(-14, 14, 10, 10.4, 0, 24, "#E4F6EC"); r.box(-9, 9, 9.9, 10, 0, 1.2, "#BFE3CF"); r.cyl(0, 3.6, 0, 0.5, 2.1, WHITE, 2.0, n=48); r.cyl(0, 3.6, 0.5, 0.95, 1.6, "#CDEBDD", 1.5, n=44)
    with r.part(("bob", (0, 0, 0.1), 0.4, 0), ("swing", "z", (0, 3.6, 3), 24, 0.32, 0)): chip(r, 0, 3.6, 3.0, 2.9)
    for s in (-1, 1):
        for i in range(7):
            with r.part(("auf", (s * 3.0, 4.2, 0), f"verdient{-0.35 + 0.08 * i + 0.04 * (s > 0):+.2f}", "f", 0.28, 5)): r.cyl(s * 3.0, 4.2, i * 0.42, i * 0.42 + 0.4, 0.8, ["#FFC93C", "#FFD35C"][i % 2], n=30, ribs=14)
    for i in range(12):
        a = TAU * i / 12
        with r.part(("pulse", (2.35 * math.cos(a), 6, 3.0 + 2.35 * math.sin(a)), 0.3, 0.9, i)): r.sph(2.6 * math.cos(a), 6, 3.0 + 2.6 * math.sin(a), 0.1, "#FFE169", n=10)
    deko(r, 7.0, 4.9)


# ------------------------------------------------------------------------------------------------ 13 Kasse: die Rechnung rollt aus
@room("kasse", top="#CFE7F8", bot="#FFFDFB", gnd="#F0E4DA", tile=1.6, line="#DDCBBB")
def a13(r):
    r.box(-14, 14, 9, 9.4, 0, 24, "#E3F0FA"); r.box(-9, 9, 8.9, 9, 0, 1.2, "#B9D5EA"); r.window_grid(-5.4, 5.4, 8.86, 2.4, 8.4, 4, 2, ["#CDEBFA", "#DDF2FC"], 0.3, 0.3)
    r.box(-2.6, 2.6, 0.55, 1.25, 1.16, 1.28, "#F7E3C2"); r.box(-2.45, 2.45, 0.62, 1.2, 0, 1.16, "#5B8FD0"); r.box(-2.0, -1.0, 0.65, 1.2, 1.28, 1.8, "#5B6178"); rd(r, -1.85, -1.15, 0.63, 1.5, 1.7, "#8FE0C2", 0.6)
    with r.part(("auf", (0.75, 0.5, 1.29), "rechnung-0.55", "z")):                      # Kassenzettel hängt über die Kante und rollt auf den Boden
        rd(r, 0.05, 1.45, 0.52, 0.04, 1.29, "#FFFFFF"); r.text("RECHNUNG", 0.75, 0.49, 1.08, 0.2, RED, 0.01, edge=0)
        for i in range(4): r.ln((0.2, 0.5, 0.86 - i * 0.2), (0.85, 0.5, 0.86 - i * 0.2), 1.3, "#8A92A8"); r.ln((1.08, 0.5, 0.86 - i * 0.2), (1.32, 0.5, 0.86 - i * 0.2), 1.6)
    with r.part(("auf", (0.75, 0.5, 0.03), "rechnung-0.2", "s")):
        r.poly([(0.05, -1.5, 0.04), (1.45, -1.5, 0.04), (1.45, 0.52, 0.04), (0.05, 0.52, 0.04)], "#FFFFFF"); r.cyl(-1.5, 0.14, 0.05, 1.45, 0.14, "#F1F3F8", axis="x", n=20)
        for i in range(5): r.ln((0.2, 0.2 - i * 0.32, 0.05), (0.85, 0.2 - i * 0.32, 0.05), 1.3, "#8A92A8"); r.ln((1.05, 0.2 - i * 0.32, 0.05), (1.32, 0.2 - i * 0.32, 0.05), 1.6)
    for i, (x, y, c) in enumerate(((-3.3, 2.6, "#FF8A3D"), (3.3, 2.6, "#3F8CF0"), (-3.9, 4.2, "#8E6BE8"), (3.9, 4.2, "#35B98A"), (-2.9, 5.6, RED), (2.9, 5.6, GOLD))):
        with r.part(("auf", (x, y, 0), f"kunden{-0.25 + 0.07 * i:+.2f}", "s")):
            with r.part(("swing", "y", (x, y, 0), 3.5, 0.7, i)): peg(r, x, y, 0, c, 1.6)
    deko(r, 7.6, 5.6)


# ------------------------------------------------------------------------------------------------ 14 MSCI World: 100 Würfel, 5 davon Nvidia
@room("welt", top="#8FC8F2", bot="#F6FBFF", gnd="#DCEBF8", tile=2.0, line="#C0D6EA")
def a14(r):
    X, q = 1.05, 0.47; r.box(X - 2.6, X + 2.6, 3.0, 4.2, 0, 0.5, WHITE); r.box(X - 2.6, X + 2.6, 3.0, 4.2, 5.35, 6.35, "#3F6FD0"); r.text("MSCI WORLD", X, 2.96, 5.85, 0.6, WHITE, 0.04, edge=0)
    cols = ["#A9C4E8", "#BCD2EE", "#9DB9E0", "#C9DBF2"]; nv = {(1, 4), (2, 4), (3, 4), (2, 5), (3, 5)}
    for z in range(10):
        with r.part(("auf", (X, 3.5, 0.5), 0.12 + 0.05 * z, "f", 0.3, 5)): [r.cb(X + (c - 4.5) * q, 3.55, 0.5 + z * 0.48, q - 0.03, 0.8, 0.45, cols[(c * 3 + z * 7) % 4], 0.8) for c in range(10) if (c - 2, 9 - z) not in nv]
    for i, (c, z) in enumerate(sorted(nv)):
        x, h = X + (c + 2 - 4.5) * q, 0.5 + (9 - z) * 0.48
        with r.part(("weg", (0, -0.55, 0), f"fuenf{-0.1 + 0.06 * i:+.2f}", 0.3), ("auf", (X, 3.5, 0.5), 0.12 + 0.05 * (9 - z), "f", 0.3, 5)):
            r.cb(x, 3.55, h, q - 0.03, 0.8, 0.45, cols[(c * 3 + z) % 4], 0.8)
            with r.part(("auf", (x, 3.55, h + 0.22), f"fuenf{-0.2 + 0.06 * i:+.2f}", "s")): r.cb(x, 3.54, h - 0.01, q + 0.02, 0.84, 0.49, NV); r.text("N", x, 3.08, h + 0.23, 0.3, WHITE, 0.02, edge=0)
    G = (0.4, 17, 10.5)
    with r.part(("spin", "z", G, 14, 0)):                                               # Weltkugel im Hintergrund
        r.sph(*G, 4.6, "#6FBDEB", n=40)
        for i in range(16): a, b = i * 2.4, math.sin(i * 1.7) * 0.9; r.sph(G[0] + 4.25 * math.cos(a) * math.cos(b), G[1] + 4.25 * math.sin(a) * math.cos(b), G[2] + 4.25 * math.sin(b), 0.95 + 0.35 * (i % 3), "#7CCB8E", n=14)
    r.cyl(G[0], G[1], 0, 6.2, 1.6, WHITE, 0.5, n=30); r.tree(-5.2, 8, 3.9, "#5CC08A", 0); r.tree(5.9, 8, 3.9, "#5CC08A", 1); r.cloud(-8, 30, 19, 1.7, 0.6, 1); r.cloud(9, 30, 21, 1.7, 0.6, 2)


# ------------------------------------------------------------------------------------------------ 15 Finale: genialer Plan oder riesige Blase?
@room("finale", top="#8FD0F2", bot="#FFF4F0", gnd="#FBE3DA", tile=2.0, line="#EBC8BA")
def a15(r):
    with r.part(("auf", (-2.45, 3.4, 0), 0.15, "z")): r.cyl(-2.45, 3.4, 0, 1.2, 1.25, WHITE, 1.15, n=36); r.cyl(-2.45, 3.4, 1.2, 1.34, 1.3, "#35B98A", n=36)
    with r.part(("auf", (-2.45, 3.4, 1.34), "genial-0.2", "s"), ("bob", (0, 0, 0.12), 0.7, 0)):          # Glühbirne
        x, y, z = -2.45, 3.4, 3.35; r.sph(x, y, z, 1.05, "#FFD84A", n=28); r.cyl(x, y, z - 1.3, z - 0.85, 0.42, "#FFD84A", 0.62, n=24); r.cyl(x, y, z - 1.75, z - 1.3, 0.38, "#9AA6C2", n=24, ribs=10); r.path([(x - 0.16, y - 1.07, z - 0.72), (x - 0.32, y - 1.07, z + 0.12), (x - 0.12, y - 1.08, z - 0.06), (x, y - 1.08, z + 0.12), (x + 0.12, y - 1.08, z - 0.06), (x + 0.32, y - 1.07, z + 0.12), (x + 0.16, y - 1.07, z - 0.72)], 2.2, "#B9783F")
        for i in range(9): a = math.pi * (-0.1 + 1.2 * i / 8); r.ln((x + 1.3 * math.cos(a), y, z + 1.3 * math.sin(a)), (x + 1.65 * math.cos(a), y, z + 1.65 * math.sin(a)), 3.6, GOLD)
    with r.part(("auf", (2.45, 3.4, 0), 0.25, "z")): r.cyl(2.45, 3.4, 0, 1.2, 1.25, WHITE, 1.15, n=36); r.cyl(2.45, 3.4, 1.2, 1.34, 1.3, RED, n=36)
    with r.part(("auf", (2.45, 3.4, 1.34), "riesig-0.25", "s"), ("blas", (2.45, 3.4, 1.34), 0.45, 1.35, "riesig-0.1", 1.1)):
        x, y, z = 2.45, 3.4, 2.75; r.sph(x, y, z, 1.4, "#F7B9DC", n=34); r.sph(x - 0.5, y - 1.0, z + 0.62, 0.26, WHITE, 0.7, n=14); r.sph(x - 0.72, y - 1.08, z + 0.2, 0.1, WHITE, n=10); r.text("$", x + 0.1, y - 1.5, z - 0.05, 1.2, WHITE, 0.04, edge=0)
    for i, (x, y, z, k, c) in enumerate(((-3.5, 6.5, 6.6, 1.0, "#3F8CF0"), (3.3, 6.8, 7.2, 1.1, "#8E6BE8"), (-1.5, 7.4, 8.0, 0.9, "#35B98A"), (1.4, 7.2, 6.0, 0.8, "#FF8A3D"), (0.1, 7.6, 9.4, 0.8, RED), (3.6, 7.2, 9.2, 0.85, GOLD))):   # Kommentare ploppen auf
        with r.part(("auf", (x, y, z), f"komm{-0.35 + 0.11 * i:+.2f}", "s"), ("bob", (0, 0, 0.12), 0.5, i)): r.box(x - 0.95 * k, x + 0.95 * k, y, y + 0.2, z - 0.5 * k, z + 0.5 * k, c); r.poly([(x - 0.5 * k, y, z - 0.5 * k), (x - 0.05 * k, y, z - 0.5 * k), (x - 0.55 * k, y, z - 0.95 * k)], c); [r.disc(x + q * 0.42 * k, y - 0.03, z, 0.12 * k, WHITE, n=14, edge=0) for q in (-1, 0, 1)]
    skyline(r, 24, PASTELL, [8, 11, 9, 12, 10, 13, 9, 12, 8], -19, 4.3); r.cloud(-8, 34, 20, 1.7, 0.6, 1); r.cloud(8, 34, 23, 1.7, 0.6, 2)


if __name__ == "__main__":
    w.main()
