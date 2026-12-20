"""Blender (bpy 5.x, EEVEE) – cleane 3D-Stadt (New-York-artig, eigene Geometrie) für News-Shorts:
Kamera fliegt als Drohne von Billboard zu Billboard. Grafiken kommen NICHT aus Blender, sondern aus Remotion:
pro Frame werden die vier Bildschirm-Ecken jedes Billboards exportiert (Homographie in Remotion).

    /tmp/claude-0/bpyenv/bin/python tools/blender/city.py plan.json OUTDIR [--scale 67] [--frames a:b] [--still N]

plan.json: {"fps":30, "frames":N, "stations":[{"t0":..,"side":-1|1,"y":..,"z":..}], "flights":[[start,end],..],
            "intro":[t0,t1], "outro":t}
Ausgabe: OUTDIR/f_0001.jpg …, OUTDIR/track.json (Ecken je Billboard je Frame, Kamera).
EEVEE braucht libEGL (apt: libegl1 libegl-mesa0 libgl1-mesa-dri) – läuft dann headless per Software-Rendering.
"""
import argparse
import json
import math
import os
import random
import sys
from pathlib import Path

import bpy  # noqa: E402 (bpy zuerst)
import bmesh  # noqa: F401
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from props import mat, srgb  # noqa: E402

BW = 70.0           # Boulevard-Breite (Fassade zu Fassade)
SCR_W, SCR_H = 26.0, 16.25   # Billboard 16:10


def ease(u):
    u = min(1.0, max(0.0, u))
    return 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------- Szene
def setup(scale):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    e = s.eevee
    for k, v in (("taa_render_samples", 24), ("use_shadows", True), ("use_raytracing", False),
                 ("shadow_ray_count", 1), ("shadow_step_count", 6), ("use_gtao", True), ("gtao_distance", 6.0),
                 ("use_motion_blur", True), ("motion_blur_shutter", 0.12), ("motion_blur_steps", 1)):
        try:
            setattr(e, k, v)
        except Exception:
            pass
    try:
        s.render.use_motion_blur = True
        s.render.motion_blur_shutter = 0.12
    except Exception:
        pass
    s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.render.resolution_percentage = scale
    s.render.image_settings.file_format = "JPEG"
    s.render.image_settings.quality = 93
    s.view_settings.view_transform = "AgX"
    try:
        s.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    s.view_settings.exposure = 0.0
    # Himmel: heller Verlauf (oben klares Blau, Horizont warmes Weiß) – clean, kein Dunst-Grau
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.05
    mr.inputs["From Max"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    cr = ramp.color_ramp
    cr.elements[0].position = 0.0
    cr.elements[0].color = (*srgb("#FFF4E6"), 1)
    cr.elements[1].position = 1.0
    cr.elements[1].color = (*srgb("#4F97E3"), 1)
    el = cr.elements.new(0.3)
    el.color = (*srgb("#BBDAF7"), 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 0.7
    # Sonne: warm, tief genug für lange, weiche Schatten zwischen den Türmen
    sun = bpy.data.lights.new("sun", "SUN")
    sun.energy = 5.5
    sun.color = srgb("#FFF1DD")
    sun.angle = math.radians(2.5)
    so = bpy.data.objects.new("sun", sun)
    so.rotation_euler = (math.radians(52), 0, math.radians(-38))
    s.collection.objects.link(so)
    return s


MATS = {}


def M(name, hexc, **kw):
    if name not in MATS:
        MATS[name] = mat(name, srgb(hexc), **kw)
    return MATS[name]


def facade(name, base_hex, glass_hex, cols, rows):
    """Fassade mit Fensterraster (Brick-Texture in Objekt-Koordinaten): Rahmen = Grundfarbe, Steine = Glas."""
    key = f"fac_{name}"
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.offset = 0.0
    br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.38
    br.inputs["Brick Width"].default_value = cols
    br.inputs["Row Height"].default_value = rows
    br.inputs["Color1"].default_value = (*srgb(glass_hex), 1)
    br.inputs["Color2"].default_value = (*srgb(glass_hex), 1)
    br.inputs["Mortar"].default_value = (*srgb(base_hex), 1)
    # Koordinaten: x+y entlang der Fassade, z nach oben (Brick nimmt x/y) → Vektor (x+y, z, 0)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"
    comb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    nt.links.new(sep.outputs["X"], add.inputs[0]); nt.links.new(sep.outputs["Y"], add.inputs[1])
    nt.links.new(add.outputs[0], comb.inputs["X"]); nt.links.new(sep.outputs["Z"], comb.inputs["Y"])
    nt.links.new(comb.outputs[0], br.inputs["Vector"])
    nt.links.new(br.outputs["Color"], p.inputs["Base Color"])
    # Glas glänzt, Rahmen matt
    rr = nt.nodes.new("ShaderNodeMapRange")
    rr.inputs["To Min"].default_value = 0.18
    rr.inputs["To Max"].default_value = 0.75
    nt.links.new(br.outputs["Fac"], rr.inputs["Value"])
    nt.links.new(rr.outputs["Result"], p.inputs["Roughness"])
    MATS[key] = m
    return m


# Geometrie wird pro Material in EINEM bmesh gesammelt (tausende Objekte über bpy.ops wären extrem langsam)
BM = {}


def _bm(m):
    if m.name not in BM:
        BM[m.name] = (bmesh.new(), m)
    return BM[m.name][0]


def box(name, x, y, z0, sx, sy, sz, m, rz=0.0):
    bm = _bm(m)
    mt = Matrix.Translation((x, y, z0 + sz / 2)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Diagonal((sx, sy, sz, 1))
    bmesh.ops.create_cube(bm, size=1.0, matrix=mt)


def cyl(name, x, y, z0, r, h, m, verts=20, rot=None):
    bm = _bm(m)
    mt = Matrix.Translation((x, y, z0 + h / 2))
    if rot:
        mt = mt @ Matrix.Rotation(rot, 4, "Y")
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h, matrix=mt)


def cone(x, y, z, r1, r2, h, m, verts=20):
    bmesh.ops.create_cone(_bm(m), cap_ends=True, segments=verts, radius1=r1, radius2=r2, depth=h,
                          matrix=Matrix.Translation((x, y, z)))


def blob(x, y, z, r, m, sz=1.15):
    bmesh.ops.create_icosphere(_bm(m), subdivisions=2, radius=r,
                               matrix=Matrix.Translation((x, y, z)) @ Matrix.Diagonal((1, 1, sz, 1)))


def flush(smooth=()):
    sc = bpy.context.scene
    for name, (bm, m) in BM.items():
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        if name in smooth:
            for pl in me.polygons:
                pl.use_smooth = True
        me.materials.append(m)
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
    BM.clear()


PALETTE = [  # (Rahmen, Glas) – helle Natursteinfassaden, dunkles Glas (Kontrast = Tiefe)
    ("#F3EFE8", "#3E5468"), ("#EBDDCB", "#44596B"), ("#E4E8EC", "#35506A"), ("#F2E2D2", "#4A5D6E"),
    ("#E8EAE5", "#3B5560"), ("#DCCFC0", "#3F4F60"), ("#F6F4F0", "#2F4A63"), ("#E9D6C6", "#4B5A66"),
]


def mixhex(a, b, k):
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * k):02X}" for x, y in zip(ca, cb))


