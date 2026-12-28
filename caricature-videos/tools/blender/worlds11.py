"""Story-Orte „Kuba-Angriff, reine News“ (10 Stationen, Kino-Licht): Bausteine und einige Orte aus worlds10.py + post, naehe, schiffe, kreml, drohung, ende.

    GEO=/tmp/claude-0/geo/package /tmp/claude-0/bpyenv/bin/python tools/blender/worlds11.py OUTDIR [--only a,b]
Sachlich: Rauch statt Explosion, keine Opferbilder, keine Porträts, kein Logo, der Post ist sinngemäß übersetzt und so beschriftet.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import worlds10 as k  # noqa: E402

w, w5, w8 = k.w, k.w5, k.w8
ALT = dict(w.R); w.R.clear()
for n in ("karte", "hafen", "beweis", "waage"): w.R[n] = ALT[n]
k.WAAGE = ((15, "zurueck2-0.15", 0.5), (-31, "verhandelt-0.15", 0.55), (3, "reden+0.2", 0.6))
room, INK, TAU, rd, WHITE, GOLD, RED, GREEN, BLUE = k.room, k.INK, k.TAU, k.rd, k.WHITE, k.GOLD, k.RED, k.GREEN, k.BLUE
blatt, rrect, platte, sup, loft, vorn3, DUNKEL, LICHT, PASTELL = k.blatt, k.rrect, k.platte, k.sup, k.loft, k.vorn3, k.DUNKEL, k.LICHT, k.PASTELL


def rakete(r, x, y, z, q, c="#E9EDF4"):
    """Rakete, Spitze oben, Höhe rund 2,2 q"""
    loft(r, [(z + a * q, b * q, b * q, x, y) for a, b in ((0, .17), (.1, .2), (1.5, .2), (1.75, .16), (2.0, .08), (2.15, .004))], c, 30); r.cyl(x, y, z + 1.3 * q, z + 1.5 * q, 0.205 * q, RED, n=30, edge=0)
    for s in (-1, 1): platte(r, vorn3([(x + s * .18 * q, z + .05 * q), (x + s * .48 * q, z - .08 * q), (x + s * .48 * q, z + .18 * q), (x + s * .18 * q, z + .6 * q)]), y - .03 * q, y + .03 * q, RED, 0.6)


def kopfzeile(r, X, Z, f, b, h, v):
    """Absenderzeile ohne Logo und ohne Porträt: Megafon im Kreis"""
    x, z = X(.19), Z(v); r.disc(x, f, z, .105 * b, BLUE, n=40, edge=0); platte(r, vorn3([(x - .055 * b, z - .018 * b), (x + .0 * b, z - .018 * b), (x + .055 * b, z - .055 * b), (x + .055 * b, z + .055 * b), (x, z + .018 * b), (x - .055 * b, z + .018 * b)]), f - .03, f - .02, WHITE, 0)
    r.text("TRUMP", X(.52), f - .02, Z(v + .014), .115 * b, INK, .02, edge=0); r.text("eigener Beitrag", X(.555), f - .02, Z(v - .022), .062 * b, "#6B7288", .02, edge=0)


def kriegsschiff(r, x, y, z, q):
    """Graues Marineschiff, Bug nach links, Länge rund 8 q, ohne Kennung"""
    X, Z = (lambda v: x + v * q), (lambda v: z + v * q); G = ["#8D99AA", "#A3AEBD", "#76839A"]
    platte(r, vorn3([(X(-3.2), Z(0)), (X(3.6), Z(0)), (X(3.8), Z(1.0)), (X(-4.3), Z(1.25))]), y, y + 1.3 * q, G[0], 0.8); platte(r, vorn3([(X(-3.2), Z(0)), (X(3.6), Z(0)), (X(3.62), Z(.18)), (X(-3.38), Z(.18))]), y - .02, y + 1.3 * q, "#8E3A3A", 0.5)
    platte(r, vorn3([(X(-1.7), Z(1.1)), (X(1.6), Z(1.05)), (X(1.4), Z(1.75)), (X(-1.4), Z(1.75))]), y + .15 * q, y + 1.1 * q, G[1], 0.8); platte(r, vorn3([(X(-1.1), Z(1.75)), (X(.2), Z(1.75)), (X(.05), Z(2.45)), (X(-.85), Z(2.45))]), y + .25 * q, y + 1.0 * q, G[1], 0.8)
    [rd(r, X(-.82 + .2 * i), X(-.68 + .2 * i), y + .24 * q, Z(2.08), Z(2.28), "#2F4A66", 0.4) for i in range(5)]; r.pipe([(X(-.35), y + .6 * q, Z(2.45)), (X(-.35), y + .6 * q, Z(3.7))], .06 * q, G[2], n=12); r.box(X(-.75), X(.05), y + .55 * q, y + .65 * q, Z(3.1), Z(3.2), G[2], 0.5)
    with r.part(("spin", "z", (X(-.35), y + .6 * q, 0), 80, 0)): r.box(X(-.85), X(.15), y + .56 * q, y + .64 * q, Z(3.7), Z(3.95), "#C9D0DB", 0.5)
    r.cyl(X(.9), y + .6 * q, Z(1.75), Z(2.4), .28 * q, G[2], n=24, edge=0.6); r.sph(X(-2.5), y + .6 * q, Z(1.35), .34 * q, G[1], sz=.8, n=24); r.pipe([(X(-2.6), y + .6 * q, Z(1.45)), (X(-3.5), y + .6 * q, Z(1.62))], .06 * q, G[2], n=12)
    [r.ln((X(a), y, Z(1.1)), (X(a), y, Z(1.36)), 0.7, "#C9D0DB") for a in (1.9, 2.3, 2.7, 3.1, 3.5)]


# ------------------------------------------------------------------------------------------------ 2 Trumps eigener Beitrag: Ziel, Drohne, Rakete springen aus dem Handy
@room("post", top="#BBD8F3", bot="#FFFFFF", gnd="#E3E9F3", tile=2.0, line="#CDD6E5", boden=0.5, strahl=0.5)
def p2(r):
    x, y, b, h = 1.15, 7.6, 4.0, 7.7
    with r.part(("auf", (x, y, .3), -0.15, "f", 0.45, 5), ("tilt", "z", (x, y, 0), 7)):
        X, Z, f = w8.telefon(r, x, y, .35, b, h); kopfzeile(r, X, Z, f, b, h, .845); r.ln((X(.08), f, Z(.785)), (X(.92), f, Z(.785)), 1.0, "#D3D9E6")
        with r.part(("auf", (x, f, Z(.70)), "praez-0.55", "s")): r.text("„PRÄZISIONS-", X(.5), f - .02, Z(.715), .125 * b, INK, .02, edge=0)
        with r.part(("auf", (x, f, Z(.64)), "praez-0.25", "s")): r.text("SCHLAG“", X(.5), f - .02, Z(.645), .165 * b, RED, .02, edge=0)
        blatt(r, f - .005, rrect(x, Z(.36), .84 * b, .40 * h, .06 * b), "#DDEBFA"); [r.box(X(.12 + .27 * i), X(.23 + .27 * i), f - .02, f, Z(.085), Z(.10), "#B9C3D4", 0) for i in range(3)]
        zx, zz = x, Z(.36)
        with r.part(("auf", (zx, f - .1, zz), "praez", "s")):
            [r.torus(zx, f - .12, zz, q, .05, RED, n=60, m=8) for q in (.55, 1.0)]; [r.pipe([(zx + a * .75, f - .12, zz + c * .75), (zx + a * 1.3, f - .12, zz + c * 1.3)], .05, RED, n=10) for a, c in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        with r.part(("auf", (zx - .75, f - .8, zz), "drohnen-0.08", "s"), ("bob", (0, 0, .08), .8, 0)): k.drohne(r, zx - .72, f - .9, zz + .35, .72, c="#8793A6")
        with r.part(("auf", (zx + .85, f - .8, zz), "raketen-0.04", "s"), ("bob", (0, 0, .08), .8, 2)): rakete(r, zx + .92, f - .9, zz - 1.1, 1.0)
    for i in range(4):                                                                        # Schallringe vom Handy
        with r.part(("puff", (0, 0, 0), 2.2, i / 4, (x, y + 1.2, 5.6), .8, 2.6)): r.torus(x, y + 1.2, 5.6, 1.9, .03, "#9DBDE6", n=70, m=6)
    [r.tree(s * 6.4, 15, 4.0, "#5CC08A", s) for s in (-1, 1)]; k.stadt(r)


# ------------------------------------------------------------------------------------------------ 5 Nähe: Maßband von Florida nach Kuba
def ufer(r, x, y, b, c):
    platte(r, vorn3([(x - b, 0), (x + b, 0), (x + b * .93, 1.0), (x - b * .93, 1.0)]), y, y + 5, "#D9BE8F", 0.8); r.box(x - b * .95, x + b * .95, y + .1, y + 5, 1.0, 1.18, c, 0.7)


@room("naehe", top="#7CC4EE", bot="#FFF3E0", gnd="#5FB6D6", tile=0, line="#8FD0E4", boden=0, strahl=0.9, dunst=0.05)
def p5(r):
    k.meer(r); r.box(-12, 0.4, -4, 4.2, 0, .1, "#DDD2C2", 0.6); y = 13; a, c = -3.4, 5.0
    ufer(r, a, y, 2.3, "#7CC48E"); ufer(r, c, y, 2.3, "#7CC48E"); w8.usflagge(r, a - .6, y + 1.5, 4.9, 3.2, 1.7); k.kubaflagge(r, c - 1.0, y + 1.5, 4.9, 3.2, 1.6); k.palme(r, a - 1.7, y + 2, 4.6, .3); k.palme(r, c + 1.9, y + 2, 4.6, 1.2)
    for X, t, ev in ((a + .9, "FLORIDA", "florida-0.05"), (c + .5, "KUBA", "kuba5-0.05")):
        with r.part(("auf", (X, y + 1, 7.5), ev, "s")): r.box(X - 1.9, X + 1.9, y + 1, y + 1.2, 7.0, 8.2, WHITE, 0.8); r.text(t, X, y + .96, 7.6, .82, INK, .02, edge=0)
    k.fassade(r, a + .3, a + 1.9, y + 3, 1.18, 3, 2, "#F9E0A6", d=1.5, dach=None); k.fassade(r, c - .4, c + 1.2, y + 3, 1.18, 2, 2, "#F3B8B0", d=1.5, dach=None)
    x0, x1, z, f = a + 1.6, c - 1.6, 2.1, y - .5; n = 56                                       # Maßband fährt aus, bis zum Wort „140“
    T = lambda u: f"florida{.1 + 1.55 * u:+.2f}"
    r.cyl(x0 - .5, z + .1, f - .25, f + .35, .72, "#E8A33A", axis="y", n=44, edge=0.8); r.cyl(x0 - .5, z + .1, f - .29, f - .25, .42, WHITE, axis="y", n=36, edge=0)
    for i in range(n):
        u, v = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
        with r.part(("an", T(i / n))): r.box(u, v, f, f + .06, z - .30, z + .30, "#FFD84A", 0); r.box(u, u + .03, f - .015, f, z + (.02 if i % 4 == 0 else .14), z + .30, INK, 0)
        with r.part(("an", T(i / n), T((i + 1) / n) if i < n - 1 else 999)): r.box(v, v + .10, f - .05, f + .12, z - .46, z + .34, "#C9CEDB", 0.5)
    for i, (p, q) in enumerate(((.6, 9.4), (3.4, 8.2))):
        with r.part(("bob", (0, 0, .08), .6, i)): platte(r, vorn3([(p - .8, .05), (p + .7, .05), (p + 1.0, .5), (p - .95, .5)]), q, q + .6, [WHITE, "#3F8CF0"][i], 0.7); r.poly([(p, q + .3, .5), (p + .9, q + .3, .6), (p, q + .3, 2.0)], "#FFF6E8", 0.7); r.poly([(p + .9, q + .32, .6), (p, q + .32, .5), (p, q + .32, 2.0)], "#FFF6E8", 0)
    r.cloud(-7, 44, 20, 2.4, .7, 1); r.cloud(6, 46, 26, 2.2, .6, 2)


# ------------------------------------------------------------------------------------------------ 6 Steigerung: Tanker wird gestoppt, Kriegsschiff kommt, dann Jets
@room("schiffe", top="#7CC4EE", bot="#FFF6E8", gnd="#5FB6D6", tile=0, line="#8FD0E4", boden=0, strahl=0.8, dunst=0.06)
def p6(r):
    k.meer(r); r.box(-12, 0.5, -4, 4.2, 0, .10, "#DDD2C2", 0.6)
    with r.part(("weg", (-7.0, 0, 0), -9.0, .01), ("weg", (7.0, 0, 0), "druck-0.4", 2.2), ("bob", (0, 0, .07), .45, 0)): k.tanker(r, -0.6, 15.5, -.2, .98)
    for i in range(7):
        a, b = 4.6 + .12 * i, 11.0 + 1.5 * i
        with r.part(("weg", (0, 0, -2.6), -9.0, .01), ("weg", (0, 0, 2.6), f"blockade{-.55 + .05 * i:+.2f}", .35), ("bob", (0, 0, .09), .6, i)): r.cyl(a, b, 0, .5, .52, RED, n=26, edge=0); r.cyl(a, b, .5, 1.7, .36, WHITE, .2, n=26, edge=0); r.cyl(a, b, .95, 1.3, .31, RED, .255, n=26, edge=0); r.sph(a, b, 1.85, .17, "#FFD24A", n=16)
    with r.part(("auf", (1.2, 12.6, 4.2), "blockade-0.05", "s"), ("ab", (1.2, 12.6, 4.6), "schiff-0.3")): r.cyl(1.2, 4.9, 12.5, 12.7, 1.35, RED, axis="y", n=50, edge=0); r.disc(1.2, 12.47, 4.9, 1.1, WHITE, n=46, edge=0); rd(r, .45, 1.95, 12.45, 4.68, 5.12, RED, 0)
    with r.part(("weg", (11, 0, 0), -9.0, .01), ("weg", (-11, 0, 0), "schiff-0.55", 1.15), ("bob", (0, 0, .06), .5, 1)): kriegsschiff(r, 2.4, 8.4, -.1, .92)
    for i, (a, c) in enumerate(((0, 0), (2.4, 1.3), (-2.4, 1.3))):
        with r.part(("weg", (13, 0, 4), -9.0, .01), ("weg", (-13, 0, -4), f"jetzt{-.42 + .08 * i:+.2f}", .62), ("bob", (.05, 0, .08), .8, i), ("tilt", "y", (1.6 + a, 9.5, 6.4 + c), 60)): k.jet(r, 1.6 + a, 9.5, 6.4 + c, 1.05)
    for i, a in enumerate(range(7, 28, 4)): k.fassade(r, a, a + 3.8, 29, 0, 4 + i % 3, 3, k.TUECHER[i % 6], d=2.5, dach=None)
    r.cloud(-7, 44, 20, 2.4, .7, 1); r.cloud(6, 46, 26, 2.2, .6, 2)


# ------------------------------------------------------------------------------------------------ 7 Kuba antwortet: Völkerrechtsbuch mit Riss, dann der Ausruf
@room("kontert", top="#8CCBF0", bot="#FFF4E2", gnd="#E7DECF", tile=2.0, line="#D6CAB6", boden=0.3, strahl=0.8)
def p7(r):
    k.kubaflagge(r, -1.9, 10.5, 7.2, 6.6, 3.0); x, y, z, b, h, d = 1.55, 6.6, 1.05, 2.9, 3.9, .85
    r.box(x - 1.9, x + 1.9, y - .5, y + 1.5, 0, .9, "#F4EEE2", 0.7); r.box(x - 2.1, x + 2.1, y - .6, y + 1.6, .9, 1.05, "#D9CDB8", 0.7)
    with r.part(("ab", (x, y, z), "vaterland-0.42")):
        r.box(x - b / 2 + .08, x + b / 2 - .04, y + .1, y + d - .1, z + .08, z + h - .08, "#FBF6E8", 0.5); r.box(x - b / 2, x + b / 2, y, y + .12, z, z + h, "#24427C", 0.8); r.box(x - b / 2, x + b / 2, y + d - .12, y + d, z, z + h, "#24427C", 0.8); r.box(x - b / 2 - .05, x - b / 2 + .1, y, y + d, z, z + h, "#1B3463", 0.6)
        r.text("§", x + .03, y - .03, z + 2.4, 2.1, GOLD, .03, edge=0); r.text("VÖLKERRECHT", x + .03, y - .03, z + .62, .335, WHITE, .02, edge=0); L = [(-.05, 3.9), (.35, 3.3), (.04, 2.75), (.53, 2.05), (.21, 1.45), (.65, 1.05)]
        with r.part(("an", "bruch+0.05")): [r.poly(k.vorn([(x + p[0], y - .05, z + p[1]), (x + q[0], y - .05, z + q[1]), (x + q[0] + .16 * (1 - (j + 1) / 5), y - .05, z + q[1]), (x + p[0] + .16 * (1 - j / 5), y - .05, z + p[1])]), "#0E1C38", 0) for j, (p, q) in enumerate(zip(L, L[1:]))]
    X, Zz = x + .1, z + 2.5                                                                    # Ausruf als große Sprechblase
    with r.part(("auf", (X, y, z), "vaterland-0.24", "s"), ("bob", (0, 0, .04), .7, 0)):
        platte(r, vorn3([(X + a, Zz + c) for a, c in rrect(0, 0, 4.7, 3.0, .5)]), y, y + .22, RED, 0.8); platte(r, vorn3([(X - .5, Zz - 1.45), (X + .4, Zz - 1.45), (X - .1, z + .1)]), y + .02, y + .2, RED, 0.6)
        for t, q, s, ev in (("„VATERLAND", .78, .62, "vaterland-0.14"), ("ODER", .02, .42, "oder1-0.08"), ("TOD“", -.76, .80, "tod-0.08")):
            with r.part(("auf", (X, y, Zz + q), ev, "s")): r.text(t, X, y - .04, Zz + q, s, WHITE, .03, edge=0)
    for i, a in enumerate((-9.2, -5.0, 4.6, 8.8)): k.fassade(r, a - 2, a + 2, 19 + i % 2, 0, 3 + i % 2, 3, k.TUECHER[i], d=3, dach=None)
    k.palme(r, -5.2, 12.5, 6.4, .3); k.palme(r, 5.6, 11.5, 7.0, 1.2); k.skyline(r, 42, PASTELL, [7, 10, 6, 9, 8, 7, 10, 8, 9, 6, 10, 7], -25, 4.3, grow=False); r.cloud(-9, 44, 22, 2.2, .6, 1); r.cloud(10, 46, 26, 2.2, .6, 2)


# ------------------------------------------------------------------------------------------------ 8 Kreml: Mauer, Turm mit Uhr, russische Flagge
@room("kreml", top="#9CC9EC", bot="#FFF5EC", gnd="#DAD5D2", tile=1.6, line="#C4BDB9", boden=0.35, strahl=0.6)
def p8(r):
    M, S = "#B4463C", "#F3EDE4"; y = 14.0; r.box(-22, 22, y, y + 1.4, 0, 3.4, M, 0.6); r.box(-22, 22, y - .06, y + 1.4, 3.1, 3.3, S, 0.4)
    for i in range(-18, 19): platte(r, vorn3([(i * 1.2 - .42, 3.4), (i * 1.2 + .42, 3.4), (i * 1.2 + .42, 4.3), (i * 1.2, 3.95), (i * 1.2 - .42, 4.3)]), y, y + .5, M, 0.6)
    x = 1.5; r.box(x - 1.7, x + 1.7, y - 1.0, y + 2.2, 0, 6.6, M, 0.8); [r.box(x - 1.8, x + 1.8, y - 1.1, y + 2.3, q, q + .22, S, 0.5) for q in (4.0, 6.5)]; r.box(x - .75, x + .75, y - 1.05, y, 0, 2.4, "#5E2B26", 0.6); r.disc(x, y - 1.06, 2.4, .75, "#5E2B26", a1=math.pi, n=24)
    r.box(x - 1.3, x + 1.3, y - .7, y + 1.9, 6.7, 9.0, M, 0.8); r.cyl(x, 7.85, y - .82, y - .70, .92, GOLD, axis="y", n=48, edge=0); r.disc(x, y - .84, 7.85, .78, "#20242E", n=44, edge=0); [r.pipe([(x, y - .88, 7.85), (x + a, y - .88, 7.85 + c)], .05, GOLD, n=8) for a, c in ((.3, .35), (-.12, .62))]
    [r.cyl(x + s * 1.45, y - .8, 6.7, 7.5, .16, S, .02, n=16, edge=0) for s in (-1, 1)]; r.box(x - .95, x + .95, y - .4, y + 1.6, 9.0, 10.0, S, 0.6); r.cyl(x, y + .6, 10.0, 12.6, 1.15, "#3E8F72", .10, n=8, edge=0.8); r.cyl(x, y + .6, 12.6, 12.9, .07, GOLD, n=10, edge=0)
    r.poly(k.vorn([(x + q * math.sin(i * math.pi / 5), y + .6, 13.35 + q * math.cos(i * math.pi / 5)) for i in range(10) for q in (.62 if i % 2 == 0 else .26,)]), "#E2434F", 0)
    w5.zwiebel(r, -6.6, y + 5, 4.6, 1.5); r.cyl(-6.6, y + 5, 0, 4.7, .95, S, n=24); w5.zwiebel(r, 7.4, y + 5, 5.4, 1.7); r.cyl(7.4, y + 5, 0, 5.5, 1.08, S, n=24)
    fx, fz = -3.5, 6.6; r.cyl(fx, y - 2, 0, fz + 2.2, .07, "#DDE2EA", n=14, edge=0); n = 26; Y = lambda u: y - 2 + .16 * math.sin(u * 7) * min(1, 4 * u)
    [r.poly([(fx + 3.0 * i / n, Y(i / n), fz + j * .66), (fx + 3.0 * (i + 1) / n, Y((i + 1) / n), fz + j * .66), (fx + 3.0 * (i + 1) / n, Y((i + 1) / n), fz + (j + 1) * .66), (fx + 3.0 * i / n, Y(i / n), fz + (j + 1) * .66)], c, 0) for i in range(n) for j, c in enumerate(("#D8342C", "#2A4FA8", WHITE))]
    for i in range(3):                                                                         # scharfe Worte: Ausrufezeichen
        with r.part(("auf", (2.9 + .85 * i, 7.0, 5.0), f"scharf{-.75 + .13 * i:+.2f}", "s"), ("bob", (0, 0, .08), 1.0, i)): r.text("!", 2.9 + .85 * i, 7.0, 5.4 + .15 * (i == 1), 2.0, RED, .2, edge=0)
    [k.w.R and r.cone_tree(a, y - 2.2, 3.2, "#3F8F6C") for a in (-7.4, -5.6, 5.2, 7.0)]; r.cloud(-8, 44, 24, 2.2, .6, 1); r.cloud(9, 46, 27, 2.2, .6, 2)


# ------------------------------------------------------------------------------------------------ 9 Drohung: hinter einem Jet taucht eine ganze Staffel auf, danach dreht sie ab
@room("drohung", top="#6FB4E8", bot="#FFEBD6", gnd="#D9DEE6", tile=2.4, line="#C2CAD6", boden=0.3, strahl=0.9, dunst=0.05)
def p9(r):
    x, y, z = 1.0, 11.0, 4.9
    with r.part(("auf", (x, y, z), -0.2, "s"), ("weg", (0, 0, 16), "nicht3-0.45", 1.1), ("bob", (.06, 0, .10), .7, 0), ("tilt", "y", (x, y, z), 180)): k.jet(r, x, y, z, 1.15)
    for i, (a, c) in enumerate(((-2.3, 6.2), (2.3, 6.2), (-1.2, 8.4), (1.2, 8.4), (-3.5, 8.5), (3.5, 8.5), (0, 10.7), (-2.4, 10.8), (2.4, 10.8))):
        X, Zz, q = x + a, c, 1.15
        with r.part(("weg", (15 * (1 if a > 0 else -1), 0, -2.5), -9.0, .01), ("an", "folgt-0.35"), ("weg", (-15 * (1 if a > 0 else -1), 0, 2.5), f"viel{-.38 + .05 * i:+.2f}", .75), ("weg", (0, 0, 16), f"nicht3{-.45 + .04 * i:+.2f}", 1.1), ("bob", (.05, 0, .09), .7, i), ("tilt", "y", (X, y + .3, Zz), 180)): k.jet(r, X, y + .3 + .1 * i, Zz, q, "#7F8B9E")
    r.poly([(-5, 6, .02), (9, 6, .02), (6, 60, .02), (-3, 60, .02)], "#7E8897", 0); [r.poly([(x - .16, 7 + 4.4 * i, .04), (x + .16, 7 + 4.4 * i, .04), (x + .16, 9.4 + 4.4 * i, .04), (x - .16, 9.4 + 4.4 * i, .04)], WHITE, 0) for i in range(10)]
    r.box(7.6, 12, 19, 25, 0, 3.0, "#C9D2DF"); r.cyl(8.6, 18, 0, 6.0, .8, "#E6EBF2", .7, n=28); r.cyl(8.6, 18, 6.0, 7.3, 1.2, "#7FB4D6", 1.45, n=28); r.cyl(8.6, 18, 7.3, 7.6, 1.55, "#E6EBF2", n=28)
    for i in range(3): r.box(-12 + 3.4 * i, -9.0 + 3.4 * i, 24, 29, 0, 2.4, "#CBD4E0"); r.cyl(26, 2.4 - .0, -12 + 3.4 * i, -9.0 + 3.4 * i, 1.4, "#AEB9C9", axis="x", n=30, edge=0.5)
    r.cloud(-9, 40, 14, 2.4, .7, 1); r.cloud(8, 44, 20, 2.6, .6, 2); r.cloud(-4, 48, 27, 2.2, .6, 3)


# ------------------------------------------------------------------------------------------------ 11 Schluss: das Handy mit den Beiträgen läuft weiter
@room("ende", top="#BBD8F3", bot="#FFF7EC", gnd="#E3E9F3", tile=2.0, line="#CDD6E5", boden=0.5, strahl=0.6)
def p11(r):
    x, y, b, h = 1.5, 8.4, 4.0, 7.7
    with r.part(("tilt", "z", (x, y, 0), -8), ("schwing", "y", (x, y, .4), 1.6, 1.6, 0, "zuende")):
        X, Z, f = w8.telefon(r, x, y, .35, b, h); kopfzeile(r, X, Z, f, b, h, .845); r.ln((X(.08), f, Z(.785)), (X(.92), f, Z(.785)), 1.0, "#D3D9E6")
        for i, (v, c) in enumerate(((.655, RED), (.41, BLUE), (.165, GOLD))):
            ev = ("es-0.2", "was2-0.1", "sogar-0.15")[i]
            with r.part(("auf", (x, f, Z(v)), ev, "s")):
                blatt(r, f - .01, rrect(x, Z(v), .84 * b, .215 * h, .05 * b), ["#FDE7E8", "#E3EEFC", "#FFF3D3"][i]); [rd(r, X(.36), X(e), f - .03, Z(v + q) - .05, Z(v + q) + .05, "#B9C3D4", 0) for q, e in ((.055, .86), (.018, .80), (-.019, .84), (-.056, .62))]
                r.disc(X(.21), f - .03, Z(v), .09 * b, c, n=36, edge=0); r.text("!" if i == 0 else "?" if i == 1 else "@", X(.21), f - .05, Z(v), .13 * b, WHITE, .02, edge=0)
    for i in range(9):                                                                         # Reaktionen steigen auf
        with r.part(("strom", (x + 2.1 + .25 * (i % 3), y - .6, 2.2), (.5 * ((i * 7 % 5) / 4 - .3), 0, 4.6), 0, 2.3, i / 9, -9.0, "zuende")): (w5.herz(r, 0, 0, 0, .55, RED) if i % 3 else r.sph(0, 0, 0, .22, BLUE, n=20))
    [r.tree(s * 6.4, 15, 4.0, "#5CC08A", s) for s in (-1, 1)]; k.stadt(r)


if __name__ == "__main__": w.main()
