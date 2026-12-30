"""Burger-Video (Inflation und MSCI World), Echt-Look: Standbilder fürs Storyboard (1 Einheit = 1 Meter).
    REAL=/tmp/claude-0/real /tmp/claude-0/bpyenv/bin/python tools/blender/real_burger.py ZIEL szene[,szene] [--skala .6] [--proben 48] [--faden 2]
Je Szene ZIEL/szene.png, bei „vorn“ zusätzlich ZIEL/szene_t.exr (Entfernung): alles näher als „vorn“ liegt im Bild vor dem Panda."""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import real as r  # noqa: E402
import real_tank as T  # noqa: E402
import bpy  # noqa: E402
from mathutils import Vector, noise  # noqa: E402
stoff, kasten, zyl, rohr, kugel, dreh, netz, flaeche, leucht, modell = r.stoff, r.kasten, r.zyl, r.rohr, r.kugel, r.dreh, r.netz, r.flaeche, r.leucht, T.modell
B = r.REAL / "bild_burger"; S = {}; fb = lambda x, y, z=0., o=4: noise.fractal(Vector((x, y, z)), 1.0, 2.0, o); TAU = math.tau


def szene(**k):
    def d(f): S[f.__name__] = (f, k); return f
    return d


# ---------------------------------------------------------------- Burger
def essen(name, rau=.5, poren=900, relief=.3, lack=.0, streu=.0, ton=.12):
    """Lebensmittel: Farbe je Punkt aus dem Netz („farbe“), dazu Poren, Glanz und Lichtstreuung"""
    if name in r.M: return r.M[name]
    m = bpy.data.materials.new(name); r.M[name] = m; k = r.K(m); b = k.b; a = k.n("VertexColor"); a.layer_name = "farbe"; c = k.n("TexCoord"); n = k.n("TexNoise", _Scale=float(poren), _Detail=6.0, _Roughness=.65); k.v(c.outputs["Object"], n.inputs[0]); n2 = k.n("TexNoise", _Scale=poren * .13, _Detail=5.0); k.v(c.outputs["Object"], n2.inputs[0])
    k.v(k.mix(1.0, a.outputs[0], k.rampe(n2.outputs[0], (.32, 1 - ton * 2), (.68, 1 + ton)), "MULTIPLY"), b.inputs["Base Color"]); mr = k.n("MapRange", _To_Min=max(.05, rau - .15), _To_Max=min(1, rau + .15)); k.v(n2.outputs[0], mr.inputs[0]); k.v(mr.outputs[0], b.inputs["Roughness"]); bp = k.n("Bump", _Strength=relief, _Distance=.0006); k.v(n.outputs[0], bp.inputs["Height"]); k.v(bp.outputs[0], b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = lack; b.inputs["Coat Roughness"].default_value = .25
    if streu: b.inputs["Subsurface Weight"].default_value = streu; b.inputs["Subsurface Radius"].default_value = (1, .45, .2); b.inputs["Subsurface Scale"].default_value = .004
    return m


def farben(o, f):
    """Punktfarben aus f(x, y, z) → (r, g, b) linear"""
    a = o.data.color_attributes.new("farbe", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(o.data.vertices): a.data[i].color = (*f(*v.co), 1)
    return o


mi = lambda a, b, t: tuple(p + (q - p) * min(1, max(0, t)) for p, q in zip(a, b)); C = {k: r.rgb(v) for k, v in dict(hell="#EBC488", gold="#C9812F", braun="#8A4313", krume="#F3DDB4", fleisch="#4E2C1A", dunkel="#24120B", fett="#7A4A2C", kaese="#F2A51E", gurke="#6E7F2B", gurkeh="#A9B45A", zwiebel="#EFE7DA", ketchup="#8E0D08", sesam="#EBD5A6").items()}


def scheibe(n, m, form, mat, farbe):
    """geschlossener Körper aus Ringen: form(u 0..1, Winkel) → (Radius, Höhe)"""
    v, f = [], []
    for i in range(m + 1):
        for j in range(n): a = TAU * j / n; R, z = form(i / m, a); v.append((R * math.cos(a), R * math.sin(a), z))
    f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m) for j in range(n)]; return farben(netz(v, f, mat, glatt=True), farbe)


