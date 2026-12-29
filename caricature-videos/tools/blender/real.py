"""Baukasten „Echt“: fotorealistische Modelle und Materialien für Cycles (Talks-Videos). Einheit wie in worlds*.py: x rechts, y weg von der Kamera, z oben.

Materialien: `stoff(name, …)` nimmt gescannte Texturen aus $REAL/tex (Poly Haven, CC0), sonst Rauschen als Ersatz.
Zehn Bausteine für Realismus: Relief, echte Materialien, verstreute Details, weiche Schatten, Spiegelungen, Lichtstrahlen, Partikel, Tiefenunschärfe, Farblook, passender Ton.
"""
import math
import os
from pathlib import Path

import bpy
import bmesh  # erst nach bpy verfügbar
import numpy as np
from mathutils import Matrix, Vector

REAL = Path(os.environ.get("REAL", "/tmp/claude-0/real")); TEX = REAL / "tex"; FONT = REAL / "fonts"
TAU = math.tau; M = {}; LAYER = ["fest"]


def neu():
    bpy.ops.wm.read_factory_settings(use_empty=True); M.clear(); LAYER[0] = "fest"; s = bpy.context.scene; s.render.engine = "CYCLES"; s.world = bpy.data.worlds.new("w"); return s


class ebene:
    """with ebene("jet"): …  → alles darin wird als eigenes Freistellbild gerendert"""
    def __init__(s, n): s.n = n
    def __enter__(s): s.a = LAYER[0]; LAYER[0] = s.n
    def __exit__(s, *a): LAYER[0] = s.a


def rgb(h):
    if not isinstance(h, str): return tuple(h)
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x < 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in v)


# ------------------------------------------------------------------------------------------------ Materialien
class K:
    """kleine Hilfe für Material-Knoten"""
    def __init__(s, m): s.t = m.node_tree; s.b = next(n for n in s.t.nodes if n.type == "BSDF_PRINCIPLED"); s.o = next(n for n in s.t.nodes if n.type == "OUTPUT_MATERIAL")
    def n(s, art, **k):
        x = s.t.nodes.new("ShaderNode" + art)
        for a, v in k.items():
            if a.startswith("_"): x.inputs[a[1:].replace("_", " ")].default_value = v
            else: setattr(x, a, v)
        return x
    def v(s, a, b): s.t.links.new(a, b)
    def mix(s, f, a, b, art="MIX"):
        x = s.t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = art; q = [i for i in x.inputs if i.enabled]
        for i, w in zip(q, (f, a, b)):
            if hasattr(w, "links"): s.v(w, i)
            else: i.default_value = w if i.type == "VALUE" else (*w[:3], 1)
        return next(o for o in x.outputs if o.enabled)
    def rampe(s, f, *p):
        x = s.n("ValToRGB"); e = x.color_ramp.elements
        while len(e) < len(p): e.new(0.5)
        for q, (a, c) in zip(e, p): q.position = a; q.color = (*((c,) * 3 if not isinstance(c, tuple) else c), 1)
        s.v(f, x.inputs[0]); return x.outputs[0]


def stoff(name, farbe="#888888", rau=0.5, metall=0.0, tex=None, skala=1.0, relief=0.3, fleck=0.15, koernung=6.0, ton=None, tonf=0.0, lack=0.0, streu=0.0, drehung=0.0, hell=1.0, satt=1.0):
    """Material: gescannte Textur (tex) oder Farbe mit Flecken, Schmutz und feinem Relief"""
    if name in M: return M[name]
    m = bpy.data.materials.new(name); M[name] = m; k = K(m); b = k.b; b.inputs["Metallic"].default_value = metall; b.inputs["Roughness"].default_value = rau; b.inputs["Coat Weight"].default_value = lack; b.inputs["Coat Roughness"].default_value = 0.08
    c = k.n("TexCoord"); mp = k.n("Mapping"); k.v(c.outputs["Object"], mp.inputs[0]); mp.inputs["Scale"].default_value = (skala,) * 3; mp.inputs["Rotation"].default_value = (0, 0, drehung)
    f = {a: next((p for p in (TEX / f"{tex}_{a}_2k.jpg", TEX / f"{tex}_{a}.jpg") if p.exists()), None) for a in ("diff", "rough", "nor_gl", "disp")} if tex else {}
    if f.get("diff"):
        def bild(a, farbig=False):
            i = k.n("TexImage", projection="BOX", projection_blend=0.25); i.image = bpy.data.images.load(str(f[a]), check_existing=True); i.image.colorspace_settings.name = "sRGB" if farbig else "Non-Color"; k.v(mp.outputs[0], i.inputs[0]); return i.outputs[0]
        g = k.n("TexNoise", _Scale=0.35, _Detail=4.0); k.v(c.outputs["Object"], g.inputs[0]); d = bild("diff", True)
        if hell != 1 or satt != 1: hs = k.n("HueSaturation", _Saturation=satt, _Value=hell); k.v(d, hs.inputs["Color"]); d = hs.outputs[0]
        if name == "schnee": d = k.mix(.80, d, (.84, .87, .92), "MIX")
        if ton: d = k.mix(tonf, d, rgb(ton), "MULTIPLY") if tonf < 1 else k.mix(1.0, d, rgb(ton), "MULTIPLY")
        k.v(k.mix(fleck, d, k.rampe(g.outputs[0], (0.3, 0.45), (0.7, 1.0)), "MULTIPLY"), b.inputs["Base Color"])
        if f.get("rough"): k.v(bild("rough"), b.inputs["Roughness"])
        if f.get("disp") or f.get("nor_gl"):
            h = bild("disp") if f.get("disp") else bild("diff"); bp = k.n("Bump", _Strength=min(1, relief * 2), _Distance=0.05 / skala); k.v(h, bp.inputs["Height"]); k.v(bp.outputs[0], b.inputs["Normal"])
        return m
    n1 = k.n("TexNoise", _Scale=koernung * 0.12, _Detail=8.0, _Roughness=0.6); n2 = k.n("TexNoise", _Scale=koernung * 4, _Detail=6.0, _Roughness=0.7)
    for n in (n1, n2): k.v(mp.outputs[0], n.inputs[0])
    F = rgb(farbe); k.v(k.mix(k.rampe(n1.outputs[0], (0.35, 0.0), (0.7, 1.0)), tuple(x * (1 - fleck) for x in F), tuple(min(1, x * (1 + fleck * 0.6)) for x in F)), b.inputs["Base Color"])
    r = k.n("MapRange", _To_Min=max(0.02, rau - 0.12 * min(1, fleck * 5)), _To_Max=min(1, rau + 0.12 * min(1, fleck * 5))); k.v(n1.outputs[0], r.inputs[0]); k.v(r.outputs[0], b.inputs["Roughness"])
    if relief: bp = k.n("Bump", _Strength=relief, _Distance=0.01); k.v(n2.outputs[0], bp.inputs["Height"]); k.v(bp.outputs[0], b.inputs["Normal"])
    return m