def tower(name, x, y, w, d, h, rnd, setbacks=True, top=True, haze=0.0):
    base, glass = rnd.choice(PALETTE)
    hz = round(min(0.7, haze) * 5) / 5                          # Luftperspektive: Ferne heller/blauer (5 Stufen)
    if hz:
        base, glass = mixhex(base, "#E6EEF6", hz), mixhex(glass, "#C9D9E8", hz)
    fm = facade(f"{base}{glass}", base, glass, rnd.choice((1.8, 2.1, 2.4)), rnd.choice((3.3, 3.6)))
    trim = M(f"trim{base}", base, rough=0.6)
    z = 0.0
    segs = [(1.0, 0.62)] + ([(0.84, 0.24), (0.66, 0.14)] if setbacks and h > 70 else [(0.9, 0.38)])
    for k, (f, hf) in enumerate(segs):
        sh = h * hf
        box(f"{name}_{k}", x, y, z, w * f, d * f, sh, fm)
        box(f"{name}_c{k}", x, y, z + sh - 0.6, w * f + 0.6, d * f + 0.6, 0.9, trim)    # Gesims
        z += sh
    import zlib
    r2 = random.Random(zlib.crc32(name.encode()))
    if h > 95 and r2.random() < 0.55:                           # Art-déco-Krone: gestufte Spitze + Nadel
        cw, cd = w * segs[-1][0], d * segs[-1][0]
        crown = M(f"crown{base}", mixhex(base, "#FFFFFF", 0.25), rough=0.45, metallic=0.15)
        for q, sh in ((0.78, 7.0), (0.56, 6.0), (0.36, 5.0), (0.2, 4.0)):
            box(f"{name}_cr", x, y, z, cw * q, cd * q, sh, crown)
            z += sh
        cyl(f"{name}_nd", x, y, z, 0.45, h * 0.12, crown, 8)
        return z
    if top:
        r = rnd.random()
        wt = M("watertower", "#8A6A52", rough=0.8)
        if r < 0.45:                                            # Wassertank auf Stelzen (NY-Gefühl)
            cx, cy = x + rnd.uniform(-w, w) * 0.15, y + rnd.uniform(-d, d) * 0.15
            for a in range(4):
                box("leg", cx + 1.5 * math.cos(a * 1.57), cy + 1.5 * math.sin(a * 1.57), z, 0.3, 0.3, 3, M("steel", "#5B6068"))
            cyl("wt", cx, cy, z + 3, 2.4, 4.2, wt)
            cone(cx, cy, z + 8.1, 2.6, 0.2, 1.8, M("wtroof", "#4A4F57"))
        elif r < 0.8:                                           # Technik-Aufbau
            box("hvac", x, y, z, w * 0.35, d * 0.3, 3.0, M("hvac", "#C9CED4", rough=0.5))
    return z


