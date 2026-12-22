"""Blender (Cycles): goldener Quantencomputer-Kryostat („Kronleuchter“) als freigestellte Comic-3D-Grafik mit schwarzer Kontur.

    /tmp/claude-0/bpyenv/bin/python tools/blender/kryostat.py OUTDIR --frames 24     (60°-Drehung, nahtlos)
"""
import argparse, math
from pathlib import Path
import bpy

ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--frames", type=int, default=24); a = ap.parse_args()
out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s = bpy.context.scene
s.render.engine = "CYCLES"; s.cycles.samples = 40; s.cycles.use_denoising = True; s.render.film_transparent = True
s.view_settings.view_transform = "Standard"
s.render.resolution_x, s.render.resolution_y = 560, 760
w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 1, 1, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.75


def mat(n, c, m, r):
    x = bpy.data.materials.new(n); x.use_nodes = True; b = x.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Metallic"].default_value = m; b.inputs["Roughness"].default_value = r
    return x


gold = mat("gold", (0.95, 0.52, 0.09), 0.55, 0.32); dark = mat("dunkel", (0.62, 0.30, 0.05), 0.5, 0.4); chip = mat("chip", (0.03, 0.42, 0.27), 0.2, 0.35)
ink = bpy.data.materials.new("ink"); ink.use_nodes = True; nt = ink.node_tree; nt.nodes.clear()
o = nt.nodes.new("ShaderNodeOutputMaterial"); mx = nt.nodes.new("ShaderNodeMixShader"); tr = nt.nodes.new("ShaderNodeBsdfTransparent")
em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.004, 0.004, 0.005, 1); g = nt.nodes.new("ShaderNodeNewGeometry")
nt.links.new(g.outputs["Backfacing"], mx.inputs[0]); nt.links.new(em.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
root = bpy.data.objects.new("root", None); s.collection.objects.link(root)


def cyl(x, y, z0, z1, r, m, k=0.035):
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2)); ob = bpy.context.object
    ob.data.materials.append(m); bv = ob.modifiers.new("b", "BEVEL"); bv.width = min(0.02, r * 0.3); bv.segments = 2
    for f in ob.data.polygons: f.use_smooth = len(f.vertices) == 4
    ob.parent = root
    bpy.ops.mesh.primitive_cylinder_add(vertices=72, radius=r + k, depth=z1 - z0 + 2 * k, location=(x, y, (z0 + z1) / 2)); h = bpy.context.object
    h.data.flip_normals(); h.data.materials.append(ink); h.parent = root
    h.visible_shadow = h.visible_glossy = h.visible_diffuse = False


z = 0.0
for i, (r, dz) in enumerate(((1.5, 0.98), (1.28, 0.9), (1.04, 0.82), (0.8, 0.72), (0.58, 0.62))):
    cyl(0, 0, z - 0.15, z, r, gold)
    for j in range(6):
        t = j * math.pi / 3 + i * 0.35; q = r * 0.62
        cyl(q * math.cos(t), q * math.sin(t), z - dz, z - 0.15, 0.045 if i else 0.055, dark, 0.02)
    cyl(0, 0, z - dz, z - 0.15, 0.13, gold, 0.02)
    z -= dz
cyl(0, 0, z - 0.12, z, 0.42, gold); cyl(0, 0, z - 0.75, z - 0.12, 0.27, chip); cyl(0, 0, z - 0.86, z - 0.75, 0.33, gold)
for loc, e, sz in (((-4, -5, 3), 420, 3), ((5, -4, 0), 160, 4)):
    ld = bpy.data.lights.new("l", "AREA"); ld.energy = e; ld.size = sz; lo = bpy.data.objects.new("l", ld); s.collection.objects.link(lo); lo.location = loc
    c = lo.constraints.new("TRACK_TO"); e2 = bpy.data.objects.new("t", None); s.collection.objects.link(e2); e2.location = (0, 0, -2.2); c.target = e2; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); s.collection.objects.link(cam); s.camera = cam
cd.lens = 60; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cam.location = (0, -9.2, 0.35); cam.rotation_euler = (math.radians(90 - 15.2), 0, 0)
s.render.image_settings.file_format = "PNG"; s.render.image_settings.color_mode = "RGBA"
for f in range(a.frames):
    root.rotation_euler[2] = math.radians(60 * f / a.frames)
    s.render.filepath = str(out / f"k_{f:02d}.png"); bpy.ops.render.render(write_still=True)
