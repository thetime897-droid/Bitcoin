"""Blender (bpy 5.x, Cycles) – Hintergrund-Räume im weichen „Clay“-Look für den Fuchs-Stil (Hochformat 1080×1920).
Der Panda steht unten davor (Kopf ab ~56 % der Höhe), Grafiken oben → Inhalte der Räume liegen seitlich/mittig.

    /tmp/claude-0/bpyenv/bin/python tools/blender/rooms.py shop|office|vault OUT.png [--samples 64]

Nur eigene Grundformen (Würfel/Zylinder/Kugeln mit Fasen), keine fremden Modelle oder Texturen.
"""
import argparse
import math
import sys
from pathlib import Path

import bpy  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from props import mat, srgb, text, FONT_B  # noqa: E402

RNG = [12345]


def rnd():
    RNG[0] = (RNG[0] * 1103515245 + 12345) % 2 ** 31
    return RNG[0] / 2 ** 31


def reset(samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = True
    s.cycles.max_bounces = 6
    s.render.resolution_x, s.render.resolution_y = 1080, 1920
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Punchy"
    s.view_settings.exposure = -0.35
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (*srgb("#EAF2FF"), 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    return s


_mats = {}


def M(hexc, rough=0.6, metallic=0.0, emit=0.0, coat=0.0):
    k = (hexc, rough, metallic, emit, coat)
    if k not in _mats:
        c = srgb(hexc)
        _mats[k] = mat(hexc, c, metallic=metallic, rough=rough, coat=coat, emit=c if emit else None, emit_s=emit)
    return _mats[k]


def box(size, loc, color, bevel=0.04, rot=(0, 0, 0), **kw):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = min(bevel, min(size) * 0.45), 4
        bpy.ops.object.shade_smooth()
    o.data.materials.append(M(color, **kw))
    return o


def cyl(r, h, loc, color, rot=(0, 0, 0), bevel=0.02, verts=64, **kw):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    o = bpy.context.object
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = min(bevel, h * 0.4), 3
        bpy.ops.object.shade_smooth()
    o.data.materials.append(M(color, **kw))
    return o


def ball(r, loc, color, scale=(1, 1, 1), **kw):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=40, ring_count=20)
    o = bpy.context.object
    o.scale = scale
    bpy.ops.object.shade_smooth()
    o.data.materials.append(M(color, **kw))
    return o


def area(loc, rot, size, energy, color="#FFFFFF"):
    bpy.ops.object.light_add(type="AREA", location=loc, rotation=rot)
    L = bpy.context.object
    L.data.shape = "RECTANGLE"
    L.data.size, L.data.size_y = size
    L.data.energy = energy
    L.data.color = srgb(color)
    return L


def point(loc, energy, color="#FFE2B8", radius=0.15):
    bpy.ops.object.light_add(type="POINT", location=loc)
    L = bpy.context.object
    L.data.energy = energy
    L.data.color = srgb(color)
    L.data.shadow_soft_size = radius
    return L


def camera(loc=(0, -6.0, 1.75), look=(0, 2, 2.05), lens=40, focus=7.5, fstop=4.0):
    bpy.ops.object.camera_add(location=loc)
    cam = bpy.context.object
    cam.data.lens = lens
    cam.data.sensor_fit = "VERTICAL"
    cam.data.sensor_height = 36
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = focus
    cam.data.dof.aperture_fstop = fstop
    e = bpy.data.objects.new("look", None)
    bpy.context.collection.objects.link(e)
    e.location = look
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = e, "TRACK_NEGATIVE_Z", "UP_Y"
    bpy.context.scene.camera = cam
    return cam


def shell(wall, floor, ceil="#FBF7F0", trim=None, depth=2.0):
    box((14, 0.2, 7), (0, depth + 0.1, 3.5), wall, bevel=0)                 # Rückwand
    box((0.2, 12, 7), (-3.2, -3, 3.5), wall, bevel=0)                       # Seitenwände
    box((0.2, 12, 7), (3.2, -3, 3.5), wall, bevel=0)
    box((14, 14, 0.2), (0, -3, -0.1), floor, bevel=0, rough=0.35)           # Boden
    box((14, 14, 0.2), (0, -3, 5.6), ceil, bevel=0)                          # Decke
    if trim:
        box((6.4, 0.12, 0.16), (0, depth - 0.02, 0.08), trim, bevel=0.02)   # Sockelleiste
        box((6.4, 0.08, 0.06), (0, depth - 0.0, 1.05), trim, bevel=0.01)    # Lambris-Leiste


# ---------------------------------------------------------------- Laden (Einkauf mit Karte)
def shop():
    shell("#FFD9C2", "#E9C9A6", trim="#F7B796")
    box((6.4, 0.06, 1.0), (0, 1.96, 0.55), "#FFC7A8", bevel=0.01)
    # Regale mit bunten Produkten (links und rechts)
    cols = ["#5BC0EB", "#FDE74C", "#9BC53D", "#E55934", "#FA7921", "#B388EB", "#F7AEF8", "#4ECDC4"]
    for side in (-1, 1):
        x0 = side * 1.45
        for lvl, z in enumerate((1.25, 1.95, 2.65, 3.35)):
            box((1.5, 0.5, 0.06), (x0, 1.7, z), "#FFFFFF", bevel=0.02)
            x = x0 - 0.66
            while x < x0 + 0.6:
                w = 0.14 + 0.12 * rnd()
                h = 0.22 + 0.3 * rnd()
                c = cols[int(rnd() * len(cols))]
                if rnd() < 0.35:
                    cyl(w / 2, h, (x + w / 2, 1.68, z + 0.03 + h / 2), c, rough=0.35)
                else:
                    box((w, 0.28, h), (x + w / 2, 1.68, z + 0.03 + h / 2), c, bevel=0.025, rough=0.45)
                x += w + 0.03
        box((0.08, 0.5, 2.6), (x0 - 0.79, 1.7, 2.3), "#FFFFFF", bevel=0.02)
        box((0.08, 0.5, 2.6), (x0 + 0.79, 1.7, 2.3), "#FFFFFF", bevel=0.02)
    # Schild in der Mitte (rund, „%“) + Hängeleuchten
    cyl(0.42, 0.08, (0, 1.85, 3.2), "#17B26A", rot=(math.pi / 2, 0, 0), rough=0.4)
    text("%", FONT_B, 0.5, (0, 1.79, 3.2), M("#FFFFFF", emit=0.6), extrude=0.02, align="CENTER")
    for x in (-1.3, 0, 1.3):
        cyl(0.01, 1.2, (x, 0.6, 4.95), "#2B2B33")
        ball(0.2, (x, 0.6, 4.3), "#FFF4D6", scale=(1, 1, 0.6), emit=4)
        point((x, 0.6, 4.1), 60)
    # Theke vorne mit Kartenterminal
    box((3.2, 0.9, 1.05), (0, -0.4, 0.52), "#FFFFFF", bevel=0.05)
    box((3.3, 1.0, 0.07), (0, -0.4, 1.08), "#F2A07B", bevel=0.03)
    t = box((0.34, 0.5, 0.12), (0.95, -0.45, 1.2), "#2B2D36", bevel=0.05, rot=(0.35, 0, -0.2), rough=0.3)
    box((0.26, 0.02, 0.18), (0.96, -0.6, 1.33), "#7FE0B0", bevel=0.01, rot=(0.35, 0, -0.2), emit=1.5)
    # Pflanze links vorne
    cyl(0.22, 0.42, (-1.05, -0.35, 1.32), "#E07A5F", rough=0.5)
    for i in range(9):
        a = i / 9 * math.tau
        ball(0.16, (-1.05 + 0.15 * math.cos(a), -0.35 + 0.12 * math.sin(a), 1.7 + 0.2 * rnd()), "#57B36A", scale=(1, 0.7, 1.4))
    area((0, -3.0, 4.2), (math.radians(55), 0, 0), (4, 2), 480, "#FFF1E0")
    area((-2.6, 0.5, 3.0), (0, math.radians(-90), 0), (2, 2), 220, "#DDEBFF")
    camera()


# ---------------------------------------------------------------- Büro (Panda-HQ)
def office():
    shell("#CDEBDF", "#C99A6B", trim="#FFFFFF")
    box((6.4, 0.05, 1.0), (0, 1.97, 0.55), "#BCE2D2", bevel=0.01)
    # Fenster mit Himmel + Stadt
    box((1.9, 0.1, 1.7), (0, 1.98, 2.75), "#FFFFFF", bevel=0.04)
    box((1.7, 0.05, 1.5), (0, 1.93, 2.75), "#8CC8FF", bevel=0, emit=0.35)
    for i in range(7):
        h = 0.35 + 0.6 * rnd()
        x = -0.75 + i * 0.25
        box((0.2, 0.03, h), (x, 1.9, 2.0 + h / 2), "#3E6E9E", bevel=0.005)
    box((0.04, 0.06, 1.5), (0, 1.9, 2.75), "#FFFFFF", bevel=0.005)
    box((1.7, 0.06, 0.04), (0, 1.9, 2.75), "#FFFFFF", bevel=0.005)
    # Bild mit steigendem Chart links
    box((0.9, 0.06, 0.7), (-1.5, 1.95, 2.9), "#FFFFFF", bevel=0.02)
    pts = [(-1.85, 2.65), (-1.65, 2.75), (-1.5, 2.7), (-1.35, 2.95), (-1.15, 3.12)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, z1 - z0)
        box((L, 0.02, 0.035), ((x0 + x1) / 2, 1.91, (z0 + z1) / 2), "#17B26A", bevel=0.01, rot=(0, -math.atan2(z1 - z0, x1 - x0), 0))
    # Regal rechts mit Büchern + Topfpflanze
    for z in (1.6, 2.3, 3.0):
        box((1.0, 0.35, 0.05), (1.55, 1.8, z), "#FFFFFF", bevel=0.015)
        x = 1.1
        while x < 1.95:
            w = 0.06 + 0.05 * rnd()
            h = 0.25 + 0.15 * rnd()
            box((w, 0.24, h), (x + w / 2, 1.78, z + 0.03 + h / 2), ["#2F6690", "#F6AE2D", "#F26419", "#86BBD8", "#33658A", "#E4572E"][int(rnd() * 6)],
                bevel=0.012, rot=(0, 0.08 * (rnd() - 0.5), 0))
            x += w + 0.015
    cyl(0.12, 0.2, (1.25, 1.8, 3.13), "#FFFFFF")
    for i in range(6):
        ball(0.07, (1.25 + 0.08 * math.cos(i), 1.8, 3.3 + 0.06 * i % 0.2), "#4CAF50", scale=(1, 0.6, 1.6))
    # große Pflanze links vorne + Stehlampe
    cyl(0.28, 0.6, (-1.25, 0.2, 0.3), "#FFFFFF", rough=0.4)
    for i in range(14):
        a = i / 14 * math.tau
        ball(0.2, (-1.25 + 0.22 * math.cos(a), 0.2 + 0.15 * math.sin(a), 0.85 + 0.5 * rnd()), "#3FA34D", scale=(1, 0.6, 1.5))
    cyl(0.015, 2.4, (1.3, 0.4, 1.2), "#2B2B33")
    cyl(0.22, 0.28, (1.3, 0.4, 2.45), "#FFF1C9", emit=3)
    point((1.3, 0.4, 2.3), 80)
    area((0, 1.2, 2.75), (math.radians(90), 0, 0), (1.7, 1.5), 120, "#E8F4FF")
    area((0, -3.0, 4.2), (math.radians(55), 0, 0), (4, 2), 380, "#FFF4E8")
    camera()


# ---------------------------------------------------------------- Tresor (Sparplan / Saveback)
def vault():
    shell("#D5DEEA", "#8E9AAF", ceil="#E9EEF5", trim="#B7C3D3")
    # Kacheln
    for i in range(-6, 7):
        box((0.02, 0.02, 4.6), (i * 0.5, 1.98, 2.3), "#C3CEDC", bevel=0)
    # runde Tresortür
    cyl(1.05, 0.3, (0, 1.85, 2.55), "#A7B2C3", rot=(math.pi / 2, 0, 0), metallic=1.0, rough=0.25, bevel=0.06)
    cyl(0.85, 0.12, (0, 1.65, 2.55), "#C9D2DF", rot=(math.pi / 2, 0, 0), metallic=1.0, rough=0.2, bevel=0.04)
    for i in range(12):
        a = i / 12 * math.tau
        ball(0.06, (0.95 * math.cos(a), 1.68, 2.55 + 0.95 * math.sin(a)), "#8792A6", metallic=1.0, rough=0.3)
    cyl(0.16, 0.12, (0, 1.55, 2.55), "#E2B557", rot=(math.pi / 2, 0, 0), metallic=1.0, rough=0.2)
    for k in range(3):
        a = k * math.pi / 3
        box((0.9, 0.06, 0.07), (0, 1.5, 2.55), "#E2B557", bevel=0.02, rot=(0, a, 0), metallic=1.0, rough=0.2)
    # Goldbarren-Stapel links/rechts + Münztürme
    for side in (-1, 1):
        for row in range(3):
            for j in range(3 - row):
                box((0.46, 0.24, 0.15), (side * (1.05 + (j - (2 - row) / 2) * 0.5), 0.9, 0.08 + row * 0.16), "#F0C04A",
                    bevel=0.03, metallic=1.0, rough=0.22)
        for j in range(3):
            h = 0.25 + 0.35 * rnd()
            cyl(0.13, h, (side * (0.35 + 0.28 * j), 0.2, h / 2), "#F0C04A", metallic=1.0, rough=0.25, verts=48)
    # Spotlights
    for x in (-1.6, 0, 1.6):
        bpy.ops.object.light_add(type="SPOT", location=(x, 0.4, 5.3))
        L = bpy.context.object
        L.data.energy = 520
        L.data.spot_size = math.radians(48)
        L.data.spot_blend = 0.8
        L.data.color = srgb("#FFE6C0")
        L.rotation_euler = (math.radians(20), 0, 0)
    area((0, -3.0, 4.2), (math.radians(55), 0, 0), (4, 2), 420, "#EAF2FF")
    camera()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("room", choices=["shop", "office", "vault"])
    ap.add_argument("out")
    ap.add_argument("--samples", type=int, default=64)
    ap.add_argument("--scale", type=int, default=100)
    a = ap.parse_args()
    s = reset(a.samples)
    s.render.resolution_percentage = a.scale
    {"shop": shop, "office": office, "vault": vault}[a.room]()
    s.render.filepath = a.out
    bpy.ops.render.render(write_still=True)
