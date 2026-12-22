"""Blender (bpy 5.x, EEVEE): weiße 3D-Welt im feinen Linien-Look, die Kamera fliegt von Raum zu Raum.

    /tmp/claude-0/bpyenv/bin/python tools/blender/linerooms.py plan.json OUTDIR [--frames a:b] [--step 1] [--still raum]

plan.json: {"fps":30,"frames":N,"stations":[{"room":"labor","t0":0.0,"t1":10.2}, …], "flight":0.9}
Eigene Geometrie; alle Kanten sind dünne Stäbe, Flächen verdecken sauber, Ferne läuft ins Weiß (kein Rauschen, 1 Pass).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).parent))
from linecam import LENS, PITCH, SPOT, camera  # noqa: E402

FACES, LINES, GRID = [], [], []      # (Punkte-Listen)


def quad(*p):
    FACES.append(p)


def line(a, b, r=0.018, store=None):
    (LINES if store is None else store).append((Vector(a), Vector(b), r))


class At:
    """Zeichnet relativ zu einem Raum-Ursprung (Panda steht bei 0,0; Blick in +y)."""

    def __init__(s, ox, oy, yaw=0.0):
        s.o, s.c, s.s = (ox, oy), math.cos(yaw), math.sin(yaw)

    def p(s, x, y, z):
        return (s.o[0] + x * s.c - y * s.s, s.o[1] + x * s.s + y * s.c, z)

    def box(s, x0, x1, y0, y1, z0, z1, r=0.018, faces=True):
        P = [s.p(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        if faces:
            for f in ((0, 1, 2, 3), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
                quad(*[P[i] for i in f])
        for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)):
            line(P[a], P[b], r)

    def ln(s, a, b, r=0.014):
        line(s.p(*a), s.p(*b), r)

    def cyl(s, x, y, r0, z0, z1, r1=None, n=28, ribs=0, w=0.016, faces=True):
        r1 = r0 if r1 is None else r1
        A = [s.p(x + r0 * math.cos(t), y + r0 * math.sin(t), z0) for t in [2 * math.pi * i / n for i in range(n)]]
        B = [s.p(x + r1 * math.cos(t), y + r1 * math.sin(t), z1) for t in [2 * math.pi * i / n for i in range(n)]]
        for i in range(n):
            j = (i + 1) % n
            if faces:
                quad(A[i], A[j], B[j], B[i])
            line(A[i], A[j], w); line(B[i], B[j], w)
        if faces:
            quad(*A); quad(*B)
        for k in range(ribs):
            i = k * n // ribs
            line(A[i], B[i], w * 0.8)

    def ring(s, x, y, z, r, axis="z", n=40, w=0.016, a0=0, a1=2 * math.pi):
        pt = []
        for i in range(n + 1):
            t = a0 + (a1 - a0) * i / n
            c, q = r * math.cos(t), r * math.sin(t)
            pt.append(s.p(x + c, y + q, z) if axis == "z" else s.p(x + c, y, z + q) if axis == "y" else s.p(x, y + c, z + q))
        for a, b in zip(pt, pt[1:]):
            line(a, b, w)
        return pt


# ------------------------------------------------------------------------------------------------ Räume
def rack(a, x0, x1, y0, y1, h, face):
    a.box(x0, x1, y0, y1, 0, h)
    fx = x1 + 0.01 if face > 0 else x0 - 0.01
    n = int(h / 0.42)
    for i in range(1, n):
        a.ln((fx, y0 + 0.1, i * h / n), (fx, y1 - 0.1, i * h / n), 0.010)
    a.ln((fx, (y0 + y1) / 2, 0.1), (fx, (y0 + y1) / 2, h - 0.1), 0.008)


def ceiling_panels(a, z, ys, w=2.0, d=1.4):
    for y in ys:
        for x in (-w * 1.35, w * 1.35):
            a.box(x - w / 2, x + w / 2, y, y + d, z, z + 0.12, 0.014)


def chandelier(a, x, y, z, k=1.0):
    """Verdünnungskryostat eines Quantencomputers: gestufte Platten an Stäben."""
    zz = z
    for i, (r, dz) in enumerate(((1.5, 1.2), (1.3, 1.1), (1.05, 1.0), (0.82, 0.9), (0.6, 0.8), (0.4, 0.7))):
        a.cyl(x, y, r * k, zz - 0.12 * k, zz, ribs=0, n=36, w=0.014)
        for j in range(6):
            t = j * math.pi / 3 + i * 0.3
            q = r * 0.62 * k
            a.ln((x + q * math.cos(t), y + q * math.sin(t), zz - 0.12 * k), (x + q * math.cos(t), y + q * math.sin(t), zz - dz * k), 0.012)
        zz -= dz * k
    a.cyl(x, y, 0.3 * k, zz - 0.7 * k, zz, n=20, ribs=6, w=0.012)
    a.ln((x, y, z), (x, y, z + 8), 0.02)


def labor(a):
    a.box(-14, 14, 22, 22.4, 0, 12)
    for x in range(-12, 13, 4):
        a.ln((x, 21.98, 0), (x, 21.98, 12), 0.012)
    for z in (4, 8):
        a.ln((-14, 21.98, z), (14, 21.98, z), 0.012)
    # Portalrahmen mit Kryostat
    for x in (-5.2, 5.2):
        a.box(x - 0.35, x + 0.35, 12, 12.7, 0, 8.6)
    a.box(-5.8, 5.8, 11.9, 12.8, 8.6, 9.4)
    chandelier(a, 0, 12.35, 8.6, 1.05)
    for sx in (-1, 1):                                       # Labortische + Schränke
        for y in (9, 14):
            a.box(sx * 9 - 1.4, sx * 9 + 1.4, y, y + 2.6, 1.0, 1.15)
            for dx in (-1.2, 1.2):
                a.ln((sx * 9 + dx, y + 0.1, 0), (sx * 9 + dx, y + 0.1, 1.0))
            a.box(sx * 9 - 0.7, sx * 9 + 0.7, y + 1.2, y + 1.35, 1.45, 2.35)
            a.ln((sx * 9, y + 1.3, 1.15), (sx * 9, y + 1.3, 1.45))
        a.cyl(sx * 11.6, 18.5, 1.1, 0, 5.2, ribs=8)
        a.cyl(sx * 11.6, 18.5, 1.1, 5.2, 6.0, 0.3, ribs=8)


def rechen(a):
    for sx in (-1, 1):
        for i in range(12):
            y = 5 + i * 3.1
            x0, x1 = sorted((sx * 5.2, sx * 7.4))
            rack(a, x0, x1, y, y + 2.7, 5.0, -sx)
        a.box(*sorted((sx * 5.0, sx * 7.6)), 4.8, 42, 5.2, 5.45)
    a.box(-7.6, 7.6, 42, 42.4, 0, 9)
    a.box(-1.8, 1.8, 41.9, 42, 0, 4.4)
    for i in range(6):
        a.box(-1.7, 1.7, 12 + i * 5, 13.8 + i * 5, 8.2, 8.35, 0.014)


def zentrale(a):
    a.box(-7, 7, 24, 34, 0, 34)
    for z in [2 + i * 1.7 for i in range(19)]:
        a.box(-6.4, 6.4, 23.7, 24, z + 3, z + 4.05, 0.014)
    a.box(-3.4, 3.4, 20, 24, 3.6, 4.0)
    for x in (-3.1, 3.1):
        a.box(x - 0.15, x + 0.15, 20.2, 20.5, 0, 3.6)
    a.box(-1.7, 1.7, 23.8, 23.9, 0, 3.2)
    a.ln((0, 23.75, 0), (0, 23.75, 3.2))
    for sx in (-1, 1):
        a.box(*sorted((sx * 8.5, sx * 17)), 26, 36, 0, 11)
        for z in range(2, 11, 2):
            a.ln((sx * 8.6, 25.98, z), (sx * 16.9, 25.98, z), 0.010)
        for x in range(10, 17, 2):
            a.ln((sx * x, 25.98, 0.2), (sx * x, 25.98, 10.8), 0.010)
        for y in (11, 17):                                   # Bäume
            a.box(sx * 8 - 0.8, sx * 8 + 0.8, y - 0.8, y + 0.8, 0, 0.7)
            a.cyl(sx * 8, y, 0.12, 0.7, 2.2, n=8)
            a.cyl(sx * 8, y, 0.75, 2.2, 3.2, 1.3, n=14, ribs=7)
            a.cyl(sx * 8, y, 1.3, 3.2, 5.0, 0.35, n=14, ribs=7)
    a.cyl(0, 13, 2.6, 0, 0.5, n=36)
    a.cyl(0, 13, 0.5, 0.5, 1.5, n=16)


def galerie(a):
    for sx in (-1, 1):
        a.box(*sorted((sx * 6.2, sx * 6.6)), 2, 44, 0, 8)
        for i in range(7):
            y = 6 + i * 5.2
            a.box(*sorted((sx * 6.1, sx * 6.2)), y, y + 3.4, 1.8, 4.9)
            a.box(*sorted((sx * 6.05, sx * 6.1)), y + 0.35, y + 3.05, 2.15, 4.55, 0.010)
            a.box(*sorted((sx * 5.7, sx * 6.2)), y + 3.9, y + 4.6, 0, 8)
    for i in range(7):
        y = 9.9 + i * 5.2
        a.box(-6.2, 6.2, y, y + 0.7, 7.4, 8.0)
    a.box(-6.6, 6.6, 44, 44.4, 0, 8)
    a.ring(0, 43.9, 3.6, 2.4, "y"); a.ring(0, 43.9, 3.6, 2.15, "y")
    for i in range(12):
        t = i * math.pi / 6
        a.ln((1.8 * math.cos(t), 43.85, 3.6 + 1.8 * math.sin(t)), (2.1 * math.cos(t), 43.85, 3.6 + 2.1 * math.sin(t)))
    a.ln((0, 43.8, 3.6), (0, 43.8, 5.3), 0.03); a.ln((0, 43.8, 3.6), (1.1, 43.8, 4.1), 0.03)


def fabrik(a):
    a.box(-15, 15, 30, 30.4, 0, 13)
    for i in range(7):
        x = -15 + i * 5
        a.ln((x, 29.98, 0), (x, 29.98, 13), 0.012)
    for y in (10, 18, 26):                                   # Hallenbinder
        for x in (-11.5, 11.5):
            a.box(x - 0.3, x + 0.3, y, y + 0.6, 0, 9)
        a.box(-11.8, 11.8, y, y + 0.5, 9, 9.35)
        a.box(-11.8, 11.8, y, y + 0.5, 10.7, 11.0)
        for i in range(12):
            x = -11.8 + i * 1.966
            a.ln((x, y, 9.35 if i % 2 else 10.7), (x + 1.966, y, 10.7 if i % 2 else 9.35), 0.02)
    for sx in (-1, 1):
        for i in range(4):
            y = 7 + i * 5.2
            a.box(*sorted((sx * 6.4, sx * 9.6)), y, y + 3.6, 0, 3.0)
            a.box(*sorted((sx * 6.35, sx * 6.4)), y + 0.4, y + 2.2, 1.2, 2.5, 0.012)
            a.cyl(sx * 8, y + 1.8, 0.8, 3.0, 4.4, ribs=6, n=20)
            a.ln((sx * 8, y + 1.8, 4.4), (sx * 8, y + 1.8, 9), 0.03)
    a.box(-1.8, 1.8, 14, 29, 0.8, 1.0)                       # Förderband mit Wafern
    for i in range(6):
        a.cyl(0, 15.5 + i * 2.4, 0.85, 1.0, 1.08, n=26)


def boerse(a):
    for i in range(6):
        a.box(-13 + i * 0.35, 13 - i * 0.35, 15 + i * 0.6, 34, i * 0.28, (i + 1) * 0.28)
    top = 1.68
    a.box(-9.5, 9.5, 23, 33, top, 11)
    a.box(-1.6, 1.6, 22.9, 23, top, 6.2); a.ln((0, 22.85, top), (0, 22.85, 6.2))
    for i in range(8):
        x = -9.6 + i * 2.743
        a.box(x - 0.75, x + 0.75, 18.9, 20.4, top, top + 0.35)
        a.cyl(x, 19.65, 0.55, top + 0.35, 10.2, 0.47, ribs=10, n=20)
        a.box(x - 0.75, x + 0.75, 18.9, 20.4, 10.2, 10.6)
    a.box(-11.2, 11.2, 18.5, 33, 10.6, 12.2)
    A, B, C = a.p(-11.6, 18.3, 12.2), a.p(11.6, 18.3, 12.2), a.p(0, 18.3, 16.6)
    A2, B2, C2 = a.p(-11.6, 33, 12.2), a.p(11.6, 33, 12.2), a.p(0, 33, 16.6)
    quad(A, B, C); quad(A, C, C2, A2); quad(B, C, C2, B2)
    for p, q in ((A, B), (B, C), (C, A), (C, C2), (A, A2), (B, B2)):
        line(p, q, 0.022)
    a.ln((-8.6, 18.25, 12.7), (8.6, 18.25, 12.7)); a.ln((8.6, 18.25, 12.7), (0, 18.25, 15.9)); a.ln((0, 18.25, 15.9), (-8.6, 18.25, 12.7))
    for sx in (-1, 1):
        a.box(*sorted((sx * 14.5, sx * 24)), 24, 36, 0, 9)
        for x in (16, 18.2, 20.4, 22.6):
            for z in (1.4, 5.2):
                a.box(*sorted((sx * x - 0.6, sx * x + 0.6)), 23.95, 24, z, z + 2.4, 0.012)
        a.cyl(sx * 10.5, 12, 0.1, 0, 7, n=8)
        a.box(*sorted((sx * 10.5, sx * 12.9)), 11.98, 12.02, 5.4, 6.9, 0.014)


def kuppel(a):
    for i in range(5):
        a.box(-16 + i * 0.4, 16 - i * 0.4, 18 + i * 0.6, 42, i * 0.25, (i + 1) * 0.25)
    a.box(-15, 15, 23, 40, 1.25, 7.4); a.box(-15.4, 15.4, 22.7, 40.3, 7.4, 8.0)
    for i in range(15):
        x = -14 + i * 2
        if abs(x) > 4.5:
            a.box(x - 0.45, x + 0.45, 22.95, 23, 2.4, 4.0, 0.012); a.box(x - 0.45, x + 0.45, 22.95, 23, 4.9, 6.4, 0.012)
    for i in range(6):
        x = -4 + i * 1.6
        a.cyl(x, 21.6, 0.32, 1.25, 7.0, ribs=6, n=14)
    a.box(-4.8, 4.8, 21, 23, 7.0, 7.9)
    a.cyl(0, 31, 5.4, 8, 9.2, n=40); a.cyl(0, 31, 4.6, 9.2, 13, n=40, ribs=20); a.cyl(0, 31, 5.0, 13, 13.5, n=40)
    pr = 4.6
    for k in range(1, 9):
        t = k / 8 * math.pi / 2 * 0.94
        r, z0 = 4.6 * math.cos(t), 13.5 + 5.6 * math.sin(t)
        zp = 13.5 + 5.6 * math.sin((k - 1) / 8 * math.pi / 2 * 0.94)
        a.cyl(0, 31, pr, zp, z0, r, n=40, ribs=20, w=0.012); pr = r
    a.cyl(0, 31, 0.9, z0, z0 + 1.8, n=16, ribs=8); a.cyl(0, 31, 0.9, z0 + 1.8, z0 + 3.4, 0.05, n=16)
    for sx in (-1, 1):
        for y in (9, 15):
            a.cyl(sx * 9, y, 0.12, 0, 2.0, n=8); a.cyl(sx * 9, y, 0.8, 2.0, 3.2, 1.3, n=14, ribs=7); a.cyl(sx * 9, y, 1.3, 3.2, 5.0, 0.35, n=14, ribs=7)


def tresor(a):
    a.box(-13, -5.4, 18, 19, 0, 12); a.box(5.4, 13, 18, 19, 0, 12); a.box(-5.4, 5.4, 18, 19, 10.4, 12)
    quad(*[a.p(x, 19.2, z) for x, z in ((-6, 0), (6, 0), (6, 11), (-6, 11))])
    for r in (5.1, 4.7, 4.1, 1.5, 1.2):
        a.ring(0, 17.95 if r < 5 else 18.0, 5.2, r, "y", n=64, w=0.022)
    for i in range(16):
        t = i * math.pi / 8
        a.ring(4.4 * math.cos(t), 17.9, 5.2 + 4.4 * math.sin(t), 0.17, "y", n=12, w=0.012)
    for i in range(5):
        t = i * 2 * math.pi / 5 + 0.3
        a.ln((0, 17.8, 5.2), (2.2 * math.cos(t), 17.8, 5.2 + 2.2 * math.sin(t)), 0.05)
        a.ring(2.2 * math.cos(t), 17.8, 5.2 + 2.2 * math.sin(t), 0.2, "y", n=12, w=0.02)
    for sx in (-1, 1):                                       # Schließfächer
        a.box(*sorted((sx * 7.0, sx * 7.4)), 3, 18, 0, 8.4)
        for i in range(1, 8):
            a.ln((sx * 6.98, 3, i * 1.05), (sx * 6.98, 18, i * 1.05), 0.010)
        for j in range(1, 10):
            a.ln((sx * 6.98, 3 + j * 1.5, 0), (sx * 6.98, 3 + j * 1.5, 8.4), 0.010)


def buehne(a):
    a.cyl(0, 11, 6.4, 0, 0.35, n=60); a.cyl(0, 11, 5.6, 0.35, 0.7, n=60)
    a.box(-9, 9, 20, 20.5, 0, 12)
    a.box(-7.6, 7.6, 19.9, 20, 1.6, 10.6)
    for x in (-10.5, 10.5):
        a.box(x - 0.4, x + 0.4, 15, 15.8, 0, 12.5)
    for y in (15, ):
        a.box(-10.9, 10.9, y, y + 0.8, 12.5, 13.3)
        for i in range(6):
            x = -7.5 + i * 3
            a.cyl(x, y + 0.4, 0.28, 11.6, 12.3, 0.42, n=14)
    for r in range(3):
        for sx in (-1, 1):
            for i in range(3):
                x = sx * (5.2 + i * 1.5); y = 3 + r * 2
                a.box(x - 0.5, x + 0.5, y, y + 0.9, 0.45, 0.55); a.box(x - 0.5, x + 0.5, y - 0.08, y, 0.55, 1.5)


ROOMS = dict(labor=labor, rechen=rechen, zentrale=zentrale, galerie=galerie, fabrik=fabrik, boerse=boerse, kuppel=kuppel, tresor=tresor, buehne=buehne, labor2=labor)
# ------------------------------------------------------------------------------------------------ Mesh + Material
def emit(name, col, far, white=(0.985, 0.985, 0.99), shade=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial"); em = n.new("ShaderNodeEmission"); mix = n.new("ShaderNodeMix"); mix.data_type = "RGBA"
    cam = n.new("ShaderNodeCameraData"); mp = n.new("ShaderNodeMapRange"); mp.interpolation_type = "SMOOTHSTEP"
    mp.inputs["From Min"].default_value, mp.inputs["From Max"].default_value = far
    lin = lambda c: [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c] + [1]
    mix.inputs["B"].default_value = lin(white)
    if shade:
        geo = n.new("ShaderNodeNewGeometry"); sep = n.new("ShaderNodeSeparateXYZ"); ab = n.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"
        m2 = n.new("ShaderNodeMix"); m2.data_type = "RGBA"
        m2.inputs["A"].default_value = lin(col); m2.inputs["B"].default_value = lin([c - shade for c in col])
        l.new(geo.outputs["Normal"], sep.inputs[0]); l.new(sep.outputs["X"], ab.inputs[0]); l.new(ab.outputs[0], m2.inputs["Factor"])
        l.new(m2.outputs["Result"], mix.inputs["A"])
    else:
        mix.inputs["A"].default_value = lin(col)
    l.new(cam.outputs["View Distance"], mp.inputs["Value"]); l.new(mp.outputs["Result"], mix.inputs["Factor"])
    l.new(mix.outputs["Result"], em.inputs["Color"]); l.new(em.outputs[0], out.inputs["Surface"])
    return m


def mesh(name, verts, faces, mat):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.materials.append(mat)
    ob = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(ob)


def tubes(ls):
    V, F = [], []
    for a, b, r in ls:
        d = (b - a)
        if d.length < 1e-6:
            continue
        d.normalize()
        u = d.cross(Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))).normalized() * r
        v = d.cross(u).normalized() * r
        i = len(V)
        for p in (a - d * r * 0.7, b + d * r * 0.7):
            V += [tuple(p + u + v), tuple(p - u + v), tuple(p - u - v), tuple(p + u - v)]
        F += [(i + k, i + (k + 1) % 4, i + 4 + (k + 1) % 4, i + 4 + k) for k in range(4)]
    return V, F


def build(rooms):
    for r in rooms:
        ROOMS[r](At(*SPOT[r]))
    V, F = [], []
    for q in FACES:
        F.append(tuple(range(len(V), len(V) + len(q)))); V += list(q)
    mesh("flaechen", V, F, emit("weiss", (0.99, 0.99, 0.995), (30, 75), shade=0.018))
    mesh("linien", *tubes(LINES), emit("linie", (0.70, 0.71, 0.75), (16, 62)))
    g = [(Vector((x, -60, 0.0)), Vector((x, 700, 0.0)), 0.016) for x in range(-90, 131, 2)]
    g += [(Vector((-90, y, 0.0)), Vector((130, y, 0.0)), 0.016) for y in range(-60, 701, 2)]
    mesh("raster", *tubes(g), emit("raster", (0.84, 0.845, 0.875), (6, 46)))
    mesh("boden", [(-300, -300, -0.012), (400, -300, -0.012), (400, 900, -0.012), (-300, 900, -0.012)], [(0, 1, 2, 3)], emit("boden", (0.985, 0.985, 0.99), (30, 75)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan"); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--still"); ap.add_argument("--step", type=int, default=1)
    ap.add_argument("--export", action="store_true", help="nur Geometrie → OUT/world.npz (für tools/linerender.py, viel schneller)")
    ap.add_argument("--scale", type=int, default=100); ap.add_argument("--samples", type=int, default=8)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.still:
        plan = dict(fps=30, frames=300, stations=[dict(room=a.still, t0=0, t1=8)])
    else:
        plan = json.loads(Path(a.plan).read_text())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.eevee.taa_render_samples = a.samples
    for k, v in (("use_shadows", False), ("use_raytracing", False), ("use_gtao", False)):
        try: setattr(s.eevee, k, v)
        except Exception: pass
    s.view_settings.view_transform = "Standard"
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = 1080, 1920, a.scale
    s.render.image_settings.file_format = "JPEG"; s.render.image_settings.quality = 95
    s.render.use_motion_blur = False
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.968, 0.968, 0.979, 1)
    build([a.still] if a.still else [x["room"] for x in plan["stations"]])
    if a.export:
        import numpy as np
        arr = {}
        for ob in bpy.data.objects:
            me = ob.data
            me.calc_loop_triangles()
            co = np.array([v.co[:] for v in me.vertices], "f4")
            tri = np.array([t.vertices[:] for t in me.loop_triangles], "i4")
            no = np.array([t.normal[:] for t in me.loop_triangles], "f4")
            arr[ob.name + "_v"] = co[tri].reshape(-1, 3)
            arr[ob.name + "_n"] = np.repeat(no, 3, 0)
        np.savez(out / "world.npz", **arr)
        print("exportiert", {k: len(v) // 3 for k, v in arr.items() if k.endswith("_v")})
        return
    cd = bpy.data.cameras.new("c"); cam = bpy.data.objects.new("c", cd); bpy.context.collection.objects.link(cam); s.camera = cam
    cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.lens = LENS; cd.clip_end = 400; cd.clip_start = 0.05
    cam.rotation_mode = "XYZ"
    fr = [int(5 * 30)] if a.still else list(range(*(map(int, a.frames.split(":")) if a.frames else (0, plan["frames"])), a.step))
    for f in fr:
        t = f / plan["fps"]
        p = out / (f"{a.still}.jpg" if a.still else f"f_{f:04d}.jpg")
        if p.exists() and not a.still:
            continue
        pos, yaw, _, _ = camera(plan, t)
        cam.location = pos; cam.rotation_euler = (math.radians(PITCH), 0, yaw)
        s.render.filepath = str(p); bpy.ops.render.render(write_still=True)
    print("fertig", len(fr))


if __name__ == "__main__":
    main()