def street_dressing(rnd, y0, y1):
    road = M("road", "#A19C95", rough=0.85)
    walk = M("walk", "#E4E0D8", rough=0.8)
    plaza = M("plaza", "#ECE7DE", rough=0.75)
    white = M("paint", "#F7F7F4", rough=0.6)
    yel = M("yellow", "#E9B949", rough=0.6)
    L = y1 - y0
    cy = (y0 + y1) / 2
    box("ground", 0, cy, -0.2, 1400, L + 1400, 0.2, M("ground", "#DAD5CC", rough=0.9))
    box("road", 0, cy, 0, BW - 16, L, 0.05, road)
    for sx in (-1, 1):
        box("walk", sx * (BW / 2 - 4), cy, 0, 8, L, 0.25, walk)
    box("median", 0, cy, 0, 8, L, 0.3, plaza)
    for yy in range(int(y0), int(y1), 12):                       # Fahrbahnmarkierungen
        for sx in (-1, 1):
            box("lane", sx * 15, yy, 0.05, 0.35, 5, 0.02, white)
    for yy in range(int(y0) + 40, int(y1), 90):                  # Zebrastreifen an Querstraßen
        for k in range(-11, 12):
            box("zebra", k * 2.4, yy, 0.05, 1.3, 7, 0.02, white)
    tree_m = M("leaf", "#7DB36A", rough=0.85)
    tree_m2 = M("leaf2", "#93C27A", rough=0.85)
    trunk = M("trunk", "#7A5B46", rough=0.9)
    for yy in range(int(y0), int(y1), 14):
        for sx in (-1, 0, 1):
            if sx == 0 and yy % 28:
                continue
            x = sx * (BW / 2 - 3.2)
            if abs(((yy - y0) % 90) - 40) < 6:
                continue
            cyl("trunk", x, yy, 0, 0.25, 3.2, trunk, 8)
            blob(x, yy, 4.8, rnd.uniform(2.1, 2.7), rnd.choice((tree_m, tree_m2)))
    for yy in range(int(y0) + 7, int(y1), 28):                   # Laternen
        for sx in (-1, 1):
            x = sx * (BW / 2 - 7.6)
            cyl("pole", x, yy, 0, 0.12, 7.5, M("steel", "#5B6068"), 8)
            box("arm", x - sx * 1.0, yy, 7.3, 2.2, 0.2, 0.2, M("steel", "#5B6068"))
    # Taxis + Busse (generisch, keine Marken)
    taxi = M("taxi", "#F2C230", rough=0.35, coat=0.6)
    glass = M("carglass", "#2E3A46", rough=0.15)
    bus = M("bus", "#F4F4F1", rough=0.4)
    tyre = M("tyre", "#222428", rough=0.9)
    for yy in range(int(y0), int(y1), 23):
        lane = rnd.choice((-11, -6, 6, 11))
        if rnd.random() < 0.82:
            box("car", lane, yy, 0.45, 2.0, 4.6, 0.9, taxi)
            box("cab", lane, yy - 0.2, 1.35, 1.8, 2.4, 0.7, glass)
        else:
            box("bus", lane, yy, 0.5, 2.6, 12, 3.0, bus)
            box("busglass", lane, yy, 2.0, 2.65, 11.2, 1.0, glass)
        for dx in (-0.9, 0.9):
            for dy in (-1.4, 1.4):
                cyl("tyre", lane + dx, yy + dy, 0.33, 0.38, 0.4, tyre, 10, rot=math.pi / 2)


