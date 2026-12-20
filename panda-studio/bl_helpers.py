"""Blender-Helfer: Materialien, Primitive, Text, Lichter."""
import bpy, bmesh, math, os
from mathutils import Vector, Euler

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_BLACK = "/usr/share/fonts/opentype/inter/InterDisplay-Black.otf"
FONT_BOLD = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"

R = {}  # Registry


def hexrgb(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*c, a)


# ---------------------------------------------------------------- Helfer
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(obj, coll=None):
    (coll or bpy.context.scene.collection).objects.link(obj)
    return obj


def smooth(obj, sub=2):
    for p in obj.data.polygons:
        p.use_smooth = True
    if sub:
        m = obj.modifiers.new("sub", "SUBSURF")
        m.levels = sub; m.render_levels = sub
    return obj


def mat(name, color="#808080", rough=0.5, metal=0.0, emit=None, estr=0.0, coat=0.0, sheen=0.0,
        sss=0.0, transm=0.0, alpha=1.0, ior=1.45, bump=None, sheen_tint=None):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    b.inputs["Base Color"].default_value = hexrgb(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["IOR"].default_value = ior
    if coat:
        b.inputs["Coat Weight"].default_value = coat
        b.inputs["Coat Roughness"].default_value = 0.05
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.35
        if sheen_tint:
            b.inputs["Sheen Tint"].default_value = hexrgb(sheen_tint)
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.05, 0.04, 0.03)
        b.inputs["Subsurface Scale"].default_value = 0.02
    if transm:
        b.inputs["Transmission Weight"].default_value = transm
    if emit:
        b.inputs["Emission Color"].default_value = hexrgb(emit)
        b.inputs["Emission Strength"].default_value = estr
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if bump:
        scale, strength = bump
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = scale
        tex.inputs["Detail"].default_value = 8
        bn = nt.nodes.new("ShaderNodeBump")
        bn.inputs["Strength"].default_value = strength
        bn.inputs["Distance"].default_value = 0.01
        nt.links.new(tex.outputs["Fac"], bn.inputs["Height"])
        nt.links.new(bn.outputs["Normal"], b.inputs["Normal"])
    return m


def emission_mat(name, color, strength):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexrgb(color)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def screen_mat(name, seq_dir, frames, strength=2.2, alpha=False, base_color="#05070C"):
    """Emissive Bildschirm-Material mit Bildsequenz (Frame-genau)."""
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tex = nt.nodes.new("ShaderNodeTexImage")
    first = os.path.join(seq_dir, "f_0001.png")
    img = bpy.data.images.load(first)
    img.source = "SEQUENCE"
    tex.image = img
    tex.image_user.frame_duration = frames
    tex.image_user.frame_start = 1
    tex.image_user.frame_offset = 0
    tex.image_user.use_auto_refresh = True
    tex.interpolation = "Cubic"
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    # Glas-Reflexion über dem Screen
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.08
    gl.inputs["Color"].default_value = (0.5, 0.5, 0.5, 1)
    mix = nt.nodes.new("ShaderNodeAddShader")
    nt.links.new(em.outputs[0], mix.inputs[0])
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.15
    mixs = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Fresnel"], mixs.inputs[0])
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(gl.outputs[0], mixs.inputs[2])
    if alpha:
        # Hologramm: transparente Bereiche durchsichtig
        mixa = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(tex.outputs["Alpha"], mixa.inputs[0])
        nt.links.new(tr.outputs[0], mixa.inputs[1])
        nt.links.new(em.outputs[0], mixa.inputs[2])
        nt.links.new(mixa.outputs[0], mix.inputs[0])
        nt.links.new(tr.outputs[0], mixs.inputs[1])
    else:
        nt.links.new(em.outputs[0], mix.inputs[0])
        dif = nt.nodes.new("ShaderNodeBsdfDiffuse")
        dif.inputs["Color"].default_value = hexrgb(base_color)
        nt.links.new(dif.outputs[0], mixs.inputs[1])
    nt.links.new(mixs.outputs[0], mix.inputs[1])
    nt.links.new(mix.outputs[0], out.inputs[0])
    m["strength_node"] = em.name
    return m


def add_sphere(name, loc, scale, material, parent=None, seg=32, sub=1):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    o.location = loc
    if parent:
        o.parent = parent
    o.data.materials.append(material)
    smooth(o, sub)
    return o


def add_box(name, loc, size, material, parent=None, bevel=0.02, seg=3):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if parent:
        o.parent = parent
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width = bevel; m.segments = seg; m.limit_method = "ANGLE"
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(material)
    return o


def add_cyl(name, loc, r, depth, material, parent=None, verts=48, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    if parent:
        o.parent = parent
    if bevel:
        m = o.modifiers.new("bev", "BEVEL")
        m.width = bevel; m.segments = 3; m.limit_method = "ANGLE"
    for p in o.data.polygons:
        p.use_smooth = True
    o.data.materials.append(material)
    return o


def add_empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_size = 0.1
    link(e)
    if parent:
        e.parent = parent
    e.location = loc
    e.rotation_euler = rot
    return e


def add_text(name, body, size, material, loc=(0, 0, 0), rot=(math.radians(90), 0, 0), extrude=0.02,
             bevel=0.004, font=FONT_BLACK, align="CENTER", parent=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 2
    cu.align_x = align
    cu.align_y = "CENTER"
    o = bpy.data.objects.new(name, cu)
    link(o)
    o.location = loc
    o.rotation_euler = rot
    o.data.materials.append(material)
    if parent:
        o.parent = parent
    return o


def area_light(name, loc, rot, size, energy, color="#FFFFFF", shape="RECTANGLE", size_y=None, spread=180):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = energy
    ld.color = hexrgb(color)[:3]
    ld.shape = shape
    ld.size = size
    if size_y:
        ld.size_y = size_y
    ld.spread = math.radians(spread)
    o = bpy.data.objects.new(name, ld)
    link(o)
    o.location = loc
    o.rotation_euler = rot
    return o


def look_rot(src, dst):
    d = Vector(dst) - Vector(src)
    return d.to_track_quat("-Z", "Y").to_euler()


