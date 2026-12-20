"""Blender (bpy 5.x, Cycles) – 3D-Requisiten für den Fuchs-Stil: schwarze Metall-Debitkarte und Euro-Münze als
Dreh-Sequenzen mit Alpha (pro Bild ein Winkel; Remotion wählt das Bild nach Winkel → beliebige Drehkurven).

    /tmp/claude-0/bpyenv/bin/python tools/blender/props.py card OUTDIR [--frames 72] [--samples 40]
    /tmp/claude-0/bpyenv/bin/python tools/blender/props.py coin OUTDIR [--frames 36]

bpy = offizielles Blender-Python-Modul von PyPI (GPL, mit OpenImageDenoise). Nur eigene Geometrie, keine fremden Assets.
"""
import argparse
import math
import os
import sys
from pathlib import Path

import bpy  # noqa: E402 (bpy zuerst, sonst fehlt bmesh)
import bmesh

ROOT = Path(__file__).resolve().parents[2]
FONT_B = str(ROOT / "toonfin/fonts/InterDisplay-ExtraBold.otf")
FONT_M = str(ROOT / "toonfin/fonts/InterDisplay-SemiBold.otf")


# ---------------------------------------------------------------- Grundlagen
def reset(res, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = res
    s.render.resolution_percentage = 100
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.92, 0.9, 0.88, 1)
    bg.inputs["Strength"].default_value = 0.35
    return s


def mat(name, color, metallic=0.0, rough=0.5, aniso=0.0, coat=0.0, emit=None, emit_s=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Metallic"].default_value = metallic
    p.inputs["Roughness"].default_value = rough
    if aniso:
        p.inputs["Anisotropic"].default_value = aniso
    if coat:
        p.inputs["Coat Weight"].default_value = coat
        p.inputs["Coat Roughness"].default_value = 0.08
    if emit:
        p.inputs["Emission Color"].default_value = (*emit, 1)
        p.inputs["Emission Strength"].default_value = emit_s
    return m


def srgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def rounded_rect(name, w, h, r, depth, seg=10):
    """Abgerundetes Rechteck in der XZ-Ebene (Front zeigt nach −Y), Dicke entlang Y."""
    bm = bmesh.new()
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    vs = [bm.verts.new((x, depth / 2, z)) for x, z in pts]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    moved = [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, verts=moved, vec=(0, -depth, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    bev = ob.modifiers.new("bev", "BEVEL")
    bev.width = min(depth * 0.35, 0.004)
    bev.segments = 4
    bev.limit_method = "ANGLE"
    for p in me.polygons:
        p.use_smooth = True
    return ob


def text(body, font, size, loc, mat_, extrude=0.0006, align="LEFT", parent=None, rot=(math.pi / 2, 0, 0)):
    cu = bpy.data.curves.new(body[:12], "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    ob = bpy.data.objects.new("t_" + body[:8], cu)
    bpy.context.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat_)
    if parent:
        ob.parent = parent
    return ob


def softbox(loc, rot, size, strength, color=(1, 1, 1)):
    """Flächenlicht + sichtbares Emissionsrechteck (für schöne Reflexstreifen auf Metall)."""
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    L = bpy.context.object
    L.data.shape = "RECTANGLE"
    L.data.size, L.data.size_y = size
    L.data.energy = strength
    L.data.color = color
    bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot)
    pl = bpy.context.object
    pl.scale = (size[0], size[1], 1)
    pl.data.materials.append(mat("sb", (1, 1, 1), emit=color, emit_s=6))
    pl.visible_camera = False
    pl.visible_shadow = False
    return L


def camera(loc, look, lens=60):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.data.lens = lens
    d = [look[i] - loc[i] for i in range(3)]
    cam.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), -d[2]), 0, math.atan2(d[0], -d[1]) * -1)
    # einfacher: Track-To
    c = cam.constraints.new("TRACK_TO")
    e = bpy.data.objects.new("look", None)
    bpy.context.collection.objects.link(e)
    e.location = look
    c.target = e
    c.track_axis = "TRACK_NEGATIVE_Z"
    c.up_axis = "UP_Y"
    bpy.context.scene.camera = cam
    return cam