def bb_frame(st):
    """Mittelpunkt, Normale (zeigt zur Kamera), Rechts-Vektor (aus Kamerasicht) und Größe eines Billboards.
    Station-Billboards stehen um `yaw` (Standard 40°) zur Boulevard-Achse gedreht an einem Ausleger vor der Fassade
    → die Kamera blickt frontal darauf UND die Straße hinunter (Tiefe, Skyline)."""
    sx = st["side"]
    yaw = math.radians(st.get("yaw", 40.0))
    n = Vector((-sx * math.cos(yaw), -math.sin(yaw), 0.0))
    W_, H_ = SCR_W * st.get("size", 1.0), SCR_H * st.get("size", 1.0)
    c = Vector((sx * (BW / 2 + 13.0), st["y"], st["z"]))         # auf dem Dach des Host-Gebäudes
    right = (-n).cross(Vector((0, 0, 1))).normalized()
    return c, n, right, W_, H_


def billboard(i, st):
    """Station-Billboard: Bildschirm = dunkles Glas (aus); Remotion legt den Inhalt per Homographie auf die Ecken."""
    c, n, right, W_, H_ = bb_frame(st)
    rz = math.atan2(n.y, n.x)
    frame = M("bbframe", "#1D2026", rough=0.35, metallic=0.4)
    scr = M("bbscreen", "#0E1116", rough=0.12)
    up = Vector((0, 0, 1))
    box(f"bbf{i}", c.x - n.x * 0.6, c.y - n.y * 0.6, c.z - H_ / 2 - 0.9, 1.0, W_ + 1.8, H_ + 1.8, frame, rz)
    box(f"bbs{i}", c.x - n.x * 0.06, c.y - n.y * 0.06, c.z - H_ / 2, 0.06, W_, H_, scr, rz)
    # Stahl-Stützen vom Dach bis unter den Rahmen + Laufsteg, dünne grüne LED-Kante unten (Markenakzent)
    roof = st.get("_roof", 0.0)
    for k in (-0.38, 0.0, 0.38):
        q = c - n * 1.4 + right * W_ * k
        box("bbpost", q.x, q.y, roof, 0.7, 0.7, c.z - H_ / 2 - 0.9 - roof, frame)
    q = c - n * 0.2
    box("bbwalk", q.x, q.y, c.z - H_ / 2 - 1.6, 2.2, W_ + 1.0, 0.25, frame, rz)
    box("bbled", c.x + n.x * 0.05, c.y + n.y * 0.05, c.z - H_ / 2 - 0.75, 0.08, W_ + 1.0, 0.35,
        M("led", "#17B26A", emit=srgb("#2BD885"), emit_s=6.0), rz)
    sp = c + n * 0.02
    return [sp - right * W_ / 2 + up * H_ / 2, sp + right * W_ / 2 + up * H_ / 2,
            sp + right * W_ / 2 - up * H_ / 2, sp - right * W_ / 2 - up * H_ / 2]   # TL, TR, BR, BL


DECOR = []


def decor_textures(out):
    """Werbetafeln der Stadt (eigene Motive, keine echten Marken) als Bild-Texturen."""
    from PIL import Image, ImageDraw, ImageFont
    F = lambda sz, w="ExtraBold": ImageFont.truetype(str(ROOT / f"toonfin/fonts/InterDisplay-{w}.otf"), sz)
    BB = lambda sz: ImageFont.truetype(str(ROOT / "toonfin/fonts/BebasNeue-Regular.ttf"), sz)
    os.makedirs(out, exist_ok=True)
    paths = []
    W_, H_ = 1600, 1000
    # 1 PANDA NEWS
    im = Image.new("RGB", (W_, H_), "#FFFFFF"); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 60, H_], fill="#17B26A")
    d.text((150, 300), "PANDA", font=BB(330), fill="#111114"); d.text((150, 610), "NEWS · LIVE", font=BB(170), fill="#17B26A")
    paths.append(im)
    # 2 Münze auf Mint
    im = Image.new("RGB", (W_, H_), "#CFF1DF"); d = ImageDraw.Draw(im)
    d.ellipse([980, 180, 1620, 820], fill="#F1C34A", outline="#C99A1E", width=30)
    d.text((1180, 300), "€", font=F(380), fill="#B8860B")
    d.text((100, 330), "SPAREN.", font=BB(230), fill="#0E5C3A"); d.text((100, 560), "INVESTIEREN.", font=BB(170), fill="#17B26A")
    paths.append(im)
    # 3 Chart auf Navy
    im = Image.new("RGB", (W_, H_), "#14233A"); d = ImageDraw.Draw(im)
    pts, y = [], 760
    rr = random.Random(3)
    for k in range(17):
        y = max(220, min(820, y - rr.uniform(-40, 75))); pts.append((120 + k * 85, y))
    d.line(pts, fill="#2BD885", width=22, joint="curve")
    d.text((110, 70), "MÄRKTE", font=BB(190), fill="#FFFFFF")
    paths.append(im)
    # 4 Pfirsich
    im = Image.new("RGB", (W_, H_), "#FFE2CC"); d = ImageDraw.Draw(im)
    d.text((110, 250), "DEIN GELD.", font=BB(260), fill="#1B1517"); d.text((110, 540), "DEIN PLAN.", font=BB(260), fill="#E5484D")
    paths.append(im)
    # 5 LIVE BÖRSE
    im = Image.new("RGB", (W_, H_), "#111419"); d = ImageDraw.Draw(im)
    d.ellipse([120, 170, 260, 310], fill="#E5484D"); d.text((300, 150), "LIVE", font=BB(190), fill="#FFFFFF")
    d.text((120, 420), "BÖRSE", font=BB(380), fill="#F1C34A")
    paths.append(im)
    out_p = []
    for k, im in enumerate(paths):
        pth = os.path.join(out, f"decor{k}.png"); im.save(pth); out_p.append(pth)
    return out_p


