"""Schnee-Video, Echt-Look: bewegliche Szenen (Platten mit Tiefe + Freisteller) für tools/realcomp.py. Bausteine aus real_schnee.py, Ablauf aus real_tankfilm.main.
    REAL=/tmp/claude-0/real /tmp/claude-0/bpyenv/bin/python tools/blender/real_schneefilm.py ZIEL szene[,szene] [--skala .8] [--proben 40] [--faden 1] [--nur fest_0,sack] [--bilder 0:12]"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import real_schnee as N  # noqa: E402
import real_tankfilm as TF  # noqa: E402
from real_schnee import B, LAND, TAL, T, bpy, dreh, fb, feld, flaeche, gitter, haube, kasten, klarglas, kugel, leucht, netz, r, rohr, schnee, stoff, zyl  # noqa: E402
TF.S.clear(); szene = TF.szene; g_ = lambda d, w: math.exp(-(d / w) ** 2)


def latte(x, y, null, b=.24, h=1.4, ab=0.0):
    """breiter Schneepegel; null = Höhe des Nullstrichs"""
    M = r.bildstoff("pegelg", B / "pegel_gross.png", .45, 0, relief=(90, .08), lack=.15); H = stoff("latte", "#D9A914", .5, relief=.2, fleck=.25, koernung=30); b /= 2; z = null + ab; kasten(x - b, x + b, y, y + .026, z, null + h, H, .003); flaeche([(x - b + .001, y - .0008, z), (x + b - .001, y - .0008, z), (x + b - .001, y - .0008, null + h), (x - b + .001, y - .0008, null + h)], M, uv=((0, ab / h), (1, ab / h), (1, 1), (0, 1))); haube(x - b - .006, x + b + .006, y - .008, y + .036, null + h, .045, 2.)


def wehe(x, y):
    """Schneewehe vor dem Panda: links hoch bis unters Kinn, läuft zum Pegel hin flach aus (Kamm bei y = KAMM(x))"""
    q = lambda u: (lambda w: w * w * (3 - 2 * w))(min(1, max(0, u))); h = .54 * q((x + 2.3) / 1.6) * (1 - .66 * q((x - .02) / .46)) * g_(max(0, x - .5), .8); k = kamm(x); d = y - k; return h * (math.exp(-(d / .52) ** 2) if d < 0 else math.exp(-(d / .30) ** 2) * .55 + .45 * math.exp(-(d / .9) ** 2)) + (.030 * fb(x * 3.5, y * 3.5, 7, 4) + .010 * fb(x * 11, y * 11, 2, 3)) * min(1, h * 3)


kamm = lambda x: -.36 + .05 * math.sin(x * 3.1 + .6)
grund = lambda x, y: .10 * fb(x * .35, y * .35) * min(1, abs(y) * .4 + .1) + .022 * fb(x * 2.1, y * 2.1, 3)
wall = lambda x, y: grund(x, y) + wehe(x, y)
PEGEL = (.36, -.16)


@szene(blicke=[(.06, -1.62, .90, 90, 0), (.04, -2.6, 1.12, 92, 0), (0, -3.75, 1.4, 94, 0)], rand=1.4, licht=.12, frei={"latte": ((.06, -1.62, .90, 90, 0), 1.0)})
def pegel(v=0):
    X = np.concatenate([np.linspace(-1.6, 1.4, 340), 1.4 + np.sinh(np.linspace(.05, 3.6, 110)) / math.sinh(3.6) * 44]); X = np.concatenate([-1.6 - np.sinh(np.linspace(3.6, .05, 110)) / math.sinh(3.6) * 44, X]); Y = np.concatenate([np.linspace(-4.4, -1.6, 110), np.linspace(-1.59, 1.2, 300), 1.2 + (np.exp(np.linspace(.03, 4.2, 150)) - 1) / (math.exp(4.2) - 1) * 60])
    gitter(X, Y, wall, schnee()); x, y = PEGEL
    with r.ebene("latte"): latte(x, y, wall(x, y) - .235, .19, ab=.222)
    r.himmel(**{**LAND, "dreh": TAL, "kraft": .95}); r.sonne(15, 78, 4.6, 2, "#FFE6CC")


@szene(blicke=[(0, -.62, 1.42, 47, 0)], rand=1.45, licht=.1, fest=2, fokus={"fest": (.86, .005)})
def zeitung(v=0):
    """v0 freigewischt, v1 dick verschneit (die Regie wischt mit der Hand von v1 nach v0)"""
    N.S["zeitung"][0]()
    if v: X, Y = np.linspace(-.27, .30, 190), np.linspace(-.74, .22, 300); gitter(X, Y, lambda x, y: .7665 + .026 + .016 * fb(x * 7, y * 7, 3) + .006 * fb(x * 30, y * 30, 9, 3) - .03 * max(0, abs((x - .015) / .285) - .9) * 10, schnee())


@szene(blicke=[(0, -.52, 1.575, 90, 0)], rand=1.45, licht=.35, fest=2, fokus={"fest": (.575, .005)})
def thermometer(v=0):
    """v0 mild und trocken, v1 eisig mit Schnee und Zapfen; die rote Säule zeichnet die Regie"""
    flaeche([(-3, .10, 0), (3, .10, 0), (3, .10, 4), (-3, .10, 4)], stoff("hauswand", tex="red_brick_03", skala=.75, hell=.8, satt=.7, relief=.6)); kasten(-.095, .095, .055, .098, 1.27, 1.83, stoff("thermoholz", "#4A3324", .5, relief=.3, fleck=.3, koernung=40, lack=.2), .010)
    flaeche([(-.080, .0535, 1.30), (.080, .0535, 1.30), (.080, .0535, 1.795), (-.080, .0535, 1.795)], r.bildstoff("thermo", B / "thermometer.png", .25, 0, lack=.7)); z = lambda g: 1.795 - (1080 - (g + 20) * 15.4) / 1300 * .495; R = leucht("saeule", "#D8121A", .8); zyl(0, .049, z(-24), z(-19), .0036, R); kugel(0, .049, z(-25.5), .011, R); zyl(0, .049, z(-24), z(41), .0062, klarglas("rohrglas"))
    if v:
        haube(-.11, .11, .035, .10, 1.83, .045, 2.); W = schnee(); q = np.random.default_rng(3); [kugel(q.uniform(-.09, .09), .052, 1.30 + abs(q.normal(0, .035)), q.uniform(.0010, .0032), W, 1, 8) for _ in range(260)]; [kugel(s * (.080 - abs(q.normal(0, .006))), .0525, q.uniform(1.29, 1.80), q.uniform(.0006, .0020), W, 1, 8) for s in (-1, 1) for _ in range(200)]
        for x, l in ((-.055, .16), (.035, .10), (-.012, .06), (.071, .075)): dreh([(.001, .0), (.012 * l / .16 + .003, -.02 * l / .16), (.007, -.4 * l), (.002, -.8 * l), (.0005, -l)], x, .06, 1.275, r.glas("eis", "#EAF4FF", .02), 20)
        r.himmel(hdri="snowy_hillside", kraft=1.7, dreh=120); r.lampe((-1.0, -1.2, 2.4), (0, .05, 1.55), .4, 9, "#C4DCFF")
    else: r.himmel(hdri="snowy_hillside", kraft=.9, dreh=120); r.lampe((-1.0, -1.2, 2.4), (0, .05, 1.55), .4, 24, "#FFC98A")


@szene(blicke=[(0, -9.0, 4.3, 87, 0)], rand=1.45, licht=.0, fest=2)
def berge(v=0):
    """v0 ganz ohne Schnee, v1 oben weiß; die Regie lässt die Schneegrenze herunterwandern"""
    N.S["berge"][0]()
    if v: return
    w = r.M["schnee"]; [o.data.materials.clear() or o.data.materials.append(r.M["hang"]) for o in bpy.data.objects if o.type == "MESH" and len(o.data.materials) and o.data.materials[0] == w]; [setattr(o, "data", D) for D in [next(o.data for o in bpy.data.objects if o.type == "MESH" and len(o.data.materials) and o.data.materials[0] == r.M["nadel"])] for o in bpy.data.objects if o.type == "MESH" and len(o.data.materials) and o.data.materials[0] == r.M["nadelweiss"]]


@szene(blicke=[(0, -3.3, 1.5, 94.5, 0)], rand=1.4, licht=.25)
def tal(v=0):
    """unten im Tal: nasse Straße, grüne Wiese, Häuser, oben auf den Hügeln liegt Schnee"""
    G = stoff("wiese", tex="aerial_grass_rock", skala=.6, hell=1.25, satt=.9, relief=.6, ton="#86B06C", tonf=.6); X = np.sinh(np.linspace(-3.4, 3.4, 260)) / math.sinh(3.4) * 60; Y = -4 + (np.exp(np.linspace(0, 4, 220)) - 1) / (math.exp(4) - 1) * 75; br = lambda y: 1.9 + .0 * y; mi = lambda y: -.25 + .010 * max(0, y) ** 1.55
    gitter(X, Y, lambda x, y: (.10 * fb(x * .5, y * .5, 2) + .035 * fb(x * 4, y * 4, 4)) * min(1, max(0, abs(x - mi(y)) - br(y))) + min(.10, max(0, abs(x - mi(y)) - br(y)) * .4) + .0016 * max(0, y - 14) ** 2 - (.06 if abs(x - mi(y)) < br(y) - .05 else 0), G)
    Q = np.linspace(-4, 60, 120); netz([(mi(y) + s * (br(y) + .1), y, .004 + .0016 * max(0, y - 14) ** 2) for y in Q for s in (-1, 1)], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(Q) - 1)], T.nass("talstrasse", "asphalt_02", .35, 1.2, .5, (.42, .58), .35, .22)); q = np.random.default_rng(7)
    HM = [stoff(f"haus{i}", c, .8, relief=.25, fleck=.25, koernung=20) for i, c in enumerate(("#E7E0D2", "#D8CDB8", "#F0EDE6"))]; DR = stoff("ziegel", "#6E3527", .7, relief=.5, fleck=.4, koernung=25); FE = leucht("fensterlicht", "#FFCF86", 3.2); FR = stoff("fensterrahmen", "#ECEBE6", .5); HO = stoff("tuer", "#4A3324", .6, relief=.3)
    for i, (x, y, b, t, h, w) in enumerate(((-7.6, 15, 3.0, 3.6, 3.4, -8), (8.8, 19, 3.4, 4.0, 3.6, 10), (-14.5, 25, 3.2, 4.2, 3.5, -14), (17.0, 31, 3.6, 4.0, 3.4, 14), (-9.4, 36, 3.2, 3.8, 3.6, 4))):
        z0 = .0016 * max(0, y - 14) ** 2 - .2; a = set(bpy.data.objects); kasten(-b, b, -t, t, z0, z0 + h, HM[i % 3], .02); netz([(-b * 1.12, -t * 1.1, z0 + h), (b * 1.12, -t * 1.1, z0 + h), (b * 1.12, t * 1.1, z0 + h), (-b * 1.12, t * 1.1, z0 + h), (-b * 1.12, 0, z0 + h + t * .8), (b * 1.12, 0, z0 + h + t * .8)], [(0, 1, 5, 4), (3, 4, 5, 2), (0, 4, 3), (1, 2, 5)], DR)
        for fx in (-.62, .0, .62): kasten(fx * b - .55, fx * b + .55, -t - .05, -t - .01, z0 + 1.15, z0 + 2.45, FR, .02); kasten(fx * b - .47, fx * b - .03, -t - .07, -t - .04, z0 + 1.23, z0 + 2.37, FE, 0); kasten(fx * b + .03, fx * b + .47, -t - .07, -t - .04, z0 + 1.23, z0 + 2.37, FE, 0)
        e = bpy.data.objects.new(f"h{i}", None); bpy.context.scene.collection.objects.link(e); [setattr(o, "parent", e) for o in bpy.data.objects if o not in a and o is not e]; e.location = (x, y, 0); e.rotation_euler = (0, 0, math.radians(w))
    P = [(s * q.uniform(7 + (y - 20) * .16, 32), y, .0016 * max(0, y - 14) ** 2 - .1)[:2] for y in np.linspace(22, 48, 34) for s in (-1, 1)]; N.tannen(P, .9, 1.6); H = stoff("zaunholz", "#6B5540", .8, relief=.5, fleck=.4, koernung=30)
    for y in np.arange(1.5, 26, 2.2): x = mi(y) + br(y) + .55; kasten(x - .05, x + .05, y - .05, y + .05, 0, 1.05, H, .01)
    for z in (.45, .85): [kasten(mi(y) + br(y) + .52, mi(y) + br(y) + .56, y, y + 2.22, z - .05, z + .05, H, .005) for y in np.arange(1.5, 24, 2.2)]
    r.himmel(hdri="snowy_hillside", kraft=1.7, dreh=TAL); r.sonne(35, 40, 1.0, 14, "#E6EEFF")


@szene(blicke=[(0, -3.4, 1.35, 97, 0)], rand=1.4, licht=.0, frei={"sack": ((0, -3.4, 1.35, 97, 0), 1.0)}, folge={"sack": 24})
def windsack(v=0):
    """der Sack flattert in 24 Bildern einmal durch (Schleife)"""
    feld(huegel=.35); G = stoff("mastgrau", "#A9AEB2", .3, .9, relief=.06, fleck=.2); zyl(-.35, .9, -.5, 3.05, .032, G); haube(-.42, -.28, .84, .96, 3.05, .03); RO, WE = stoff("sackrot", "#C8231B", .7, relief=.25, koernung=120, fleck=.12), stoff("sackweiss", "#E9E7E0", .7, relief=.25, koernung=120, fleck=.12)
    for j in range(24):
        p = math.tau * j / 24
        with r.ebene(f"sack.{j}"):
            rohr([(-.35 + .036 * math.cos(a), .9 + .30 * math.sin(a), 2.72 + .30 * math.cos(a)) for a in np.linspace(0, math.tau, 40)], .010, G)
            for s in range(5):
                ri = []
                for k in range(9): u = (s + k / 8) / 5; R = .30 * (1 - .55 * u); cx, cz = -.33 + 1.75 * u - .05 * u * math.sin(p), 2.72 - .10 * u + .10 * math.sin(u * 8 - p) * u + .03 * math.sin(u * 15 - 2 * p) * u; ri.append([(cx + .02 * math.sin(3 * a + u * 14 - p), .9 + R * math.sin(a) + .09 * math.sin(u * 9 - p + 1) * u, cz + R * math.cos(a) * (1 + .07 * math.sin(4 * a + u * 18 - 2 * p))) for a in np.linspace(0, math.tau, 48, endpoint=False)])
                r.loft(ri, WE if s % 2 else RO, False)
    r.himmel(hdri="snowy_hillside", kraft=1.5, dreh=TAL + 14); r.sonne(18, 70, 1.6, 3, "#FFE3C0")


@szene(blicke=[(0, -3.0, 1.25, 94, 0)], rand=1.4, licht=.75, frei={"rakete": ((0, -3.0, 1.25, 94, 0), 1.6)})
def rakete(v=0):
    """Rakete in der Flasche als Freisteller: die Regie kippt sie in der Böe (3-fach vergrößert, damit sie neben dem Panda wirkt)"""
    feld(um=(.52, 0, .3)); a = set(bpy.data.objects); g = klarglas("flasche", "#5FA070")
    with r.ebene("rakete"):
        k = 2.5; dreh([(q * k, z * k) for q, z in [(.001, 0), (.036, 0), (.038, .01), (.038, .16), (.030, .20), (.014, .245), (.0135, .29), (.016, .292), (.016, .305), (.012, .305), (.0115, .245), (.027, .198), (.0345, .158), (.0345, .012), (.001, .008)]], .52, 0, -.06, g, 48); X = lambda x: .52 + x * k; Z = lambda z: z * k - .06
        zyl(X(.006), 0, Z(.03), Z(.62), .0035 * k, stoff("stab", "#B98B57", .7, relief=.3)); zyl(X(.022), 0, Z(.50), Z(.70), .018 * k, stoff("rakrot", "#B8161B", .45, lack=.4)); zyl(X(.022), 0, Z(.565), Z(.60), .0184 * k, stoff("rakgold", "#D9A93A", .3, .8)); dreh([(.021 * k, .70 * k), (.001, .76 * k)], X(.022), 0, -.06, stoff("rakblau", "#173B7A", .4, lack=.4), 32); rohr([(X(.022), 0, Z(.50)), (X(.030), -.01, Z(.475)), (X(.046), -.01, Z(.455)), (X(.058), -.005, Z(.462))], .0016 * k, stoff("lunte", "#3F8F4F", .8), 8)
    r.himmel(hdri="snowy_hillside", kraft=.22, dreh=TAL); r.lampe((-2.4, -2.4, 3.4), (.2, 0, .6), .8, 110, "#FFCF95"); r.lampe((3.2, 1.8, 2.6), (.5, 0, 1), .6, 60, "#A9C8FF"); q = np.random.default_rng(8)
    for _ in range(60): x, y = q.uniform(-18, 18), q.uniform(28, 50); kugel(x, y, q.uniform(.4, 2.6), .08, leucht("dorflicht", "#FFC36B", 30), 1, 8)


@szene(blicke=[(-.2, -3.3, 1.5, 94.5, 0)], rand=1.45, licht=.9, frei={"schild": ((-.2, -3.3, 1.5, 94.5, 0), 1.3), "pfosten": ((-.2, -3.3, 1.5, 94.5, 0), 1.3)})
def strasse(v=0):
    """Schild und vorderer Leitpfosten als Freisteller: bleiben bei der Fahrt scharf"""
    N.S["strasse"][0]()
    for o in bpy.data.objects:
        if o.type != "MESH": continue
        n = {m.name for m in o.data.materials if m}; P = [o.matrix_world @ N.Vector(c) for c in o.bound_box]; y = sum(p.y for p in P) / 8; x = sum(p.x for p in P) / 8
        if n & {"schild", "mastgrau"}: o["ebene"] = "schild"
        elif abs(y - 1.2) < .12 and x > 0 and max(p.z for p in P) < 1.2 and max(p.x for p in P) - min(p.x for p in P) < .3: o["ebene"] = "pfosten"


HOEHEN = (.10, .14, .18, .22, .26, .30)
@szene(blicke=[(-.22, -3.2, 1.5, 94.5, 0)], rand=1.55, licht=-.1, fest=6)
def schwanken(v=0):
    """Pegel, an dem der Schnee steigt und sinkt: Platte v = Höhe HOEHEN[v]"""
    h = HOEHEN[v] - .15; X = np.concatenate([-1.2 - np.sinh(np.linspace(3.6, .05, 100)) / math.sinh(3.6) * 44, np.linspace(-1.2, 1.6, 240), 1.6 + np.sinh(np.linspace(.05, 3.6, 100)) / math.sinh(3.6) * 44]); Y = -4 + (np.exp(np.linspace(0, 4.2, 330)) - 1) / (math.exp(4.2) - 1) * 60
    gitter(X, Y, lambda x, y: .09 * fb(x * .35, y * .35) * min(1, math.hypot(x - .5, y - .3)) + .020 * fb(x * 2.1, y * 2.1, 3) + (h + .05) * g_(math.hypot(x - .5, y - .3), .75) + .02 * g_(math.hypot(x - .5, y - .3), .22), schnee()); latte(.5, .3, -.075); r.himmel(**{**LAND, "dreh": 40, "kraft": 1.7}); r.sonne(12, -60, 2.2, 3, "#CFE0FF")


FUELL = {"links": (-.215, .30, 24), "rechts": (.215, .15, 14)}
@szene(blicke=[(0, -1.02, 1.24, 89, 0)], rand=1.4, licht=.35, fokus={"fest": (1.0, .005), "links": (.97, .005), "rechts": (.97, .005)}, frei={k: ((0, -1.02, 1.24, 89, 0), 1.0) for k in FUELL}, folge={k: q[2] for k, q in FUELL.items()})
def modelle(v=0):
    """zwei Glaszylinder füllen sich: Bild j = Anteil j/(n-1); Fenster ohne Mittelpfosten, dahinter schaut der Panda herein"""
    H = stoff("tischholz2", tex="wood_table_001", skala=.9, hell=1.5, satt=.9, relief=.15, lack=.3); kasten(-1.6, 1.6, -1.1, .5, .94, .98, H, .012); G = klarglas("zylinder"); L = stoff("strich", "#1B2A44", .5, relief=0); W = schnee()
    for name, (x, s_, n_) in FUELL.items():
        for j in range(n_):
            s = .004 + (s_ - .004) * j / (n_ - 1)
            with r.ebene(f"{name}.{j}"):
                dreh([(.092, .0), (.092, .40), (.094, .403), (.096, .40), (.096, -.004), (.001, -.004), (.001, .0)], x, 0, .985, G, 96); n = 60; T_ = np.linspace(0, math.tau, n, endpoint=False); o = lambda a, q: s + .010 * min(1, s * 20) * fb(math.cos(a) * q * 3 + x * 9 + s * 4, math.sin(a) * q * 3) + .012 * min(1, s * 20) * (1 - q * q) * (1 if j < n_ - 1 else .3)
                r.loft([[(x + .0895 * math.cos(a), .0895 * math.sin(a), .987 + z) for a in T_] for z in np.linspace(0, max(.001, s - .012), 12)] + [[(x + .0895 * q * math.cos(a), .0895 * q * math.sin(a), .987 + o(a, q)) for a in T_] for q in (.985, .9, .7, .45, .2, .01)], W, False)
                for c in range(0, 41, 5): zz = .985 + c / 100; w = .30 if c % 10 == 0 else .18; rohr([(x + .0975 * math.sin(a), -.0975 * math.cos(a), zz) for a in np.linspace(-w, w, 10)], .0011 if c % 10 else .0016, L, 6)
                for c in (10, 20, 30): r.schrift(str(c), x, -.0985, .985 + c / 100 + .006, .034, L, (90, 0, 0), tief=.0005)
    R = stoff("rahmenholz", "#E8E6E0", .4, relief=.08, lack=.2); [kasten(x - .05, x + .05, 1.6, 1.72, .2, 3.4, R, .01) for x in (-1.15, 1.15)]; [kasten(-1.2, 1.2, 1.585, 1.735, z - .05, z + .05, R, .01) for z in (.95, 2.3)]; haube(-1.1, 1.1, 1.72, 1.95, 1.0, .07, 4.); P = stoff("innenputz", "#CFC8BA", .9, relief=.1); kasten(-6, -1.2, 1.55, 1.8, -1, 5, P, 0); kasten(1.2, 6, 1.55, 1.8, -1, 5, P, 0); kasten(-1.2, 1.2, 1.55, 1.8, -1, .9, P, 0); kasten(-1.2, 1.2, 1.55, 1.8, 2.35, 5, P, 0)
    r.himmel(hdri="snowy_forest_path_01", kraft=.95, dreh=20); r.lampe((-1.2, -1.4, 2.4), (0, 0, 1.1), .8, 16, "#FFDDB0"); r.lampe((1.6, .8, 2.0), (0, 0, 1.2), .8, 14, "#CFE2FF")


@szene(blicke=[(0, -2, 0, 90, 0)], rand=1.0, licht=.75, frei={"kappe": ((0, -2, 0, 90, 0), 1.0), "klumpen": ((0, -2, 0, 90, 0), 1.0)}, folge={"klumpen": 6})
def haufen(v=0):
    """Schneeladung für den Pandakopf und lose Brocken (nur Freisteller, liegen in Remotion am Kopf)"""
    n, m = 150, 60; P = []; q = np.random.default_rng(2)
    for j in range(m + 1):
        for i in range(n):
            a, e = math.tau * i / n, (j / m) * 1.78; ca, sa, ce, se = math.cos(a), math.sin(a), math.cos(e), math.sin(e); k = 1 + .15 * fb(ca * se * 2.3, sa * se * 2.3, ce * 2.3 + 4, 5) + .03 * fb(ca * se * 11, sa * se * 11, ce * 11, 3); z = .235 * ce * k; z = z - (.10 * max(0, ca ** 2 * se - .35) + .035 * fb(ca * 3, sa * 3, 2.) * se if e > 1.0 else 0) * min(1, max(0, (e - 1.0) / .5)); P.append((.42 * ca * se * k, .30 * sa * se * k, z))
    with r.ebene("kappe"): netz(P, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)][::1], schnee(), glatt=True)
    for b in range(6):
        with r.ebene(f"klumpen.{b}"):
            o = kugel(0, 0, 0, .2, schnee(), 1, 64)
            for w in o.data.vertices: c = w.co.normalized(); w.co = c * .2 * (1 + .38 * fb(c.x * 1.7 + b * 5, c.y * 1.7, c.z * 1.7, 5) + .018 * fb(c.x * 7 + b, c.y * 7, c.z * 7, 3))
    r.himmel(**{**LAND, "dreh": TAL}); r.sonne(40, -30, 2.2, 6, "#FFE9CF")


if __name__ == "__main__": TF.main()