def burger(saat=0, fein=1.0, sesam=150):
    """Cheeseburger, Ø 11 cm, rund 6,5 cm hoch, steht auf z = 0; gibt die Teile zurück"""
    q = np.random.default_rng(saat); alt = set(bpy.data.objects); N = int(220 * fein); sd = saat * 7.3; BR = essen("broetchen", .42, 700, .22, .10, .10); FL = essen("patty", .42, 420, .9, .45, .0, .35); KA = essen("kaese", .30, 500, .06, .35, .35, .04); w = lambda a, k, s=0: fb(math.cos(a) * k + sd, math.sin(a) * k + s, sd)
    def unten(u, a):                                                                   # Unterseite
        R = .0530 + .0012 * w(a, 1.5); t = u * 5
        if t < 1: return R * .90 * t + .0001, .0
        if t < 3: b = (t - 1) / 2 * math.pi / 2; return R * (.90 + .10 * math.sin(b)), .0075 * (1 - math.cos(b))
        if t < 4: return R * (1 - .01 * (t - 3)), .0075 + .0075 * (t - 3)
        return R * .99 * (5 - t) + .0001, .015 + .0004 * w(a, 30, u * 40)
    scheibe(N, int(40 * fein) + 10, unten, BR, lambda x, y, z: mi(mi(C["braun"], C["gold"], z / .003), mi(C["hell"], C["krume"], (z - .012) / .003), (z - .003) / .008 + .25 * fb(x * 90, y * 90, z * 90)))
    def fl(u, a):
        t = u * 4; R = .0555 + .0022 * w(a, 2.2, 3) + .0016 * w(a, 9, 5); k = .0011 * fb(math.cos(a) * u * 25 + sd, math.sin(a) * u * 25, 9 + sd) + .0007 * fb(math.cos(a) * 50, math.sin(a) * 50, u * 60)
        if t < 1: return R * .93 * t + .0001, .0165 + k * .3
        if t < 3: b = (t - 1) / 2 * math.pi; return R * (.93 + .07 * math.sin(b)) + k * 1.6, .0165 + .0055 * (1 - math.cos(b)) + k
        return R * .93 * (4 - t) + .0001, .0275 + k
    scheibe(N, int(80 * fein) + 12, fl, FL, lambda x, y, z: mi(mi(C["dunkel"], C["fleisch"], .5 + 1.5 * fb(x * 260 + sd, y * 260, z * 260)), C["fett"], 1.4 * fb(x * 420, y * 420 + sd, z * 420) - .25))
    n = int(70 * fein) + 8; wi = .35 + saat * 1.1; v = []                             # Käse: liegt auf, die Ecken hängen herunter
    def kae(x, y, dick):
        R = math.hypot(x, y); a = math.atan2(y, x); u = max(0, R - .0535 - .001 * w(a, 3)); s = min(u, .0035); h = max(0, u - .0035); return R - max(0, u - s) * .86, .0290 - 1.1 * s ** 2 / .0035 * .5 - h * .93 + .0005 * fb(x * 90, y * 90, sd) - dick
    for d in (0, .0022):
        for j in range(n + 1):
            for i in range(n + 1):
                x, y = (i / n - .5) * .114, (j / n - .5) * .114; ex = min(1, (.057 - max(abs(x), abs(y))) / .0012); R0 = math.hypot(x, y) or 1e-6; R, z = kae(x, y, 0); s = R / R0; o_ = (.0011 if d == 0 else -.0011) * math.sqrt(max(0, 1 - (1 - max(0, ex)) ** 2)); st = min(1, max(0, (R0 - .055) / .004)); v.append((x * s + x / R0 * o_ * st, y * s + y / R0 * o_ * st, z + o_ * (1 - .75 * st)))
    M_ = (n + 1) ** 2; f = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]; rand = [i for i in range(n)] + [(j + 1) * (n + 1) - 1 for j in range(n)] + [n * (n + 1) + n - i for i in range(n)] + [(n - j) * (n + 1) for j in range(n)]
    o = netz(v, f + [tuple(p + M_ for p in reversed(g)) for g in f] + [(rand[i], rand[i] + M_, rand[(i + 1) % len(rand)] + M_, rand[(i + 1) % len(rand)]) for i in range(len(rand))], KA, glatt=True); o.rotation_euler[2] = wi; farben(o, lambda x, y, z: mi(C["kaese"], (.62, .22, .012), .4 + fb(x * 60, y * 60, z * 60)))
    GU = essen("gurke", .28, 500, .25, .5, .4, .1)
    for i in range(3):                                                                 # Gurken schauen am Rand heraus
        a = -math.pi / 2 + (-.75, .15, 1.05)[i] + .3 * q.uniform(-1, 1) + saat; o = scheibe(int(60 * fein) + 8, 10, lambda u, b: ((.0175 + .0006 * math.sin(9 * b)) * min(1, u * 2.4 if u < .5 else (1 - u) * 2.4) + .0001, (.0 if u < .5 else .0028) + .0005 * math.sin(3 * b)), GU, lambda x, y, z: mi(C["gurkeh"], C["gurke"], (math.hypot(x, y) - .0135) / .003)); o.location = (.041 * math.cos(a), .041 * math.sin(a), .0296 + .0006 * i); o.rotation_euler = (.10 * math.sin(a), -.10 * math.cos(a), 0)
    KE = essen("ketchup", .12, 200, .05, .9, .25, .05); ph = q.uniform(0, 6, 8)       # Ketchup quillt ungleichmäßig heraus
    def ke(u, a):
        t = u * TAU; dr = .0022 + .0016 * max(0, w(a, 2.6, 7) * 2); R = .0490 + .0045 * w(a, 2.0, 4) + dr * .6; return R + dr * 1.5 * math.cos(t), .0322 + dr * .75 * math.sin(t) - .0010 * max(0, w(a, 2.6, 7) * 2)
    scheibe(N, 14, ke, KE, lambda *_: C["ketchup"])
    ZW = essen("zwiebel", .25, 300, .08, .4, .6, .05)
    for _ in range(int(26 * fein) + 4): a = q.uniform(0, TAU); R = q.uniform(.046, .0545); s = q.uniform(.0014, .0026); o = kasten(-s, s, -s, s, -s * .6, s * .6, ZW, .0004); farben(o, lambda *_: C["zwiebel"]); o.location = (R * math.cos(a), R * math.sin(a), q.uniform(.0310, .0340)); o.rotation_euler = q.uniform(-.6, .6, 3)
    dell = lambda a: .0009 * w(a, 1.3, 11)
    def oben(u, a):                                                                    # Deckel: Kuppel mit weicher Kante
        t = u * 6; R = .0555 + .0010 * w(a, 1.6, 2)
        if t < 1: return R * .92 * t + .0001, .0342
        if t < 2: b = (t - 1) * math.pi / 2; return R * (.92 + .08 * math.sin(b)), .0342 + .0065 * (1 - math.cos(b))
        b = (t - 2) / 4 * math.pi / 2; c = max(0, math.cos(b)); rr = R * c ** .80; z = .0407 + .0265 * math.sin(b) ** .92 + dell(a) * math.sin(b); fz = .00016 * fb(math.cos(a) * rr * 900, math.sin(a) * rr * 900, sd, 3) + .0005 * fb(math.cos(a) * rr * 60, math.sin(a) * rr * 60, sd); return rr + .0001, z + fz
    top = scheibe(N, int(110 * fein) + 14, oben, BR, lambda x, y, z: mi(mi(C["krume"], C["hell"], (z - .0345) / .003), mi(C["gold"], C["braun"], (z - .053) / .014 + .5 * fb(x * 45 + sd, y * 45, 2)), (z - .0395 + .003 * fb(x * 60, y * 60, 5)) / .008))
    SE = essen("sesam", .35, 900, .1, .2, .3, .08); k = 0
    while k < sesam:                                                                   # Sesam: Tropfenform, liegt auf der Kuppel
        a, b = q.uniform(0, TAU), math.asin(q.uniform(.42, 1)); R, z = oben((2 + 4 * b / (math.pi / 2)) / 6, a); nr = Vector((math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b) * 1.25)).normalized(); s = q.uniform(.85, 1.15); bpy.ops.mesh.primitive_uv_sphere_add(segments=14 if fein > .5 else 8, ring_count=8 if fein > .5 else 5, radius=1); o = bpy.context.object
        for p in o.data.vertices: x = p.co.x; p.co = (x * .00175 * s, p.co.y * .00105 * s * (1 - .38 * x), p.co.z * .00062 * s)
        r.leg(o, SE, glatt=True); farben(o, lambda *_: mi(C["sesam"], C["gold"], q.uniform(-.2, .35))); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = nr.to_track_quat("Z", "Y") @ Vector((math.cos(k * 2.4), math.sin(k * 2.4), 0)).to_track_quat("X", "Z"); o.location = Vector((R * math.cos(a), R * math.sin(a), z)) + nr * .00030; k += 1
    return [o for o in bpy.data.objects if o not in alt]


