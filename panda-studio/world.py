"""Baut die helle 3D-Welt (ohne Panda) und backt die komplette Animation als Keyframes.

Zonen:  GPU-Void (G) · Studio (S, Hauptwand + Chart-Wand + Podest) · Stadt (C) · Sitzungssaal (B)
Aufruf: python3 world.py [--save build/scene.blend]
"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler, Matrix
from common import *
import bl_helpers as H
from bl_helpers import mat, emission_mat, add_box, add_cyl, add_sphere, add_empty, add_text, hexrgb

R = {}
G = Vector((0, -60, 0))
S = Vector((0, 0, 0))
C = Vector((80, 0, 0))
B = Vector((-80, 0, 0))
FONT_BLACK = F_BLACK
FONT_BOLD = F_BOLD
COLS = CFG["colors"]


# ======================================================================= Setup
def setup_render():
    sc = bpy.context.scene
    r = CFG["render"]
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = r["samples"]
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.04
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 3
    sc.cycles.transparent_max_bounces = 4
    sc.cycles.sample_clamp_indirect = 3
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    sc.render.use_persistent_data = True
    sc.render.resolution_x = int(r["width"] * r["render_scale"])
    sc.render.resolution_y = int(r["height"] * r["render_scale"])
    sc.render.resolution_percentage = 100
    sc.render.fps = FPS
    sc.frame_start = 1
    sc.frame_end = NFRAMES
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = r["motion_blur_shutter"]
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    w = bpy.data.worlds.new("World")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    bg = w.node_tree.nodes.get("Background")
    bg.inputs["Color"].default_value = hexrgb("#EEF2F7")
    bg.inputs["Strength"].default_value = 1.0
    R["world_bg"] = bg
    sun = bpy.data.lights.new("Sun", "SUN")
    sun.energy = 2.6
    sun.angle = math.radians(6)
    sun.color = hexrgb("#FFF8EE")[:3]
    so = bpy.data.objects.new("Sun", sun)
    H.link(so)
    so.rotation_euler = (math.radians(42), math.radians(8), math.radians(-28))
    R["sun"] = sun


# ======================================================================= Materialien
def materials():
    M = {}
    M["floor"] = floor_material()
    M["wall"] = mat("Wall", "#F3F5F8", rough=0.7)
    M["wall2"] = mat("Wall2", "#E9EDF2", rough=0.6)
    M["white_gloss"] = mat("WhiteGloss", "#F7F8FA", rough=0.18, coat=0.6)
    M["bezel"] = mat("Bezel", "#262A32", rough=0.25, coat=0.6)
    M["black"] = mat("ChairBlack", "#17191E", rough=0.4, sheen=0.3)
    M["metal"] = mat("Metal", "#B8BEC8", rough=0.25, metal=1.0)
    M["dark_metal"] = mat("DarkMetal", "#3A3F48", rough=0.3, metal=1.0)
    M["glass"] = mat("Glass", "#FFFFFF", rough=0.02, transm=1.0, ior=1.45)
    M["green"] = mat("GreenGloss", COLS["positive"], rough=0.2, coat=0.8, emit=COLS["positive_light"], estr=0.4)
    M["red"] = mat("RedGloss", COLS["negative"], rough=0.2, coat=0.8, emit=COLS["negative"], estr=0.3)
    M["accent"] = emission_mat("Accent", COLS["positive_light"], 3.0)
    R["accent_mat"] = M["accent"]
    M["cove"] = emission_mat("Cove", "#FFFFFF", 2.5)
    return M


def floor_material():
    m = bpy.data.materials.new("Floor")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Roughness"].default_value = 0.35
    brick = nt.nodes.new("ShaderNodeTexBrick")
    brick.inputs["Scale"].default_value = 0.25
    brick.inputs["Mortar Size"].default_value = 0.003
    brick.inputs["Color1"].default_value = hexrgb("#F1F3F6")
    brick.inputs["Color2"].default_value = hexrgb("#EDF0F4")
    brick.inputs["Mortar"].default_value = hexrgb("#D9DEE5")
    brick.offset = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
    nt.links.new(brick.outputs["Color"], b.inputs["Base Color"])
    return m


def screen(name, seq, loc, w, h, rot, M, bezel=0.07, strength=1.0):
    """Bildschirm mit dünnem Rahmen; rot = Euler (Plane-Normal zeigt zum Betrachter)."""
    piv = add_empty(name + "Piv", loc, rot=rot)
    bpy.ops.mesh.primitive_plane_add(size=1)
    p = bpy.context.active_object
    p.name = name
    p.scale = (w, h, 1)
    bpy.ops.object.transform_apply(scale=True)
    p.parent = piv
    p.location = (0, 0, 0.004)
    m = H.screen_mat(name + "M", os.path.join(BUILD, "seq_" + seq), NFRAMES, strength=strength)
    p.data.materials.append(m)
    fr = add_box(name + "Frame", (0, 0, -0.03), (w + 2 * bezel, h + 2 * bezel, 0.06), M["bezel"], piv, bevel=0.015)
    return piv


def rot_facing(direction):
    """Euler, sodass die +Z-Achse einer Plane in 'direction' zeigt (zum Betrachter)."""
    return Vector(direction).to_track_quat("Z", "Y").to_euler()


# ======================================================================= GPU-Void
def build_gpu(M):
    # weiße Hohlkehle (Cyclorama) hinter der GPU
    bpy.ops.mesh.primitive_cylinder_add(vertices=96, radius=9, depth=10, location=G + Vector((0, 2.5, 5)),
                                        end_fill_type="NOTHING")
    cyc = bpy.context.active_object
    cyc.name = "Cyclo"
    cyc.data.materials.append(M["wall"])
    for p in cyc.data.polygons:
        p.use_smooth = True
    ped = add_cyl("GPUPedestal", G + Vector((0, 0, 0.03)), 1.6, 0.06, M["white_gloss"], verts=96, bevel=0.02)
    bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=0.012, location=G + Vector((0, 0, 0.065)),
                                     major_segments=128, minor_segments=8)
    t = bpy.context.active_object; t.data.materials.append(M["accent"])

    pcb = mat("PCB", "#0E6B3A", rough=0.35, coat=0.6, bump=(60, 0.05))
    shroud = mat("Shroud", "#1C1F25", rough=0.3, metal=0.5, coat=0.6)
    gold = mat("GoldPins", "#D9A830", rough=0.2, metal=1.0)
    chip = mat("Chip", "#BFC5CE", rough=0.2, metal=1.0)
    core = emission_mat("Core", COLS["positive"], 1.6)
    R["core_mat"] = core
    g = add_empty("GPU", G + Vector((0, 0, 1.0)))
    R["gpu"] = g
    L = {}
    back = add_empty("Back", (0, 0, 0), g)
    add_box("BackPlate", (0, 0, 0), (2.0, 0.72, 0.03), mat("BackPlateM", "#2B2F37", rough=0.35, metal=0.6), back, bevel=0.01)
    add_box("BackStripe", (0, 0, 0.016), (1.6, 0.04, 0.004), M["accent"], back, bevel=0)
    L["back"] = back
    board = add_empty("Board", (0, 0, 0), g)
    add_box("PCBPlate", (0, 0, 0), (1.96, 0.66, 0.03), pcb, board, bevel=0.005)
    add_box("PCIe", (0.25, -0.345, 0), (0.95, 0.05, 0.022), gold, board, bevel=0)
    add_box("Die", (0, 0, 0.025), (0.3, 0.3, 0.025), chip, board, bevel=0.01)
    add_box("DieCore", (0, 0, 0.04), (0.17, 0.17, 0.006), core, board, bevel=0)
    rnd = random.Random(3)
    blk = mat("ChipBlack", "#101114", rough=0.25, coat=0.8)
    for k in range(10):
        a = k / 10 * 2 * math.pi
        add_box(f"VRAM{k}", (math.cos(a) * 0.36, math.sin(a) * 0.22, 0.022), (0.09, 0.06, 0.016), blk, board, bevel=0.004)
    for k in range(50):
        x = rnd.uniform(-0.92, 0.92); y = rnd.uniform(-0.28, 0.28)
        if abs(x) < 0.5 and abs(y) < 0.3:
            continue
        add_box(f"Cap{k}", (x, y, 0.022), (rnd.uniform(0.02, 0.06), rnd.uniform(0.02, 0.06), rnd.uniform(0.01, 0.03)),
                rnd.choice([blk, M["metal"], gold]), board, bevel=0.002)
    L["board"] = board
    fins = add_empty("Fins", (0, 0, 0), g)
    for k in range(36):
        add_box(f"Fin{k}", (-0.94 + k * 0.0537, 0, 0), (0.008, 0.62, 0.2), M["metal"], fins, bevel=0)
    cu = mat("Copper", "#C46A3A", rough=0.25, metal=1.0)
    for y in (-0.15, 0.0, 0.15):
        add_cyl(f"Pipe{y}", (0, y, -0.06), 0.016, 1.95, cu, fins, rot=(0, math.radians(90), 0))
    L["fins"] = fins
    top = add_empty("Shroud", (0, 0, 0), g)
    add_box("ShroudBody", (0, 0, 0), (2.02, 0.74, 0.09), shroud, top, bevel=0.03)
    add_box("ShroudLine", (0, -0.371, -0.01), (1.85, 0.004, 0.012), M["accent"], top, bevel=0)
    add_box("ShroudLine2", (0, 0.371, -0.01), (1.85, 0.004, 0.012), M["accent"], top, bevel=0)
    for s in (-1, 1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.27, minor_radius=0.016, location=(s * 0.5, 0, 0.05),
                                         major_segments=64, minor_segments=10)
        t = bpy.context.active_object; t.parent = top; t.data.materials.append(M["metal"])
        fan = add_empty(f"Fan{s}", (s * 0.5, 0, 0.05), top)
        add_cyl(f"Hub{s}", (0, 0, 0), 0.07, 0.03, shroud, fan)
        add_cyl(f"HubLogo{s}", (0, 0, 0.016), 0.045, 0.003, M["accent"], fan)
        for k in range(9):
            a = k * 2 * math.pi / 9
            bl = add_box(f"Blade{s}_{k}", (math.cos(a) * 0.16, math.sin(a) * 0.16, 0), (0.17, 0.065, 0.008), shroud,
                         fan, bevel=0.004)
            bl.rotation_euler = (math.radians(22), 0, a)
        R[f"fan{s}"] = fan
    L["top"] = top
    R["gpu_layers"] = L


# ======================================================================= Studio
def build_studio(M):
    # Rückwand + linke Wand, mit Lichtfugen
    add_box("SBack", S + Vector((0, 6.4, 3.2)), (18, 0.3, 6.4), M["wall"], bevel=0)
    add_box("SLeft", S + Vector((-7.2, 0, 3.2)), (0.3, 13, 6.4), M["wall"], bevel=0)
    for x in (-6.5, -4.6, 4.6, 6.5, 8.4):
        add_box(f"SSlot{x}", S + Vector((x, 6.24, 3.2)), (0.05, 0.02, 6.4), M["cove"], bevel=0)
    for y in (-5.5, -4.2, 4.6):
        add_box(f"SSlotL{y}", S + Vector((-7.04, y, 3.2)), (0.02, 0.05, 6.4), M["cove"], bevel=0)
    add_box("SCoveB", S + Vector((0, 6.22, 0.04)), (18, 0.03, 0.05), M["accent"], bevel=0)
    add_box("SCoveL", S + Vector((-7.03, 0, 0.04)), (0.03, 13, 0.05), M["accent"], bevel=0)
    # Hauptwand-Screen (16:9) + Chart-Wand links
    screen("MainScreen", "main", S + Vector((0, 6.18, 2.75)), 6.4, 3.6, rot_facing((0, -1, 0)), M)
    screen("ChartScreen", "chart", S + Vector((-6.98, 0.6, 2.75)), 7.35, 3.36, rot_facing((1, 0, 0)), M)
    # Podest
    add_cyl("Podium", S + Vector((0, 1.8, 0.4)), 0.95, 0.8, M["white_gloss"], verts=96, bevel=0.03)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.95, minor_radius=0.015, location=S + Vector((0, 1.8, 0.8)),
                                     major_segments=128, minor_segments=8)
    ring = bpy.context.active_object; ring.name = "PodRing"; ring.data.materials.append(M["accent"])
    R["pod_ring"] = ring
    # Publikumsstühle (Vordergrund, wie im Original)
    for gx, gy in ((3.0, -3.6), (-3.4, -3.8), (3.6, -1.4), (-4.4, -1.0)):
        for r in range(2):
            for c in range(4):
                chair(M, S + Vector((gx + c * 0.62, gy + r * 0.85, 0)), 0)
    # Deckenträger für Tiefe
    for y in (-2, 1, 4):
        add_box(f"Truss{y}", S + Vector((0, y, 6.2)), (14, 0.12, 0.12), M["dark_metal"], bevel=0)
        add_box(f"TrussL{y}", S + Vector((0, y, 6.12)), (12, 0.04, 0.02), M["cove"], bevel=0)
    build_podium_props(M)


def chair(M, loc, rotz, name="Chair"):
    piv = add_empty(name, loc, rot=(0, 0, rotz))
    add_box(name + "Seat", (0, 0, 0.46), (0.48, 0.46, 0.08), M["black"], piv, bevel=0.03)
    add_box(name + "Back", (0, 0.22, 0.78), (0.48, 0.07, 0.58), M["black"], piv, bevel=0.03)
    add_cyl(name + "Leg", (0, 0, 0.23), 0.03, 0.46, M["metal"], piv, verts=16)
    add_cyl(name + "Foot", (0, 0, 0.015), 0.2, 0.03, M["metal"], piv, verts=32)
    return piv


def build_podium_props(M):
    top = S + Vector((0, 1.8, 0.82))
    # Pfeil nach oben
    arrow = add_empty("Arrow", top)
    add_cyl("ArrowShaft", (0, 0, 0.45), 0.11, 0.9, M["green"], arrow, verts=48, bevel=0.01)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.28, depth=0.42, location=(0, 0, 1.08))
    cone = bpy.context.active_object; cone.parent = arrow; cone.data.materials.append(M["green"])
    for p in cone.data.polygons:
        p.use_smooth = True
    R["arrow"] = arrow
    # Partikel (grüne Würfel)
    rnd = random.Random(11)
    R["particles"] = []
    pm = emission_mat("PartM", COLS["positive_light"], 3.5)
    for k in range(26):
        a = rnd.uniform(0, 2 * math.pi); rr = rnd.uniform(0.3, 1.3)
        o = add_box(f"Part{k}", top + Vector((math.cos(a) * rr, math.sin(a) * rr, 0)), (0.05, 0.05, 0.05), pm, bevel=0)
        R["particles"].append((o, Vector(o.location), rnd.uniform(0.6, 1.5), rnd.uniform(0, 0.8)))
    # Warnschild
    warn = add_empty("Warn", top + Vector((0, 0, 1.0)))
    me = bpy.data.meshes.new("Tri")
    r = 0.62
    verts = [(r * math.cos(math.radians(90 + 120 * i)), 0, r * math.sin(math.radians(90 + 120 * i))) for i in range(3)]
    me.from_pydata(verts, [], [[0, 1, 2]])
    tri = bpy.data.objects.new("WarnTri", me); H.link(tri); tri.parent = warn
    sol = tri.modifiers.new("so", "SOLIDIFY"); sol.thickness = 0.12; sol.offset = 0
    bev = tri.modifiers.new("bv", "BEVEL"); bev.width = 0.06; bev.segments = 4
    tri.data.materials.append(M["red"])
    add_text("WarnEx", "!", 0.62, mat("WarnWhite", "#FFFFFF", rough=0.3, emit="#FFFFFF", estr=0.6),
             loc=(0, -0.075, -0.05), extrude=0.02, bevel=0.004, parent=warn)
    add_text("WarnEx2", "!", 0.62, bpy.data.materials["WarnWhite"], loc=(0, 0.075, -0.05),
             rot=(math.radians(90), 0, math.radians(180)), extrude=0.02, bevel=0.004, parent=warn)
    R["warn"] = warn
    # Kalender
    cal = add_empty("Cal", top + Vector((0, 0, 0.95)))
    add_box("CalBody", (0, 0.04, 0), (0.9, 0.08, 1.0), mat("CalBodyM", "#FFFFFF", rough=0.45), cal, bevel=0.04)
    add_box("CalHead", (0, 0.0, 0.36), (0.92, 0.1, 0.3), M["red"], cal, bevel=0.04)
    add_text("CalMonth", CFG["data"]["hearing_month"], 0.17, mat("CalW", "#FFFFFF", rough=0.3, emit="#FFFFFF", estr=0.8),
             loc=(0, -0.052, 0.36), extrude=0.004, bevel=0, font=FONT_BLACK, parent=cal)
    add_text("CalDay", CFG["data"]["hearing_day"], 0.55, mat("CalInk", "#0F172A", rough=0.4),
             loc=(0, -0.002, -0.12), extrude=0.004, bevel=0, font=FONT_BLACK, parent=cal)
    page = add_empty("CalPage", (0, -0.012, 0.21), cal)
    add_box("CalPageM", (0, 0, -0.37), (0.86, 0.01, 0.74), mat("Paper", "#F8FAFC", rough=0.6), page, bevel=0.006)
    add_text("CalPageNum", "30", 0.42, bpy.data.materials["CalInk"], loc=(0, -0.008, -0.38), extrude=0.003, bevel=0,
             font=FONT_BLACK, parent=page)
    R["cal"] = cal; R["cal_page"] = page
    # Kapitol (vereinfacht)
    cap = add_empty("Capitol", top)
    marble = mat("Marble", "#F5F6F8", rough=0.35, coat=0.3)
    add_box("CapBase", (0, 0, 0.1), (1.5, 0.7, 0.2), marble, cap, bevel=0.02)
    add_box("CapBase2", (0, 0, 0.26), (1.2, 0.55, 0.12), marble, cap, bevel=0.02)
    for i in range(8):
        add_cyl(f"Col{i}", (-0.49 + i * 0.14, -0.24, 0.52), 0.03, 0.4, marble, cap, verts=16)
    add_box("CapRoof", (0, 0, 0.75), (1.22, 0.58, 0.07), marble, cap, bevel=0.02)
    add_cyl("Drum", (0, 0, 0.92), 0.3, 0.3, marble, cap, verts=48)
    for i in range(16):
        a = i / 16 * 2 * math.pi
        add_cyl(f"DCol{i}", (math.cos(a) * 0.31, math.sin(a) * 0.31, 0.92), 0.014, 0.28, marble, cap, verts=8)
    add_sphere("Dome", (0, 0, 1.07), (0.3, 0.3, 0.3), marble, cap, seg=48)
    bpy.data.objects["Dome"].scale = (0.3, 0.3, 0.32)
    add_cyl("Lantern", (0, 0, 1.43), 0.05, 0.12, marble, cap, verts=16)
    add_sphere("Statue", (0, 0, 1.53), (0.03, 0.03, 0.05), mat("Bronze", "#8C6A3A", rough=0.3, metal=1.0), cap, 16)
    R["capitol"] = cap
    for k in ("arrow", "warn", "cal", "capitol"):
        R[k].scale = (0, 0, 0)


# ======================================================================= Stadt
def build_city(M):
    asphalt = mat("Asphalt", "#C9CED6", rough=0.7)
    side = mat("Sidewalk", "#E6EAF0", rough=0.6)
    lane = mat("Lane", "#FFFFFF", rough=0.5)
    bld_m = [mat("Bld1", "#F4F6F9", rough=0.55), mat("Bld2", "#E8ECF1", rough=0.55), mat("Bld3", "#DDE3EA", rough=0.5)]
    win = mat("Window", "#A9C7E8", rough=0.05, coat=1.0, metal=0.3)
    add_box("Road", C + Vector((0, 30, 0.005)), (5, 90, 0.01), asphalt, bevel=0)
    for k in range(18):
        add_box(f"Lane{k}", C + Vector((0, -10 + k * 5, 0.012)), (0.12, 2.2, 0.005), lane, bevel=0)
    for s in (-1, 1):
        add_box(f"Walk{s}", C + Vector((s * 3.4, 30, 0.06)), (1.8, 90, 0.12), side, bevel=0.01)
    rnd = random.Random(5)
    R["stacks"] = []
    bill = bill_material()
    tree_m = mat("Tree", "#7BC67E", rough=0.6, sheen=0.3)
    trunk = mat("Trunk", "#9A8B7A", rough=0.7)
    lamp = mat("Lamp", "#5B6170", rough=0.3, metal=0.8)
    for s in (-1, 1):
        y = -4.0
        while y < 70:
            w = rnd.uniform(3.5, 6); d = rnd.uniform(4, 7); h = rnd.uniform(8, 26)
            x = C.x + s * (11 + d / 2 + rnd.uniform(0, 1.5))
            b = add_box(f"B{s}_{y:.0f}", (x, y + w / 2, h / 2), (d, w, h), rnd.choice(bld_m), bevel=0.05)
            # Fensterbänder zur Straße
            for z in [1.6 + 1.5 * i for i in range(int((h - 2) / 1.5))]:
                add_box(f"Wn{s}_{y:.0f}_{z:.0f}", (x - s * (d / 2 + 0.01), y + w / 2, z), (0.02, w * 0.86, 0.7), win, bevel=0)
            y += w + rnd.uniform(0.6, 1.5)
        # Bäume + Laternen
        for k in range(10):
            ty = -2 + k * 6
            add_cyl(f"Trunk{s}{k}", C + Vector((s * 3.9, ty, 0.6)), 0.06, 1.2, trunk, verts=12)
            add_sphere(f"Crown{s}{k}", C + Vector((s * 3.9, ty, 1.55)), (0.55, 0.55, 0.62), tree_m, seg=24)
            if k % 2 == 0:
                add_cyl(f"Pole{s}{k}", C + Vector((s * 2.7, ty + 3, 1.6)), 0.04, 3.2, lamp, verts=12)
                add_box(f"LampH{s}{k}", C + Vector((s * 2.45, ty + 3, 3.2)), (0.6, 0.12, 0.06), lamp, bevel=0.02)
        # Geldstapel-Felder zwischen Gehweg und Häusern
        for iy in range(14):
            for ix in range(5):
                yy = 1 + iy * 1.7 + rnd.uniform(-0.2, 0.2)
                xx = C.x + s * (5.0 + ix * 1.25 + rnd.uniform(-0.1, 0.1))
                hgt = rnd.uniform(0.6, 1.0) * (1.6 + iy * 0.45) * (1.25 - ix * 0.08)
                piv = add_empty(f"StackP{s}_{iy}_{ix}", (xx, yy, 0))
                add_box(f"Stack{s}_{iy}_{ix}", (0, 0, 0.5), (0.95, 0.5, 1.0), bill, piv, bevel=0.01)
                start = 4.25 + iy * 0.11 + ix * 0.05 + rnd.uniform(0, 0.12)
                R["stacks"].append((piv, hgt, start))
                piv.scale = (1, 1, 0.0001)


def bill_material():
    m = bpy.data.materials.new("Bills")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Roughness"].default_value = 0.55
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 30
    wave.inputs["Distortion"].default_value = 1.5
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = hexrgb("#4FAF6D")
    ramp.color_ramp.elements[1].color = hexrgb("#8DD3A0")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], b.inputs["Base Color"])
    return m


# ======================================================================= Sitzungssaal
def build_board(M):
    add_box("BBack", B + Vector((0, 5.0, 3.0)), (12, 0.3, 6.0), M["wall"], bevel=0)
    add_box("BLeft", B + Vector((-4.6, 0, 3.0)), (0.3, 14, 6.0), M["wall2"], bevel=0)
    add_box("BRight", B + Vector((4.6, 0, 3.0)), (0.3, 14, 6.0), M["wall2"], bevel=0)
    for x in (-3.6, -2.4, 2.4, 3.6):
        add_box(f"BSlot{x}", B + Vector((x, 4.84, 3.0)), (0.05, 0.02, 6.0), M["cove"], bevel=0)
    for s in (-1, 1):
        for y in (-5, -2.5, 0, 2.5):
            add_box(f"BWin{s}{y}", B + Vector((s * 4.44, y, 3.1)), (0.02, 1.8, 3.4), M["cove"], bevel=0)
    screen("BoardScreen", "board", B + Vector((0, 4.82, 2.6)), 4.8, 2.7, rot_facing((0, -1, 0)), M)
    add_box("BTable", B + Vector((0, -1.1, 0.76)), (1.8, 7.2, 0.07), M["white_gloss"], bevel=0.03)
    add_box("BTableEdge", B + Vector((0, -1.1, 0.72)), (1.82, 7.22, 0.015), M["accent"], bevel=0)
    add_box("BTableBase", B + Vector((0, -1.1, 0.37)), (0.6, 6.2, 0.72), M["wall2"], bevel=0.02)
    R["votes"] = []
    vm_on = COLS["positive_light"]
    k = 0
    for i, y in enumerate((-4.0, -2.8, -1.6, -0.4, 0.8, 2.0)):
        for s in (-1, 1):
            chair(M, B + Vector((s * 1.25, y, 0)), math.radians(90 * s), name=f"BC{k}")
            lm = emission_mat(f"Vote{k}", "#CBD5E1", 1.0)
            piv = add_empty(f"VoteP{k}", B + Vector((s * 0.62, y, 0.83)))
            add_cyl(f"VoteDisk{k}", (0, 0, 0), 0.09, 0.02, lm, piv, verts=32)
            add_cyl(f"VoteBase{k}", (0, 0, -0.02), 0.11, 0.02, M["dark_metal"], piv, verts=32)
            start = 7.25 + (k * 0.13)
            R["votes"].append((piv, lm, start))
            k += 1


# ======================================================================= Kamera
def build_camera():
    cd = bpy.data.cameras.new("Cam")
    cd.lens = 32
    cd.sensor_width = 36
    cd.sensor_fit = "VERTICAL"
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 4.0
    cd.clip_start = 0.02
    cd.clip_end = 400
    cam = bpy.data.objects.new("Cam", cd)
    H.link(cam)
    bpy.context.scene.camera = cam
    R["cam"] = cam
    return cam


def V(*a):
    return Vector(a)


# Kamera-Keys pro Szene: (u, Position, Ziel, Brennweite, Roll°); u = 0..1 innerhalb der Szene
CAM = {
    "gpu": [(0.0, G + V(2.9, -3.8, 3.3), G + V(0, 0, 1.05), 34, 0),
            (0.55, G + V(1.9, -2.7, 2.5), G + V(0, 0, 1.1), 36, -2),
            (0.85, G + V(0.7, -1.3, 1.65), G + V(0, 0, 1.03), 38, -4),
            (1.0, G + V(0.1, -0.5, 1.2), G + V(0, 0, 1.02), 40, -6)],
    "studio": [(0.0, S + V(0.2, 0.9, 1.15), S + V(0, 2.2, 1.0), 24, 4),
               (0.3, S + V(1.4, -3.2, 1.7), S + V(0, 3.0, 2.0), 26, 1),
               (1.0, S + V(0.4, -4.4, 2.2), S + V(0, 6.0, 2.6), 25, 0)],
    "city": [(0.0, C + V(0.9, -7.0, 1.3), C + V(0, 10, 1.8), 28, 0),
             (0.45, C + V(2.0, -3.0, 3.6), C + V(0, 12, 2.4), 28, -2),
             (1.0, C + V(6.0, 2.0, 11.0), C + V(0, 15, 1.0), 26, -4)],
    "board": [(0.0, B + V(-0.6, -9.0, 2.7), B + V(0, 4.6, 2.2), 28, 0),
              (0.5, B + V(-0.3, -6.6, 2.5), B + V(0, 4.6, 2.2), 29, 1),
              (1.0, B + V(0.6, -4.6, 2.6), B + V(0, 4.8, 2.3), 27, 0)],
    "chart": [(0.0, S + V(1.6, -3.4, 2.4), S + V(-7.0, -0.4, 2.7), 21, 0),
              (0.45, S + V(2.3, -0.2, 2.6), S + V(-7.0, 0.7, 2.75), 21, 0),
              (0.72, S + V(1.6, 1.3, 2.7), S + V(-7.0, 1.4, 2.85), 23, 0),
              (1.0, S + V(1.2, 0.4, 2.6), S + V(-7.0, 1.0, 2.75), 21, 0)],
    "twist": [(0.0, S + V(-2.4, -3.2, 1.35), S + V(0, 2.4, 1.9), 28, 7),
              (0.45, S + V(-1.2, -2.4, 1.55), S + V(0, 2.2, 1.85), 32, 5),
              (0.75, S + V(0.6, -3.0, 1.9), S + V(0, 2.2, 2.2), 30, 0),
              (1.0, S + V(1.4, -3.3, 2.1), S + V(0, 2.2, 2.35), 30, -3)],
    "outro": [(0.0, S + V(0.4, -1.8, 1.9), S + V(0, 6.0, 2.6), 30, 0),
              (1.0, S + V(3.8, -11.5, 6.8), S + V(0, 4.0, 1.9), 26, 0)],
}


def catmull(pts, u):
    n = len(pts)
    if n == 1:
        return pts[0]
    seg = min(int(u * (n - 1)), n - 2)
    lu = u * (n - 1) - seg
    p0 = pts[max(seg - 1, 0)]; p1 = pts[seg]; p2 = pts[seg + 1]; p3 = pts[min(seg + 2, n - 1)]
    t2, t3 = lu * lu, lu * lu * lu
    return 0.5 * ((2 * p1) + (-p0 + p2) * lu + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3)


def keys_interp(keys, u):
    # Zeit-Keys -> gleichmäßiger Parameter für Catmull-Rom
    us = [k[0] for k in keys]
    for i in range(len(us) - 1):
        if us[i] <= u <= us[i + 1]:
            lu = (u - us[i]) / (us[i + 1] - us[i])
            return (i + lu) / (len(us) - 1)
    return 1.0


SCENE_EASE = {"gpu": ease_in, "studio": ease_out, "city": ease_io, "board": ease_io, "chart": ease_io,
              "twist": ease_io, "outro": ease_io}
WHIP = 0.14  # Sekunden


def camera_at(t):
    if t >= 19.30:  # Loop: zurück zum ersten Frame
        sc = scene("gpu"); u = 0.0; key = CAM["gpu"]
    else:
        sc = scene_at(t); key = CAM[sc["id"]]
        x = lin(t, sc["t0"], sc["t1"])
        f = SCENE_EASE[sc["id"]]
        u = f(x) if sc["id"] != "gpu" else 0.55 * x + 0.45 * ease_in(x, 3)
    pu = keys_interp(key, u)
    pos = catmull([Vector(k[1]) for k in key], pu)
    tgt = catmull([Vector(k[2]) for k in key], pu)
    lens = catmull([Vector((k[3], 0, 0)) for k in key], pu).x
    roll = catmull([Vector((k[4], 0, 0)) for k in key], pu).x
    yaw = 0.0
    # Whip-Pans an Szenengrenzen (nicht GPU->Studio: dort Flash)
    bounds = [s["t0"] for s in CFG["scenes"][2:]] + [19.30]
    for b in bounds:
        if b - WHIP <= t < b:
            yaw += 38 * ease_in(lin(t, b - WHIP, b), 2)
        elif b <= t < b + WHIP:
            yaw -= 38 * (1 - ease_out(lin(t, b, b + WHIP), 2))
    # Kamera-Shake beim Ausbruch im Chart
    shake = Vector((0, 0, 0))
    for ts, amp in ((12.72, 0.05), (1.62, 0.03), (15.55, 0.025)):
        if ts <= t < ts + 0.45:
            k = (1 - lin(t, ts, ts + 0.45)) ** 2 * amp
            shake = Vector((math.sin(t * 91) * k, math.cos(t * 73) * k * 0.5, math.sin(t * 57) * k))
    # leichter Handheld-Drift
    drift = Vector((math.sin(t * 1.3) * 0.015, 0, math.sin(t * 1.7 + 1) * 0.012))
    pos = pos + shake + drift
    q = (tgt - pos).to_track_quat("-Z", "Y")
    rot = q.to_euler()
    m = q.to_matrix().to_4x4()
    m = m @ Matrix.Rotation(math.radians(roll), 4, "Z")
    m = Matrix.Rotation(math.radians(yaw), 4, "Z") @ m
    return pos, m.to_euler(), lens, (tgt - pos).length


# ======================================================================= Animation
class Baker:
    def __init__(self):
        self.items = []

    def add(self, owner, path):
        self.items.append((owner, path))

    def key(self, f):
        for owner, path in self.items:
            owner.keyframe_insert(path, frame=f)


def animate():
    bk = Baker()
    cam = R["cam"]
    for p in ("location", "rotation_euler"):
        bk.add(cam, p)
    bk.add(cam.data, "lens")
    bk.add(cam.data.dof, "focus_distance")
    L = R["gpu_layers"]
    for k in ("back", "board", "fins", "top"):
        bk.add(L[k], "location"); bk.add(L[k], "rotation_euler")
    bk.add(R["gpu"], "rotation_euler")
    for s in (-1, 1):
        bk.add(R[f"fan{s}"], "rotation_euler")
    core_strength = R["core_mat"].node_tree.nodes["Emission"].inputs["Strength"]
    bk.add(core_strength, "default_value")
    for k in ("arrow", "warn", "cal", "capitol"):
        bk.add(R[k], "scale"); bk.add(R[k], "rotation_euler"); bk.add(R[k], "location")
    bk.add(R["cal_page"], "rotation_euler"); bk.add(R["cal_page"], "location")
    for o, base, sp, dl in R["particles"]:
        bk.add(o, "location"); bk.add(o, "scale")
    for piv, h, st in R["stacks"]:
        bk.add(piv, "scale")
    for piv, lm, st in R["votes"]:
        bk.add(piv, "scale")
        n = lm.node_tree.nodes["Emission"]
        bk.add(n.inputs["Color"], "default_value"); bk.add(n.inputs["Strength"], "default_value")
    acc = R["accent_mat"].node_tree.nodes["Emission"]
    bk.add(acc.inputs["Color"], "default_value")
    bk.add(R["pod_ring"], "scale")

    base_pos = {k: R[k].location.copy() for k in ("arrow", "warn", "cal", "capitol")}
    green = hexrgb(COLS["positive_light"]); red = hexrgb(COLS["negative"])
    grey = hexrgb("#CBD5E1")

    for f in range(1, NFRAMES + 1):
        t = (f - 1) / FPS
        pos, rot, lens, fd = camera_at(t)
        cam.location = pos; cam.rotation_euler = rot; cam.data.lens = lens
        cam.data.dof.focus_distance = fd

        # --- GPU: Explosion 0.15 -> 1.2, Loop-Ende kollabiert wieder
        e = ease_out(lin(t, 0.12, 1.15), 3)
        if t > 19.2:
            e = 0.0
        L["back"].location = (0, 0, -0.04 - 0.42 * e)
        L["board"].location = (0, 0, 0)
        L["fins"].location = (0, 0, 0.14 + 0.38 * e)
        L["top"].location = (0, 0, 0.30 + 0.80 * e)
        L["top"].rotation_euler = (math.radians(-6 * e), 0, 0)
        L["back"].rotation_euler = (math.radians(4 * e), 0, 0)
        R["gpu"].rotation_euler = (0, 0, math.radians(-12 + 10 * lin(t, 0, 1.6)))
        for s in (-1, 1):
            R[f"fan{s}"].rotation_euler = (0, 0, s * t * 14)
        core_strength.default_value = 1.6 + 30 * ease_in(lin(t, 1.05, 1.6), 2) if t < 1.6 else 1.6

        # --- Podest-Requisiten
        def pop(t0, t1, dur=0.45):
            a = spring(lin(t, t0, t0 + dur) * 1.0, 1.4, 5.5) if t >= t0 else 0
            b = 1 - ease_in(lin(t, t1 - 0.25, t1), 2)
            return max(0.0, a * b)
        sa = pop(2.35, 4.05, 0.55)
        R["arrow"].scale = (sa, sa, sa)
        rise = ease_out(lin(t, 2.35, 3.8))
        R["arrow"].location = base_pos["arrow"] + Vector((0, 0, -0.6 + 0.9 * rise + 0.04 * math.sin(t * 3)))
        R["arrow"].rotation_euler = (0, 0, t * 1.6)
        for o, b0, sp, dl in R["particles"]:
            pt = t - 2.4 - dl
            if 0 < pt < 1.8 and t < 4.0:
                o.location = b0 + Vector((0, 0, pt * sp * 1.6))
                k = 1 - lin(pt, 1.2, 1.8)
                o.scale = (k, k, k)
            else:
                o.location = b0; o.scale = (0, 0, 0)
        sw = pop(13.82, 15.4, 0.5)
        R["warn"].scale = (sw, sw, sw)
        R["warn"].rotation_euler = (0, 0, math.radians(25 * math.sin(t * 2.2)))
        R["warn"].location = base_pos["warn"] + Vector((0, 0, 0.05 * math.sin(t * 2.6)))
        sc_ = pop(15.3, 16.6, 0.5)
        R["cal"].scale = (sc_, sc_, sc_)
        R["cal"].rotation_euler = (0, 0, math.radians(-14 + 8 * math.sin(t * 1.5)))
        R["cal"].location = base_pos["cal"]
        tear = ease_in(lin(t, 15.5, 15.95), 2)
        R["cal_page"].rotation_euler = (math.radians(-170 * tear), math.radians(25 * tear), 0)
        R["cal_page"].location = Vector((0, -0.012, 0.21)) + Vector((0.4 * tear, -1.6 * tear, 0.6 * tear))
        sp_ = pop(16.55, 17.55, 0.6)
        R["capitol"].scale = (sp_, sp_, sp_)
        R["capitol"].location = base_pos["capitol"] + Vector((0, 0, -0.5 * (1 - ease_out(lin(t, 16.55, 17.0)))))
        R["capitol"].rotation_euler = (0, 0, math.radians(-30 + 22 * lin(t, 16.55, 17.5)))
        rp = 1 + 0.06 * math.exp(-6 * max(0, t - 2.4)) * (1 if t > 2.4 else 0)
        R["pod_ring"].scale = (rp, rp, 1)

        # --- Stadt: Geldtürme wachsen
        for piv, h, st in R["stacks"]:
            x = lin(t, st, st + 0.7)
            piv.scale = (1, 1, max(0.0001, h * ease_out_back(x, 1.3)))

        # --- Sitzungssaal: Stimmen
        for piv, lm, st in R["votes"]:
            on = lin(t, st, st + 0.18)
            n = lm.node_tree.nodes["Emission"]
            n.inputs["Color"].default_value = tuple(mix(grey[i], green[i], on) for i in range(4))
            n.inputs["Strength"].default_value = 1.0 + 4.0 * on
            p = 1 + 0.6 * math.sin(math.pi * on) if 0 < on < 1 else 1
            piv.scale = (p, p, 1)

        # --- Stimmung: Akzentfarbe (rot in der Wende-Szene)
        redf = ease_io(lin(t, 13.8, 14.1)) * (1 - ease_io(lin(t, 17.3, 17.6)))
        acc.inputs["Color"].default_value = tuple(mix(green[i], red[i], redf) for i in range(4))

        bk.key(f)
    # alle Kurven linear (Werte sind bereits pro Frame gebacken)
    for a in bpy.data.actions:
        try:
            fcs = a.fcurves
        except Exception:
            fcs = [fc for l in a.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
        for fc in fcs:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


def build():
    H.reset()
    setup_render()
    M = materials()
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, 0))
    fl = bpy.context.active_object; fl.name = "Floor"; fl.data.materials.append(M["floor"])
    build_gpu(M)
    build_studio(M)
    build_city(M)
    build_board(M)
    build_camera()
    try:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    except Exception:
        pass
    animate()


if __name__ == "__main__":
    build()
    out = os.path.join(BUILD, "scene.blend")
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("saved", out)
