"""Schnee-News, Echt-Look: Standbilder fürs Storyboard (1 Einheit = 1 Meter).
    REAL=/tmp/claude-0/real /tmp/claude-0/bpyenv/bin/python tools/blender/real_schnee.py ZIEL szene[,szene] [--skala .6] [--proben 48] [--faden 2]"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import real as r  # noqa: E402
import real_tank as T  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
stoff, kasten, zyl, rohr, kugel, dreh, netz, flaeche, leucht, modell = r.stoff, r.kasten, r.zyl, r.rohr, r.kugel, r.dreh, r.netz, r.flaeche, r.leucht, T.modell
B = r.REAL / "bild_schnee"; S = {}; fb = lambda x, y, z=0., o=4: noise.fractal(Vector((x, y, z)), 1.0, 2.0, o)


def szene(**k):
    def d(f): S[f.__name__] = (f, k); return f
    return d


def schnee(): return stoff("schnee", tex="snow_02", skala=.9, hell=1.1, satt=.5, relief=.45, fleck=.10, streu=.1)


def gitter(X, Y, h, mat, **k):
    """Fläche mit Höhenformel h(x, y)"""
    n = len(X); v = [(x, y, h(x, y)) for y in Y for x in X]; return netz(v, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(Y) - 1) for i in range(n - 1)], mat, glatt=True, **k)


def feld(tief=60, um=None, z0=0.0, huegel=.10):
    """verschneiter Boden: nah fein, fern grob; um = (x, y, r) kleine Wehe um einen Pfahl"""
    X = np.sinh(np.linspace(-3.6, 3.6, 260)) / math.sinh(3.6) * 45; Y = -3.5 + (np.exp(np.linspace(0, 4.2, 240)) - 1) / (math.exp(4.2) - 1) * tief
    def h(x, y):
        z = z0 + huegel * fb(x * .35, y * .35) + .022 * fb(x * 2.1, y * 2.1, 3)
        if um: d = math.hypot(x - um[0], y - um[1]); g = math.exp(-(d / .5) ** 2); z = z * (1 - g) + z0 * g + .020 * math.exp(-(d / um[2]) ** 2)
        return z
    return gitter(X, Y, h, schnee())


def haube(x0, x1, y0, y1, z, d=.05, saat=0., mat=None):
    """Schnee auf einer Kante oder einem Brett"""
    X, Y = np.linspace(x0, x1, 50), np.linspace(y0, y1, 26); rd = lambda u: max(0, 1 - abs(2 * u - 1) ** 5) ** .5; return gitter(X, Y, lambda x, y: z - .004 + d * rd((x - x0) / (x1 - x0)) * rd((y - y0) / (y1 - y0)) * (1 + .45 * fb(x * 5, y * 5, saat)), mat or schnee())


def pegel(x, y, stand=.30):
    """Schneepegel: gelbe Latte mit Zentimetern, der Schnee steht bei „stand“"""
    M = r.bildstoff("pegel", B / "pegel.png", .45, 0, relief=(90, .08), lack=.15); H = stoff("latte", "#D9A914", .5, relief=.2, fleck=.25, koernung=30); kasten(x - .07, x + .07, y, y + .022, -stand, 1.4 - stand, H, .002); flaeche([(x - .069, y - .0008, -stand), (x + .069, y - .0008, -stand), (x + .069, y - .0008, 1.4 - stand), (x - .069, y - .0008, 1.4 - stand)], M); haube(x - .074, x + .074, y - .006, y + .030, 1.4 - stand, .035, 2.)


def tannen(P, k0=2.2, k1=4.2, saat=3):
    q = np.random.default_rng(saat); e = modell("fir_sapling_medium", (*P[0], 0), q.uniform(0, 360), k0)
    for x, y, *z in P[1:]: r.kopie(e, (x, y, z[0] if z else 0), (0, 0, q.uniform(0, 360)), q.uniform(k0, k1))
    return e


def klarglas(name, farbe="#F7FBFF"):
    """Glas, das Licht durchlässt (Schatten- und Streustrahlen gehen gerade durch), sonst wird der Inhalt schwarz"""
    neu_ = name not in r.M; m = r.glas(name, farbe, .0)
    if neu_: k = r.K(m); k.b.inputs["IOR"].default_value = 1.14; t, l, x, a = k.n("BsdfTransparent"), k.n("LightPath"), k.n("MixShader"), k.n("Math", operation="MAXIMUM"); k.v(l.outputs["Is Shadow Ray"], a.inputs[0]); k.v(l.outputs["Is Diffuse Ray"], a.inputs[1]); k.v(a.outputs[0], x.inputs[0]); k.v(k.b.outputs[0], x.inputs[1]); k.v(t.outputs[0], x.inputs[2]); k.v(x.outputs[0], k.o.inputs[0])
    return m


LAND = dict(hdri="snowy_hillside", kraft=1.9, dreh=-55); TAL = 149


@szene(c=(.0, -.27, .052, 90, 0), fokus=(0, .0, .05), blende=.0040, licht=.1)
def pegel_nah(): feld(um=(0, 0, .16)); pegel(0, 0, .268); r.himmel(**LAND); r.sonne(16, 60, 1.6, 3, "#FFE3C0")


@szene(c=(0, -2.75, 1.20, 88, 0), fokus=(.3, .0, .8), blende=.006, licht=.1)
def pegel_weit(): feld(um=(.40, -.35, .18)); pegel(.40, -.35); r.himmel(**{**LAND, "dreh": TAL}); r.sonne(16, 60, 1.6, 3, "#FFE3C0")


@szene(c=(.35, -2.0, .95, 89, 0), fokus=(.42, .0, .5), blende=.006, licht=-.1)
def pegel_15(): feld(um=(.42, 0, .18)); pegel(.42, 0, .15); r.himmel(**{**LAND, "dreh": 40, "kraft": 1.7}); r.sonne(12, -60, 2.2, 3, "#CFE0FF")


@szene(c=(0, -.62, 1.42, 47, 0), fokus=(0, -.05, .80), blende=.006, licht=.1)
def zeitung():
    H = stoff("tischholz", tex="wood_table_001", skala=1.1, hell=.9, satt=.6, relief=.35); [kasten(-1.2, 1.2, -.60 + i * .17, -.45 + i * .17, .72, .76, H, .008) for i in range(8)]; feld(); M = r.bildstoff("zeitung", B / "zeitung.png", .75, 0, relief=(60, .05), durch=.15); n, m = 40, 50; v, f = [], []
    for j in range(m + 1):
        for i in range(n + 1): u, w = i / n, j / m; v.append((-.17 + .36 * u + .02 * w, -.33 + .48 * w, .7645 + .018 * math.exp(-((u - .5) / .06) ** 2) + .05 * max(0, u - .8) ** 1.5 * 4 * w + .006 * fb(u * 4, w * 4)))
    for j in range(m):
        for i in range(n): f.append((j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i))
    o = netz(v, f, M, glatt=True); l = o.data.uv_layers.new()
    for q in o.data.loops: i = q.vertex_index; l.data[q.index].uv = ((i % (n + 1)) / n, (i // (n + 1)) / m)
    haube(-1.1, -.24, -.58, .74, .76, .05, 1.); haube(.27, 1.1, -.58, .74, .76, .06, 5.); haube(-.30, .34, .20, .74, .76, .05, 9.); q = np.random.default_rng(5); W = schnee()
    for _ in range(170): x, y = q.uniform(-.24, .27), q.uniform(-.5, .2); kugel(x, y, .772, q.uniform(.0012, .0042), W, .7, 8)
    r.himmel(**LAND); r.sonne(28, 50, 1.6, 4, "#FFE9CF")


@szene(c=(0, -.72, 1.645, 90, 0), fokus=(0, 0, 1.55), blende=.006, licht=.35)
def thermometer():
    flaeche([(-3, .10, 0), (3, .10, 0), (3, .10, 4), (-3, .10, 4)], stoff("hauswand", tex="red_brick_03", skala=.75, hell=.8, satt=.7, relief=.6)); kasten(-.095, .095, .055, .098, 1.27, 1.83, stoff("thermoholz", "#4A3324", .5, relief=.3, fleck=.3, koernung=40, lack=.2), .010)
    flaeche([(-.080, .0535, 1.30), (.080, .0535, 1.30), (.080, .0535, 1.795), (-.080, .0535, 1.795)], r.bildstoff("thermo", B / "thermometer.png", .25, 0, lack=.7)); z = lambda g: 1.795 - (1080 - (g + 20) * 15.4) / 1300 * .495; R = leucht("saeule", "#D8121A", .8); zyl(0, .049, z(-24), z(3), .0036, R); kugel(0, .049, z(-25.5), .011, R); zyl(0, .049, z(-24), z(41), .0062, klarglas("rohrglas"))
    haube(-.11, .11, .035, .10, 1.83, .045, 2.); W = schnee(); q = np.random.default_rng(3); [kugel(q.uniform(-.09, .09), .052, 1.30 + abs(q.normal(0, .035)), q.uniform(.0010, .0032), W, 1, 8) for _ in range(220)]
    dreh([(.001, .0), (.012, -.02), (.007, -.06), (.002, -.13), (.0005, -.16)], -.055, .06, 1.275, r.glas("eis", "#EAF4FF", .02), 20); dreh([(.001, .0), (.010, -.015), (.005, -.05), (.0005, -.10)], .035, .06, 1.275, r.glas("eis"), 20); r.himmel(hdri="snowy_hillside", kraft=1.3, dreh=120); r.lampe((-1.0, -1.2, 2.4), (0, .05, 1.55), .4, 16, "#FFD9A3")


@szene(c=(0, -9.0, 4.3, 87, 0), fokus=(0, 6, 1), blende=.0, licht=.0)
def berge():
    """Mittelgebirge als Landschaft (1 Einheit = 100 m): oben Schnee, unten grün, Grenze bei 3,0 bis 4,0"""
    def h(x, y): return max(0, 1.4 + 6.6 * math.exp(-((y - 11) / 6.5) ** 2) * max(.45, .70 + .42 * fb(x * .15 + 3, y * .13, 0, 3)) + .55 * fb(x * .5, y * .5, 5) - 1.2 * math.exp(-((y + 2) / 5) ** 2))
    G = stoff("hang", tex="aerial_grass_rock", skala=.35, hell=1.5, satt=.8, relief=.5, ton="#9CC48C", tonf=.8); X, Y = np.linspace(-15, 15, 330), np.linspace(-7, 24, 340); gitter(X, Y, h, G); gitter(X, Y, lambda x, y: h(x, y) + .05 * min(1, max(-1, (h(x, y) - 3.4 - .8 * fb(x * 1.3, y * 1.3, 8)) * 1.4)), schnee()); q = np.random.default_rng(4); P = []
    while len(P) < 5200:
        x, y = q.uniform(-10, 10), q.uniform(-4, 13)
        if fb(x * .35, y * .35, 20) > -.06 and h(x, y) < 5.4: P.append((x, y, h(x, y) - .02))
    N, W = stoff("nadel", "#1E3322", .8, relief=.6, fleck=.4, koernung=30), stoff("nadelweiss", "#B9C6CC", .8, relief=.6, fleck=.35, koernung=30); V = []
    for m in (N, W): V.append(dreh([(.001, .34), (.03, .26), (.022, .25), (.055, .17), (.04, .16), (.075, .07), (.012, .06), (.012, 0)], 0, 0, 0, m, 9))
    for x, y, z in P: o = V[int(z > 3.4 + .7 * fb(x * .9, y * .9, 8))].copy(); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.scale = (q.uniform(.7, 1.2),) * 3; o["ebene"] = "fest"
    for o in V: o["ebene"] = "vorlage"
    HM, DR = [stoff(f"haus{i}", c, .7, relief=.1) for i, c in enumerate(("#E7E0D2", "#D8CDB8", "#F0EDE6"))], stoff("ziegel", "#7A3A2A", .7, relief=.3)
    for _ in range(46):
        x, y = q.normal(1.6, 1.8), q.uniform(-4.6, -1.2); z = h(x, y); b, t, g = q.uniform(.07, .11), q.uniform(.06, .08), .08; kasten(x - b, x + b, y - t, y + t, z - .05, z + g, HM[q.integers(3)], 0); netz([(x - b * 1.1, y - t * 1.2, z + g), (x + b * 1.1, y - t * 1.2, z + g), (x + b * 1.1, y + t * 1.2, z + g), (x - b * 1.1, y + t * 1.2, z + g), (x - b * 1.1, y, z + g * 2), (x + b * 1.1, y, z + g * 2)], [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)], DR)
    r.himmel(hdri="snowy_hillside", kraft=1.5, dreh=TAL); r.sonne(24, -40, 3.6, 3, "#FFE7C8")


@szene(c=(0, -3.4, 1.35, 97, 0), fokus=(.8, .8, 2.4), blende=.006, licht=.0)
def windsack():
    feld(huegel=.35); G = stoff("mastgrau", "#A9AEB2", .3, .9, relief=.06, fleck=.2); zyl(-.35, .9, -.5, 3.05, .032, G); RO, WE = stoff("sackrot", "#C8231B", .7, relief=.25, koernung=120, fleck=.12), stoff("sackweiss", "#E9E7E0", .7, relief=.25, koernung=120, fleck=.12); rohr([(-.35 + .30 * math.cos(a) * .12, .9 + .30 * math.sin(a), 2.72 + .30 * math.cos(a)) for a in np.linspace(0, math.tau, 40)], .010, G)
    for s in range(5):
        ri = []
        for k in range(9): u = (s + k / 8) / 5; R = .30 * (1 - .55 * u); cx, cz = -.33 + 1.75 * u, 2.72 - .10 * u + .07 * math.sin(u * 9) * u; ri.append([(cx + .02 * math.sin(3 * a + u * 14), .9 + R * math.sin(a) + .06 * math.sin(u * 11) * u, cz + R * math.cos(a) * (1 + .06 * math.sin(4 * a + u * 20))) for a in np.linspace(0, math.tau, 48, endpoint=False)])
        r.loft(ri, WE if s % 2 else RO, False)
    haube(-.42, -.28, .84, .96, 3.05, .03); r.himmel(hdri="snowy_hillside", kraft=1.5, dreh=TAL + 14); r.sonne(18, 70, 1.6, 3, "#FFE3C0")


@szene(c=(0, -1.25, .50, 90, 0), fokus=(.28, .0, .45), blende=.007, licht=.55)
def rakete():
    feld(um=(.28, 0, .12)); g = klarglas("flasche", "#5FA070"); a = set(bpy.data.objects); dreh([(.001, 0), (.036, 0), (.038, .01), (.038, .16), (.030, .20), (.014, .245), (.0135, .29), (.016, .292), (.016, .305), (.012, .305), (.0115, .245), (.027, .198), (.0345, .158), (.0345, .012), (.001, .008)], 0, 0, 0, g, 48)
    zyl(.006, 0, .03, .62, .0035, stoff("stab", "#B98B57", .7, relief=.3)); zyl(.022, 0, .50, .70, .018, stoff("rakrot", "#B8161B", .45, lack=.4)); zyl(.022, 0, .565, .60, .0184, stoff("rakgold", "#D9A93A", .3, .8)); dreh([(.021, .70), (.001, .76)], .022, 0, 0, stoff("rakblau", "#173B7A", .4, lack=.4), 32); rohr([(.022, 0, .50), (.030, -.004, .475), (.046, -.004, .455), (.058, -.002, .462)], .0016, stoff("lunte", "#3F8F4F", .8), 8)
    e = bpy.data.objects.new("rk", None); bpy.context.scene.collection.objects.link(e); [setattr(o, "parent", e) for o in bpy.data.objects if o not in a and o is not e]; e.location = (.10, 0, -.035); e.rotation_euler = (math.radians(-4), math.radians(17), 0)
    r.himmel(hdri="snowy_hillside", kraft=.20, dreh=TAL); r.lampe((-1.4, -1.2, 1.8), (.3, 0, .3), .5, 26, "#FFCF95"); r.lampe((1.4, .8, 1.2), (.28, 0, .5), .4, 16, "#A9C8FF"); q = np.random.default_rng(8)
    for _ in range(46): x, y = q.uniform(-16, 16), q.uniform(26, 48); kugel(x, y, q.uniform(.4, 2.2), .07, leucht("dorflicht", "#FFC36B", 30), 1, 8)


@szene(c=(-.2, -3.6, 1.45, 91, 0), fokus=(.8, 4, 1), blende=.007, licht=.9)
def strasse():
    kurve = lambda y: -1.0 - .012 * max(0, y - 2) ** 1.7; br = 1.75
    def h(x, y): d = abs(x - kurve(y)); return .20 * min(1, max(0, (d - br) / .35)) ** .7 + (.12 * fb(x * .6, y * .6) + .05 * fb(x * 3, y * 3, 2)) * min(1, max(0, d - br)) + .05 * max(0, d - 3)
    X, Y = np.sinh(np.linspace(-3, 3, 300)) / math.sinh(3) * 26, -4.2 + (np.exp(np.linspace(0, 3.6, 260)) - 1) / (math.exp(3.6) - 1) * 50; gitter(X, Y, lambda x, y: h(x, y) - (.05 if abs(x - kurve(y)) < br - .1 else 0), schnee())
    m = T.nass("glatteis", "asphalt_02", .35, 1.3, .35, (.36, .60), .25, .16); Q = np.linspace(-4.2, 40, 90); netz([(kurve(y) + s * (br + .1), y, .004) for y in Q for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)], m); W = stoff("pfosten", "#E9EAE8", .5, relief=.05); K_ = stoff("pfostenschwarz", "#141416", .5); O = leucht("reflektor", "#FFB23A", 7)
    for y in (1.2, 5.5, 10.5, 16, 22):
        for s in (1, -1): x = kurve(y) + s * (br + .32); kasten(x - .055, x + .055, y - .03, y + .03, 0, 1.0, W, .02); kasten(x - .057, x + .057, y - .032, y + .032, .74, .93, K_, .005); kasten(x - .022, x + .022, y - .036, y - .03, .77, .90, O, .004); haube(x - .06, x + .06, y - .035, y + .035, 1.0, .03, y)
    xs, ys = 1.22, 2.3; G = stoff("mastgrau", "#A9AEB2", .3, .9, relief=.06, fleck=.2); zyl(xs, ys, 0, 2.45, .03, G); sb = r.bildstoff("schild", B / "schild.png", .35, .12, lack=.3); dr = [(xs + .50 * math.cos(a), ys - .035, 1.98 + .50 * math.sin(a)) for a in (math.pi / 2, -math.pi / 6, -math.pi * 5 / 6)]; o = netz(dr, [(0, 2, 1)], sb); l = o.data.uv_layers.new(); uv = {0: (.5, 1 - 50 / 1060), 1: ((600 + 554) / 1200, 1 - 1010 / 1060), 2: ((600 - 554) / 1200, 1 - 1010 / 1060)}
    for q_ in o.data.loops: l.data[q_.index].uv = uv[q_.vertex_index]
    netz([(p[0], p[1] + .006, p[2]) for p in dr], [(0, 1, 2)], G); q = np.random.default_rng(6); r.himmel(hdri="snowy_forest_path_01", kraft=.30, dreh=20); r.lampe((-.5, -5.0, 1.0), (.2, 8, .3), .3, 420, "#FFF0D6"); r.lampe((-1.2, -5.0, 1.0), (-.6, 8, .3), .3, 420, "#FFF0D6")


@szene(c=(0, -1.02, 1.24, 89, 0), fokus=(0, -.05, 1.2), blende=.006, licht=.35)
def modelle():
    """zwei Glaszylinder mit Schnee: 30 cm gegen höchstens 15 cm"""
    H = stoff("tischholz2", tex="wood_table_001", skala=.9, hell=1.5, satt=.9, relief=.15, lack=.3); kasten(-1.6, 1.6, -1.1, .5, .94, .98, H, .012); G = klarglas("zylinder"); L = stoff("strich", "#1B2A44", .5, relief=0); W = schnee()
    for x, s in ((-.20, .30), (.20, .15)):
        dreh([(.092, .0), (.092, .40), (.094, .403), (.096, .40), (.096, -.004), (.001, -.004), (.001, .0)], x, 0, .985, G, 96); n = 60; T_ = np.linspace(0, math.tau, n, endpoint=False); o = lambda a, q: s + .010 * fb(math.cos(a) * q * 3 + x * 9, math.sin(a) * q * 3)
        r.loft([[(x + .0895 * math.cos(a), .0895 * math.sin(a), .987 + z) for a in T_] for z in np.linspace(0, s - .012, 12)] + [[(x + .0895 * q * math.cos(a), .0895 * q * math.sin(a), .987 + o(a, q)) for a in T_] for q in (.985, .9, .7, .45, .2, .01)], W, False)
        for c in range(0, 41, 5): zz = .985 + c / 100; w = .30 if c % 10 == 0 else .18; rohr([(x + .0975 * math.sin(a), -.0975 * math.cos(a), zz) for a in np.linspace(-w, w, 10)], .0011 if c % 10 else .0016, L, 6)
        for c in (10, 20, 30): r.schrift(str(c), x + .055, -.0835, .985 + c / 100 - .011, .022, L, (90, 0, 33), tief=.0005)
    flaeche([(-6, 2.2, -1), (6, 2.2, -1), (6, 2.2, 5), (-6, 2.2, 5)], stoff("putz", tex="painted_plaster_wall", skala=.5, hell=1.0, satt=.5)) if False else None
    R = stoff("rahmenholz", "#E8E6E0", .4, relief=.08, lack=.2); [kasten(x - .05, x + .05, 1.6, 1.72, .2, 3.4, R, .01) for x in (-1.15, 0, 1.15)]; [kasten(-1.2, 1.2, 1.585, 1.735, z - .05, z + .05, R, .01) for z in (.95, 2.3)]; haube(-1.1, 1.1, 1.72, 1.95, 1.0, .10, 4.); P = stoff("innenputz", "#CFC8BA", .9, relief=.1); kasten(-6, -1.2, 1.55, 1.8, -1, 5, P, 0); kasten(1.2, 6, 1.55, 1.8, -1, 5, P, 0); kasten(-1.2, 1.2, 1.55, 1.8, -1, .9, P, 0); kasten(-1.2, 1.2, 1.55, 1.8, 2.35, 5, P, 0)
    r.himmel(hdri="snowy_forest_path_01", kraft=.95, dreh=20); r.lampe((-1.2, -1.4, 2.4), (0, 0, 1.1), .8, 16, "#FFDDB0"); r.lampe((1.6, .8, 2.0), (0, 0, 1.2), .8, 14, "#CFE2FF")


if __name__ == "__main__":
    a = sys.argv; opt = lambda n, d: type(d)(a[a.index(n) + 1]) if n in a else d; Z = Path(a[1]); Z.mkdir(parents=True, exist_ok=True)
    for n in a[2].split(","):
        f, k = S[n]; r.neu(); f(); c = k["c"]; r.werte(opt("--proben", 48), k["licht"], faden=opt("--faden", 2)); fo = k["fokus"]; r.kamera(c, 1.0, max(.05, (fo[1] - c[1])), k["blende"], opt("--skala", .6)); r.sichtbar(lambda e: (e != "vorlage",) * 2); r.rendern(Z / f"{n}.png"); print("fertig", n, flush=True)
