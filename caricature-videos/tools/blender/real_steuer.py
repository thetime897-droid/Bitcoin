"""Steuer-Video (Aktienverluste, Karlsruhe), Echt-Look: Standbilder fürs Storyboard. Aufruf wie real_burger.py"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import real as r  # noqa: E402
import real_burger as b  # noqa: E402
from weiss import buehne  # noqa: E402
import real_schnee as sn  # noqa: E402
import real_tank as T  # noqa: E402
import bpy  # noqa: E402
stoff, kasten, zyl, rohr, kugel, dreh, netz, flaeche, leucht, modell, kop, TAU, fb = r.stoff, r.kasten, r.zyl, r.rohr, r.kugel, r.dreh, r.netz, r.flaeche, r.leucht, T.modell, b.kop, math.tau, b.fb
B = r.REAL / "bild_steuer"; S = {}


def szene(**k):
    def d(f): S[f.__name__] = (f, k); return f
    return d


ME = lambda: stoff("messing", "#E2B566", .24, 1.0, relief=.05, fleck=.15); ST = lambda: stoff("stahl", "#8E9296", .32, 1.0, relief=.08, fleck=.2, koernung=60)
def bild(n, rau=.5, **k): return r.bildstoff("b_" + n, B / f"{n}.png", rau, 0, **k)
def tafel(n, x, y, z, w, h, mat=None): kasten(x - w / 2 - .004, x + w / 2 + .004, y, y + .006, z - h / 2 - .004, z + h / 2 + .004, mat or ST(), .001); flaeche([(x - w / 2, y - .0006, z - h / 2), (x + w / 2, y - .0006, z - h / 2), (x + w / 2, y - .0006, z + h / 2), (x - w / 2, y - .0006, z + h / 2)], bild(n, .45, lack=.3))


def blatt(n, x, y, z, w, h, dr=0, welle=.004, roll=0.):
    """Papier auf dem Tisch, leicht gewellt; roll hebt das hintere Ende"""
    p, q = 40, 60; V = [((u - .5) * w, (v - .5) * h, .0008 + welle * (.5 + .5 * math.sin(u * 3 + v * 5)) * abs(u - .5) * 2 + roll * max(0, v - .8) ** 2 * 25) for j in range(q + 1) for i in range(p + 1) for u, v in [(i / p, j / q)]]; o = netz(V, [(j * (p + 1) + i, j * (p + 1) + i + 1, (j + 1) * (p + 1) + i + 1, (j + 1) * (p + 1) + i) for j in range(q) for i in range(p)], bild(n, .7, relief=(500, .08), durch=.1), glatt=True); l = o.data.uv_layers.new()
    for s in o.data.loops: i = s.vertex_index; l.data[s.index].uv = ((i % (p + 1)) / p, (i // (p + 1)) / q)
    o.location = (x, y, z); o.rotation_euler[2] = math.radians(dr); return o


def glas_topf(x, y, z=0., R=.055, H=.15, schildname=None, muenzen=0, M=None, liegt=False, saat=1, deckel=True, sch=(.082, .051), quer=False):
    """Einmachglas mit Schild und Münzen"""
    alt = set(bpy.data.objects); dreh([(.001, .004), (R * .92, .004), (R, .012), (R, H * .80), (R * .80, H * .92), (R * .80, H), (R * .84, H), (R * .84, H * .93), (R * 1.05, H * .81), (R * 1.05, .008), (R * .95, 0), (.001, 0)], 0, 0, 0, sn.klarglas("topfglas"), 96)
    if deckel: dreh([(.001, H + .012), (R * .86, H + .012), (R * .90, H + .008), (R * .90, H - .010), (R * .86, H - .010), (R * .86, H + .002), (.001, H + .002)], 0, 0, 0, ME(), 72)
    if schildname:
        n = 24; w, h = sch; V = [((R * 1.06) * math.sin(a), -(R * 1.06) * math.cos(a), H * .42 + s * h / 2) for s in (-1, 1) for a in np.linspace(-w / 2 / R, w / 2 / R, n + 1)]
        if quer: V = [((R * 1.06) * math.sin(a), -(R * 1.06) * math.cos(a), H * .40 + (u - .5) * w) for s in (-1, 1) for u in np.linspace(0, 1, n + 1) for a in (-s * h / 2 / R - .25,)]
        o = netz(V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], bild(schildname, .6), glatt=True); l = o.data.uv_layers.new()
        for s in o.data.loops: i = s.vertex_index; l.data[s.index].uv = ((i % (n + 1)) / n, i // (n + 1))
    e = r.verschmelz([o for o in bpy.data.objects if o not in alt], (x, y, z)); q = np.random.default_rng(saat)
    for i in range(muenzen): a, d = q.uniform(0, TAU), (R - .014) * q.random() ** .5; o = kop(M, (x + d * math.cos(a), y + d * math.sin(a), z + .008 + i * .0150 * (.050 / R) ** 2 / 5.2), q.uniform(0, TAU)); o.rotation_euler[0], o.rotation_euler[1] = q.normal(0, .22, 2)
    return e


def stempel(x, y, z, neig=(0, 0, 0)):
    alt = set(bpy.data.objects); H = stoff("stempelholz", tex="oak_veneer_01", skala=6, hell=.62, satt=1.2, relief=.1, lack=.6); kasten(-.062, .062, -.032, .032, .006, .024, H, .004); kasten(-.060, .060, -.030, .030, 0, .006, stoff("stempelgummi", "#8E0F16", .6, relief=.1), .001); dreh([(.016, .022), (.013, .034), (.012, .050), (.020, .070), (.025, .092), (.021, .112), (.010, .120), (.001, .121)], 0, 0, 0, H, 64); return r.verschmelz([o for o in bpy.data.objects if o not in alt], (x, y, z), neig)




@szene(c=(0, -.50, .40, 60, 0), blende=.0030, fokus=(0, -.10, .0), vorn=.72)
def hook(): buehne(pult=.17); kasten(-.21, .21, -.215, .100, 0, .0035, stoff("unterlage", "#1E2430", .55, relief=.2, koernung=300, fleck=.05), .0015); blatt("abrechnung", 0, -.055, .0036, .328, .246, -2); stempel(.110, .035, .085, (-16, 20, -24))


@szene(c=(0, -.44, .36, 60, 0), blende=.0030, fokus=(0, -.10, .0), vorn=.66)
def hook0(): buehne(pult=.17); kasten(-.21, .21, -.215, .100, 0, .0035, stoff("unterlage", "#1E2430", .55, relief=.2, koernung=300, fleck=.05), .0015); blatt("abrechnung_leer", 0, -.055, .0036, .328, .246, -2); stempel(.112, .010, .108, (-12, 16, -18))


@szene(c=(0, -.44, .36, 60, 0), blende=.0030, fokus=(0, -.10, .0), vorn=.66)
def hook1(): buehne(pult=.17); kasten(-.21, .21, -.215, .100, 0, .0035, stoff("unterlage", "#1E2430", .55, relief=.2, koernung=300, fleck=.05), .0015); blatt("abrechnung_leer", 0, -.055, .0036, .328, .246, -2); stempel(.0, -.090, .002, (0, 0, 4))


@szene(c=(0, -.80, .33, 82, 0), blende=.0032, fokus=(.05, -.12, .12), vorn=.92)
def gesetz():
    buehne(pult=.22); P = stoff("papierkante", "#E9DFC6", .8, relief=.5, koernung=400, fleck=.15); L = stoff("leder", "#7A1620", .45, relief=.3, koernung=120, fleck=.12, lack=.15); alt = set(bpy.data.objects)
    kasten(-.150, .150, -.105, .105, .005, .068, P, .002); kasten(-.156, .156, -.112, .110, 0, .005, L, .002); kasten(-.156, .156, -.112, .110, .068, .073, L, .002); kasten(-.156, .156, -.116, -.110, 0, .073, L, .003); flaeche([(-.154, -.1166, .003), (.154, -.1166, .003), (.154, -.1166, .070), (-.154, -.1166, .070)], bild("ruecken", .45)); r.verschmelz([o for o in bpy.data.objects if o not in alt], (.055, -.06, 0), (0, 0, 7), 1.0)
    r.schrift("§", .065, -.06, .190, .27, ME(), (90, 0, 9), tief=.016)


@szene(c=(0, -.60, .22, 82, 0), blende=.0030, fokus=(0, -.12, .05), vorn=.83)
def verlust():
    buehne(pult=.25, vorne=-.32); M = b.muenze_(); e = glas_topf(-.115, .0, .058, schildname="minus", deckel=False, H=.19, sch=(.110, .068), quer=True); e.rotation_euler = (math.radians(8), math.radians(96), math.radians(-14)); q = np.random.default_rng(3)
    for i in range(70): t = q.random() ** 1.3; x = .05 + .10 * t + q.normal(0, .035); y = -.03 - .26 * t + q.normal(0, .035); o = kop(M, (x, y, .0003 + .0022 * (i % 3) * (1 - t)), q.uniform(0, TAU)); o.rotation_euler[0] = q.normal(0, .06)
    for i in range(9): o = kop(M, (.10 + q.uniform(-.08, .10), -.34 - q.uniform(0, .05), -.02 - .022 * i), 0); o.rotation_euler = q.uniform(-1.5, 1.5, 3)
    [setattr(kop(M, (.0 + .012 * i, -.012 - .006 * i, .012 + .004 * (i % 3)), i), "rotation_euler", (.5 * (i % 3), .4, i)) for i in range(7)]


@szene(c=(0, -.84, .30, 86, 0), blende=.0030, fokus=(0, -.05, .22))
def waage():
    buehne(pult=.16); G = ME(); dreh([(.001, .035), (.03, .034), (.06, .022), (.095, .014), (.10, 0), (.001, 0)], 0, 0, 0, G, 80); dreh([(.012, .03), (.009, .10), (.014, .12), (.008, .15), (.008, .40), (.016, .415), (.010, .43), (.013, .445), (.001, .455)], 0, 0, 0, G, 48); rohr([(x, 0, .405 + .018 * math.cos(x / .20 * math.pi / 2)) for x in np.linspace(-.205, .205, 30)], .0065, G, 16); tafel("null", 0, -.022, .30, .105, .060, G); M = b.muenze_()
    for s in (-1, 1):
        X = s * .200; kugel(X, 0, .405, .010, G, 1, 24); [rohr([(X, 0, .40), (X + .082 * math.cos(a), .082 * math.sin(a), .150)], .0010, G, 6, False) for a in (math.pi / 6, math.pi * 5 / 6, math.pi * 1.5 + .5)]; dreh([(.001, .128), (.05, .130), (.078, .142), (.088, .152), (.090, .150), (.080, .138), (.05, .125), (.001, .123)], X, 0, 0, G, 72)
        if s > 0: [b.stapel(M, n, X + dx, dy, .130, i) for i, (n, dx, dy) in enumerate(((14, -.026, .02), (18, .004, .030), (13, .030, .012)))]
        else: EI = stoff("eisen", "#3A3C40", .45, .9, relief=.3, fleck=.3, koernung=60); dreh([(.001, 0), (.040, 0), (.042, .004), (.040, .042), (.030, .048), (.010, .050), (.009, .058), (.015, .064), (.012, .072), (.001, .074)], X, .012, .130, EI, 56)
        tafel(("minus", None, "plus")[s + 1], X, -.060, .078, .135, .084, G)
    


@szene(c=(0, -.72, .24, 86, 0), blende=.0030, fokus=(0, -.06, .12), vorn=.80)
def sperre():
    buehne(pult=.16); M = b.muenze_(); glas_topf(-.145, .0, 0, .072, .20, "minus", 0, M, sch=(.112, .070)); glas_topf(.145, .0, 0, .072, .20, "plus", 90, M, sch=(.112, .070)); D = ST(); [zyl(x, -.02, 0, .205, .0048, D) for x in np.linspace(-.054, .054, 6)]; [rohr([(-.060, -.02, z), (.060, -.02, z)], .0062, D, 12, False) for z in (.015, .108, .200)]; [kasten(x - .008, x + .008, -.030, -.010, 0, .218, D, .002) for x in (-.064, .064)]
    a = math.pi; e = r.verschmelz([kasten(-.036, .036, -.014, .014, -.052, .0, stoff("schlossmessing", "#C99A3C", .28, 1.0, relief=.1, fleck=.2), .006), rohr([(-.022, 0, -.004), (-.022, 0, .022), (-.012, 0, .040), (.012, 0, .040), (.022, 0, .022), (.022, 0, -.004)], .0055, D, 16), zyl(0, -.0145, -.036, -.018, .004, stoff("loch", "#050505", .9, relief=0))], (.0, -.050, .098), (0, 0, 0), .95)
    


@szene(c=(0, -.56, .50, 50, 0), blende=.0030, fokus=(0, -.05, .0))
def bon(): buehne(pult=.60); kasten(-.178, .178, -.305, .185, 0, .0035, stoff("unterlage", "#1E2430", .55, relief=.2, koernung=300, fleck=.05), .0015); blatt("bon", 0, -.060, .0036, .270, .450, 3, .006, .02); M = b.muenze_(); [kop(M, (x, y, .0003), i) for i, (x, y) in enumerate(((-.205, -.18), (.210, -.10), (-.200, .05), (-.206, .025), (.205, .10)))]


@szene(c=(0, -3.5, 1.10, 90, 0), blende=.005, fokus=(0, 0, 1.3))
def gericht():
    """Gravur im Stein: Wortlaut Art. 3 Abs. 1 GG; die Steintafel steht frei auf der Bühne"""
    buehne(richtung=-58, hoehe=48); m = stoff("sandstein", tex="marble_01", skala=.55, hell=1.75, satt=.35, relief=.12, ton="#FFF6E6", tonf=.6); n = m.copy(); r.M["gravur"] = n; k = r.K(n); u = k.n("TexCoord"); i, j = (k.n("TexImage", extension="EXTEND") for _ in range(2)); i.image = bpy.data.images.load(str(B / "wand.png")); j.image = bpy.data.images.load(str(B / "wand_maske.png")); i.image.colorspace_settings.name = j.image.colorspace_settings.name = "Non-Color"; k.v(u.outputs["UV"], i.inputs[0]); k.v(u.outputs["UV"], j.inputs[0]); f = k.b.inputs["Base Color"].links[0].from_socket; k.v(k.mix(j.outputs[0], (.055, .035, .018), f), k.b.inputs["Base Color"]); bp = k.n("Bump", _Strength=1.0, _Distance=.03); k.v(i.outputs[0], bp.inputs["Height"]); k.v(bp.outputs[0], k.b.inputs["Normal"])
    flaeche([(-.90, -.012, .74), (.90, -.012, .74), (.90, -.012, 1.97), (-.90, -.012, 1.97)], n); kasten(-1.0, 1.0, -.010, .28, .14, 2.10, m, .02); kasten(-1.10, 1.10, -.10, .36, 0, .14, m, .015); kasten(-1.06, 1.06, -.05, .32, 2.10, 2.20, m, .015)


def schranken(links, rechts, schild="fonds"):
    """zwei Schranken auf der Bühne: Aktien links, Aktienfonds rechts; Winkel 0 = zu, 78 = offen"""
    buehne(1.6, kachel=.9); G, RO, WE = stoff("schrankenkasten", "#2A2E37", .4, .2, relief=.05, fleck=.15), stoff("schrankenrot", "#C1121F", .4, relief=.04, lack=.3), stoff("schrankenweiss", "#F0F0EC", .4, relief=.04, lack=.3)
    for s, w in ((-1, links), (1, rechts)):
        x0 = s * 2.45; kasten(x0 - .16, x0 + .16, -.14, .14, 0, 1.05, G, .02); kasten(x0 - .17, x0 + .17, -.15, .15, 1.05, 1.12, RO, .01); t = []
        for i in range(7): t.append(kasten(-s * (.12 + i * .31) - .155, -s * (.12 + i * .31) + .155, -.02, .02, -.055, .055, RO if i % 2 == 0 else WE, .004))
        z = zyl(-s * 2.20, 0, -.05, .05, .02, RO); a = w; e = r.verschmelz(t + [z], (x0, -.18, .92), (0, s * a, 0)); LA = leucht("rot_an" if w < 40 else "gruen_an", "#F01208" if w < 40 else "#0FBF4B", 1.1); kugel(x0, -.17, 1.25, .095, LA, 1, 24)
        xs = s * 1.24; tafel(("aktien", None, schild)[s + 1], xs, 1.4, 2.78, 2.02, .673)
    [zyl(x, 1.45, 0, 3.05, .05, ST()) for x in (-2.35, 0, 2.35)]; rohr([(-2.35, 1.45, 3.05), (2.35, 1.45, 3.05)], .05, ST(), 16, False)


SK = dict(c=(0, -7.2, 1.75, 90, 0), blende=.010, fokus=(0, 0, 1.3))
@szene(**SK)
def spur_mix(): schranken(0, 78)


@szene(**SK)
def spur_auf(): schranken(78, 78)


@szene(**SK)
def spur_zu(): schranken(0, 0, "etf")


@szene(c=(0, -1.05, 1.57, 90, 0), blende=.004, fokus=(.06, 0, 1.5))
def kalender():
    buehne(.45, z=1.17); P = stoff("papierkante", "#EDE6D6", .8, relief=.5, koernung=400, fleck=.15); x = .10; kasten(x - .17, x + .17, -.045, .018, 1.36, 1.80, P, .002); kasten(x - .185, x + .185, -.02, .02, 1.33, 1.86, stoff("brett", tex="oak_veneer_01", skala=3, hell=.7, relief=.15, lack=.3), .004); flaeche([(x - .168, -.0462, 1.362), (x + .168, -.0462, 1.362), (x + .168, -.0462, 1.782), (x - .168, -.0462, 1.782)], bild("kalender", .7)); [kasten(x + d - .012, x + d + .012, -.06, .10, 1.17, 1.35, ST(), .003) for d in (-.13, .13)]; [zyl(x + d, -.047, 1.802, 1.812, .006, ME()) for d in (-.1, .1)]
    n = 24; V = [(x - .168 + .336 * u, -.050 - .11 * v ** 1.6 - .012 * math.sin(u * 3) * v, 1.782 - .14 * (1 - v) * 0 - .40 * (v - .30 * v ** 2)) for v in np.linspace(0, .62, n) for u in np.linspace(0, .42, n)]; None
    D = ST(); [rohr([(x + .030 * math.cos(t) + dx, -.075 + .010 * math.sin(t), z + .018 * math.sin(t)) for t in np.linspace(0, TAU, 24)], .0045, D, 10) for dx, z in [(-.18 + i * .046, 1.335 + .012 * math.cos(i * 1.1)) for i in range(1, 8)]]; kasten(x - .042, x + .042, -.115, -.080, 1.230, 1.295, stoff("schlossmessing", "#C99A3C", .28, 1.0, relief=.1, fleck=.2), .008); rohr([(x - .026, -.097, 1.290), (x - .026, -.097, 1.320), (x - .012, -.097, 1.342), (x + .012, -.097, 1.342), (x + .026, -.097, 1.320), (x + .026, -.097, 1.290)], .0065, D, 16); zyl(x, -.1155, 1.252, 1.272, .005, stoff("loch", "#050505", .9, relief=0))
    


@szene(c=(0, -1.10, .34, 88, 0), blende=.0035, fokus=(0, -.04, .30))
def vortrag():
    H = stoff("regalholz", tex="oak_veneer_01", skala=2.2, hell=.62, satt=1.1, relief=.15, lack=.3); M = b.muenze_(); buehne(.40, z=-.16); [kasten(s * .43 - .011, s * .43 + .011, -.11, .22, -.16, .66, H, .003) for s in (-1, 1)]
    for i, j in enumerate((2026, 2027, 2028)): z = .46 - i * .235; kasten(-.42, .42, -.11, .22, z - .022, z, H, .003); tafel(f"j{j}", -.235, -.118, z - .011 + .034, .115, .043, ME())
    for i, (x, z) in enumerate(((.05, .46), (.10, .225), (.21, -.01))): glas_topf(x, .02, z, .068, .180, "verlust", 0, M, sch=(.112, .070)) if i == 1 else None
    


@szene(c=(0, -.70, .27, 82, 0), blende=.0030, fokus=(0, -.14, .08), vorn=.80)
def meinung(): buehne(pult=.10); M = b.muenze_(); glas_topf(-.152, -.12, 0, .066, .165, "gerecht", 26, M, deckel=False, sch=(.118, .0393)); glas_topf(.152, -.12, 0, .066, .165, "abzocke", 62, M, deckel=False, saat=5, sch=(.118, .0393)); [kop(M, (x, y, .0003), i) for i, (x, y) in enumerate(((-.02, -.25), (.03, -.22), (.0, -.17)))]


if __name__ == "__main__": b.lauf(S)