def bildstoff(name, pfad, rau=0.5, leucht=0.0, metall=0.0, relief=None, lack=0.0, durch=0.0):
    """Material mit einem Bild über UV (Bildschirm, Flagge, Schild, Karte)"""
    if name in M: return M[name]
    m = bpy.data.materials.new(name); M[name] = m; k = K(m); b = k.b; i = k.n("TexImage", interpolation="Cubic", extension="EXTEND"); i.image = bpy.data.images.load(str(pfad), check_existing=True); k.v(i.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rau; b.inputs["Metallic"].default_value = metall; b.inputs["Coat Weight"].default_value = lack; b.inputs["Coat Roughness"].default_value = 0.03
    if leucht: k.v(i.outputs[0], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = leucht; k.v(k.mix(1.0, i.outputs[0], (0.05, 0.05, 0.05), "MULTIPLY"), b.inputs["Base Color"])
    if relief: c = k.n("TexCoord"); w = k.n("TexNoise", _Scale=relief[0], _Detail=6.0); k.v(c.outputs["Object"], w.inputs[0]); bp = k.n("Bump", _Strength=relief[1], _Distance=0.02); k.v(w.outputs[0], bp.inputs["Height"]); k.v(bp.outputs[0], b.inputs["Normal"])
    if durch:
        t = k.n("BsdfTranslucent"); k.v(i.outputs[0], t.inputs[0]); x = k.n("MixShader", _Fac=durch); k.v(b.outputs[0], x.inputs[1]); k.v(t.outputs[0], x.inputs[2]); k.v(x.outputs[0], k.o.inputs[0])
    return m


def glas(name="glas", farbe="#ffffff", rau=0.02):
    if name in M: return M[name]
    m = bpy.data.materials.new(name); M[name] = m; b = K(m).b; b.inputs["Base Color"].default_value = (*rgb(farbe), 1); b.inputs["Transmission Weight"].default_value = 1; b.inputs["Roughness"].default_value = rau; return m


def leucht(name, farbe, kraft):
    if name in M: return M[name]
    m = bpy.data.materials.new(name); M[name] = m; b = K(m).b; b.inputs["Emission Color"].default_value = (*rgb(farbe), 1); b.inputs["Emission Strength"].default_value = kraft; b.inputs["Base Color"].default_value = (0, 0, 0, 1); return m


# ------------------------------------------------------------------------------------------------ Formen
def leg(o, mat=None, glatt=False, fase=0.0, teile=3, unter=0):
    o["ebene"] = LAYER[0]
    if mat: o.data.materials.append(mat)
    if o.type == "MESH":
        if fase: b = o.modifiers.new("b", "BEVEL"); b.width = fase; b.segments = teile; b.limit_method = "ANGLE"; b.angle_limit = math.radians(35); b.harden_normals = False
        if unter: u = o.modifiers.new("s", "SUBSURF"); u.levels = u.render_levels = unter
        if glatt or fase or unter:
            for p in o.data.polygons: p.use_smooth = True
            if not unter: e = o.modifiers.new("e", "EDGE_SPLIT"); e.split_angle = math.radians(40); e.use_edge_sharp = False
    return o


def netz(v, f, mat, **k):
    me = bpy.data.meshes.new("n"); me.from_pydata([tuple(map(float, p)) for p in v], [], [tuple(int(i) for i in q) for q in f]); me.update(); o = bpy.data.objects.new("n", me); bpy.context.scene.collection.objects.link(o); return leg(o, mat, **k)


def kasten(x0, x1, y0, y1, z0, z1, mat, fase=0.02, **k): return netz([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, fase=fase, **k)


def dreh(profil, x, y, z, mat, n=64, achse="z", glatt=True, **k):
    """Drehkörper aus (Radius, Höhe)"""
    v, f = [], []; p = len(profil)
    for i in range(n):
        a = TAU * i / n; c, s = math.cos(a), math.sin(a)
        for r, h in profil: q = (r * c, r * s, h); v.append((x + q[0], y + q[1], z + q[2]) if achse == "z" else (x + q[0], y + q[2], z + q[1]) if achse == "y" else (x + q[2], y + q[0], z + q[1]))
    for i in range(n):
        for j in range(p - 1): a, b = i * p + j, (i + 1) % n * p + j; f.append((a, b, b + 1, a + 1) if achse != "y" else (a, a + 1, b + 1, b))
    if profil[0][0] > 1e-6: f.append([i * p for i in range(n)][::-1])
    if profil[-1][0] > 1e-6: f.append([i * p + p - 1 for i in range(n)])
    return netz(v, f, mat, glatt=glatt, **k)


def zyl(x, y, z0, z1, r, mat, r2=None, n=48, fase=0.0, achse="z"):
    r2 = r if r2 is None else r2; q = min(fase, abs(z1 - z0) / 3, r / 2) or min(r, abs(z1 - z0)) * 0.04
    return dreh([(r - q, 0), (r, q), (r2, z1 - z0 - q), (max(r2 - q, 1e-4), z1 - z0)], *((x, y, z0) if achse == "z" else (x, z0, y) if achse == "y" else (z0, x, y)), mat, n, achse)


def rohr(pkt, r, mat, n=12, rund=True, zu=False):
    c = bpy.data.curves.new("r", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = max(1, n // 4); c.use_fill_caps = True; s = c.splines.new("NURBS" if rund and len(pkt) > 3 else "POLY"); s.points.add(len(pkt) - 1); s.use_cyclic_u = zu
    for p, q in zip(s.points, pkt): p.co = (*q, 1)
    if s.type == "NURBS": s.use_endpoint_u = True; s.order_u = 4; s.resolution_u = 6
    o = bpy.data.objects.new("r", c); bpy.context.scene.collection.objects.link(o); return leg(o, mat)


def kugel(x, y, z, r, mat, sz=1.0, n=48): bpy.ops.mesh.primitive_uv_sphere_add(segments=n, ring_count=n // 2, radius=r, location=(x, y, z)); o = bpy.context.object; o.scale = (1, 1, sz); return leg(o, mat, glatt=True)


def schrift(t, x, y, z, h, mat, dreh=(90, 0, 0), font="inter.otf", tief=0.01, mitte=True):
    c = bpy.data.curves.new("t", "FONT"); c.body = t; p = FONT / font
    if p.exists(): c.font = bpy.data.fonts.load(str(p), check_existing=True)
    c.size = h; c.extrude = tief; c.align_x = "CENTER" if mitte else "LEFT"; c.align_y = "CENTER"; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = [math.radians(a) for a in dreh]; return leg(o, mat)


def flaeche(p, mat, teile=1, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    """Viereck mit UV: Punkte unten links, unten rechts, oben rechts, oben links"""
    P = [Vector(q) for q in p]; n = teile; v, f, U = [], [], []
    for j in range(n + 1):
        for i in range(n + 1): a, b = i / n, j / n; v.append(P[0].lerp(P[1], a).lerp(P[3].lerp(P[2], a), b)); U.append([(uv[0][c] * (1 - a) + uv[1][c] * a) * (1 - b) + (uv[3][c] * (1 - a) + uv[2][c] * a) * b for c in (0, 1)])
    for j in range(n):
        for i in range(n): a = j * (n + 1) + i; f.append((a, a + 1, a + n + 2, a + n + 1))
    o = netz(v, f, mat); l = o.data.uv_layers.new()
    for q in o.data.loops: l.data[q.index].uv = U[q.vertex_index]
    return o


def loft(ringe, mat, zu=True, glatt=True, **k):
    """Ringe gleicher Punktzahl → Körper"""
    n = len(ringe[0]); v = [p for r in ringe for p in r]; f = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(ringe) - 1) for j in range(n)]
    if zu: f += [tuple(range(n))[::-1], tuple((len(ringe) - 1) * n + j for j in range(n))]
    return netz(v, f, mat, glatt=glatt, **k)


def verschmelz(obj, ort=(0, 0, 0), dreh=(0, 0, 0), k=1.0, spiegel=False):
    """Gruppe von Objekten unter ein leeres Objekt hängen → bewegen/drehen/skalieren"""
    e = bpy.data.objects.new("grp", None); bpy.context.scene.collection.objects.link(e)
    for o in obj:
        if o.parent is None: o.parent = e
    e.location = ort; e.rotation_euler = [math.radians(a) for a in dreh]; e.scale = (k * (-1 if spiegel else 1), k, k); return e


class gruppe:
    """with gruppe() as g: …; g.setz(ort, dreh, k)"""
    def __enter__(s): s.v = set(bpy.data.objects); return s
    def __exit__(s, *a): s.o = [o for o in bpy.data.objects if o not in s.v]
    def setz(s, ort=(0, 0, 0), dreh=(0, 0, 0), k=1.0): return verschmelz(s.o, ort, dreh, k)


def kopie(e, ort, dreh=(0, 0, 0), k=1.0):
    """Gruppe verdoppeln (gleiche Netze)"""
    kinder = []
    for o in e.children: c = o.copy(); c.parent = None; bpy.context.scene.collection.objects.link(c); c["ebene"] = LAYER[0]; kinder.append(c)
    return verschmelz(kinder, ort, dreh, k)


# ------------------------------------------------------------------------------------------------ Modelle
def jet():
    """Tarnkappen-Kampfjet ohne Kennung, Nase nach -y, Länge rund 4 (Mitte im Ursprung, Oberseite +z)"""
    G = stoff("jetgrau", "#767D84", 0.46, 0.15, relief=0.03, fleck=0.12, koernung=9); D = stoff("jetdunkel", "#4A4F56", 0.5, 0.3, relief=0.05, fleck=0.1); H = stoff("jetkante", "#6B7178", 0.5, 0.2, relief=0.03)
    if "jetnaht" not in M and (REAL / "bild/blech.png").exists():                              # Blechkarte aus blech.py: Fugen, Nieten, Klappen, Schlieren
        k = K(G); M["jetnaht"] = G; c = k.n("TexCoord"); mp = k.n("Mapping", _Location=(.5, .5, 0), _Scale=(1 / 3.2, 1 / 4.7, 1)); k.v(c.outputs["Object"], mp.inputs[0])
        def bild(n): i = k.n("TexImage", interpolation="Cubic", extension="EXTEND"); i.image = bpy.data.images.load(str(REAL / f"bild/{n}.png"), check_existing=True); i.image.colorspace_settings.name = "Non-Color"; k.v(mp.outputs[0], i.inputs[0]); return i.outputs[0]
        alt = k.b.inputs["Base Color"].links[0].from_socket; k.v(k.mix(1.0, alt, bild("blech"), "MULTIPLY"), k.b.inputs["Base Color"]); bp = k.n("Bump", _Strength=0.6, _Distance=0.006); k.v(bild("blech_f"), bp.inputs["Height"]); k.v(k.b.inputs["Normal"].links[0].from_socket, bp.inputs["Normal"]); k.v(bp.outputs[0], k.b.inputs["Normal"])
    def ring(y, w, ho, hu, zc, kante=0.0, n=40):
        r = []
        for i in range(n):
            a = TAU * i / n; c, s = math.cos(a), math.sin(a); e = 0.72; r.append((w * math.copysign(abs(c) ** e, c), y, zc + (ho if s > 0 else hu) * math.copysign(abs(s) ** (1.15 + kante), s)))
        return r
    S = [(-2.08, .006, .006, .006, -.02), (-2.0, .055, .05, .04, -.02), (-1.75, .15, .12, .10, -.01), (-1.4, .235, .19, .155, 0), (-1.05, .30, .235, .20, 0), (-.8, .42, .25, .24, 0), (-.45, .50, .27, .26, 0), (.1, .52, .28, .27, 0), (.7, .50, .27, .25, 0), (1.15, .42, .24, .22, .01), (1.5, .30, .215, .20, .01), (1.72, .235, .20, .195, .01)]
    loft([ring(y, w, o, u, z, 0.25) for y, w, o, u, z in S], G, unter=2)
    def platte(p, z, d, mat, sp=1, neig=0.0):
        """flache Tragfläche mit Profil: Punkte (x, y), Dicke innen d"""
        X = [q[0] for q in p]; x0, x1 = min(X), max(X); f = lambda x: 1 - 0.8 * (x - x0) / (x1 - x0); C = np.mean(p, 0); v = []
        for s in (1, -1):
            for x, y in p: v.append((sp * x, y, z + (x - x0) * neig + s * d * 0.12 * f(x)))
            for x, y in p: q = np.array([x, y]) * 0.86 + C * 0.14; v.append((sp * q[0], q[1], z + (q[0] - x0) * neig + s * d * f(q[0])))
        n = len(p); F = []
        for j in range(n):
            a = (j + 1) % n; F += [(j, a, a + n, j + n), (2 * n + j, 3 * n + j, 3 * n + a, 2 * n + a), (j, 2 * n + j, 2 * n + a, a)]
        F += [tuple(range(n, 2 * n)), tuple(range(3 * n, 4 * n))[::-1]]
        o = netz(v, F, mat, fase=0.006, teile=1); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
    for s in (-1, 1):
        platte([(.30, -.75), (1.42, .42), (1.42, .72), (.42, .98)], .03, .045, G, s, -.01); platte([(1.36, .36), (1.425, .425), (1.425, .725), (1.36, .74)], .026, .02, H, s)
        platte([(.30, 1.18), (.92, 1.52), (.92, 1.72), (.34, 1.78)], .0, .03, G, s); platte([(.24, -1.2), (.46, -.72), (.52, -.3), (.24, -.3)], .04, .04, G, s)
        v = [(.36, .92, .16), (.36, 1.62, .16), (.66, 1.78, .82), (.66, 1.45, .84)]; q = 0.028; o = netz([(s * (a + e * q * (1 if i < 2 else .3)), b, c) for e in (1, -1) for i, (a, b, c) in enumerate(v)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], G, fase=0.01, teile=2)
        loft([[(s * (.40 + a * (.13 - .02 * i)), -.86 + .5 * i + .12 * b, b * (.17 - .02 * i)) for a, b in ((-1, -.9), (.5, -1), (1, -.2), (.9, .8), (-1, .95))] for i in range(3)], D)       # Lufteinlass
        netz([(s * a, -.925 + .115 * b, c) for a, b, c in ((.30, -1, -.12), (.46, -1, -.15), (.52, -.3, -.02), (.50, .5, .11), (.30, 1, .13))], [(0, 1, 2, 3, 4)], stoff("jetschwarz", "#0A0B0D", 0.7, 0, relief=0, fleck=0))
    Du = stoff("duese", "#4A4541", 0.38, 0.9, relief=0.1, fleck=0.35, koernung=14); Di = stoff("dueseinnen", "#171412", 0.6, 0.6, relief=0.1)
    for i in range(18):                                                                        # Düsenblätter mit gezackter Kante
        a0, a1 = TAU * (i + .04) / 18, TAU * (i + .96) / 18; am = (a0 + a1) / 2; P = lambda a, r, y: (r * math.cos(a), y, .012 + r * math.sin(a)); netz([P(a0, .212, 1.66), P(a1, .212, 1.66), P(a1, .205, 1.90), P(a0, .205, 1.90), P(a1, .172, 2.04), P(am, .166, 2.09), P(a0, .172, 2.04)] + [P(a0, .196, 1.66), P(a1, .196, 1.66), P(a1, .19, 1.90), P(a0, .19, 1.90), P(a1, .160, 2.04), P(am, .155, 2.085), P(a0, .160, 2.04)], [(0, 1, 2, 3), (3, 2, 4, 5, 6), (10, 9, 8, 7), (13, 12, 11, 9, 10), (6, 5, 12, 13), (5, 4, 11, 12), (0, 3, 10, 7), (3, 6, 13, 10), (1, 8, 9, 2), (2, 9, 11, 4)], Du)
    zyl(0, .012, 1.62, 1.70, .19, Di, achse="y"); dreh([(.0, .0), (.06, .05), (.10, .0)], 0, 1.72, .012, leucht("glut", "#FF9A4A", 2.2), 24, "y")
    for s in (-1, 1): kasten(s * .505 - .004, s * .505 + .004, -.10, .12, .02, .05, leucht("formlicht", "#D8E8C8", .7), 0); netz([(s * .05 - .006, -.62, .27), (s * .05 + .006, -.62, .27), (s * .05 + .004, -.54, .27), (s * .05, -.55, .33)], [(0, 1, 3), (1, 2, 3), (2, 0, 3)], D)
    bw = [(.158 * math.cos(q), -1.23, .17 + .146 * math.sin(q)) for q in np.linspace(0, math.pi, 22)]; rohr(bw, .008, D, 8); [rohr([(s * .157 * math.sqrt(max(0, 1 - ((y + 1.12) / .43) ** 2)), y, .178) for y in np.linspace(-1.54, -.70, 22)], .009, D, 8) for s in (-1, 1)]
    o = kugel(0, -1.12, .17, 1, stoff("kanzel", "#5A4A2C", 0.04, 0.80, relief=0, fleck=0.0, lack=1.0)); o.scale = (.155, .43, .145)
    zyl(0, .06, -1.84, -1.6, .035, D, achse="y") if False else None


def drohne():
    """Kamera-Quadrokopter, Spannweite rund 2"""
    D = stoff("drohne", "#2C2F34", 0.38, 0.1, relief=0.04, fleck=0.08); A = stoff("alu", "#B8BCC2", 0.28, 0.95, relief=0.02, fleck=0.1)
    o = kugel(0, 0, 0, 1, D); o.scale = (.36, .52, .15); o = kugel(0, -.1, .08, 1, stoff("drohneoben", "#3D4148", 0.3, 0.2, relief=0.02, lack=0.5)); o.scale = (.25, .36, .13)
    for sx in (-1, 1):
        for sy in (-1, 1):
            rohr([(sx * .22, sy * .25, .02), (sx * .6, sy * .55, .07), (sx * .85, sy * .72, .08)], .045, D); zyl(sx * .85, sy * .72, -.02, .16, .075, A); zyl(sx * .85, sy * .72, .16, .19, .03, D)
            for a in (20 * sx * sy, 180 + 20 * sx * sy): a = math.radians(a + 40 * sy); netz([(sx * .85 + math.cos(a) * r - math.sin(a) * w, sy * .72 + math.sin(a) * r + math.cos(a) * w, .185 + h) for r, w, h in ((.03, -.03, 0), (.42, -.045, .012), (.47, -.01, .01), (.42, .035, -.004), (.03, .03, 0))], [(0, 1, 2, 3, 4)], stoff("blatt", "#1B1C1F", 0.35, 0, relief=0))
        rohr([(sx * .25, -.35, -.08), (sx * .32, -.36, -.34)], .022, D); rohr([(sx * .25, .35, -.08), (sx * .32, .36, -.34)], .022, D)
    kugel(0, -.42, -.10, .13, D); zyl(0, -.10, -.60, -.5, .085, A, achse="y"); zyl(0, -.10, -.615, -.6, .065, stoff("linse", "#0B1626", 0.03, 0.2, relief=0, fleck=0, lack=1), achse="y")


def rakete():
    """Marschflugkörper/Rakete, Spitze nach +z, Länge rund 2,4, Mitte im Ursprung"""
    W = stoff("raketenweiss", "#D9DBDD", 0.35, 0.05, relief=0.04, fleck=0.12, lack=0.3); G = stoff("raketengrau", "#596067", 0.45, 0.3, relief=0.04)
    dreh([(.13, -1.15), (.165, -1.1), (.17, .45), (.165, .62), (.145, .82), (.11, 1.0), (.06, 1.14), (.0, 1.2)], 0, 0, 0, W, 56); zyl(0, 0, .28, .33, .173, G); zyl(0, 0, -.62, -.6, .172, G); zyl(0, 0, -1.02, -.94, .173, stoff("rotband", "#A33129", 0.45, 0, relief=0.03)); zyl(0, 0, -1.28, -1.1, .10, G, .125)
    for i in range(4):
        with gruppe() as g: netz([(x, y, z) for y in (-.012, .012) for x, z in ((.15, -1.1), (.46, -1.16), (.46, -.98), (.15, -.66))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3)], G, fase=0.006)
        g.setz(dreh=(0, 0, 45 + 90 * i))


def telefon(bild, b=4.0, h=8.2, t=0.42):
    """Smartphone aufrecht, Vorderseite nach -y, Fuß bei z = 0"""
    r = b * 0.16; T = stoff("titan", "#7D7A76", 0.28, 0.95, relief=0.03, fleck=0.06, koernung=30)
    def rr(b, h, r, n=14): return [(sx * (b / 2 - r) + r * math.cos(a), h / 2 + sz * (h / 2 - r) - (h / 2 - h / 2) + r * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in [math.radians(a0 + 90 * i / n) for i in range(n + 1)]]
    R = lambda d, y: [(x * (1 - 2 * d / b), y, h / 2 + (z - h / 2) * (1 - 2 * d / h)) for x, z in rr(b, h, r)]
    loft([R(.10, -t / 2), R(.03, -t / 2 + .02), R(0, -t / 2 + .09), R(0, t / 2 - .09), R(.03, t / 2 - .02), R(.10, t / 2)][::-1], T)
    def tafel(d, y, mat):
        q = R(d, y); o = netz(q, [tuple(range(len(q)))[::-1]], mat); l = o.data.uv_layers.new()
        for x in o.data.loops: c = o.data.vertices[x.vertex_index].co; l.data[x.index].uv = ((c.x + b / 2 - d) / (b - 2 * d), (c.z - d) / (h - 2 * d))
        return o
    tafel(.085, -t / 2 - .004, stoff("rahmen", "#050506", 0.08, 0, relief=0, fleck=0, lack=1)); tafel(.17, -t / 2 - .008, bildstoff("schirm", bild, 0.12, 0.35, lack=1.0))
    o = kugel(0, -t / 2 - .008, h * .955, 1, stoff("kameraloch", "#020203", 0.1, 0, relief=0, fleck=0, lack=1)); o.scale = (b * .11, .004, b * .032)
    kasten(b / 2 - .01, b / 2 + .035, -.07, .07, h * .62, h * .75, T, 0.02); kasten(-b / 2 - .035, -b / 2 + .01, -.07, .07, h * .66, h * .74, T, 0.02); kasten(-b / 2 - .035, -b / 2 + .01, -.07, .07, h * .55, h * .63, T, 0.02)


def fahne(bild, b, h, phase=0.0, wind=1.0, name="f"):
    """wehende Fahne aus Stoff, Mast bei x = 0, Tuch nach +x, Unterkante bei z = 0"""
    n, m = 70, 40; v, f, U = [], [], []
    for j in range(m + 1):
        for i in range(n + 1):
            u, w = i / n, j / m; g = u ** 0.8; ph = u * 9.5 - phase * TAU + w * 1.3; v.append((b * u * (0.965 - .02 * math.sin(ph)), wind * b * (0.055 * g * math.sin(ph) + 0.025 * g * math.sin(2 * ph * 0.93 + 1.1 + 2 * w) + 0.012 * g * math.sin(u * 23 + w * 5 - 2 * phase * TAU)), h * w - 0.10 * h * g * u + 0.02 * h * g * math.sin(ph * 0.8 + 0.6))); U.append((u, w))
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; f.append((a, a + 1, a + n + 2, a + n + 1))
    o = netz(v, f, bildstoff("fahne_" + name, bild, 0.75, relief=(60, 0.15), durch=0.35), glatt=True); l = o.data.uv_layers.new()
    for q in o.data.loops: l.data[q.index].uv = U[q.vertex_index]
    return o


def mast(x, y, z0, z1, r=0.05): zyl(x, y, z0, z1, r, stoff("mastalu", "#C9CDD2", 0.3, 0.9, relief=0.02, fleck=0.06), r * 0.8); kugel(x, y, z1 + r * 1.2, r * 1.9, stoff("gold", "#D9A33A", 0.22, 1.0, relief=0.02, fleck=0.05))


def palme(x, y, h, saat=0, k=1.0):
    r = np.random.default_rng(saat); S = stoff("palmstamm", "#8D7C67", 0.85, 0, relief=0.8, fleck=0.35, koernung=14); L = stoff("palmblatt", "#4C7A2E", 0.55, 0, relief=0.1, fleck=0.35, koernung=3); L2 = stoff("palmtrocken", "#9A8A55", 0.7, 0, relief=0.1, fleck=0.3); d = r.uniform(-.12, .12); K_ = lambda t: (x + d * h * t * t, y, h * t)
    n = 26; loft([[(K_(i / n)[0] + q * math.cos(TAU * j / 14), K_(i / n)[1] + q * math.sin(TAU * j / 14), K_(i / n)[2]) for j in range(14)] for i in range(n + 1) for q in [k * (.17 - .07 * i / n + (.05 * math.exp(-i / 2)) + .012 * (i % 2))]], S)
    X, Y, Z = K_(1)
    for w in range(22):
        a = TAU * w / 22 + r.uniform(-.15, .15); el = r.uniform(-.25, 1.05); l = k * r.uniform(1.9, 2.5); v, f = [], []; tr = el < -.05; N = 34
        def P(t): q = l * t; return np.array([X + math.cos(a) * q * math.cos(el * (1 - t * .6)), Y + math.sin(a) * q * math.cos(el * (1 - t * .6)), Z + q * math.sin(el) - l * .62 * t * t * (1.15 - .4 * el)])
        for i in range(2, N):
            t = i / N; p, q = P(t), P(t + .02); T = (q - p) / np.linalg.norm(q - p); sd = np.cross(T, [0, 0, 1.0]); sd /= np.linalg.norm(sd) + 1e-6
            for s in (-1, 1): e = p + s * sd * k * .62 * math.sin(math.pi * min(1, t * 1.02)) ** .55 + T * k * .24 + np.array([0, 0, -k * r.uniform(.10, .30)]); o = len(v); wd = T * k * .036; v += [p - wd, p + wd, (p + e) / 2 + wd * .9 + [0, 0, k * .03], e, (p + e) / 2 - wd * .9 + [0, 0, k * .03]]; f.append((o, o + 1, o + 2, o + 3, o + 4))
        netz(v, f, L2 if tr else L); rohr([tuple(P(t)) for t in (0, .25, .5, .75, .97)], k * .018, L2 if tr else L, 6)


def halle(b=2.2, l=5.0, h=1.5, d=0.7, rost=0.4, name="halle"):
    """Wellblech-Lagerhalle, Giebel nach -y, Mitte des Giebels bei x = 0, y = 0…l"""
    W = stoff("wellblech", "#A9A69E", 0.5, 0.35, tex="corrugated_iron_02", skala=0.5, relief=0.6, fleck=0.45); D = stoff("dachblech", "#8E8A84", 0.5, 0.4, tex="corrugated_iron", skala=0.45, relief=0.6, fleck=0.5); T = stoff("tor", "#5C6468", 0.5, 0.4, relief=0.2, fleck=0.4); B = stoff("sockel", "#8F8C86", 0.85, 0, tex="concrete_wall_008", skala=0.4, relief=0.3)
    x = b / 2; netz([(-x, 0, 0), (x, 0, 0), (x, 0, h), (0, 0, h + d), (-x, 0, h), (-x, l, 0), (x, l, 0), (x, l, h), (0, l, h + d), (-x, l, h)], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 4, 9, 5), (1, 6, 7, 2)], W)
    n = 26; q = .09
    for s in (-1, 1):                                                                          # gewelltes Dach
        v, f = [], []; N = int(l / .055)
        for i in range(N + 1):
            y = -q + (l + 2 * q) * i / N; z = .014 * math.sin(i * math.pi / 2)
            for u in (0, 1.09): v.append((s * x * u, y, h + d * (1 - u) + .03 + z))
        for i in range(N): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        netz(v, f, D, glatt=True)
        for i in range(int(l / .9)): kasten(s * x * .55 - .16, s * x * .55 + .16, .5 + i * .9, .78 + i * .9, h + d * .45 + .05, h + d * .45 + .075, stoff("oberlicht", "#B9C7CC", 0.25, 0, relief=0.02), 0.01)
    rohr([(0, -q, h + d + .05), (0, l + q, h + d + .05)], .035, D); tb = b * .36
    kasten(-tb / 2 - .05, tb / 2 + .05, -.03, .02, 0, h * .82, stoff("torrahmen", "#3B4044", 0.5, 0.5, relief=0.1), 0.01)
    for i in range(9): kasten(-tb / 2, tb / 2, -.05, -.02, h * .78 * i / 9 + .01, h * .78 * (i + 1) / 9 - .01, T, 0.012)
    kasten(-x - .02, x + .02, -.04, l, -.05, .10, B, 0.01)
    for s in (-1, 1): rohr([(s * (x + .03), -.03, .1), (s * (x + .03), -.03, h)], .03, T)


def kran(h=6.0, a=3.6, winkel=0):
    """Hafen-Wippkran aus Stahl (Fuß im Ursprung)"""
    Y = stoff("krangelb", "#C98A22", 0.45, 0.2, relief=0.15, fleck=0.35, koernung=12); G = stoff("kranglas", "#1E2C38", 0.1, 0.2, relief=0, lack=1); S = stoff("seil", "#2A2A2A", 0.6, 0.4, relief=0)
    for sx in (-1, 1):
        for sy in (-1, 1): rohr([(sx * .75, sy * .6, 0), (sx * .35, sy * .3, h * .45)], .07, Y); kasten(sx * .75 - .14, sx * .75 + .14, sy * .6 - .2, sy * .6 + .2, 0, .18, S)
        rohr([(sx * .75, -.6, .5), (sx * .75, .6, .5)], .05, Y); rohr([(sx * .72, -.57, .55), (sx * .40, .34, h * .42)], .035, Y)
    kasten(-.55, .55, -.45, .45, h * .45, h * .49, Y, 0.03); zyl(0, 0, h * .49, h * .53, .4, S); kasten(-.4, .75, -.36, .36, h * .53, h * .70, Y, 0.05); kasten(-.62, -.3, -.42, -.08, h * .55, h * .69, G, 0.03); kasten(.75, 1.25, -.4, .4, h * .53, h * .64, S, 0.03)
    def gitter(p, q, b0, b1, n):
        p, q = np.array(p, float), np.array(q, float); up = np.array([0, 0, 1.0]); r = q - p; up = up - r * (up @ r) / (r @ r); up /= np.linalg.norm(up); sd = np.array([0, 1.0, 0]); E = lambda t, a, b: tuple(p + r * t + (sd * a + up * b) * (b0 * (1 - t) + b1 * t))
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): rohr([E(0, a, b), E(1, a, b)], .035, Y, 8)
        for i in range(n):
            t, u = i / n, (i + 1) / n
            for a in (-1, 1): rohr([E(t, a, -1 if i % 2 else 1), E(u, a, 1 if i % 2 else -1)], .018, Y, 6)
            rohr([E(t, -1, 1), E(t, 1, 1)], .018, Y, 6)
    gitter((-.3, 0, h * .60), (-a, 0, h * 1.12), .16, .07, 11); gitter((.45, 0, h * .7), (.3, 0, h * 1.02), .14, .08, 4); rohr([(.3, 0, h * 1.03), (-a * .92, 0, h * 1.10)], .014, S); rohr([(.3, 0, h * 1.03), (1.0, 0, h * .64)], .02, S); rohr([(-a, 0, h * 1.12), (-a, 0, h * .62)], .012, S); kasten(-a - .06, -a + .06, -.05, .05, h * .58, h * .63, Y)


def rumpf(L, B, H, tief, mat, mat2, bug=0.22, heck=0.9, sprung=0.12, z2=0.0):
    """Schiffsrumpf, Bug nach -x, Wasserlinie z = 0 → Deck-Höhe"""
    n = 44; R = []; unten = []
    for i in range(n + 1):
        t = i / n; w = min(1, (t / bug) ** 0.62) if t < bug else 1 - (1 - heck) * max(0, (t - .82) / .18) ** 2; w = max(w, .012); hh = H * (1 + sprung * max(0, 1 - t / .35) ** 2); x = -L / 2 + L * t; ov = -L * .055 * max(0, 1 - t / bug) ** 1.2
        P = []
        for a, z in ((1, 1), (.985, .72), (.95, .45), (.90, .18), (.86, 0)): e = w ** (1 + .9 * (1 - z)); P.append((x + ov * (z - .1) * 1.2, B / 2 * a * e, hh * z))
        R.append([(p[0], -p[1], p[2]) for p in P] + [(P[-1][0], -P[-1][1] * .9, -tief), (P[-1][0], P[-1][1] * .9, -tief)] + P[::-1])
    o = loft(R, mat); return H


def fenster(x0, x1, y, z, h, n, mat, seite="y", b=0.62):
    for i in range(n):
        a = x0 + (x1 - x0) * (i + .5) / n; d = (x1 - x0) / n * b / 2
        kasten(a - d, a + d, y - .012, y + .012, z, z + h, mat, 0.004) if seite == "y" else kasten(y - .012, y + .012, a - d, a + d, z, z + h, mat, 0.004)


def reling(pkt, h, mat, abst=0.35):
    for q in (1.0, .5): rohr([(a, b, c + h * q) for a, b, c in pkt], .008, mat, 6, rund=False)
    for (a, b, c), (d, e, f) in zip(pkt, pkt[1:]):
        n = max(1, int(math.dist((a, b, c), (d, e, f)) / abst))
        for i in range(n + 1): t = i / n; p = (a + (d - a) * t, b + (e - b) * t, c + (f - c) * t); rohr([p, (p[0], p[1], p[2] + h)], .007, mat, 6)


def kriegsschiff():
    """graues Marineschiff ohne Kennung, Bug nach -x, Länge 9"""
    G = stoff("marine", "#5F6A74", 0.55, 0.1, relief=0.06, fleck=0.16, koernung=8); G2 = stoff("marinehell", "#74808A", 0.55, 0.1, relief=0.05, fleck=0.12); D = stoff("marinedunkel", "#3F474F", 0.6, 0.2, relief=0.05); F = stoff("schiffglas", "#101C26", 0.08, 0.1, relief=0, fleck=0, lack=1); W = stoff("marineweiss", "#D8DCDF", 0.4, 0, relief=0.03)
    rumpf(9, 1.25, .78, .25, G, D, sprung=.55); H = .78; netz([(-3.0, -.55, H), (4.35, -.56, H), (4.35, .56, H), (-3.0, .55, H), (-4.2, 0, H * 1.35)], [(4, 0, 1, 2, 3)], D)
    def keil(x0, x1, x2, x3, b0, b1, z0, z1, m=G): return netz([(x0, -b0, z0), (x1, -b0, z0), (x1, b0, z0), (x0, b0, z0), (x2, -b1, z1), (x3, -b1, z1), (x3, b1, z1), (x2, b1, z1)], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, fase=0.02)
    keil(-1.75, 2.9, -1.55, 2.75, .56, .48, H, H + .42, G2); keil(-1.45, .15, -1.15, .02, .48, .38, H + .42, H + .95, G2); keil(-1.0, -.1, -.8, -.18, .34, .26, H + .95, H + 1.22, G); fenster(-1.15, 0, -.405, H + .72, .11, 8, F); 
    for s in (-1, 1): keil(-1.36, -1.0, -1.22, -.95, .47, .44, H + .70, H + .83, F) if s > 0 else None
    keil(-.72, -.3, -.6, -.42, .2, .07, H + 1.22, H + 2.05, G); 
    for z, b in ((1.5, .42), (1.75, .32), (1.98, .5)): rohr([(-.51, -b, H + z), (-.51, b, H + z)], .018, D, 6); rohr([(-.51 - b * .7, 0, H + z), (-.51 + b * .7, 0, H + z)], .016, D, 6)
    rohr([(-.51, 0, H + 2.0), (-.51, 0, H + 2.75)], .02, D, 6); kugel(-.95, 0, H + 1.38, .14, W); kugel(.6, .25, H + .60, .16, W); kasten(-.80, -.22, -.03, .03, H + 2.08, H + 2.22, D, 0.01)
    keil(.75, 1.55, .85, 1.5, .34, .24, H + .42, H + 1.0, G); kasten(.95, 1.4, -.2, .2, H + 1.0, H + 1.07, D); keil(2.0, 2.8, 2.05, 2.75, .44, .40, H + .42, H + .78, G2); kasten(2.79, 2.81, -.3, .3, H + .02, H + .62, D)
    keil(-2.75, -2.2, -2.62, -2.25, .2, .13, H + .02, H + .30, G2); rohr([(-2.65, 0, H + .2), (-3.35, 0, H + .30)], .028, D); kasten(-2.12, -1.85, -.3, .3, H, H + .08, D)
    for s in (-1, 1): o = kugel(1.85, s * .5, H + .32, 1, stoff("boot", "#C4672A", 0.5, 0, relief=0.03)); o.scale = (.34, .1, .1); fenster(.2, 2.7, s * .535, H + .16, .06, 14, F)
    reling([(-3.9, -.18, H * 1.24), (-3.0, -.50, H * 1.07), (-1.8, -.58, H)], .16, W); reling([(2.95, -.56, H), (4.38, -.55, H)], .16, W); reling([(-1.5, -.47, H + .42), (.1, -.47, H + .42)], .13, W); mastf = rohr([(4.3, 0, H), (4.45, 0, H + .75)], .014, W)


def tanker():
    """Öltanker ohne Namen, Bug nach -x, Länge 13"""
    S = stoff("tankerschwarz", "#23272C", 0.5, 0.1, relief=0.08, fleck=0.35, koernung=7); R = stoff("tankerrot", "#7E2E24", 0.6, 0.1, relief=0.1, fleck=0.4, koernung=9); D = stoff("tankerdeck", "#7B3A30", 0.7, 0.1, relief=0.1, fleck=0.35); W = stoff("aufbau", "#DDDCD6", 0.45, 0, relief=0.04, fleck=0.14, koernung=5); F = stoff("schiffglas", "#101C26", 0.08, 0.1, relief=0, fleck=0, lack=1); G = stoff("rohrgrau", "#9A9C9B", 0.4, 0.5, relief=0.05); O = stoff("schornstein", "#2D4F74", 0.5, 0, relief=0.05)
    rumpf(13, 2.1, 1.05, .3, S, R, sprung=.18, bug=.14, heck=.94); H = 1.05; kasten(-6.0, 6.3, -1.06, 1.06, .0, .16, R, 0.0) if False else None
    netz([(-5.4, -.98, H), (6.45, -.98, H), (6.45, .98, H), (-5.4, .98, H), (-6.7, 0, H * 1.12)], [(4, 0, 1, 2, 3)], D)
    for i, y in enumerate((-.3, -.18, -.06, .06, .18)): rohr([(-4.9, y, H + .16), (3.6, y, H + .16)], .035, (G, R, G, O, G)[i], 10)
    for x in np.arange(-4.8, 3.6, .7): kasten(x - .03, x + .03, -.42, .3, H, H + .12, G, 0.005)
    for x in (-3.9, -2.1, -.3, 1.5):
        for y in (-.68, .62): zyl(x, y, H, H + .10, .16, D); zyl(x + .5, y, H, H + .34, .03, G)
    for x in (-.6, -.35, -.1, .15): rohr([(x, -.95, H + .22), (x, .95, H + .22)], .04, G)
    rohr([(-1.2, 0, H), (-1.2, 0, H + 1.15)], .07, G); rohr([(-1.2, 0, H + .9), (.5, -.3, H + .62)], .04, G); rohr([(-5.0, 0, H), (-5.0, 0, H + 1.3)], .05, W)
    for i, (a, b, c) in enumerate(((3.9, 6.0, .95), (3.95, 5.6, .9), (3.98, 5.4, .86), (4.0, 5.3, .82), (4.02, 5.2, 1.06))): kasten(a, b, -c, c, H + .36 * i, H + .36 * (i + 1) - .03, W, 0.015); fenster(a + .1, b - .1, -c - .004, H + .36 * i + .13, .11 if i < 4 else .15, 8 if i < 4 else 6, F); fenster(-c + .05, c - .05, a - .004, H + .36 * i + .13, .11 if i < 4 else .16, 8, F, "x", .62 if i < 4 else .85); reling([(a - .02, -c - .03, H + .36 * i), (b, -c - .03, H + .36 * i)], .13, W)
    kasten(5.3, 6.0, -.35, .35, H + .36, H + 2.35, O, 0.05); kasten(5.28, 6.02, -.37, .37, H + 1.75, H + 1.95, W, 0.02); zyl(5.5, .1, H + 2.35, H + 2.6, .07, S); zyl(5.75, -.05, H + 2.35, H + 2.55, .06, S); rohr([(4.4, 0, H + 1.8), (4.4, 0, H + 2.7)], .03, W); rohr([(4.4, -.35, H + 2.35), (4.4, .35, H + 2.35)], .02, W)
    o = kugel(5.8, -.95, H + .62, 1, stoff("boot", "#C4672A", 0.5, 0, relief=0.03)); o.scale = (.42, .13, .13); reling([(-6.4, -.35, H * 1.1), (-5.4, -1.0, H), (3.8, -1.02, H)], .16, W, .5)


def sperre(punkte, k=0.30):
    """schwimmende Sperre: Kette aus orangen Schwimmkörpern mit Stahlseil, an den Enden Leuchttonnen"""
    O = stoff("sperrorange", "#D2510F", 0.42, 0, relief=0.10, fleck=0.35, koernung=12); A = stoff("sperralge", "#3C4030", 0.8, 0, relief=0.3, fleck=0.4); S = stoff("bojestahl", "#4A4E52", 0.5, 0.7, relief=0.1); n = len(punkte)
    for i, (x, y) in enumerate(punkte):
        a, b = punkte[min(i + 1, n - 1)], punkte[max(i - 1, 0)]; w = math.degrees(math.atan2(a[1] - b[1], a[0] - b[0]))
        with gruppe() as g: dreh([(.0, -.62), (.16, -.62), (.40, -.50), (.46, -.36), (.46, .36), (.40, .50), (.16, .62), (.0, .62)], 0, 0, 0, O, 36, "x"); [dreh([(.475, d - .03), (.475, d + .03)], 0, 0, 0, S, 36, "x") for d in (-.30, .30)]
        g.setz((x, y, .10 * k), (0, 0, w), k)
    rohr([(x, y, .12 * k) for x, y in punkte], .05 * k, S, 8)
    R = stoff("bojerot", "#A81D14", 0.45, 0, relief=0.08, fleck=0.3, koernung=10)
    for x, y in (punkte[0], punkte[-1]):
        with gruppe() as g:
            dreh([(.62, -.35), (.80, -.2), (.80, .22), (.70, .36), (.0, .40)], 0, 0, 0, R, 48); [rohr([(.55 * math.cos(q), .55 * math.sin(q), .36), (.16 * math.cos(q), .16 * math.sin(q), 2.0)], .035, R, 8) for q in (math.pi / 4 + i * TAU / 4 for i in range(4))]; [rohr([((.55 - .39 * u) * math.cos(q), (.55 - .39 * u) * math.sin(q), .36 + 1.64 * u) for q in np.linspace(0, TAU, 21)], .022, R, 6) for u in (.35, .7)]; zyl(0, 0, 1.98, 2.06, .24, S); zyl(0, 0, 2.06, 2.36, .11, leucht("bojelicht", "#FFC04A", 2.5)); zyl(0, 0, 2.36, 2.42, .13, S)
        g.setz((x, y, 0), k=k * 1.5)


# ------------------------------------------------------------------------------------------------ Licht, Kamera, Rendern
def himmel(hoehe=32, richtung=-140, kraft=0.12, sonne=1.0, hdri=None, dreh=0.0, dunst=1.0, sichtbar=True):
    """Tageslicht: HDRI (falls da) oder physikalischer Himmel mit Sonne"""
    w = bpy.context.scene.world; t = w.node_tree; bg = next(n for n in t.nodes if n.type == "BACKGROUND"); p = TEX / f"{hdri}.hdr" if hdri else None
    if p and p.exists():
        e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(str(p)); c = t.nodes.new("ShaderNodeTexCoord"); m = t.nodes.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value = (0, 0, math.radians(dreh)); t.links.new(c.outputs["Generated"], m.inputs[0]); t.links.new(m.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = kraft
    else:
        s = t.nodes.new("ShaderNodeTexSky"); s.sky_type = "MULTIPLE_SCATTERING"; s.sun_elevation = math.radians(hoehe); s.sun_rotation = math.radians(richtung); s.sun_size = math.radians(1.6); s.sun_intensity = sonne; s.aerosol_density = dunst; t.links.new(s.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = kraft
    return w


def sonne(hoehe, richtung, kraft, weich=1.5, farbe="#FFF1DC"):
    l = bpy.data.lights.new("sonne", "SUN"); l.energy = kraft; l.angle = math.radians(weich); l.color = rgb(farbe); o = bpy.data.objects.new("sonne", l); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (math.radians(90 - hoehe), 0, math.radians(richtung)); o["ebene"] = "licht"; return o


def lampe(ort, ziel, groesse, kraft, farbe="#ffffff", form="SQUARE"):
    l = bpy.data.lights.new("l", "AREA"); l.energy = kraft; l.size = groesse; l.color = rgb(farbe); l.shape = form; o = bpy.data.objects.new("l", l); bpy.context.scene.collection.objects.link(o); o.location = ort; o.rotation_euler = (Vector(ziel) - Vector(ort)).to_track_quat("-Z", "Y").to_euler(); o["ebene"] = "licht"; return o


F0, W0, H0 = 27 / 36 * 1920, 1080, 1920


def kamera(c, rand=1.25, fokus=None, blende=0.0, skala=1.0):
    """gleiche Kamera wie storycam.py: c = (x, y, z, Neigung, Gier); rand = Überstand für die Fahrt"""
    s = bpy.context.scene; k = bpy.data.cameras.new("k"); o = bpy.data.objects.new("k", k); s.collection.objects.link(o); o["ebene"] = "licht"; o.location = c[:3]; o.rotation_euler = (math.radians(c[3]), 0, math.radians(c[4])); w, h = int(W0 * rand / 2) * 2, int(H0 * rand / 2) * 2
    k.sensor_fit = "VERTICAL"; k.sensor_height = 36; k.lens = F0 / h * 36; k.clip_start = 0.05; k.clip_end = 5000; s.camera = o; s.render.resolution_x = int(w * skala); s.render.resolution_y = int(h * skala); s.render.resolution_percentage = 100
    if fokus and blende: k.dof.use_dof = True; k.dof.focus_distance = fokus; k.dof.aperture_fstop = 1; k.lens_unit = "MILLIMETERS"; k.dof.aperture_fstop = max(0.01, (k.lens / 1000) / (2 * blende)); k.dof.aperture_blades = 7
    return o


def werte(proben=96, belichtung=0.0, look="AgX - Punchy", stufen=8, faden=3):
    s = bpy.context.scene; c = s.cycles; c.samples = proben; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = stufen; c.diffuse_bounces = 3; c.glossy_bounces = 4; c.transmission_bounces = 6; c.transparent_max_bounces = 8; c.sample_clamp_indirect = 6; c.caustics_reflective = c.caustics_refractive = False
    s.render.use_persistent_data = True; s.render.threads_mode = "FIXED"; s.render.threads = faden; s.view_settings.view_transform = "AgX"; s.view_settings.exposure = belichtung
    try: s.view_settings.look = look
    except TypeError: pass


def sichtbar(pruef):
    """pruef(ebene) → (für Kamera sichtbar, wirft Schatten/Spiegelung)"""
    for o in bpy.data.objects:
        if o.type in ("EMPTY", "LIGHT", "CAMERA"): continue
        a, b = pruef(o.get("ebene", "fest")); o.visible_camera = a; o.visible_shadow = b; o.visible_diffuse = b; o.visible_glossy = b; o.visible_transmission = b; o.hide_render = not (a or b)


def rendern(pfad, durchsichtig=False, rahmen=None):
    s = bpy.context.scene; s.render.film_transparent = durchsichtig; i = s.render.image_settings; i.file_format = "PNG"; i.color_mode = "RGBA" if durchsichtig else "RGB"; i.color_depth = "16"; i.compression = 15; s.render.filepath = str(pfad)
    s.render.use_border = s.render.use_crop_to_border = bool(rahmen)
    if rahmen: s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = rahmen
    bpy.ops.render.render(write_still=True)


def tiefe(pfad, rahmen=None):
    """Entfernung entlang der Blickachse als EXR"""
    s = bpy.context.scene; k = s.camera.data; dof = k.dof.use_dof; k.dof.use_dof = False; m = bpy.data.materials.get("_tiefe")
    if m is None: m = bpy.data.materials.new("_tiefe"); q = K(m); e = q.n("Emission"); c = q.n("CameraData"); q.v(c.outputs["View Z Depth"], e.inputs[0]); q.v(e.outputs[0], q.o.inputs[0])
    vl = s.view_layers[0]; vl.material_override = m; c = s.cycles; alt = (c.samples, c.use_denoising, s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure, c.pixel_filter_type, c.filter_width, s.world); w = bpy.data.worlds.new("leer"); s.world = w; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (900, 900, 900, 1); b.inputs[1].default_value = 1
    c.samples = 1; c.use_denoising = False; s.view_settings.look = "None"; s.view_settings.view_transform = "Raw"; s.view_settings.exposure = 0; c.pixel_filter_type = "BOX"; c.filter_width = 0.01; i = s.render.image_settings; i.file_format = "OPEN_EXR"; i.color_mode = "RGB"; i.color_depth = "32"; s.render.film_transparent = False; s.render.filepath = str(pfad); s.render.use_border = s.render.use_crop_to_border = bool(rahmen); bpy.ops.render.render(write_still=True)
    vl.material_override = None; s.world = alt[7]; s.view_settings.view_transform = alt[2]; s.view_settings.look = alt[3]; s.view_settings.exposure = alt[4]; c.samples, c.use_denoising = alt[:2]; c.pixel_filter_type, c.filter_width = alt[5:7]; k.dof.use_dof = dof