# ---------------------------------------------------------------- Karte
def build_card():
    W, H, D = 0.856, 0.54, 0.012
    card = rounded_rect("card", W, H, 0.04, D)
    m_card = mat("metal_black", srgb("#2A2A31"), metallic=0.65, rough=0.3, aniso=0.5, coat=0.7)
    card.data.materials.append(m_card)
    root = bpy.data.objects.new("cardroot", None)
    bpy.context.collection.objects.link(root)
    card.parent = root
    fy = -D / 2 - 0.0004          # Vorderseite
    by = D / 2 + 0.0004           # Rückseite
    m_txt = mat("silver", srgb("#E8E8EC"), metallic=0.9, rough=0.28)
    m_gold = mat("gold", srgb("#E2B557"), metallic=1.0, rough=0.22)
    # Chip
    chip = rounded_rect("chip", 0.115, 0.09, 0.014, 0.003)
    chip.location = (-0.27, fy - 0.0005, 0.03)
    chip.data.materials.append(m_gold)
    chip.parent = root
    m_line = mat("chipline", srgb("#8A6A2A"), metallic=1.0, rough=0.4)
    for zz in (-0.016, 0.016):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.27, fy - 0.0022, 0.03 + zz))
        ln = bpy.context.object
        ln.scale = (0.1, 0.0006, 0.004)
        ln.data.materials.append(m_line)
        ln.parent = root
    bpy.ops.mesh.primitive_cube_add(size=1, location=(-0.27, fy - 0.0022, 0.03))
    ln = bpy.context.object
    ln.scale = (0.004, 0.0006, 0.07)
    ln.data.materials.append(m_line)
    ln.parent = root
    # Kontaktlos-Symbol: drei Bögen
    for i, r in enumerate((0.022, 0.036, 0.05)):
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.0035, location=(-0.17, fy - 0.001, 0.03),
                                         rotation=(math.pi / 2, 0, 0))
        tor = bpy.context.object
        tor.data.materials.append(m_txt)
        tor.parent = root
        # nur rechte Hälfte sichtbar: Boolean-frei per Bisect
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_all(action="SELECT")
        bpy.ops.mesh.bisect(plane_co=(-0.17 + 0.004 + r * 0.25, 0, 0), plane_no=(1, 0, 0), clear_inner=True)
        bpy.ops.object.mode_set(mode="OBJECT")
    text("TRADE REPUBLIC", FONT_B, 0.048, (-0.375, fy - 0.0006, 0.2), m_txt, parent=root)
    text("DEBIT", FONT_B, 0.05, (0.375, fy - 0.0006, -0.2), m_txt, align="RIGHT", parent=root)
    text("••••  2026", FONT_M, 0.036, (-0.375, fy - 0.0006, -0.2), m_txt, parent=root)
    # Rückseite: kleine Schrift
    text("Saveback 1 %", FONT_M, 0.036, (0.33, by + 0.0006, -0.2), m_txt, parent=root, rot=(math.pi / 2, 0, math.pi))
    return root


def scene_card(out, frames, samples):
    s = reset((820, 620), samples)
    root = build_card()
    root.rotation_euler = (math.radians(-10), 0, 0)
    camera((0, -2.15, 0.05), (0, 0, 0), lens=60)
    softbox((-1.4, -1.2, 1.2), (math.radians(-55), math.radians(-40), 0), (1.6, 0.5), 220)
    softbox((1.5, -0.6, 0.4), (math.radians(-80), math.radians(65), 0), (0.4, 1.8), 160, color=srgb("#CFE6FF"))
    softbox((0.2, 1.4, 1.2), (math.radians(-130), 0, 0), (1.5, 0.4), 120)
    # Reflex-Leiste hinter der Kamera (spiegelt sich als weicher Streifen über die Karte)
    softbox((0.7, -2.9, 0.9), (math.radians(70), 0, math.radians(14)), (2.2, 0.5), 90)
    softbox((-0.9, -2.9, -0.6), (math.radians(100), 0, math.radians(-18)), (1.6, 0.25), 50, color=srgb("#FFE3C4"))
    os.makedirs(out, exist_ok=True)
    for i in range(frames):
        root.rotation_euler[2] = math.radians(360 * i / frames)
        s.render.filepath = os.path.join(out, f"card_{i:03d}.png")
        bpy.ops.render.render(write_still=True)
        print("frame", i, flush=True)


# ---------------------------------------------------------------- Münze
def scene_coin(out, frames, samples):
    s = reset((360, 360), samples)
    gold = mat("gold", srgb("#F0C04A"), metallic=1.0, rough=0.2)
    gold_d = mat("gold_d", srgb("#C9902A"), metallic=1.0, rough=0.3)
    root = bpy.data.objects.new("coinroot", None)
    bpy.context.collection.objects.link(root)
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=0.5, depth=0.09, rotation=(math.pi / 2, 0, 0))
    c = bpy.context.object
    c.data.materials.append(gold)
    bv = c.modifiers.new("b", "BEVEL")
    bv.width, bv.segments = 0.018, 4
    bpy.ops.object.shade_smooth()
    c.parent = root
    for y in (-0.046, 0.046):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.43, minor_radius=0.018, location=(0, y, 0), rotation=(math.pi / 2, 0, 0))
        t = bpy.context.object
        t.data.materials.append(gold_d)
        t.parent = root
    text("€", FONT_B, 0.62, (0.0, -0.046, 0.0), gold_d, extrude=0.012, align="CENTER", parent=root)
    text("€", FONT_B, 0.62, (0.0, 0.046, 0.0), gold_d, extrude=0.012, align="CENTER", parent=root, rot=(math.pi / 2, 0, math.pi))
    camera((0, -3.0, 0.0), (0, 0, 0), lens=60)
    softbox((-1.5, -1.5, 1.5), (math.radians(-50), math.radians(-40), 0), (1.4, 1.0), 260)
    softbox((1.6, -0.8, -0.2), (math.radians(-90), math.radians(60), 0), (0.5, 1.6), 140, color=srgb("#FFE6B0"))
    os.makedirs(out, exist_ok=True)
    for i in range(frames):
        root.rotation_euler[2] = math.radians(360 * i / frames)
        s.render.filepath = os.path.join(out, f"coin_{i:03d}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["card", "coin"])
    ap.add_argument("out")
    ap.add_argument("--frames", type=int, default=72)
    ap.add_argument("--samples", type=int, default=40)
    a = ap.parse_args(sys.argv[1:] if "--" not in sys.argv else sys.argv[sys.argv.index("--") + 1:])
    (scene_card if a.what == "card" else scene_coin)(a.out, a.frames, a.samples)