def decor_billboard(k, x, y, z, side, W_, H_, tex):
    """Flache Werbetafel an der Fassade, selbstleuchtend (Bild-Textur)."""
    key = f"decor_{os.path.basename(tex)}"
    if key not in MATS:
        m = bpy.data.materials.new(key); m.use_nodes = True
        nt = m.node_tree; nt.nodes.clear()
        o = nt.nodes.new("ShaderNodeOutputMaterial"); em = nt.nodes.new("ShaderNodeEmission")
        it = nt.nodes.new("ShaderNodeTexImage"); it.image = bpy.data.images.load(tex)
        em.inputs["Strength"].default_value = 1.15
        nt.links.new(it.outputs["Color"], em.inputs["Color"]); nt.links.new(em.outputs[0], o.inputs["Surface"])
        MATS[key] = m
    m = MATS[key]
    # eigenes Objekt mit UVs (Ebene, zeigt zur Boulevard-Mitte)
    me = bpy.data.meshes.new(key + str(k))
    fx = side * BW / 2 - side * 0.3
    vs = [(fx, y + side * W_ / 2, z + H_ / 2), (fx, y - side * W_ / 2, z + H_ / 2), (fx, y - side * W_ / 2, z - H_ / 2), (fx, y + side * W_ / 2, z - H_ / 2)]
    me.from_pydata(vs, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in enumerate(((0, 1), (1, 1), (1, 0), (0, 0))):
        uv.data[li].uv = (u, v)
    me.materials.append(m)
    ob = bpy.data.objects.new(key + str(k), me)
    bpy.context.scene.collection.objects.link(ob)
    box("decorframe", fx + side * 0.2, y, z - H_ / 2 - 0.6, 0.5, W_ + 1.2, H_ + 1.2, M("bbframe", "#1D2026", rough=0.35, metallic=0.4))


def build_city(plan, rnd):
    sts = plan["stations"]
    ymin, ymax = -260, max(s["y"] for s in sts) + 520
    street_dressing(rnd, ymin, ymax)
    hosts = {}
    for i, st in enumerate(sts):                                 # Host-Türme hinter den Billboards
        hosts[i] = (st["side"], st["y"])
    # Häuserzeilen entlang des Boulevards (Querstraßen alle 90 m), Host-Türme höher + breiter
    for sx in (-1, 1):
        yy = ymin
        while yy < ymax:
            blk_end = yy + 74
            y = yy
            while y < blk_end:
                w = rnd.uniform(16, 26)
                host = [i for i, (hs, hy) in hosts.items() if hs == sx and y - 4 <= hy <= y + w + 4]
                d = rnd.uniform(26, 40)
                h = rnd.uniform(16, 46) if rnd.random() < 0.85 else rnd.uniform(55, 80)
                if host:                                          # Billboard steht auf dem Dach → Gebäude darunter
                    st = sts[host[0]]
                    w = max(w, SCR_W * st.get("size", 1.0) * 0.8 + 10)
                    d = 36.0
                    y = st["y"] - w / 2
                    h = st["z"] - SCR_H * st.get("size", 1.0) / 2 - 7.0
                    st["_roof"] = h
                else:                                             # Nachbarn der Hosts niedrig halten (Himmel hinter dem Billboard)
                    if any(hs == sx and abs(y + w / 2 - hy) < 60 for hs, hy in hosts.values()):
                        h = min(h, rnd.uniform(14, 30))
                tower(f"t{sx}_{int(y)}", sx * (BW / 2 + d / 2), y + w / 2, d, w - 1.2, h, rnd, top=True)
                y += w
            yy += 90
    # Hinterland: Raster aus Türmen (Skyline), weiter weg höher; ein schlanker Spitzturm am Ende des Boulevards
    for gx in range(-6, 7):
        for gy in range(int(ymin / 70) - 2, int(ymax / 70) + 4):
            x = gx * 70 + rnd.uniform(-8, 8)
            y = gy * 70 + rnd.uniform(-8, 8)
            if abs(x) < BW / 2 + 45:
                continue
            dist = abs(x)
            if dist > 150 and rnd.random() < 0.45:                # Skyline lockerer → Himmel zwischen den Türmen
                continue
            h = rnd.uniform(24, 55) if dist < 150 else rnd.uniform(50, 130) * (1 + dist / 700)
            tower(f"bg{gx}_{gy}", x, y, rnd.uniform(24, 40), rnd.uniform(24, 40), h, rnd, top=rnd.random() < 0.5,
                  haze=max(0.0, (dist - 90) / 420))
    for gx in range(-4, 5):                                       # Abschluss hinter dem Boulevard-Ende
        x = gx * 46
        tower(f"end{gx}", x, ymax + 60 + rnd.uniform(0, 40), 40, 36, rnd.uniform(70, 160), rnd, haze=0.4)
    texs = decor_textures(str(Path(plan.get("_out", "/tmp")) / "decor")) if plan.get("billboards", True) else []
    k = 0
    for yy in (range(-40, int(ymax) - 60, 52) if texs else []):
        side = 1 if (yy // 52) % 2 else -1
        if any(abs(yy - st["y"]) < 34 and st["side"] == side for st in sts):
            side = -side
        decor_billboard(k, 0, yy, rnd.uniform(8.5, 11), side, 11, 6.9, texs[k % len(texs)]); k += 1
    sp = M("spire", "#E8E4DC", rough=0.4, metallic=0.3)
    z = tower("spire", 30, ymax + 160, 44, 44, 300, rnd, haze=0.4)
    cyl("needle", 30, ymax + 160, z, 1.2, 70, sp, 12)


# ---------------------------------------------------------------- Kamera
def look_rot(pos, tgt, roll=0.0):
    d = (tgt - pos).normalized()
    q = d.to_track_quat("-Z", "Y")
    e = q.to_euler()
    m = q.to_matrix().to_4x4() @ Matrix.Rotation(roll, 4, "Z")
    return m.to_euler()


def station_pose(st):
    """Kamera frontal vor dem (gedrehten) Billboard, Billboard in der oberen Bildhälfte (Objektiv-Shift statt Kippen
    → senkrechte Kanten bleiben senkrecht, Architektur-Look). Blick geht schräg den Boulevard hinunter."""
    c, n, right, W_, H_ = bb_frame(st)
    dist = st.get("dist", 62.0)
    pos = c + n * dist + right * st.get("dx", 0.0)
    pos.z = c.z + st.get("dz", 0.0)
    tgt = Vector((c.x, c.y, pos.z))
    return pos, tgt


SHOT_LENS = 35.0


def hold_pose(st, base, h, dur):
    """Kamera nach h Sekunden Halten an Station st (Startpose base). Bewegungsarten (`move`):
    push = langsamer Push-in, orbit = Halbkreis-Stück um den Blickpunkt (`orbit` Grad), truck = seitlicher Slide,
    crane = langsames Absinken; zusätzlich optional `dolly_zoom: [t0, t1, lens]` (Hitchcock-Effekt bei Schock-Momenten)."""
    pos, tgt = base[0].copy(), base[1].copy()
    lens = SHOT_LENS
    mv = st.get("move", "push")
    u = smooth(h / max(dur, 0.5))
    d = (tgt - pos).normalized()
    right = d.cross(Vector((0, 0, 1))).normalized()
    if mv == "orbit":
        a = math.radians(st.get("orbit", 12.0)) * u
        r = pos - tgt
        r = Matrix.Rotation(a, 3, "Z") @ r
        pos = tgt + r + d * (3.0 * u)
    elif mv == "truck":
        pos = pos + right * (st.get("truck", 12.0) * u) + d * (2.0 * u)
        tgt = tgt + right * (st.get("truck", 12.0) * 0.6 * u)
    elif mv == "crane":
        pos = pos + Vector((0, 0, -st.get("crane", 8.0) * u)) + d * (3.0 * u)
        tgt = tgt + Vector((0, 0, -st.get("crane", 8.0) * 0.5 * u))
    else:                                                        # push
        pos = pos + d * (st.get("push", 9.0) * u) + Vector((0, 0, 0.8 * u))
    dz = st.get("dolly_zoom")
    if dz:
        t_abs = st["t0"] + h
        v = smooth((t_abs - dz[0]) / (dz[1] - dz[0]))
        lens = SHOT_LENS + (dz[2] - SHOT_LENS) * v
        D = (tgt - pos).length
        pos = tgt - (tgt - pos).normalized() * (D * lens / SHOT_LENS)   # Abstand wächst mit der Brennweite
    return pos, tgt, lens


def camera_path(plan):
    """Pro Frame (pos, ziel, roll, brennweite). Flug-Arten (`flight`): arc (Bogen), crane (hoch über die Dächer,
    dann hinab zur Straße), whip (sehr kurz, Blick reißt seitlich mit = Whip-Pan), through (tief durch die
    Straßenschlucht). Outro: Pull-back + Steigen über die Skyline."""
    fps, nfr = plan["fps"], plan["frames"]
    sts = plan["stations"]
    bases = [station_pose(s) for s in sts]
    ends = [(sts[i + 1]["t0"] - sts[i + 1].get("fly", 0.0)) if i + 1 < len(sts) else nfr / fps for i in range(len(sts))]
    out = []
    for f in range(nfr):
        t = f / fps
        k = 0
        for i, s in enumerate(sts):
            if t >= s["t0"] - s.get("fly", 0.0):
                k = i
        st = sts[k]
        dur = ends[k] - st["t0"]
        roll = 0.0
        if k == 0 and t < plan["intro"][1]:
            # Establishing-Drohnenflug: hoch über der Stadt, schwenkt herunter zur ersten Station
            u = ease((t - plan["intro"][0]) / (plan["intro"][1] - plan["intro"][0]))
            p1, g1 = bases[0]
            p0 = p1 + Vector((-30, -160, 150)); g0 = g1 + Vector((0, 40, -20))
            pos = p0.lerp(p1, u); tgt = g0.lerp(g1, u); lens = SHOT_LENS
            roll = math.radians(-10) * (1 - u)
        elif k > 0 and t < st["t0"]:
            ps = sts[k - 1]
            p0, g0, l0 = hold_pose(ps, bases[k - 1], ends[k - 1] - ps["t0"], ends[k - 1] - ps["t0"])
            p1, g1, l1 = hold_pose(st, bases[k], 0.0, dur)
            fly = st["fly"]
            u = clampf((t - (st["t0"] - fly)) / fly)
            ft = st.get("flight", "arc")
            sgn = 1 if st["side"] > 0 else -1
            e = ease(u)
            bump = math.sin(math.pi * u)
            pos = p0.lerp(p1, e); tgt = g0.lerp(g1, e); lens = l0 + (l1 - l0) * e
            if ft == "crane":
                hgt = st.get("arc", 48.0)
                pos = pos + Vector((0, 0, hgt * bump))
                tgt = tgt + Vector((0, 0, hgt * bump * (0.75 if u < 0.5 else 0.25)))   # erst Skyline, dann Blick hinab
                roll = math.radians(3.0) * bump * sgn
            elif ft == "whip":
                d = (g1 - p1).normalized(); right = d.cross(Vector((0, 0, 1))).normalized()
                tgt = tgt + right * (-sgn * 70.0 * bump)              # Blick reißt in Flugrichtung
                roll = math.radians(7.0) * bump * sgn
            elif ft == "through":
                low = st.get("low", 12.0)
                pos.z = pos.z + (low - pos.z) * (math.sin(math.pi * u) ** 0.8)
                tgt.z = tgt.z + (low + 4 - tgt.z) * (math.sin(math.pi * u) ** 0.8)
                roll = math.radians(4.0) * bump * sgn
            else:
                arc = st.get("arc", 14.0)
                pos = pos + Vector((0, 0, arc * bump)); tgt = tgt + Vector((0, 0, arc * 0.4 * bump))
                roll = math.radians(5.0) * bump * sgn
        else:
            pos, tgt, lens = hold_pose(st, bases[k], max(0.0, t - st["t0"]), dur)
        if plan.get("outro") and t > plan["outro"]:              # Pull-back zum Outro: zurück + über die Skyline steigen
            v = smooth((t - plan["outro"]) / (nfr / fps - plan["outro"]))
            d = (tgt - pos).normalized()
            pos = pos - d * (55 * v) + Vector((0, 0, 42 * v))
            tgt = tgt + Vector((0, 0, 18 * v))
        out.append((pos.copy(), tgt.copy(), roll, lens))
    return out


def clampf(u):
    return min(1.0, max(0.0, u))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("out")
    ap.add_argument("--scale", type=int, default=67)
    ap.add_argument("--frames", default=None)
    ap.add_argument("--still", default=None, help="Frames mit Komma: nur diese rendern")
    ap.add_argument("--samples", type=int, default=24)
    ap.add_argument("--track-only", action="store_true")
    ap.add_argument("--skip-holds", action="store_true", help="in ruhigen Halte-Phasen nur jedes 2. Bild (Remotion blendet)")
    a = ap.parse_args()
    plan = json.load(open(a.plan))
    plan["_out"] = a.out
    os.makedirs(a.out, exist_ok=True)
    rnd = random.Random(7)
    s = setup(a.scale)
    try:
        s.eevee.taa_render_samples = a.samples
    except Exception:
        pass
    build_city(plan, rnd)
    if plan.get("billboards", True):
        corners = [billboard(i, st) for i, st in enumerate(plan["stations"])]
    else:                                                        # ohne Billboards: Ecken nur als Bezugspunkte
        corners = []
        for st in plan["stations"]:
            c, n, right, W_, H_ = bb_frame(st)
            up = Vector((0, 0, 1))
            corners.append([c - right * W_ / 2 + up * H_ / 2, c + right * W_ / 2 + up * H_ / 2,
                            c + right * W_ / 2 - up * H_ / 2, c - right * W_ / 2 - up * H_ / 2])
    flush(smooth=("leaf", "leaf2", "watertower", "trunk"))
    camd = bpy.data.cameras.new("cam")
    camd.sensor_fit = "VERTICAL"
    camd.sensor_height = 36
    camd.lens = 35
    camd.clip_end = 3000
    camd.shift_y = -0.2
    cam = bpy.data.objects.new("cam", camd)
    s.collection.objects.link(cam)
    s.camera = cam
    path = camera_path(plan)
    s.frame_start, s.frame_end = 1, plan["frames"]
    s.render.fps = plan["fps"]
    for f, (p, g, r, ln) in enumerate(path, 1):
        cam.location = p
        cam.rotation_euler = look_rot(p, g, r)
        camd.lens = ln
        cam.keyframe_insert("location", frame=f)
        cam.keyframe_insert("rotation_euler", frame=f)
        camd.keyframe_insert("lens", frame=f)
    for idb in (cam, camd):
        if idb.animation_data and idb.animation_data.action:
            try:
                for fc in idb.animation_data.action.fcurves:
                    for kp in fc.keyframe_points:
                        kp.interpolation = "LINEAR"
            except Exception:
                pass
    # Kamera-Spur (für Remotion: Tempo der Kamera → Bewegungsunschärfe bei Whip-Pans)
    track = {"frames": [[round(p.x, 2), round(p.y, 2), round(p.z, 2), round(ln, 2)] for p, g, r, ln in path]}
    json.dump(track, open(os.path.join(a.out, "track.json"), "w"), separators=(",", ":"))
    print("track ok", len(track["frames"]))
    if a.track_only:
        return
    if a.still:
        frames = [int(x) for x in a.still.split(",")]
    elif a.frames:
        f0, f1 = (int(x) for x in a.frames.split(":"))
        frames = list(range(f0, f1 + 1))
    else:
        frames = list(range(1, plan["frames"] + 1))
    if a.skip_holds:
        fps = plan["fps"]
        busy = [(plan["intro"][0], plan["intro"][1] + 0.15)] + [(st["t0"] - st.get("fly", 0) - 0.1, st["t0"] + 0.15)
                                                                for st in plan["stations"] if st.get("fly")]
        if plan.get("outro"):
            busy.append((plan["outro"], 99))
        for st in plan["stations"]:
            if st.get("dolly_zoom"):
                busy.append((st["dolly_zoom"][0] - 0.1, st["dolly_zoom"][1] + 0.1))
        frames = [f for f in frames if f % 3 == 1 or any(a0 <= (f - 1) / fps <= b0 for a0, b0 in busy)]
        print("Frames zu rendern:", len(frames))
    s.render.use_persistent_data = True
    import time
    for f in frames:
        dst = os.path.join(a.out, f"f_{f:04d}.jpg")
        if os.path.exists(dst) and not a.still:
            continue
        t = time.time()
        s.frame_set(f)
        s.render.filepath = dst
        bpy.ops.render.render(write_still=True)
        print(f"frame {f} {time.time() - t:.1f}s", flush=True)


if __name__ == "__main__":
    main()
