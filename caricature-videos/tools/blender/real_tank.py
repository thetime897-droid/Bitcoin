"""Tank-Video, Echt-Look: Standbilder fürs Storyboard (1 Einheit = 1 Meter).
    REAL=/tmp/claude-0/real /tmp/claude-0/bpyenv/bin/python tools/blender/real_tank.py ZIEL szene[,szene] [--skala .6] [--proben 64] [--faden 4]"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import real as r  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
stoff, kasten, zyl, rohr, kugel, dreh, netz, flaeche, leucht, K = r.stoff, r.kasten, r.zyl, r.rohr, r.kugel, r.dreh, r.netz, r.flaeche, r.leucht, r.K
B = r.REAL / "bild_tank"; MOD = r.REAL / "modelle"; S = {}; RG = np.random.default_rng(7)


def szene(**k):
    def d(f): S[f.__name__] = (f, k); return f
    return d


# ---------------------------------------------------------------- Material
def nass(name, tex, skala=.5, hell=1.0, satt=.6, pfuetzen=(.46, .60), relief=.35, grund=.32):
    """nasser Boden: Film überall, Pfützen spiegeln, Körnung ragt heraus"""
    if name in r.M: return r.M[name]
    m = stoff(name, tex=tex, skala=skala, hell=hell, satt=satt, relief=relief, fleck=.35); k = K(m); b = k.b; c = k.n("TexCoord"); n = k.n("TexNoise", _Scale=.55, _Detail=5.0, _Roughness=.55); k.v(c.outputs["Object"], n.inputs[0]); p = k.rampe(n.outputs[0], (pfuetzen[0], 0.0), (pfuetzen[1], 1.0))
    alt = b.inputs["Roughness"].links[0].from_socket; ml = k.n("Math", operation="MULTIPLY"); k.v(alt, ml.inputs[0]); ml.inputs[1].default_value = grund * 1.6; k.v(k.mix(p, ml.outputs[0], (.035, .035, .035)), b.inputs["Roughness"]); f = b.inputs["Base Color"].links[0].from_socket; k.v(k.mix(k.mix(p, (.35,) * 3, (.75,) * 3), f, (.008, .009, .011)), b.inputs["Base Color"])
    bp = b.inputs["Normal"].links[0].from_node; i = k.n("Invert"); k.v(p, i.inputs[1]); q = k.n("Math", operation="MULTIPLY"); k.v(i.outputs[0], q.inputs[0]); q.inputs[1].default_value = min(1, relief * 1.6); k.v(q.outputs[0], bp.inputs["Strength"]); return m


def tropfen(P, N, r0, r1, saat=1):
    """Wassertropfen auf einer Fläche"""
    g = r.glas("wasser", "#FFFFFF", .0); q = np.random.default_rng(saat)
    for p, n in zip(P, N):
        a = q.uniform(r0, r1) * (q.random() ** 1.5 + .25); bpy.ops.mesh.primitive_uv_sphere_add(segments=14, ring_count=8, radius=a, location=p); o = bpy.context.object; o.scale = (1, 1, .55); o.rotation_euler = Vector(n).to_track_quat("Z", "Y").to_euler(); r.leg(o, g, glatt=True)


def modell(name, ort, dr=0, k=1.0, neig=(0, 0)):
    """geprüftes CC0-Modell (Poly Haven, glTF) einsetzen"""
    a = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(MOD / name / f"{name}.gltf")); n = [o for o in bpy.data.objects if o not in a]; e = bpy.data.objects.new("g", None); bpy.context.scene.collection.objects.link(e)
    for o in n:
        o["ebene"] = "fest"
        if o.parent is None: o.parent = e
    e.location = ort; e.rotation_euler = (math.radians(neig[0]), math.radians(neig[1]), math.radians(dr)); e.scale = (k,) * 3; return e


# ---------------------------------------------------------------- Bausteine
def zapfpistole(ort, dr=(0, 0, 0), farbe="#1F7A3A", schlauch=None, tropf=True):
    a = set(bpy.data.objects); P = stoff("kunststoff" + farbe, farbe, .34, 0, relief=.12, fleck=.10, koernung=90, lack=.25); S_ = stoff("griffgummi", "#17181A", .55, 0, relief=.35, fleck=.2, koernung=160); A = stoff("auslauf", "#B9BDC2", .22, 1.0, relief=.10, fleck=.35, koernung=120)
    rohr([(-.01, 0, 0), (.05, 0, 0), (.10, 0, -.006), (.15, 0, -.034), (.190, 0, -.075)], .0112, A, 32); v = Vector((.040, 0, -.041)).normalized(); q = Vector((.190, 0, -.075)); rohr([q - v * .006, q + v * .0008], .0124, A, 32, False); rohr([q - v * .002, q + v * .0014], .0092, stoff("loch", "#050505", .9, 0, relief=0), 24, False)
    dreh([(.0125, -.004)] + [(.0265 + .0045 * math.cos(i * math.pi) - .0011 * i, .002 + .0050 * i) for i in range(11)] + [(.0125, .058)], 0, 0, 0, S_, 56, "x")
    def ring(x, z, b, h, n=28): return [(x, b * math.copysign(abs(math.cos(t)) ** .75, math.cos(t)), z + h * math.copysign(abs(math.sin(t)) ** .75, math.sin(t))) for t in np.linspace(0, math.tau, n, endpoint=False)]
    r.loft([ring(.004, 0, .020, .022), ring(-.004, 0, .031, .034), ring(-.03, .002, .034, .040), ring(-.065, .006, .032, .038), ring(-.092, .008, .024, .028), ring(-.105, .008, .019, .021)], P, unter=1)
    r.loft([ring(-.095, .008, .0185, .021), ring(-.12, .008, .017, .0195), ring(-.17, .010, .0165, .019), ring(-.22, .018, .017, .0195), ring(-.255, .026, .019, .021), ring(-.262, .028, .016, .018)], S_, unter=1)
    rohr([(-.055, 0, -.028), (-.060, 0, -.070), (-.085, 0, -.094), (-.150, 0, -.092), (-.215, 0, -.062), (-.246, 0, -.030), (-.250, 0, .012)], .0068, P, 16); [rohr([(-.072, y, -.028), (-.090, y, -.050), (-.150, y, -.055), (-.212, y, -.034)], .0042, A, 12) for y in (-.006, 0, .006)]
    zyl(0, .028, -.268, -.258, .0215, A, achse="x"); rohr([(-.262, 0, .028), (-.300, 0, .037)], .0165, A, 24, False)
    if schlauch: rohr([(-.295, 0, .036)] + schlauch, .0145, stoff("schlauch", "#101113", .42, 0, relief=.25, fleck=.2, koernung=200), 20)
    if tropf: kugel(q.x + .0035, 0, q.z - .0095, .0062, r.glas("benzin", "#FFDFA0", 0), 1.35)
    e = bpy.data.objects.new("z", None); bpy.context.scene.collection.objects.link(e)
    for o in [o for o in bpy.data.objects if o not in a and o is not e]: o.parent = e
    e.location = ort; e.rotation_euler = [math.radians(w) for w in dr]; return e


def saeule(x, y, bild="lcd_klein"):
    """Zapfsäule, 1,95 m hoch, Vorderseite zeigt nach −y"""
    G = stoff("saeulenlack", "#D9DCDD", .30, .1, relief=.05, fleck=.14, lack=.6, koernung=4); D = stoff("saeulendunkel", "#22262B", .38, .1, relief=.08, fleck=.2, lack=.3); T = stoff("edelstahl", "#A9ADB0", .30, 1, relief=.08, fleck=.25, koernung=40)
    kasten(x - .50, x + .50, y - .26, y + .26, .15, .32, D, .015); kasten(x - .48, x + .48, y - .25, y + .25, .32, 1.90, G, .035); kasten(x - .52, x + .52, y - .28, y + .28, 1.90, 2.08, stoff("kopfblau", "#123A63", .28, .1, relief=.04, lack=.8), .03); kasten(x - .40, x + .40, y - .272, y - .24, 1.18, 1.76, D, .02)
    flaeche([(x - .37, y - .274, 1.21), (x + .37, y - .274, 1.21), (x + .37, y - .274, 1.73), (x - .37, y - .274, 1.73)], r.bildstoff("b" + bild, B / f"{bild}.png", .18, 1.6, lack=.6)); kasten(x - .47, x + .47, y - .262, y - .24, .40, 1.10, T, .01)
    for i, c in enumerate(("#1F7A3A", "#1F7A3A", "#111214")):
        q = x - .30 + .30 * i; kasten(q - .065, q + .065, y - .33, y - .25, .74, 1.02, D, .02); zapfpistole((q, y - .36, .93), (0, 62, -90), c, None, False); kasten(q - .06, q + .06, y - .268, y - .255, 1.04, 1.10, stoff("schild" + c, {"#1F7A3A": "#2C9A4C", "#111214": "#1B1C1F"}[c], .3, 0, relief=0, lack=.5), .004)
        rohr([(q, y - .37, 1.15), (q + .02, y - .46, 1.22), (q + .05, y - .55, .95), (q + .07, y - .52, .45), (q + .10, y - .42, .28), (q + .13, y - .34, .55), (q + .14, y - .27, 1.12)], .0135, stoff("schlauch", "#101113", .42, 0, relief=.25, fleck=.2, koernung=200), 14)


def dach(x0, x1, y0, y1, z=4.6, licht=26):
    W = stoff("dachblech", "#DADCDD", .42, .2, relief=.05, fleck=.18); F = stoff("blende", "#123A63", .30, .15, relief=.04, fleck=.1, lack=.6); kasten(x0, x1, y0, y1, z, z + .18, W, .01); kasten(x0 - .06, x1 + .06, y0 - .08, y0, z - .08, z + .78, F, .02); kasten(x0 - .08, x0, y0, y1, z - .08, z + .78, F, .02); kasten(x1, x1 + .08, y0, y1, z - .08, z + .78, F, .02); kasten(x0 - .07, x1 + .07, y0 - .10, y0 - .08, z + .02, z + .10, leucht("leiste", "#FFF3DC", 9), 0)
    for i in range(1, int(x1 - x0)): kasten(x0 + i - .006, x0 + i + .006, y0, y1, z - .004, z + .01, stoff("fuge", "#7E8386", .8, 0), 0)
    for x in np.arange(x0 + 1.5, x1 - .5, 2.6):
        for y in np.arange(y0 + 1.2, y1 - .5, 2.8): kasten(x - .50, x + .50, y - .30, y + .30, z - .05, z + .01, stoff("rahmen", "#EDEDED", .3, .4), .01); kasten(x - .45, x + .45, y - .25, y + .25, z - .056, z - .05, leucht("dachlicht", "#FFF7E8", licht), 0)


def waren():
    """Verpackungen fürs Regal: Flaschen, Dosen, Tüten, Schachteln (ohne Marken), als Vorlagen zum Vervielfältigen"""
    P = []
    def vorlage(b, h, bau):
        a = set(bpy.data.objects); bau(); n = [o for o in bpy.data.objects if o not in a]
        for o in n: o.location.z -= 0; o["ebene"] = "vorlage"
        P.append((b, h, n))
    M = lambda n, c, r_=.35, l=.4: stoff("ware" + n, c, r_, 0, relief=.02, fleck=.05, lack=l)
    for i, (f, e, d) in enumerate((("#6B2A16", "#B5342A", "#D9D9D6"), ("#C9DCE4", "#2F6DA6", "#F2F2F0"), ("#B7791C", "#E8E1CC", "#2C6B3C"), ("#38562F", "#D7C46A", "#1E1E20"), ("#D8D2BE", "#7A4A86", "#E9E9E6"))):
        def flasche(f=f, e=e, d=d, i=i): dreh([(.001, 0), (.034, 0), (.036, .01), (.036, .17), (.030, .205), (.013, .245), (.012, .262)], 0, 0, 0, M(f"f{i}", f, .12, .8), 14); dreh([(.0366, .06), (.0366, .15)], 0, 0, 0, M(f"e{i}", e), 14); dreh([(.0145, .255), (.0145, .278), (.001, .279)], 0, 0, 0, M(f"d{i}", d), 10)
        vorlage(.078, .28, flasche)
    for i, (f, e) in enumerate((("#9A2620", "#E4E0D6"), ("#1F4F86", "#C9CDD2"), ("#2B2C2F", "#8FB34A"), ("#C9A227", "#3A2A1C"))):
        def dose(f=f, e=e, i=i): dreh([(.001, 0), (.028, 0), (.033, .008), (.033, .150), (.027, .160), (.001, .160)], 0, 0, 0, M(f"o{i}", f, .22, .6), 14); dreh([(.0334, .05), (.0334, .105)], 0, 0, 0, M(f"p{i}", e, .25), 14)
        vorlage(.070, .16, dose)
    for i, (f, e) in enumerate((("#B8322A", "#EFC94C"), ("#2D5E3E", "#E9E2CE"), ("#D08A24", "#7A1F1A"), ("#34507A", "#DADFE5"))):
        def tuete(f=f, e=e, i=i): r.loft([[(math.copysign(min(abs(math.cos(t)) ** .5, 1) * .085 * k, math.cos(t)), math.copysign(abs(math.sin(t)) ** .8, math.sin(t)) * .034 * m, z) for t in np.linspace(0, math.tau, 20, endpoint=False)] for z, k, m in ((0, 1, .1), (.02, .98, .5), (.12, .94, 1), (.21, .97, .5), (.235, 1, .08))], M(f"t{i}", f, .28, .5)); kasten(-.055, .055, -.0365, -.030, .075, .155, M(f"u{i}", e), .003)
        vorlage(.178, .24, tuete)
    for i, (f, e, b, h) in enumerate((("#E3DDCF", "#A33A2C", .11, .19), ("#31405A", "#D9B64A", .09, .14), ("#CFC6B4", "#3F7A63", .14, .22), ("#7C2B2B", "#E6DFD0", .10, .10))):
        def schachtel(f=f, e=e, b=b, h=h, i=i): kasten(-b / 2, b / 2, -.05, .05, 0, h, M(f"s{i}", f, .5, .1), .003); kasten(-b * .42, b * .42, -.0515, -.05, h * .35, h * .72, M(f"v{i}", e, .5, .1), 0)
        vorlage(b, h, schachtel)
    for _, _, n in P:
        for o in n: o.hide_render = True; o.location = (0, -500, 0)
    return P


def laden(y, x0=-7, x1=7):
    """Shop mit Glasfront, warmes Licht, Regale"""
    R = stoff("alurahmen", "#3A3E42", .35, .7, relief=.03); W = stoff("putzwand", "#C9C5BC", .85, tex="painted_plaster_wall", hell=1.2, satt=.5, skala=.4); kasten(x0 - 5, x0, y, y + 6, 0, 3.6, W, .02); kasten(x1, x1 + 5, y, y + 6, 0, 3.6, W, .02); kasten(x0 - 5, x1 + 5, y - .25, y + 6, 3.0, 3.75, stoff("blende2", "#1A2C40", .35, .15, lack=.5), .03); kasten(x0, x1, y + 5.5, y + 5.6, 0, 3, stoff("innen", "#D8CDB9", .8), 0); kasten(x0, x1, y, y + 6, -.02, .01, stoff("fliesen", "#B9B4A8", .2), 0)
    for x in np.arange(x0, x1 + .1, 1.75): kasten(x - .04, x + .04, y - .05, y + .05, 0, 3, R, .005)
    for z in (0.05, 2.35): kasten(x0, x1, y - .05, y + .05, z - .04, z + .04, R, .005)
    P = waren(); q = np.random.default_rng(4)
    for z in (.3, .75, 1.2, 1.65, 2.1):
        for yy in (y + 2.2, y + 5.1):
            kasten(x0 + .4, x1 - 2.2, yy, yy + .35, z - .03, z, R, 0); x = x0 + .5
            while x < x1 - 2.6:                                                                # gleiche Ware steht in Reihen nebeneinander, mit kleinen Lücken
                b, h, teile = P[q.integers(len(P))]; n = int(q.integers(4, 9)); 
                for i in range(n):
                    if x < x1 - 2.4 and q.random() > .07 and h < .42:
                        for o in teile: c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location = (x + b / 2, yy + .12 + q.uniform(-.01, .01), z); c["ebene"] = "fest"
                    x += b + .012
                x += .03
    for x in np.arange(x0 + 1, x1, 2.4): kasten(x - .5, x + .5, y + 1.2, y + 1.5, 2.93, 2.96, leucht("ladenlicht", "#FFE2B4", 30), 0)
    g = bpy.data.materials.new("scheibe"); k = K(g); t = k.n("BsdfTransparent"); s = k.n("BsdfGlossy", _Roughness=.02); x = k.n("MixShader", _Fac=.10); k.v(t.outputs[0], x.inputs[1]); k.v(s.outputs[0], x.inputs[2]); k.v(x.outputs[0], k.o.inputs[0]); flaeche([(x0, y, 0), (x1, y, 0), (x1, y, 3), (x0, y, 3)], g)


def preismast(x, y, h=6.2, bild="mast", b=1.9, kraft=3.0):
    A = stoff("mastblau", "#123A63", .30, .15, relief=.04, fleck=.12, lack=.6); G = stoff("mastgrau", "#8D9296", .35, .8, relief=.06, fleck=.2); [kasten(x + s * b * .40 - .07, x + s * b * .40 + .07, y - .07, y + .07, 0, h, G, .01) for s in (-1, 1)]; kasten(x - b / 2, x + b / 2, y - .16, y + .16, h - 3.9, h, A, .04); q = b / 2 - .08
    flaeche([(x - q, y - .165, h - 3.82), (x + q, y - .165, h - 3.82), (x + q, y - .165, h - .08), (x - q, y - .165, h - .08)], r.bildstoff("b" + bild, B / f"{bild}.png", .25, kraft, lack=.5))


def regen_boden(x=30, y0=-12, y1=60): flaeche([(-x, y0, 0), (x, y0, 0), (x, y1, 0), (-x, y1, 0)], nass("nassasphalt", "asphalt_02", .45, 1.0, .5, (.42, .54)))


def station(dachlicht=26, mast=True):
    regen_boden(); I = stoff("insel", "#8E8B85", .7, tex="concrete_floor_worn_001", hell=1.7, satt=.6, skala=.6, relief=.3)
    for x in (1.35, -4.2): kasten(x - 1.5, x + 1.5, 4.0, 5.3, 0, .15, I, .03); saeule(x, 4.7); [zyl(x + s * 1.35, 4.65, .15, 1.0, .055, stoff("poller", "#D8A31C", .35, .2, relief=.1, fleck=.3, lack=.3)) for s in (-1, 1)]; zyl(x + 0, 5.15, .15, 4.6, .13, stoff("stuetze", "#C9CDD0", .32, .6, relief=.05, fleck=.15))
    dach(-9, 7.5, 1.6, 10.2, 4.6, dachlicht); laden(14.5)
    for x in (-6.2, 0, 5): kasten(x - .05, x + .05, -4, 14, .001, .004, stoff("strich", "#C9C9C2", .5, relief=.3, fleck=.5), 0)
    modell("metal_trash_can", (2.55, 4.6, .15), 20); modell("korean_fire_extinguisher_01", (.25, 4.35, .15), 40)
    modell("covered_car", (-5.4, 11.2, 0), 78)
    if mast: preismast(5.3, 8.5, 6.4)


# ---------------------------------------------------------------- Orte
@szene(c=(.03, -.36, 1.40, 90, 0), fokus=(.02, .0, 1.38), blende=.0060, licht=.75)
def pistole():
    station(9); zapfpistole((-.022, .02, 1.435), (0, 14, 0), "#1F7A3A", [(-.40, .03, .10), (-.52, .25, .12), (-.6, .9, -.2)]); r.himmel(hdri="hansaplatz", kraft=.16, dreh=60); r.lampe((-.7, -.6, 2.2), (0, 0, 1.4), .5, 14, "#FFE3B8"); r.lampe((.7, .5, 1.75), (0, 0, 1.4), .3, 20, "#A9C8FF")
    q = np.random.default_rng(2); P, N = [], []
    for _ in range(90): t = q.uniform(-.085, -.01); a = q.uniform(.15, 2.99); P.append((-.022 + t * math.cos(math.radians(14)), .02 - .034 * math.cos(a) if a < 9 else 0, 1.435 - t * math.sin(math.radians(14)) * -1 + .039 * math.sin(a))); N.append((0, -math.cos(a), math.sin(a)))
    tropfen(P, N, .0008, .0026)


@szene(c=(-.6, -7.4, 1.55, 95, 0), fokus=(1.3, 3.5, 1), blende=.012, licht=.55)
def nacht():
    station(22, False); r.himmel(hdri="hansaplatz", kraft=.30, dreh=60)


@szene(c=(1.42, 3.32, 1.50, 90, 2), fokus=(1.35, 4.43, 1.5), blende=.012, licht=.35)
def anzeige():
    station(); r.himmel(hdri="hansaplatz", kraft=.30, dreh=60); q = np.random.default_rng(5); kasten(.95, 1.75, 4.40, 4.428, 1.16, 1.78, stoff("saeulendunkel", "#22262B", .38), .02); flaeche([(.985, 4.398, 1.195), (1.715, 4.398, 1.195), (1.715, 4.398, 1.745), (.985, 4.398, 1.745)], r.bildstoff("lcd", B / "lcd.png", .12, 1.9, lack=1.0))
    P = [(q.uniform(.97, 1.73), 4.397, q.uniform(1.17, 1.77)) for _ in range(170)]; tropfen(P, [(0, -1, 0)] * len(P), .0022, .0075)


@szene(c=(0, -1.95, 1.45, 90, 0), fokus=(.3, .5, 1.7), blende=.008, licht=1.15)
def kalender():
    W = stoff("ziegel", tex="red_brick_03", skala=.55, hell=1.25, satt=.8, relief=.5, fleck=.3); kasten(-6, 6, .6, 1.2, -1, 7, W, 0); flaeche([(-6, -4, 0), (6, -4, 0), (6, .6, 0), (-6, .6, 0)], nass("nassasphalt", "asphalt_02", .45, 1.0, .5)); kasten(-6, 6, .38, .62, 0, .14, stoff("sockel", tex="concrete_wall_008", skala=.6, hell=1.4, satt=.5), .02)
    vor = set(r.bpy.data.objects); H = stoff("brett", tex="wood_table_001", skala=.8, hell=1.6, relief=.2); kasten(.02, .80, .545, .60, 1.38, 2.42, H, .012)
    for i in range(9): kasten(.10 + .0006 * i, .72 + .0006 * i, .537 - .0022 * i, .539 - .0022 * i, 1.46, 2.24, stoff("papier", "#EDE8DC", .85, relief=.12, fleck=.05), 0)
    n = 26; v, f = [], []                                                                      # oberstes Blatt wölbt sich unten ab
    for j in range(n + 1): t = j / n; v += [(.105, .515 - .10 * t ** 3.0, 2.24 - .78 * t + .02 * t ** 4), (.725, .515 - .055 * t ** 3.0, 2.24 - .78 * t + .012 * t ** 4)]
    for j in range(n): f.append((2 * j + 2, 2 * j + 3, 2 * j + 1, 2 * j))
    o = netz(v, f, r.bildstoff("blatt", B / "kalender.png", .8, relief=(40, .08), durch=.15), glatt=True); l = o.data.uv_layers.new()
    for q in o.data.loops: i = q.vertex_index; l.data[q.index].uv = (i % 2, 1 - (i // 2) / n)
    kasten(.08, .74, .49, .545, 2.24, 2.36, stoff("klemme", "#8E1F1B", .35, .3, relief=.05, fleck=.2, lack=.5), .012); [zyl(x, 2.30, .478, .492, .012, stoff("schraube", "#C8CACC", .25, 1), achse="y") for x in (.14, .68)]
    for q in set(r.bpy.data.objects) - vor: q.location.z -= .22
    A = stoff("lampenschirm", "#1F3A33", .3, .5, lack=.6, relief=.05); rohr([(.41, .6, 3.05), (.41, .35, 3.18), (.41, .12, 3.12), (.41, .08, 2.98)], .014, A); dreh([(.03, 0), (.05, -.02), (.17, -.12), (.175, -.125), (.16, -.12), (.03, -.02)], .41, .08, 2.98, A); kugel(.41, .08, 2.89, .035, leucht("birne", "#FFD9A0", 60)); r.lampe((.41, .08, 2.86), (.41, .4, 1.6), .14, 26, "#FFCE8C"); r.lampe((-2.5, -2.5, 3.2), (0, .5, 1.3), 1.5, 40, "#8FB4E8"); r.himmel(hdri="hansaplatz", kraft=.22, dreh=200)
    modell("metal_trash_can", (1.35, .1, 0), 10); modell("security_camera_01", (-1.0, .58, 2.9), 180)


@szene(c=(0, -.34, 1.10, 82, 0), fokus=(0, .12, 1.03), blende=.005, licht=.3)
def tacho():
    D = stoff("armatur", "#15171A", .62, relief=.45, fleck=.15, koernung=190); C = stoff("chromring", "#BFC3C7", .16, 1, relief=.03, fleck=.1)
    flaeche([(-.115, .12, .925), (.115, .12, .925), (.115, .135, 1.153), (-.115, .135, 1.153)], r.bildstoff("tacho", B / "tacho.png", .35, 1.8)); r.loft([[(rr * math.cos(t), yy, 1.04 + rr * math.sin(t)) for t in np.linspace(0, math.tau, 96, endpoint=False)] for rr, yy in ((.106, .118), (.110, .108), (.114, .106), (.118, .112))], C, False)
    r.loft([[(rr * math.cos(t), yy, 1.04 + rr * math.sin(t) * (1.0 if math.sin(t) < 0 else 1 + .10 * k)) for t in np.linspace(0, math.tau, 96, endpoint=False)] for rr, yy, k in ((.117, .112, 0), (.122, .08, .2), (.130, .02, 1), (.142, .0, 1.2), (.17, .02, 1.3), (.26, .10, 1.4), (.6, .2, 1.5))], D, False)
    a = math.radians(90 + 0); N = leucht("nadel", "#FF5A1E", 3.2); L = .078; Z = 1.012; rohr([(0, .108, Z), (L * math.cos(a) * .98, .109, Z + L * math.sin(a))], .0016, N, 8, False); zyl(0, Z, .092, .116, .013, stoff("nabe", "#0E0F10", .3, .2, lack=.5), achse="y")
    kasten(-3, 3, .3, .9, .9, 1.225, D, .03); [kugel(q[0], q[1], q[2], q[3], leucht("bk%d" % i, q[4], q[5])) for i, q in enumerate(((-.9, 6, 1.75, .10, "#FFB45A", 40), (.5, 7, 1.9, .11, "#FFE7C0", 34), (1.1, 6, 1.6, .09, "#FF3A2A", 26), (-.3, 9, 2.2, .13, "#7FB0FF", 24), (-1.5, 8, 2.3, .12, "#FFE7C0", 30), (.1, 6.5, 1.55, .08, "#FF3A2A", 22), (1.4, 9, 2.6, .13, "#FFC880", 26)))]
    r.himmel(hdri="hansaplatz", kraft=.10, dreh=30); r.lampe((-.5, -.3, 1.7), (0, .1, 1), .3, 3.0, "#9DBBEA"); r.lampe((.6, -.1, 1.6), (0, .1, 1.05), .2, 2.2, "#FFD6A0")


@szene(c=(0, -2.6, 1.25, 99, 0), fokus=(1.0, 5, 4), blende=.010, licht=.55)
def mast():
    regen_boden(); r.himmel(hdri="neuer_zollhof", kraft=.55, dreh=95); preismast(1.18, 4.0, 4.2, "mast12", 2.1, 2.6); I = stoff("bord", tex="concrete_floor_worn_001", skala=.7, hell=1.7, satt=.6); kasten(-.4, 2.4, 3.4, 4.6, 0, .16, I, .03); dach(-13, -3.6, 9, 17, 4.6, 22); [zyl(x, 13, 0, 4.6, .13, stoff("stuetze", "#C9CDD0", .32, .6)) for x in (-10, -5.5)]; saeule(-5.5, 12); saeule(-9, 12); laden(20, -13, -3)
    modell("street_lamp_01", (5.2, 14, 0), 0, 1.0); modell("covered_car", (4.6, 9.0, 0), 95)


def blech(mitte=(.25, .5, 1.12), offen=True, farbe="#7A1C1C"):
    """Kotflügel mit Tankmulde"""
    x0, y0, z0 = mitte; L = stoff("autolack", farbe, .24, .55, relief=.015, fleck=.10, lack=1.0, koernung=2); G = stoff("gummischwarz", "#121315", .6, relief=.2, koernung=80); n, m = 150, 150; R = .088; v, f = [], []
    hx = lambda x, z: y0 + .16 * ((z - 1.28) / .9) ** 2 + .03 * (x - x0) ** 2 + .012 * math.exp(-((z - .93) / .018) ** 2) - .010 * math.exp(-((z - .90) / .03) ** 2)
    X, Z = np.linspace(-1.5, 1.6, n * 2), np.linspace(.15, 1.75, m * 2); q = lambda x, z: math.hypot(x - x0, z - z0)
    for z in Z:
        for x in X: v.append((x, hx(x, z), z))
    w = len(X)
    for j in range(len(Z) - 1):
        for i in range(w - 1):
            if q((X[i] + X[i + 1]) / 2, (Z[j] + Z[j + 1]) / 2) > R + .006: f.append((j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i))
    netz(v, f, L, glatt=True); T = np.linspace(0, math.tau, 96, endpoint=False); ring = lambda rr, d: [(x0 + rr * math.cos(t), hx(x0 + rr * math.cos(t), z0 + rr * math.sin(t)) + d, z0 + rr * math.sin(t)) for t in T]
    r.loft([ring(R + .022, -.0006), ring(R + .004, -.0012), ring(R, .002), ring(R - .002, .012)], L, False); r.loft([ring(R - .001, .010), ring(R - .008, .055), ring(R - .02, .072), ring(.034, .075)], G, False); r.loft([ring(.034, .075), ring(.034, .040), ring(.031, .034), ring(.027, .036), ring(.026, .10)], stoff("stutzen", "#9EA3A7", .3, 1, relief=.05, fleck=.2), False); r.loft([ring(.027, .085), ring(.001, .088)], stoff("loch", "#050505", .9, 0, relief=0), False)
    return x0, hx(x0, z0), z0, L, G, ring


def tankdeckel(x, y, z, achse="y", G=None):
    pr = [(.001, 0), (.030, 0), (.044, .004), (.046, .010), (.046, .024), (.042, .029), (.020, .030)]; P = stoff("deckelkunststoff", "#1B1D20", .42, relief=.12, koernung=120, lack=.2); dreh([(a, -h) for a, h in pr], x, y, z, P, 72, "y"); kasten(x - .036, x + .036, y - .044, y - .024, z - .008, z + .008, P, .006); [kasten(x + .046 * math.cos(t) - .0022, x + .046 * math.cos(t) + .0022, y - .024, y - .008, z + .046 * math.sin(t) - .0022, z + .046 * math.sin(t) + .0022, P, .001) for t in np.linspace(0, math.tau, 30, endpoint=False)]


def tankszene(zu, kappe=True):
    x, y, z, L, G, ring = blech(); T = np.linspace(-.9, .9, 40)
    r.loft([[(x + .098 + (.004 if k else 0) + .085 * (1 - math.cos(a)) * 0 + rr * .18, y - .004 - .095 * 1 - rr * math.cos(t) , z + rr * math.sin(t)) for t in np.linspace(0, math.tau, 64, endpoint=False) for a in (0,)] for rr, k in ((.001, 0), (.086, 0), (.089, 1), (.086, 1), (.001, 1))], L)   # Klappe offen
    if not kappe: pass
    elif zu: tankdeckel(x, y + .040, z)
    else: tankdeckel(x - .035, y - .030, z - .150); rohr([(x + .02, y + .05, z - .06), (x + .03, y - .03, z - .085), (x + .01, y - .045, z - .11), (x - .02, y - .035, z - .125)], .0028, G)
    q = np.random.default_rng(8); P, N = [], []
    for _ in range(520):
        a, b = q.uniform(-.15, .46), q.uniform(.80, 1.50)
        if math.hypot(a - x, b - z) > .115: P.append((a, .5 + .16 * ((b - 1.28) / .9) ** 2 + .03 * (a - x) ** 2 + .012 * math.exp(-((b - .93) / .018) ** 2) - .010 * math.exp(-((b - .90) / .03) ** 2) - .0004, b)); N.append((0, -1, .15))
    tropfen(P, N, .0016, .0058, 9); RL = r.bpy.data.materials.new('ruecklicht'); k = K(RL); k.b.inputs['Base Color'].default_value = (.35, .004, .004, 1); k.b.inputs['Roughness'].default_value = .06; k.b.inputs['Coat Weight'].default_value = 1; k.b.inputs['Emission Color'].default_value = (1, .03, .01, 1); k.b.inputs['Emission Strength'].default_value = .5; [kasten(.40, 1.1, .455, .53, 1.24 + .052 * i, 1.287 + .052 * i, RL, .012) for i in range(2)]; kasten(.392, 1.1, .47, .53, 1.23, 1.352, stoff('gummischwarz', '#121315', .6), .01); flaeche([(-6, -5, 0), (6, -5, 0), (6, 4, 0), (-6, 4, 0)], nass("nassasphalt", "asphalt_02", .45, 1.0, .5)); r.himmel(hdri="neuer_zollhof" if zu else "potsdamer_platz", kraft=.9 if zu else .85, dreh=250); r.lampe((-1.4, -1.6, 2.4), (.2, .5, 1.1), 1.2, 30 if zu else 16, "#FFE2BC" if zu else "#DCE8FF")


@szene(c=(.28, -.24, 1.13, 90, 0), fokus=(.25, .49, 1.1), blende=.0055, licht=1.0)
def deckel_offen(): tankszene(False)


@szene(c=(.28, -.24, 1.13, 90, 0), fokus=(.25, .49, 1.1), blende=.0055, licht=1.0)
def deckel_zu(): tankszene(True)


@szene(c=(0, -3.2, 1.7, 94, 0), fokus=(2, 14, 4), blende=.012, licht=.85)
def tanklager():
    flaeche([(-60, -8, 0), (60, -8, 0), (60, 120, 0), (-60, 120, 0)], stoff("betonplatz", tex="concrete_floor_worn_001", skala=.28, hell=1.5, satt=.7, relief=.35, fleck=.4)); W = stoff("tankweiss", "#D8D7D0", .42, .25, relief=.06, fleck=.22, koernung=2.5, lack=.2); D = stoff("gelaender", "#C79A1E", .4, .3, relief=.05, fleck=.2); G = stoff("rohrgrau", "#9AA0A4", .35, .7, relief=.08, fleck=.3); RS = stoff("rostfahne", "#6B3E22", .8, .1)
    def tank(x, y, R, h, treppe=True):
        dreh([(R, 0), (R, h), (R * .98, h + .05), (R * .5, h + .45), (.01, h + .62)], x, y, 0, W, 128); [dreh([(R + .012, z), (R + .03, z + .03), (R + .012, z + .06)], x, y, 0, W, 128) for z in np.arange(1.4, h, 1.55)]
        for k in range(90): a = k / 90 * math.tau; zyl(x + (R - .05) * math.cos(a), y + (R - .05) * math.sin(a), h, h + 1.0, .018, D, n=6)
        for z in (.5, 1.0): rohr([(x + (R - .05) * math.cos(a), y + (R - .05) * math.sin(a), h + z) for a in np.linspace(0, math.tau, 90)], .02, D, 8, False)
        if treppe:
            for k in range(46): a = -2.75 + 1.9 * k / 46; z = h * k / 46; c, s = math.cos(a), math.sin(a); o = kasten(-.38, .38, -.14, .14, -.02, .02, G, 0); o.location = (x + (R + .42) * c, y + (R + .42) * s, z); o.rotation_euler = (0, 0, a); zyl(x + (R + .8) * c, y + (R + .8) * s, z, z + 1.0, .014, D, n=6)
            rohr([(x + (R + .8) * math.cos(-2.75 + 1.9 * k / 46), y + (R + .8) * math.sin(-2.75 + 1.9 * k / 46), h * k / 46 + 1.0) for k in range(46)], .022, D, 8, False)
    tank(3.6, 16, 5.0, 8.2); tank(-9.5, 25, 5.5, 9); tank(15.5, 30, 6, 9.5, False); tank(1, 42, 6, 9.5, False)
    for i, z in enumerate((.55, .95, 1.35)): rohr([(-40, 8.6 + .1 * i, z), (40, 8.6 + .1 * i, z)], .13, G, 24, False)
    for x in np.arange(-20, 20, 2.4): kasten(x - .06, x + .06, 8.35, 9.05, 0, 1.6, D, .01)
    for x in (-3.4, 1.2, 6.0): rohr([(x, 8.6, .55), (x, 8.6, 2.0)], .10, G, 20, False); r.dreh([(.19, 0), (.21, .02), (.19, .04)], x, 8.35, 1.75, stoff("ventilrot", "#A3211B", .4, .3, lack=.4), 40, "y"); [rohr([(x, 8.33, 1.75), (x + .19 * math.cos(a), 8.33, 1.75 + .19 * math.sin(a))], .012, stoff("ventilrot", "#A3211B"), 8, False) for a in np.linspace(0, math.tau, 6)]
    modell("barrel_03", (-2.6, 7.4, 0), 30); modell("barrel_03", (-3.4, 7.7, 0), 80); modell("concrete_road_barrier", (4.4, 6.6, 0), 4); r.himmel(hdri="abandoned_tank_farm_03", kraft=.55, dreh=160); r.sonne(24, -52, 2.6, 1.2, "#FFD9A6")


@szene(c=(0, -2.4, 1.6, 95, 0), fokus=(1, 9, 3), blende=.010, licht=.6)
def autobahn(film=False):
    flaeche([(-60, -8, 0), (60, -8, 0), (60, 300, 0), (-60, 300, 0)], stoff("wiese", tex="leafy_grass", skala=.25, hell=.42 if film else .7, satt=1.25 if film else .7, relief=.5)); flaeche([(-13, -8, .02), (-1.8, -8, .02), (6.2, 300, .02), (-5, 300, .02)], nass("nassasphalt", "asphalt_02", .30, .55 if film else .9, .5, (.52, .66)))
    X = lambda y: 8 * (y + 8) / 308; S_ = stoff("strichweiss", "#DADAD4", .45, relief=.3, fleck=.3)
    for y in np.arange(-6, 280, 12): netz([(-7.1 + X(y), y, .03), (-6.95 + X(y), y, .03), (-6.95 + X(y + 6), y + 6, .03), (-7.1 + X(y + 6), y + 6, .03)], [(0, 1, 2, 3)], S_)
    for a in (-2.3, -12.4): netz([(a + X(-8), -8, .03), (a + .25 + X(-8), -8, .03), (a + .25 + X(290), 290, .03), (a + X(290), 290, .03)], [(0, 1, 2, 3)], S_)
    Z = stoff("leitplanke", "#A4A8AA", .35, .9, relief=.1, fleck=.35); pr = [(0, .0), (.05, .03), (.05, .10), (0, .15), (0, .19), (.05, .24), (.05, .31), (0, .34)]
    Y = np.linspace(-4, 200, 60); r.loft([[(-1.25 + X(y) - a, y, .48 + z) for a, z in pr] + [(-1.24 + X(y), y, .48 + z) for a, z in pr[::-1]] for y in Y], Z); [kasten(-1.24 + X(y), -1.14 + X(y), y - .04, y + .04, 0, .8, Z, .005) for y in np.arange(-4, 120, 2)]
    q = np.random.default_rng(6)
    for i in range(0 if film else 16): a = q.choice([-4.6, -9.4]) + q.uniform(-.75, .75); h = q.uniform(.55, .85); y0 = q.uniform(1, 30); y1 = y0 + q.uniform(30, 160); rohr([(a + X(y0), y0, h), (a + X(y1), y1, h)], .022 + .012 * q.random(), leucht("spur" + ("r" if a > -7 else "w"), "#FF2A18" if a > -7 else "#FFF0D8", 26), 8, False)
    preismast(1.32 if film else 2.6, 11, 6.5, "mastab_leer" if film else "mast_ab", 2.5, 3.0); A = stoff("schildblau", "#0E4C92", .35, .1, lack=.3, relief=.02); [zyl(x, 6.8, 0, 3.0, .045, Z) for x in (() if film else (-.2, .5))]; film or flaeche([(-.5, 6.72, 1.75), (.8, 6.72, 1.75), (.8, 6.72, 3.05), (-.5, 6.72, 3.05)], r.bildstoff("abschild", B / "abschild.png", .35, .55, lack=.3)); dach(4.5, 17, 24, 34, 5, 24); [zyl(x, 29, 0, 5, .15, Z) for x in (7, 13)]; saeule(8, 28); saeule(12, 28); laden(40, 5, 17); r.himmel(hdri="neuer_zollhof", kraft=.40, dreh=200); [modell("street_lamp_01", (4.2 + X(y), y, 0), 0, 1.5) for y in (30, 55)]


@szene(c=(.27, -.46, 1.31, 90, 0), fokus=(.29, .12, 1.3), blende=.006, licht=1.0)
def bon(film=False):
    H = stoff("theke", tex="wood_table_001", skala=.9, hell=1.8, satt=.9, relief=.15, lack=.4); kasten(-2, 2, -.9, .9, .96, 1.0, H, .012); laden(4.5, -6, 6); kasten(-9, 9, -3, 12, -.02, 0, stoff("fliesen", "#B9B4A8", .2), 0); W = stoff("druckerkorpus", "#1D1F22", .45, relief=.25, koernung=120, lack=.1); kasten(.14, .44, .16, .46, 1.0, 1.15, W, .015); kasten(.18, .40, .20, .23, 1.148, 1.156, stoff("schlitz", "#060606", .6), 0)
    n = 0 if film else 60; v, f = [], []
    for j in range(n + 1): t = j / max(n, 1); a = 1.25 * t ** 1.6; v += [(.19 + .01 * t, .215 - .20 * t ** 2.2, 1.15 + .36 * t - .05 * t ** 4), (.39 + .012 * t, .215 - .19 * t ** 2.2, 1.15 + .36 * t - .045 * t ** 4)]
    for j in range(n): f.append((2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2))
    if not film: o = netz(v, f, r.bildstoff("bon", B / "bon.png", .6, .05, relief=(60, .05), durch=.2), glatt=True); l = o.data.uv_layers.new()
    for q in (() if film else o.data.loops): i = q.vertex_index; l.data[q.index].uv = (i % 2, (i // 2) / n)
    r.himmel(hdri="hansaplatz", kraft=.15); r.lampe((-1.2, -1.2, 2.4), (.2, .2, 1.2), .6, 34, "#FFE0B2"); r.lampe((1.4, .3, 2.0), (.2, .3, 1.2), .4, 18, "#BFD4FF"); r.lampe((0, 2.5, 2.8), (0, .3, 1), .8, 40, "#FFD9A0")


if __name__ == "__main__":
    a = sys.argv; opt = lambda n, d: type(d)(a[a.index(n) + 1]) if n in a else d; Z = Path(a[1]); Z.mkdir(parents=True, exist_ok=True)
    for n in a[2].split(","):
        f, k = S[n]; r.neu(); f(); c = k["c"]; r.werte(opt("--proben", 64), k["licht"], faden=opt("--faden", 4)); fo = k["fokus"]; r.kamera(c, 1.0, max(.05, (fo[1] - c[1])), k["blende"], opt("--skala", .6)); r.sichtbar(lambda e: (e != "vorlage",) * 2); r.rendern(Z / f"{n}.png"); print("fertig", n, flush=True)