def einer(teile):
    """Burger zu einem Netz verbinden (für viele Kopien)"""
    dg = bpy.context.evaluated_depsgraph_get(); bpy.ops.object.select_all(action="DESELECT")
    for o in teile:
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; o.select_set(True)
    bpy.context.view_layer.objects.active = teile[0]; bpy.ops.object.join(); o = bpy.context.object; bpy.ops.object.transform_apply(location=True, rotation=True, scale=True); o["ebene"] = "fest"; return o


def kop(o, ort, dz=0., k=1.0): c = o.copy(); bpy.context.scene.collection.objects.link(c); c.location = ort; c.rotation_euler = (0, 0, dz); c.scale = (k,) * 3; c["ebene"] = "fest"; return c


# ---------------------------------------------------------------- Requisiten
def faehnchen(bild, x, y, z, b=.075, h=.046, hoch=.075, dr=0):
    """Preisfähnchen am Holzspieß, z = Einstichhöhe"""
    alt = set(bpy.data.objects); rohr([(0, 0, -.02), (0, 0, hoch + h * .62)], .0011, stoff("spiess", "#C79A5E", .6, relief=.3, koernung=300), 10); n = 26; V = []
    for j in (0, 1):
        for i in range(n + 1): u = i / n; V.append((-.001 + b * u, .0045 * math.sin(u * 5.0) * u - .0012, hoch - h / 2 + h * j + .0012 * math.sin(u * 6)))
    o = netz(V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], r.bildstoff("f_" + bild, B / f"{bild}.png", .55, 0, relief=(500, .12)), glatt=True); l = o.data.uv_layers.new()
    for q_ in o.data.loops: i = q_.vertex_index; l.data[q_.index].uv = ((i % (n + 1)) / n, i // (n + 1))
    return r.verschmelz([o for o in bpy.data.objects if o not in alt], (x, y, z), (0, 0, dr))


def schein(ort, dr=0, biss=(), k=1.0, welle=.004, name="schein"):
    """100er (eigene Zeichnung), 14,7 × 8,2 cm; biss = [(u, v, Radius)] fehlt im Papier"""
    n, m = 150, 84; V, F, U = [], [], []; W = lambda u, v: any((((u - a) * .147) ** 2 + ((v - b) * .082) ** 2) ** .5 < R + .0011 * math.sin(math.atan2((v - b) * .082, (u - a) * .147) * 9 + a * 30) for a, b, R in biss)
    for j in range(m + 1):
        for i in range(n + 1): u, v = i / n, j / m; V.append(((u - .5) * .147, (v - .5) * .082, .0012 + welle * (.5 + .5 * math.sin(u * 7 + v * 2)) * (.4 + abs(u - .5)) + .0008 * fb(u * 9, v * 6)))
    F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n) if not W((i + .5) / n, (j + .5) / m)]; o = netz(V, F, r.bildstoff(name, B / "schein.png", .6, 0, relief=(700, .1), durch=.12), glatt=True); l = o.data.uv_layers.new()
    for q_ in o.data.loops: i = q_.vertex_index; l.data[q_.index].uv = ((i % (n + 1)) / n, (i // (n + 1)) / m)
    o.location = ort; o.rotation_euler = [math.radians(a) for a in (dr if isinstance(dr, tuple) else (0, 0, dr))]; o.scale = (k,) * 3; return o


def kruemel(x0, x1, y0, y1, z, n, saat=1, s=(.0006, .0022)):
    q = np.random.default_rng(saat); m = essen("broetchen", .42, 700, .22, .10, .10)
    for _ in range(n): o = kugel(q.uniform(x0, x1), q.uniform(y0, y1), z + .0005, q.uniform(*s) * q.uniform(.4, 1), m, .7, 7); farben(o, lambda *_: mi(C["hell"], C["gold"], q.random()))


def cafe(kraft=1.0, dreh_=0, **k): r.himmel(hdri="comfy_cafe", kraft=kraft, dreh=dreh_)


def tisch(z=0., y0=-.6, y1=.5, b=1.2, tex="oak_veneer_01", hell=.75): kasten(-b, b, y0, y1, z - .04, z, stoff("tisch", tex=tex, skala=2.2, hell=hell, satt=1.1, relief=.12, lack=.35, fleck=.1), .006)


def kissen(ort, dr=(0, 0, 0), b=.36, t=.24, druck=5.0, saat=0, mat=None):
    """Kopfkissen: zwei vernähte Stofflagen, mit Luftdruck aufgeblasen (Stoffsimulation) → echte Falten"""
    n, m = 72, 48; V = [(x, y, s * .004 * (0 if i in (0, n) or j in (0, m) else 1)) for s in (1, -1) for j in range(m + 1) for i in range(n + 1) for x, y in [((i / n * 2 - 1) * b, (j / m * 2 - 1) * t)]]; k = (n + 1) * (m + 1); F = [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(m) for i in range(n)]
    o = netz(V, F + [tuple(q + k for q in reversed(f)) for f in F], mat or stoff("kissen", tex="cotton_jersey", skala=3.2, hell=1.9, satt=.12, relief=.25, fleck=.05)); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.mesh.remove_doubles(threshold=.0005); bpy.ops.object.mode_set(mode="OBJECT")
    c = o.modifiers.new("c", "CLOTH"); q = c.settings; q.quality = 6; q.mass = .25; q.tension_stiffness = q.compression_stiffness = 25; q.shear_stiffness = 12; q.bending_stiffness = .35; q.use_pressure = True; q.uniform_pressure_force = druck; q.effector_weights.gravity = .15; q.shrink_min = -.02; c.collision_settings.use_collision = False; c.point_cache.frame_end = 45; sc = bpy.context.scene
    for f in range(1, 46): sc.frame_set(f)
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; mz = sum((v.co for v in me.vertices), Vector()) / len(me.vertices); [setattr(v, "co", v.co - mz) for v in me.vertices]; sc.frame_set(1)
    for p_ in me.polygons: p_.use_smooth = True
    u = o.modifiers.new("s", "SUBSURF"); u.levels = u.render_levels = 2; o.location = ort; o.rotation_euler = [math.radians(a) for a in dr]; return o


def muenze_():
    """1-Euro-Münze (eigene Zeichnung), Ø 23 mm, 2,3 mm dick"""
    G, SI = stoff("muenzgold", "#C99A3C", .28, 1.0, relief=.10, fleck=.18, koernung=500), stoff("muenzsilber", "#BFC3C6", .26, 1.0, relief=.10, fleck=.18, koernung=500); alt = set(bpy.data.objects); dreh([(.0001, 0), (.0112, 0), (.01162, .0004), (.01162, .0019), (.0112, .0023), (.0106, .00205), (.0082, .00205), (.0082, .0001)], 0, 0, 0, G, 72); dreh([(.0081, .00208), (.0001, .00208)], 0, 0, 0, SI, 60)
    for i in range(12): a = i * TAU / 12; kugel(.0094 * math.cos(a), .0094 * math.sin(a), .00205, .0007, G, .5, 8)
    r.schrift("1", -.0014, 0, .0021, .0125, SI, (0, 0, 0), tief=.00025); r.schrift("EURO", .0043, -.0022, .0021, .0028, SI, (0, 0, 0), tief=.0002)
    T_ = [o for o in bpy.data.objects if o not in alt]; bpy.ops.object.select_all(action="DESELECT")
    for o in T_: o.select_set(True)
    bpy.context.view_layer.objects.active = T_[0]; bpy.ops.object.convert(target="MESH"); o = einer(T_); o["ebene"] = "vorlage"; o.location = (0, 0, -9); return o


def stapel(M, n, x, y, z=0., saat=0, wackel=.0004):
    q = np.random.default_rng(int(saat * 97 + n)); sx = sy = 0
    for i in range(n): sx, sy = sx * .9 + q.normal(0, wackel), sy * .9 + q.normal(0, wackel); kop(M, (x + sx, y + sy, z + i * .00232), q.uniform(0, TAU))


# MSCI World in Euro mit Dividenden, 100 = Ende November 2006; Jahresenden 2007 bis 2025, dann Ende November 2026
KURS = [100, 100.3, 62.6, 78.8, 94.1, 91.9, 104.8, 127.0, 151.8, 167.6, 185.6, 199.6, 191.4, 248.8, 264.6, 346.8, 302.4, 361.7, 457.9, 489.0, 567]


def regal(x, z, reihen, voll, sp=10, dx=.125, dz=.105, saat=0, vorl=None):
    """Warmhalteregal: „voll“ Burger, von unten nach oben gefüllt"""
    ST = stoff("edelstahl", "#B9BCBE", .28, 1.0, relief=.05, fleck=.12, koernung=60); b = sp * dx / 2 + .02; V = vorl or [einer(burger(i, .16, 34)) for i in range(4)]; [o.__setitem__("ebene", "vorlage") for o in V]; q = np.random.default_rng(saat); L = leucht("waerme", "#FFB866", 9)
    for j in range(reihen + 1): kasten(x - b, x + b, -.075, .085, z + j * dz - .008, z + j * dz, ST, .002); (kasten(x - b + .01, x + b - .01, .060, .070, z + j * dz - .013, z + j * dz - .009, L, 0) if j else None)
    for s in (-1, 1): kasten(x + s * b - .010, x + s * b + .010, -.075, .085, z - .10, z + reihen * dz + .01, ST, .003)
    kasten(x - b, x + b, .080, .088, z, z + reihen * dz, stoff("rueckwand", "#6E7072", .4, .9, relief=.05, koernung=40), 0); k = 0
    for j in range(reihen):
        for i in range(sp):
            if k < voll: kop(V[q.integers(4)], (x + (i - (sp - 1) / 2) * dx + q.normal(0, .003), q.normal(-.005, .004), z + j * dz), q.uniform(0, TAU), q.uniform(.95, 1.02))
            elif q.random() < .5: kruemel(x + (i - (sp - 1) / 2) * dx - .04, x + (i - (sp - 1) / 2) * dx + .04, -.06, .02, z + j * dz, 2, int(k), (.001, .003))
            k += 1
    return V


def kueche(z1=3.4, y=.5): W = stoff("fliesen", tex="long_white_tiles", skala=.55, hell=.9, satt=.6, relief=.2, lack=.4); flaeche([(-6, y, -.5), (6, y, -.5), (6, y, z1), (-6, y, z1)], W); kasten(-6, 6, -4, y, -.06, 0, stoff("boden", tex="square_tiles_02", skala=.8, hell=.45, satt=.5, relief=.15, lack=.4), 0)


def lokal(y=1.5, hoch=.50):
    """Hintergrund am Tisch: Fliesenwand mit rotem Sockel, rote Lampen, warme Regale (liegt in der Unschärfe)"""
    flaeche([(-4, y, -1), (4, y, -1), (4, y, 3), (-4, y, 3)], stoff("fliesen", tex="long_white_tiles", skala=.55, hell=.9, satt=.6, relief=.2, lack=.4)); kasten(-4, 4, y - .03, y, -1, .10, stoff("sockel", "#8E1B22", .4, relief=.05, lack=.5), 0); RL, BI, W_ = stoff("lampenrot", "#A3222B", .35, lack=.5), leucht("birne", "#FFCF90", 45), leucht("waerme", "#FFB866", 6)
    for x in (-.52, .02, .56): dreh([(.02, .14), (.045, .115), (.12, 0), (.117, 0), (.04, .11)], x, y - .35, hoch, RL, 48); zyl(x, y - .35, hoch + .13, 3, .004, stoff("kabel", "#222222")); kugel(x, y - .35, hoch + .035, .035, BI); r.lampe((x, y - .35, hoch - .02), (x, y - .1, -1), .2, 9, "#FFCF98", "DISK")
    [kasten(-.62, .62, y - .02, y - .005, z, z + .010, W_, 0) for z in (.20, .32)]


def auftakt(fahne=0., flug=0):
    """Burger ganz nah; fahne = Höhe über dem Einstich, flug = wegspringende Sesamkörner"""
    tisch(y1=.08); e = r.verschmelz(burger(0, 1.6, 230)); e.location = (.002, 0, .0); e.rotation_euler[2] = .3; f = faehnchen("fahne1", .012, -.012, .062 + fahne, .056, .037, .040, 6); f.rotation_euler[1] = math.radians(-9 if fahne else 0); kruemel(-.09, .09, -.10, -.03, 0, 60); lokal(); cafe(.35, 160); r.lampe((-.35, -.40, .50), (0, 0, .03), .25, 5.5, "#FFE2BC"); r.lampe((.40, .30, .35), (0, 0, .04), .2, 5, "#FFD0A0"); r.lampe((.25, -.5, .15), (0, 0, .03), .3, 1.0, "#DCE8FF"); q = np.random.default_rng(5); SE = stoff("sesamflug", "#EBD9AE", .5, relief=.05)
    for i in range(flug): w, d = q.uniform(0, TAU), q.uniform(.012, .055); o = kugel(0, 0, 0, .0017, SE); o.scale = (1.5, 1, .6); o.location = (.012 + d * math.cos(w), -.012 + d * .6 * math.sin(w), .068 + q.uniform(.002, .038)); o.rotation_euler = q.uniform(-3, 3, 3)


@szene(c=(0, -.185, .070, 92, 0), blende=.0020, fokus=(0, -.045, .045), licht=.0, vorn=.28)
def hook0(): auftakt(.034)


@szene(c=(0, -.190, .066, 93, 0), blende=.0020, fokus=(0, -.045, .045), licht=.0, vorn=.285)
def hook1(): auftakt(0, 46)


@szene(c=(0, -.215, .062, 94, 0), blende=.0020, fokus=(0, -.045, .045), licht=.0, vorn=.31)
def hook(): auftakt()


@szene(c=(0, -.62, .31, 77, 0), blende=.0028, fokus=(0, -.12, .03), licht=.0, vorn=.80)
def biss():
    tisch(y1=.16); e = r.verschmelz(burger(0, 1.2, 230), k=1.12); e.location = (.115, -.09, 0); e.rotation_euler[2] = .3; faehnchen("fahne1", .125, -.10, .070, .062, .041, .042, 6); schein((-.035, -.215, .0005), 9, [(1.0, .80, .021), (.93, .42, .019), (1.03, .10, .017)], 1.35); kruemel(.0, .15, -.27, -.15, 0, 70, 2); lokal(1.5, .62); cafe(.35, 160); r.lampe((-.5, -.6, .8), (0, -.1, .03), .3, 13, "#FFE2BC"); r.lampe((.6, .4, .5), (0, 0, .04), .3, 12, "#FFD0A0")


@szene(c=(0, -1.95, 1.38, 90, 0), blende=.006, fokus=(0, .1, 1.3), licht=-.1)
def theke():
    kueche(y=1.0); H = stoff("thekenholz", tex="dark_wood", skala=1.1, hell=.9, satt=.9, relief=.2, lack=.3); kasten(-3, 3, -.02, .55, 0, .96, stoff("thekenrot", "#A3222B", .35, relief=.05, fleck=.08, lack=.5), .01); kasten(-3, 3, -.06, .60, .96, 1.0, H, .01); ST = stoff("rahmen", "#26282B", .4, .8, relief=.05)
    kasten(-.71, .71, .93, .99, 1.55, 2.38, ST, .015); flaeche([(-.68, .925, 1.58), (.68, .925, 1.58), (.68, .925, 2.345), (-.68, .925, 2.345)], r.bildstoff("tafel", B / "tafel06.png", .4, .85)); modell("CashRegister_01", (.40, .22, 1.0), 0, .95); schein((.02, .05, 1.0015), 12, (), 1.5); v = burger(2, .7, 90); e = r.verschmelz(v); e.location = (-.33, .20, 1.0); faehnchen("fahne1", -.33, .19, 1.062, .075, .050, .05, 4)
    for x in (-.75, 0, .75): r.lampe((x, .3, 2.6), (x, .3, 0), .25, 22, "#FFDDB0", "DISK")
    r.lampe((-1.6, -2.2, 2.6), (0, .3, 1.2), 1.2, 60, "#FFEBD2"); cafe(.35, 100)


@szene(c=(0, -2.0, 1.20, 90, 0), blende=.004, fokus=(0, 0, 1.2), licht=.0)
def hundert(): kueche(); regal(0, .80, 10, 100); r.lampe((-1.6, -2.4, 2.6), (0, 0, 1.2), 1.2, 75, "#FFEBD2"); r.lampe((1.8, -1.2, 1.6), (0, 0, 1.2), .8, 22, "#FFD2A0"); cafe(.30, 100)


@szene(c=(0, -2.0, 1.20, 90, 0), blende=.004, fokus=(0, 0, 1.2), licht=-.1)
def vierzig(): kueche(); regal(0, .80, 10, 40); r.lampe((-1.6, -2.4, 2.6), (0, 0, 1.2), 1.2, 60, "#E8EEFF"); r.lampe((1.8, -1.2, 1.6), (0, 0, 1.2), .8, 16, "#FFD2A0"); cafe(.25, 100)


@szene(c=(.05, -.235, .075, 91, 9), blende=.0024, fokus=(0, -.045, .06), licht=-.1)
def teuer():
    tisch(tex="dark_wood", hell=1.1); e = r.verschmelz(burger(1, 1.6, 230)); e.rotation_euler[2] = -.6; faehnchen("fahne250", -.028, -.012, .061, .072, .047, .046, -4); kruemel(-.09, .09, -.10, -.03, 0, 50, 4); lokal(1.3, .52); cafe(.22, 40); r.lampe((.35, -.45, .45), (0, 0, .03), .22, 6, "#FFE2BC"); r.lampe((-.40, .30, .35), (0, 0, .04), .2, 7, "#FF9A7A"); r.lampe((-.3, -.5, .15), (0, 0, .03), .3, .8, "#DCE8FF")


def bett(z=.5):
    LA = stoff("laken", tex="rough_linen", skala=2.2, hell=1.0, satt=.6, relief=.25, fleck=.08, ton="#7F9CC4", tonf=.85); X, Y = np.linspace(-1.4, 1.4, 260), np.linspace(-.72, .34, 130); n = len(X); V = [(x, y, z + .016 * fb(x * 2.6, y * 4) + .010 * abs(fb(x * 5 + y * 3, y * 2.4, 4))) for y in Y for x in X]; netz(V, [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(Y) - 1) for i in range(n - 1)], LA, glatt=True); kasten(-1.4, 1.4, -.70, .32, .1, z - .03, LA, .05)
    kasten(-1.0, 1.0, .33, .38, .2, .86, stoff("kopfteil", tex="dark_wood", skala=1.4, hell=1.3, satt=1.0, relief=.2, lack=.3), .015); kasten(-6, 6, 2.0, 2.1, -.2, 4, stoff("wandblau", tex="painted_plaster_wall", skala=.6, hell=.9, satt=.5, ton="#9DB2D2", tonf=.8), 0); ME = stoff("messing", "#B98A45", .3, 1.0, relief=.05); dreh([(.001, 0), (.05, 0), (.05, .012), (.012, .02), (.010, .16)], -.40, .75, .82, ME, 40); dreh([(.13, 0), (.085, .16)], -.40, .75, .95, leucht("schirm", "#FFB870", 3.2), 48); kasten(-.8, -.1, .55, 1.0, .0, .82, stoff("nacht", tex="dark_wood", skala=1.6, hell=.9), .01)
    r.lampe((-.40, .70, 1.12), (0, -.1, .5), .15, 9, "#FFB670", "DISK"); r.lampe((-1.2, -.9, 1.7), (0, 0, .5), .4, 20, "#FFD3A0"); r.lampe((1.3, .4, 1.9), (0, 0, .5), .4, 16, "#8FB2FF"); r.himmel(hdri="hotel_room", kraft=.12, dreh=0)


@szene(c=(0, -1.02, .90, 78, 0), blende=.005, fokus=(0, -.16, .58), licht=.0, vorn=1.27)
def kissen_zu(): bett(); kissen((.03, -.08, .585), (0, 0, -3), .33, .22); schein((-.13, -.33, .512), (4, -3, 14), (), 1.45)


@szene(c=(0, -.92, .98, 64, 0), blende=.005, fokus=(0, -.20, .54), licht=.0, vorn=1.10)
def kissen_auf(): bett(); kissen((.03, .13, .74), (58, 0, -5), .33, .21, 5.0, 4); schein((-.01, -.24, .520), (0, 0, 7), [(1.0, .82, .020), (.90, .45, .022), (1.02, .05, .020), (.72, 1.02, .017), (.60, -.02, .013)], 1.95, .006); kruemel(.06, .19, -.34, -.14, .515, 40, 7)


@szene(c=(0, -.78, .30, 84, 0), blende=.0035, fokus=(0, -.05, .1), licht=-.1, vorn=1.02)
def korb():
    tisch(y1=.24, y0=-.5); e = r.verschmelz(burger(0, 1.0, 180), k=1.15); e.location = (-.165, -.14, 0); faehnchen("plus150", -.165, -.15, .070, .088, .056, .055, 6); modell("wicker_basket_01", (.11, .02, 0), 10, .62)
    modell("croissant", (.02, -.20, 0), 30, 1.0); modell("food_apple_01", (.13, -.20, 0), 0, 1.0); modell("food_apple_01", (.20, -.17, 0), 120, .95); modell("croissant", (.08, .0, .070), -20, 1.0); modell("food_apple_01", (.16, .03, .068), 40, 1.0); modell("food_apple_01", (.09, .06, .066), 90, .95); faehnchen("plus50", .105, -.03, .115, .10, .064, .08, -5); r.himmel(hdri="brown_photostudio_02", kraft=1.25, dreh=240); r.lampe((-.6, -.7, .9), (0, 0, .05), .35, 12, "#FFEBD2")


@szene(c=(0, -.92, .40, 90, 0), blende=.0040, fokus=(.05, -.10, .36), licht=.0, vorn=1.05)
def globus():
    """Weltkugel als Sparbüchse: der Schein steckt oben im Schlitz, 1.249 Lichter = Firmen im Index (November 2026)"""
    tisch(y1=.11, tex="dark_wood", hell=.9); L = np.load(B / "welt.npy"); R, X, Z = .170, .085, .335; d0 = math.radians(-52); nx, ny = 360, 180; V, F, U = [], [], []
    ne = math.radians(26)
    def P(lo, la, q=R): x, y, z = q * math.cos(la) * math.cos(lo + d0), q * math.cos(la) * math.sin(lo + d0), q * math.sin(la); return X + x, y * math.cos(ne) - z * math.sin(ne), Z + y * math.sin(ne) + z * math.cos(ne)
    land = lambda lo, la: L[min(2047, int((.5 - la / math.pi) * 2048)), int((lo / TAU + .5) % 1 * 4096) % 4096]
    m = r.bildstoff("weltkarte", B / "welt.png", .30, 0, lack=.5); k = r.K(m); bi = next(n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"); k.v(k.mix(bi.outputs[0], r.rgb("#0F2A4A"), r.rgb("#8A6230")), k.b.inputs["Base Color"]); k.v(bi.outputs[0], k.b.inputs["Metallic"]); bp = k.n("Bump", _Strength=.5, _Distance=.002); k.v(bi.outputs[0], bp.inputs["Height"]); k.v(bp.outputs[0], k.b.inputs["Normal"])
    for j in range(ny + 1):
        for i in range(nx + 1): lo, la = (i / nx - .5) * TAU, (j / ny - .5) * math.pi; V.append(P(lo, la))
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; o = netz(V, F, m, glatt=True); l = o.data.uv_layers.new()
    for q_ in o.data.loops: i = q_.vertex_index; l.data[q_.index].uv = ((i % (nx + 1)) / nx, (i // (nx + 1)) / ny)
    LI = leucht("firma", "#FFD890", 2.2); q = np.random.default_rng(2); n = 0; ORTE = [(-74, 41, 9, 330), (-88, 42, 7, 170), (-97, 32, 6, 130), (-120, 38, 5, 150), (-83, 34, 5, 80), (-79, 44, 4, 80), (-1, 52, 3, 80), (8, 49, 5, 140), (14, 58, 5, 45), (138, 36, 3, 180), (147, -35, 5, 50), (114, 23, 1.5, 25)]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.0008); vo = r.leg(bpy.context.object, LI); vo["ebene"] = "vorlage"
    for lo, la, st, anz in ORTE:
        c_ = 0
        while c_ < anz and n < 1249:
            a, b_ = math.radians(lo + q.normal(0, st)), math.radians(la + q.normal(0, st * .6))
            if land(a, b_) or q.random() < .04: kop(vo, P(a, b_, R + .0008), 0, q.uniform(.7, 1.5)); c_ += 1; n += 1
    ME = stoff("messing", "#B98A45", .3, 1.0, relief=.05); dreh([(.001, 0), (.10, 0), (.10, .012), (.03, .03), (.016, .06), (.016, .165)], X, 0, 0, ME, 64); rohr([(X + (R + .012) * math.cos(a), .0, Z + (R + .012) * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2 - .5, 40)], .005, ME, 16); kasten(X - .062, X + .062, -.007, .007, Z + R - .004, Z + R + .006, ME, .002); kasten(X - .055, X + .055, -.0025, .0025, Z + R, Z + R + .0066, stoff("schlitz", "#050505", .9, relief=0), 0)
    schein((X, 0, Z + R + .034), (90, 0, 0), (), .70, .003); r.himmel(hdri="lythwood_room", kraft=.22, dreh=180); r.lampe((-.6, -.7, .9), (X, 0, Z), .3, 14, "#FFE0B8"); r.lampe((.7, .4, .7), (X, 0, Z), .3, 16, "#8FB6FF")


def reihe(): M_ = muenze_(); [stapel(M_, round(v / 4), (i - 10) * .0272, 0, 0, i) for i, v in enumerate(KURS)]; return M_


@szene(c=(0, -.83, .235, 90, 0), blende=.0022, fokus=(0, 0, .15), licht=.0, vorn=.88)
def muenzen(): tisch(y1=.12, tex="dark_wood", hell=1.0); reihe(); r.himmel(hdri="lythwood_room", kraft=.38, dreh=90); r.lampe((-.5, -.8, .9), (0, 0, .1), .3, 16, "#FFE6C4"); r.lampe((.7, .3, .6), (.2, 0, .2), .3, 14, "#FFC98A"); r.lampe((0, -1.0, .2), (0, 0, .1), .5, 2, "#DCE8FF")


@szene(c=(-.205, -.27, .075, 88, 0), blende=.0026, fokus=(-.215, 0, .04), licht=-.2, vorn=.32)
def absturz():
    tisch(y1=.12, tex="dark_wood", hell=.8); M_ = reihe(); q = np.random.default_rng(6); x = (2 - 10) * .0272
    for i in range(11): a, R = q.uniform(math.pi, TAU), q.uniform(.028, .085); kop(M_, (x + R * math.cos(a) * 1.1, R * math.sin(a) * .9 - .005, .0002 + (i % 2) * .0023), q.uniform(0, TAU))
    for i in range(8): o = kop(M_, (x + q.uniform(-.050, .050), q.uniform(-.055, .01), .045 + .009 * i + q.uniform(0, .02)), 0); o.rotation_euler = q.uniform(-1.4, 1.4, 3)
    r.himmel(hdri="lythwood_room", kraft=.22, dreh=180); r.lampe((-.6, -.5, .5), (x, 0, .04), .2, 7, "#FFD9B0"); r.lampe((.1, .35, .3), (x, 0, .04), .2, 6, "#FF6A55"); r.lampe((-.1, -.6, .2), (x, 0, .03), .3, .8, "#C8DCFF")


@szene(c=(.0, -.46, .20, 84, 0), blende=.0022, fokus=(-.05, 0, .12), licht=.1, vorn=.62, nebel=(.55, 1.7, "#A9B4C4"))
def nebel():
    tisch(y0=-.7, y1=6, tex="dark_wood", hell=.9, b=3); M_ = muenze_(); [stapel(M_, round(v / 6), -.135 + i * .030, .02 - i * .008, 0, i) for i, v in enumerate((361.7, 457.9, 489, 567))]
    for i, (n, x, y) in enumerate((("j2027", .035, .10), ("j2036", .085, .42), ("j2046", -.03, .95))): k = 1 + i * .55; zyl(x, y, 0, .004, .020 * k, stoff("messing", "#B98A45", .3, 1.0, relief=.05)); faehnchen(n, x, y, .0, .085 * k, .054 * k, .075 * k, 6)
    r.himmel(hdri="snowy_field", kraft=.8, dreh=200); r.lampe((-.6, -.7, .8), (-.1, 0, .15), .3, 12, "#FFE6C4"); r.lampe((.8, 2.4, 1.6), (0, .5, .1), .8, 60, "#D5E1F5")


@szene(c=(0, -.72, .29, 80, 0), blende=.0030, fokus=(0, -.12, .06), licht=.0, vorn=.86)
def frage():
    tisch(y1=.12); modell("croissant", (-.150, -.16, 0), 20, 1.0); faehnchen("frage", -.165, -.16, .045, .066, .042, .045, 6); e = r.verschmelz(burger(0, 1.2, 230), k=1.05); e.location = (.0, -.23, 0); faehnchen("fahne250", .002, -.24, .066, .062, .040, .036, 4); modell("carrot_cake", (.140, -.13, 0), -20, .62); faehnchen("frage", .125, -.14, .062, .066, .042, .045, -6); modell("food_apple_01", (-.075, -.03, 0), 0, 1.0); kruemel(-.18, .18, -.30, -.14, 0, 60, 9); lokal(1.5, .62); cafe(.35, 160); r.lampe((-.5, -.6, .8), (0, -.1, .03), .3, 13, "#FFE2BC"); r.lampe((.6, .4, .5), (0, 0, .04), .3, 12, "#FFD0A0")


@szene(c=(-.10, -2.55, .85, 106, 0), blende=.004, fokus=(0, 0, 1.5), licht=.0)
def turm(): kueche(4.5); regal(.16, .45, 23, 226, saat=3); r.lampe((-1.6, -2.4, 3.0), (0, 0, 1.6), 1.4, 95, "#FFEBD2"); r.lampe((1.8, -1.2, 1.2), (0, 0, 1.4), .8, 26, "#FFD2A0"); cafe(.30, 100)


@szene(c=(0, -3.95, 1.50, 90, 0), blende=.004, fokus=(0, 0, 1.4), licht=.0)
def vergleich(): kueche(4.5); V = regal(-.72, .32, 4, 40); regal(.72, .32, 23, 226, saat=3, vorl=V); r.lampe((-2.2, -3.4, 3.4), (0, 0, 1.4), 1.6, 190, "#FFEBD2"); r.lampe((2.6, -1.6, 1.6), (.7, 0, 1.4), .9, 34, "#FFD2A0"); cafe(.30, 100)


def lauf(S):
    a = sys.argv; opt = lambda n, d: type(d)(a[a.index(n) + 1]) if n in a else d; Z = Path(a[1]); Z.mkdir(parents=True, exist_ok=True)
    for n in (S if a[2] == "alle" else a[2].split(",")):
        f, k = S[n]; r.neu(); f(); c = k["c"]; r.werte(opt("--proben", 48), k["licht"], faden=opt("--faden", 2)); fo = k["fokus"]; ka = r.kamera(c, 1.0, max(.02, (Vector(fo) - Vector(c[:3])).length), k["blende"], opt("--skala", .6)); ka.data.clip_start = .005; r.sichtbar(lambda e: (e != "vorlage",) * 2); r.rendern(Z / f"{n}.png")
        if k.get("vorn"): r.tiefe(Z / f"{n}_t.exr")
        (Z / f"{n}.json").write_text(json.dumps({q: k[q] for q in ("vorn", "nebel") if q in k})); print("fertig", n, flush=True)


if __name__ == "__main__": lauf(S)
