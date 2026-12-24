"""Blender (bpy 5.x): 12 farbige, lebendige Themen-Orte im Zeichentrick-Look (flache Farben, dunkle Konturen, bewegte Teile).

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds.py OUTDIR [--blend]     → OUTDIR/<raum>.npz + worlds.json
Rendern: tools/worldrender.py (OpenGL, gleiche Kamerabahn linecam.py). Koordinaten je Raum: Panda steht bei (0,0), Kamera bei y≈−6,2,
Blick +y. Sichtbare halbe Breite = 0,375 × (y + 6,2) → lebendige Dinge seitlich bei |x| ≈ 2,3…4 / y 2…8, große Kulisse bei y > 16.
Scheitel: Position, Normale, Farbe, Konturversatz, Teil-Nr. (Bewegung), Wellen-Stärke (Fahnen).
"""
import argparse
import json
import math
import sys
from pathlib import Path

import bpy
import numpy as np

FONT = str(Path(__file__).resolve().parents[2] / "toonfin/fonts/InterDisplay-ExtraBold.otf")
TAU = 2 * math.pi
INK = "#2A2E45"


def rgb(c):
    if not isinstance(c, str):
        return tuple(c)
    c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))


class Room:
    def __init__(s):
        s.flat, s.smooth, s.line, s.parts, s.cur = [], [], [], [[]], 0

    # ---- bewegte Teile: with r.part(op, op …): …
    def part(s, *ops):
        s.parts.append([*s.parts[s.cur], *ops]); r, old = s, s.cur; n = len(s.parts) - 1

        class C:
            def __enter__(_): r.cur = n
            def __exit__(_, *a): r.cur = old
        return C()

    def _put(s, dst, v, tri, c, n=None, off=None, wave=None):
        v = np.asarray(v, "f4"); tri = np.asarray(tri, int); p = v[tri].reshape(-1, 3)
        if n is None:
            q = np.cross(v[tri[:, 1]] - v[tri[:, 0]], v[tri[:, 2]] - v[tri[:, 0]]); q /= np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-9); nn = np.repeat(q, 3, 0)
        else:
            nn = np.asarray(n, "f4")[tri].reshape(-1, 3)
        k = len(p); col = np.tile(np.array(rgb(c), "f4"), (k, 1))
        o = np.zeros((k, 3), "f4") if off is None else np.asarray(off, "f4")[tri].reshape(-1, 3)
        w = np.zeros((k, 1), "f4") if wave is None else np.asarray(wave, "f4")[tri].reshape(-1, 1)
        dst.append(np.hstack([p, nn, col, o, np.full((k, 1), s.cur, "f4"), w]).astype("f4"))

    def poly(s, pts, c, edge=1.0, wave=None):
        n = len(pts); s._put(s.flat, pts, [(0, i, i + 1) for i in range(1, n - 1)], c, wave=wave)
        if edge:
            for i in range(n):
                s.ln(pts[i], pts[(i + 1) % n], edge, wave=None if wave is None else (wave[i], wave[(i + 1) % n]))

    def ln(s, a, b, w=1.0, c=INK, wave=None):
        """Konturlinie: Breite bleibt am Bildschirm etwa gleich (Shader)."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d)
        if L < 1e-6: return
        d /= L; u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
        r = 0.017 * w; P, O = [], []
        for e in (a, b):
            for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                P.append(e); O.append((u * x + v * y) * r * 0.72 + d * (r * 0.5 if e is b else -r * 0.5))
        F = [t for k in range(4) for t in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))]
        s._put(s.line, P, F, c, off=O, wave=None if wave is None else [wave[0]] * 4 + [wave[1]] * 4)

    def path(s, pts, w=1.0, c=INK, close=False):
        for a, b in zip(pts, pts[1:] + (pts[:1] if close else [])): s.ln(a, b, w, c)

    def box(s, x0, x1, y0, y1, z0, z1, c, edge=1.0):
        P = [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        F = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        s._put(s.flat, P, [t for q in F for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))], c)
        if edge:
            for a, b in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)): s.ln(P[a], P[b], edge)

    def cb(s, x, y, z, w, d, h, c, edge=1.0): s.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, z, z + h, c, edge)

    def cyl(s, x, y, z0, z1, r0, c, r1=None, n=28, axis="z", edge=1.0, cap=None, ribs=0):
        """Zylinder/Kegel entlang z oder (axis='y') entlang y – dann (x, z) = Mitte und z0/z1 = y-Bereich."""
        r1 = r0 if r1 is None else r1; f = (lambda a, r, h: (x + r * math.cos(a), y + r * math.sin(a), h)) if axis == "z" else (lambda a, r, h: (x + r * math.cos(a), h, y + r * math.sin(a)))
        if axis == "x": f = lambda a, r, h: (h, x + r * math.cos(a), y + r * math.sin(a))
        A = [f(TAU * i / n, r0, z0) for i in range(n)]; B = [f(TAU * i / n, r1, z1) for i in range(n)]
        flip = axis == "y"; T = []
        for i in range(n):
            j = (i + 1) % n; q = (i, j, n + j, n + i); T += [(q[0], q[2], q[1]), (q[0], q[3], q[2])] if flip else [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
        nm = [np.subtract(p, f(0, 0, z0 if k < n else z1)) for k, p in enumerate(A + B)]; k = (r0 - r1) / max(1e-6, abs(z1 - z0)); ax = np.subtract(f(0, 0, 1), f(0, 0, 0))
        nm = [m / max(1e-9, np.linalg.norm(m)) + ax * k for m in nm]; nm = [m / np.linalg.norm(m) for m in nm]
        s._put(s.smooth, A + B, T, c, n=nm)
        for R, h, sg in ((r0, z0, -1), (r1, z1, 1)):
            if R > 0.02:
                P = [f(TAU * i / n, R, h) for i in range(n)]; t = [(0, i, i + 1) if (sg > 0) != flip else (0, i + 1, i) for i in range(1, n - 1)]; s._put(s.flat, P, t, cap or c)
                if edge: s.path(P, edge, close=True)
        for i in range(ribs):
            i = i * n // ribs; s.ln(A[i], B[i], 0.7)

    def sph(s, x, y, z, r, c, sz=1.0, n=22, sx=1.0, sy=1.0):
        m = n // 2; V, N = [], []
        for i in range(m + 1):
            a = math.pi * i / m
            for j in range(n):
                b = TAU * j / n; q = (math.sin(a) * math.cos(b), math.sin(a) * math.sin(b), math.cos(a)); V.append((x + r * sx * q[0], y + r * sy * q[1], z + r * sz * q[2])); nn = np.array((q[0] / sx, q[1] / sy, q[2] / sz)); N.append(nn / np.linalg.norm(nn))
        T = [t for i in range(m) for j in range(n) for t in (((i) * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n), (i * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n))]
        s._put(s.smooth, V, T, c, n=N)

    def torus(s, x, y, z, R, r, c, axis="y", n=56, m=12, a0=0, a1=TAU):
        V, N = [], []; full = abs(a1 - a0 - TAU) < 1e-6
        for i in range(n + 1):
            a = a0 + (a1 - a0) * i / n
            for j in range(m):
                b = TAU * j / m; q = (R + r * math.cos(b)); u = (math.cos(a), math.sin(a)); h = r * math.sin(b)
                e = {"y": lambda p, k: (p[0], k, p[1]), "z": lambda p, k: (p[0], p[1], k), "x": lambda p, k: (k, p[0], p[1])}[axis]
                V.append(np.add((x, y, z), e((u[0] * q, u[1] * q), h))); N.append(e((u[0] * math.cos(b), u[1] * math.cos(b)), math.sin(b)))
        T = [t for i in range(n) for j in range(m) for t in ((i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m), (i * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m))]
        if axis == "y": T = [(a, c_, b) for a, b, c_ in T]
        s._put(s.smooth, V, T, c, n=N)

    def pipe(s, pts, r, c, n=10):
        for a, b in zip(pts, pts[1:]):
            a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; u = np.cross(d, (0, 0, 1) if abs(d[2]) < 0.9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(d, u)
            N = [u * math.cos(TAU * i / n) + v * math.sin(TAU * i / n) for i in range(n)] * 2; V = [a + q * r for q in N[:n]] + [b + q * r for q in N[:n]]
            s._put(s.smooth, V, [t for i in range(n) for t in ((i, (i + 1) % n, n + (i + 1) % n), (i, n + (i + 1) % n, n + i))], c, n=N)

    def gear(s, x, y, z, r, c, teeth=10, d=0.35, hole="#FFFFFF"):
        P = []
        for i in range(teeth):
            for k, q in ((0, 0.8), (0.22, 1), (0.5, 1), (0.72, 0.8)): a = TAU * (i + k) / teeth; P.append((x + r * q * math.cos(a), z + r * q * math.sin(a)))
        n = len(P); F = [(px, y, pz) for px, pz in P]; Bk = [(px, y + d, pz) for px, pz in P]
        s._put(s.flat, F + [(x, y, z)], [(n, i, (i + 1) % n) for i in range(n)], c); s.path(F, 1.0, close=True)
        s._put(s.flat, F + Bk, [t for i in range(n) for t in ((i, n + i, n + (i + 1) % n), (i, n + (i + 1) % n, (i + 1) % n))], tuple(v * 0.8 for v in rgb(c)))
        s.disc(x, y - 0.02, z, r * 0.42, hole); s.disc(x, y - 0.04, z, r * 0.16, c)
        for i in range(5): a = TAU * i / 5; s.disc(x + r * 0.6 * math.cos(a), y - 0.03, z + r * 0.6 * math.sin(a), r * 0.07, INK, edge=0)

    def disc(s, x, y, z, r, c, n=40, edge=1.0, a0=0, a1=TAU, sz=1.0):
        P = [(x + r * math.cos(a0 + (a1 - a0) * i / n), y, z + sz * r * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + (a1 - a0 < TAU - 1e-6))]; s.poly(P, c, edge)

    def text(s, txt, x, y, z, size, c, depth=0.06, edge=0.6, back=None, align="CENTER"):
        cu = bpy.data.curves.new("t", "FONT"); cu.body = txt; cu.font = bpy.data.fonts.load(FONT, check_existing=True); cu.size = size; cu.align_x = align; cu.align_y = "CENTER"; cu.extrude = depth / 2; cu.resolution_u = 3
        ob = bpy.data.objects.new("t", cu); bpy.context.collection.objects.link(ob); dg = bpy.context.evaluated_depsgraph_get(); me = ob.evaluated_get(dg).to_mesh(); me.calc_loop_triangles()
        V = [(x + v.co.x, y - v.co.z, z + v.co.y) for v in me.vertices]; s._put(s.flat, V, [t.vertices[:] for t in me.loop_triangles], c)
        bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)

    # ---- Bausteine
    def tree(s, x, y, h=3.2, c="#5CC08A", ph=0.0, trunk="#A8703F"):
        s.cyl(x, y, 0, h * 0.45, 0.13, trunk, 0.09, n=10)
        with s.part(("swing", "y", (x, y, h * 0.3), 2.2, 0.35, ph)):
            for dx, dz, r in ((0, 0.78, 0.30), (-0.2, 0.58, 0.24), (0.21, 0.6, 0.25), (0.02, 0.52, 0.24)): s.sph(x + dx * h, y, dz * h, r * h * 0.85, c)

    def cone_tree(s, x, y, h=3.4, c="#3FA77A"):
        s.cyl(x, y, 0, h * 0.2, 0.12, "#A8703F", n=10)
        for k, (z, r) in enumerate(((0.16, 0.3), (0.4, 0.24), (0.62, 0.17))): s.cyl(x, y, z * h, (z + 0.38) * h, r * h, c, 0.02, n=20)

    def cloud(s, x, y, z, k=1.0, drift=0.5, ph=0.0, c="#FFFFFF"):
        with s.part(("bob", (drift * 2.4, 0, 0.12), 0.06, ph)):
            for dx, dz, r in ((0, 0, 1), (-1.1, -0.2, 0.7), (1.15, -0.18, 0.75), (0.5, 0.45, 0.75), (-0.5, 0.35, 0.66)): s.sph(x + dx * k, y, z + dz * k, r * k, c, n=18, sy=0.6)

    def flag(s, x, y, z, w, h, cols, pole=True, horiz=True, n=10, amp=0.28):
        if pole: s.cyl(x, y, 0, z + h + 0.25, 0.07, "#C9CEDB", n=10); s.sph(x, y, z + h + 0.32, 0.14, "#F2B632", n=12)
        m = len(cols); W = lambda u: amp * u
        for i in range(n):
            u0, u1 = i / n, (i + 1) / n
            for j, c in enumerate(cols):
                a, b = ((0, 1), (h - h * j / m, h - h * (j + 1) / m)) if horiz else ((0, 1), (h, 0))
                if horiz: P = [(x + w * u0, y, z + b[1]), (x + w * u1, y, z + b[1]), (x + w * u1, y, z + b[0]), (x + w * u0, y, z + b[0])]
                s._put(s.flat, P, [(0, 1, 2), (0, 2, 3)], c, wave=[W(u0), W(u1), W(u1), W(u0)])
            for zz in (z, z + h): s.ln((x + w * u0, y, zz), (x + w * u1, y, zz), 1, wave=(W(u0), W(u1)))
        s.ln((x + w, y, z), (x + w, y, z + h), 1, wave=(W(1), W(1)))

    def window_grid(s, x0, x1, y, z0, z1, nx, nz, c, gx=0.3, gz=0.3, frame=0.7):
        w, h = (x1 - x0) / nx, (z1 - z0) / nz
        for i in range(nx):
            for j in range(nz):
                a, b = x0 + i * w + w * gx / 2, z0 + j * h + h * gz / 2; col = c[(i * 7 + j * 3) % len(c)] if isinstance(c, list) else c
                s.poly([(a, y, b), (a + w * (1 - gx), y, b), (a + w * (1 - gx), y, b + h * (1 - gz)), (a, y, b + h * (1 - gz))], col, frame)

    def kryo(s, x, y, z, k=1.0, gold=("#FFCB2E", "#FFB51A", "#FFD95A")):
        zz = z
        for i, (r, dz) in enumerate(((1.5, 1.2), (1.3, 1.1), (1.05, 1.0), (0.82, 0.9), (0.6, 0.8), (0.4, 0.7))):
            s.cyl(x, y, zz - 0.16 * k, zz, r * k, gold[i % 3], n=36, cap="#FFD84A")
            for j in range(6): t = j * math.pi / 3 + i * 0.3; q = r * 0.66 * k; s.cyl(x + q * math.cos(t), y + q * math.sin(t), zz - dz * k, zz - 0.14 * k, 0.045 * k, "#F0A21C", n=8, edge=0)
            zz -= dz * k
        s.cyl(x, y, zz - 0.6 * k, zz, 0.3 * k, "#35B98A", n=20)

    def clock(s, x, y, z, r, c, face="#FFFDF4", mode="zeit", k=1.0, hub="#E2574C"):
        s.cyl(x, z, y, y + 0.35, r * 1.14, c, axis="y", n=48); s.disc(x, y - 0.02, z, r, face, n=48)
        for i in range(12): a = TAU * i / 12; q = 0.8 if i % 3 else 0.7; s.ln((x + r * q * math.cos(a), y - 0.04, z + r * q * math.sin(a)), (x + r * 0.9 * math.cos(a), y - 0.04, z + r * 0.9 * math.sin(a)), 2.2 if i % 3 else 3.6)
        for L, w, sp in ((0.78, 0.045, 1.0), (0.5, 0.07, 1 / 12)):
            with s.part((mode, (x, y, z), sp * k)): s.poly([(x - w * r, y - 0.07 - 0.02 * sp, z - 0.12 * r), (x + w * r, y - 0.07 - 0.02 * sp, z - 0.12 * r), (x + w * r * 0.6, y - 0.07 - 0.02 * sp, z + L * r), (x - w * r * 0.6, y - 0.07 - 0.02 * sp, z + L * r)], INK if sp == 1 else hub, 0.6)
        s.disc(x, y - 0.12, z, 0.09 * r, hub)


# ================================================================================================ Orte
R = {}
def room(name, **st):
    def d(f): R[name] = (f, st); return f
    return d


def racks(r, sx, x0, x1, y0, n, h, cs, leds, dy=2.9, gap=0.35):
    for i in range(n):
        y = y0 + i * dy; a, b = sorted((sx * x0, sx * x1)); r.box(a, b, y, y + dy - gap, 0, h, cs[i % len(cs)])
        fx = sx * x0 - sx * 0.02
        for j in range(int(h / 0.55)):
            z = 0.35 + j * 0.55; r.poly([(fx, y + 0.2, z), (fx, y + dy - gap - 0.2, z), (fx, y + dy - gap - 0.2, z + 0.34), (fx, y + 0.2, z + 0.34)], "#2F3B6B", 0.5)
            for q in range(3):
                yy = y + 0.45 + q * 0.42
                with r.part(("blink", (fx, yy, z + 0.17), 0.7 + ((i * 7 + j * 5 + q * 3) % 9) * 0.22, (i * 1.7 + j * 2.3 + q) % 6.28)): r.poly([(fx - sx * 0.02, yy, z + 0.09), (fx - sx * 0.02, yy + 0.24, z + 0.09), (fx - sx * 0.02, yy + 0.24, z + 0.25), (fx - sx * 0.02, yy, z + 0.25)], leds[(i + j * 2 + q) % len(leds)], 0)
        # Stirnseite zur Kamera
        for j in range(int(h / 0.8)): r.poly([(a + 0.25, y - 0.02, 0.5 + j * 0.8), (b - 0.25, y - 0.02, 0.5 + j * 0.8), (b - 0.25, y - 0.02, 0.9 + j * 0.8), (a + 0.25, y - 0.02, 0.9 + j * 0.8)], "#DDE7FF", 0.5) if i == 0 else None


@room("labor", top="#A9DDF2", bot="#F1FBFF", gnd="#DDEDF5", tile=2.0, line="#BCD5E2")
def labor(r):
    # Einflug: grüne Schaltkreis-Wand mit goldenem Ring
    n, R0 = 56, 1.42
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; r.poly([(R0 * math.cos(a), -11, 3.6 + R0 * math.sin(a)), (12 * math.cos(a), -11, 3.6 + 12 * math.sin(a)), (12 * math.cos(b), -11, 3.6 + 12 * math.sin(b)), (R0 * math.cos(b), -11, 3.6 + R0 * math.sin(b))], "#2FB98A", 0)
    r.torus(0, -11, 3.6, R0 + 0.06, 0.13, "#F6C33B")
    for i in range(18):
        a = TAU * i / 18 + 0.1; q = 1.75 + (i % 3) * 0.3; r.path([(math.cos(a) * 1.55, -11.04, 3.6 + math.sin(a) * 1.55), (math.cos(a) * q, -11.04, 3.6 + math.sin(a) * q), (math.cos(a + 0.12) * (q + 0.5), -11.04, 3.6 + math.sin(a + 0.12) * (q + 0.5))], 1.0, "#C9F5E2"); r.disc(math.cos(a + 0.12) * (q + 0.5), -11.05, 3.6 + math.sin(a + 0.12) * (q + 0.5), 0.06, "#F6C33B", n=12, edge=0)
    # Rückwand + Bogenfenster
    r.box(-16, 16, 24, 24.4, 0, 17, "#8ED2CF")
    r.box(-16, 16, 23.8, 24, 0, 1.6, "#5FB4B5")
    for x in (-10, -5, 0, 5, 10):
        r.poly([(x - 1.7, 23.9, 3), (x + 1.7, 23.9, 3), (x + 1.7, 23.9, 11), (x - 1.7, 23.9, 11)], "#D8F4FA"); r.disc(x, 23.9, 11, 1.7, "#D8F4FA", a1=math.pi, n=20); r.ln((x, 23.85, 3), (x, 23.85, 12.7)); r.ln((x - 1.7, 23.85, 7), (x + 1.7, 23.85, 7))
    # Portal mit goldenem Kryostat, der sich langsam dreht
    for x in (-3.4, 3.4): r.cb(x, 12.3, 0, 0.8, 0.8, 12.0, "#6C7FDB"); r.cb(x, 12.3, 0, 1.3, 1.3, 0.5, "#4F61BD")
    r.cb(0, 12.3, 12.0, 8.6, 1.3, 0.9, "#6C7FDB")
    with r.part(("spin", "z", (0, 12.3, 0), 26, 0)): r.kryo(0, 12.3, 12.0, 1.16)
    for i in range(3):
        a = i * TAU / 3
        with r.part(("spin", "z", (0, 12.3, 7.6), 90 + 25 * i, i * 120)):
            with r.part(("tilt", "y", (0, 12.3, 7.6), 24 * (i - 1))): r.torus(0, 12.3, 7.6, 2.35, 0.035, "#E2574C" if i == 1 else "#35B98A", axis="z"); r.sph(2.35, 12.3, 7.6, 0.17, "#F6C33B", n=14)
    racks(r, -1, 4.4, 6.2, 5.0, 4, 4.2, ["#7C6BD6", "#8F80E6"], ["#7CF0B8", "#FFD75E", "#FF8A8A"]); racks(r, 1, 4.4, 6.2, 5.0, 4, 4.2, ["#7C6BD6", "#8F80E6"], ["#7CF0B8", "#FFD75E", "#7FD4FF"])
    # Labortische seitlich vorn: Kolben mit Blasen, Monitor
    for sx in (-1, 1):
        r.cb(sx * 3.3, 3.1, 0.95, 1.7, 1.1, 0.12, "#FFFFFF"); [r.cb(sx * 3.3 + d, 3.1, 0, 0.1, 0.9, 0.95, "#AEBBD0", 0.6) for d in (-0.72, 0.72)]
        x = sx * 3.0; r.cyl(x, 3.0, 1.07, 1.5, 0.3, "#FF9DB6" if sx < 0 else "#8BE0B9", 0.1, n=20); r.cyl(x, 3.0, 1.5, 1.8, 0.1, "#EAF7FF", n=14)
        for i in range(4):
            with r.part(("puff", (0.12 * sx * (i % 2), 0, 1.3), 1.7, i / 4, (x, 3.0, 1.85), 0.2, 1.0)): r.sph(x, 3.0, 1.85, 0.12, "#FFC4D3" if sx < 0 else "#C2F2DC", n=12)
        r.cb(sx * 3.75, 3.2, 1.07, 0.75, 0.12, 0.62, "#4F61BD")
        for j in range(3):
            with r.part(("grow", (sx * 3.75, 3.1, 1.17), 0.5 + 0.2 * j, 1.1 + 0.3 * j, j)): r.cb(sx * 3.55 + j * 0.2 * 1, 3.12, 1.17, 0.12, 0.02, 0.42, ["#7CF0B8", "#FFD75E", "#FF8A8A"][j], 0)


@room("rechen", top="#9CC0FF", bot="#EDF3FF", gnd="#D5E1FB", tile=1.6, line="#B3C6F0")
def rechen(r):
    for sx in (-1, 1): racks(r, sx, 3.5, 5.6, 2.4, 11, 5.4, ["#4E72DA", "#5E86F0", "#466BD0"], ["#7CF0B8", "#FFE27A", "#7FE3FF", "#FF9A9A"])
    for sx in (-1, 1): r.box(*sorted((sx * 3.3, sx * 5.9)), 2.2, 34, 5.4, 5.75, "#F6C33B"); r.pipe([(sx * 2.9, 2.4, 6.5), (sx * 2.9, 34, 6.5)], 0.14, "#FF8E72")
    r.box(-6, 6, 34, 34.4, 0, 12, "#7FA2F5"); r.disc(0, 33.9, 6.2, 3.4, "#C9DAFF"); r.disc(0, 33.85, 6.2, 2.8, "#EDF3FF")
    with r.part(("spin", "y", (0, 33.8, 6.2), 60, 0)):
        for i in range(6): a = TAU * i / 6; r.poly([(0, 33.8, 6.2), (2.6 * math.cos(a - 0.2), 33.8, 6.2 + 2.6 * math.sin(a - 0.2)), (2.6 * math.cos(a + 0.2), 33.8, 6.2 + 2.6 * math.sin(a + 0.2))], "#5E86F0", 0.7)
    for i in range(5): r.box(-2.6, 2.6, 8 + i * 5.5, 8.7 + i * 5.5, 8.4, 8.7, "#FFFFFF")
    # Datenpakete sausen über dem Boden
    for i in range(10):
        x = (-1) ** i * (2.2 + 0.4 * (i % 3)); 
        with r.part(("loop", (0, -30 if i % 2 else 30, 0), 1.5 + 0.17 * i, i * 0.13)): r.cb(x, 31 if i % 2 else 1.5, 0.06, 0.16, 1.1, 0.05, ["#35B98A", "#FF8E72", "#7C6BD6"][i % 3], 0.4)


@room("kosmos", top="#A99BF0", bot="#FFDCEB", gnd="#F6C9E4", tile=0, line="#FFFFFF", void=1)
def kosmos(r):
    with r.part(("spin", "x", (0, 1.0, -7.0), -3, 0)):
        r.sph(0, 1.0, -7.0, 6.9, "#FBE3B5", n=64)
        for i in range(26):
            a, b = i * 2.399, 0.15 + (i % 7) * 0.14; q = np.array((math.sin(b) * math.cos(a), math.sin(b) * math.sin(a), math.cos(b))); c = np.array((0, 1.0, -7.0)) + q * 6.86; r.sph(*c, 0.22 + 0.12 * (i % 3), "#E8C083", n=14)
    with r.part(("spin", "z", (-3.9, 13, 6.4), 20, 0)): r.sph(-3.9, 13, 6.4, 1.9, "#FF9F6E", n=36); [r.torus(-3.9, 13, 6.4 + h, math.sqrt(1.92 ** 2 - h * h), 0.09, "#F27F50", axis="z") for h in (-0.9, 0.1, 0.9)]
    r.torus(-3.9, 13, 6.4, 2.9, 0.13, "#FFE08A", axis="z")
    with r.part(("bob", (0, 0, 0.3), 0.2, 1)): r.sph(5.4, 17, 9.5, 2.3, "#5CC9C0", n=36); [r.sph(5.4 + dx, 15 + dy, 9.5 + dz, 0.55, "#48ADA6", n=16) for dx, dy, dz in ((-0.8, 0, 0.7), (0.7, 0.05, -0.3), (-0.2, -0.15, -1.0))]
    r.sph(-8, 30, 15, 3.2, "#8C7BE8", n=36); r.sph(3.4, 6.5, 2.2, 0.55, "#FF8FB0", n=24)
    with r.part(("spin", "z", (3.4, 6.5, 2.2), 70, 0)): r.sph(4.5, 6.5, 2.35, 0.15, "#FFFFFF", n=12)
    for i in range(70):      # Sterne funkeln
        x, y, z = ((i * 7.31) % 1 - 0.5), 26 + (i * 3.7) % 14, ((i * 0.618) % 1); p = (x * y * 1.05, y, 0.5 + z * 26); q = 0.10 + 0.09 * (i % 3)
        with r.part(("pulse", p, 0.5, 0.4 + (i % 5) * 0.17, i)):
            r.poly([(p[0] + math.cos(k * math.pi / 4) * q * (1 if k % 2 == 0 else 0.36) * 2, p[1], p[2] + math.sin(k * math.pi / 4) * q * (1 if k % 2 == 0 else 0.36) * 2) for k in range(8)], "#FFF7D6", 0)
    # Galaxie + Rakete + Satellit
    with r.part(("spin", "y", (1.0, 38, 17), 14, 0)):
        for k in range(3):
            for i in range(26): a = k * TAU / 3 + i * 0.16; q = 0.7 + i * 0.27; r.disc(1.0 + q * math.cos(a), 38, 17 + q * math.sin(a), 0.32 * (1 - i / 34), ["#FFFFFF", "#FFD9F0", "#D9CCFF"][k], n=12, edge=0)
    with r.part(("loop", (16, 0, 5), 4.4, 0.1), ("bob", (0, 0, 0.15), 1.2, 0)): rakete(r, -8, 9.5, 2.6, 0.6, 72)
    with r.part(("bob", (0.2, 0, 0.35), 0.25, 0), ("swing", "y", (-2.9, 4.5, 2.7), 12, 0.2, 0)): r.cb(-2.9, 4.5, 2.4, 0.5, 0.5, 0.6, "#E9ECF6"); [r.cb(-2.9 + d, 4.5, 2.55, 0.75, 0.06, 0.34, "#4E72DA") for d in (-0.68, 0.68)]; r.cyl(-2.9, 4.5, 3.0, 3.2, 0.05, "#FF8E72", 0.26, n=16)


def rakete(r, x, y, z, k=1.0, tilt=0.0, flame=True):
    with r.part(("tilt", "y", (x, y, z), tilt)):
        P = [(0.0, 0.55), (0.45, 0.62), (1.4, 0.72), (2.3, 0.6), (2.9, 0.36), (3.35, 0.04)]
        for i, ((a, p), (b, q)) in enumerate(zip(P, P[1:])): r.cyl(x, y, z + a * k, z + b * k, p * k, "#FFFFFF" if i < 3 else "#F05A6E", q * k, n=28, edge=1 if i in (2,) else 0)
        r.cyl(x, y, z - 0.18 * k, z, 0.38 * k, "#6B7389", 0.5 * k, n=24)
        r.disc(x, y - 0.74 * k, z + 1.65 * k, 0.3 * k, "#7FD4FF", n=24); r.torus(x, y - 0.72 * k, z + 1.65 * k, 0.3 * k, 0.05 * k, "#F6C33B", n=28)
        for sx in (-1, 1): r.poly([(x + sx * 0.6 * k, y, z + 0.9 * k), (x + sx * 1.2 * k, y, z + 0.1 * k), (x + sx * 1.15 * k, y, z - 0.4 * k), (x + sx * 0.5 * k, y, z + 0.1 * k)], "#F05A6E")
        if flame:
            for q, c, h in ((0.4, "#FFB03B", 9), (0.24, "#FFF0A0", 13)):
                with r.part(("pulse", (x, y, z - 0.15 * k), 0.22, h, q)): r.cyl(x, y, z - (1.5 if q > 0.3 else 1.0) * k, z - 0.15 * k, 0.02, c, q * k, n=18, edge=0)


@room("zentrale", top="#7CCBFF", bot="#EAF8FF", gnd="#BDE7A0", tile=0, line="#A3D586")
def zentrale(r):
    G = ["#4E8DF5", "#F05A50", "#F9BE2C", "#3DB36B"]
    r.poly([(-1.9, -20, 0.012), (1.9, -20, 0.012), (1.9, 22, 0.012), (-1.9, 22, 0.012)], "#F6EBD8", 0.8)
    for i in range(14): r.ln((-1.9, -5 + i * 2, 0.02), (1.9, -5 + i * 2, 0.02), 0.6, "#D9C7A6")
    r.box(-7.5, 7.5, 24, 34, 0, 22, "#F7F9FF"); r.window_grid(-7.1, 7.1, 23.95, 4.6, 21.6, 7, 8, ["#A8DCFF", "#C2E8FF", "#8FCFFF"], 0.22, 0.28)
    for i in range(4): r.box(-7.5 + i * 3.75, -3.75 + i * 3.75, 23.6, 24, 4.0, 4.5, G[i])
    r.poly([(-1.5, 23.9, 0), (1.5, 23.9, 0), (1.5, 23.9, 3.4), (-1.5, 23.9, 3.4)], "#8FCFFF"); r.ln((0, 23.85, 0), (0, 23.85, 3.4))
    r.box(-2.6, 2.6, 21.5, 24, 3.5, 3.9, "#FFFFFF")
    for sx, c in ((-1, "#FFD9A0"), (1, "#FFC2C2")): r.box(*sorted((sx * 9, sx * 17)), 25, 34, 0, 13, c); r.window_grid(*sorted((sx * 9.3, sx * 16.7)), 24.95, 1, 12.4, 4, 5, ["#FFFFFF", "#E2F4FF"], 0.3, 0.35)
    # Springbrunnen
    r.cyl(0, 14, 0, 0.55, 2.7, "#E8ECF5", n=40, cap="#7FD4FF"); r.cyl(0, 14, 0.5, 1.5, 0.3, "#E8ECF5", n=18); r.cyl(0, 14, 1.5, 1.7, 0.4, "#E8ECF5", 1.1, n=30, cap="#7FD4FF")
    for i in range(14):
        a = TAU * i / 14
        with r.part(("jet", (0, 14, 1.7), a, 1.9, 1.5, 0.95, (i * 0.37) % 1)): r.sph(0, 14, 1.7, 0.14, "#BFEBFF", n=10)
    for sx in (-1, 1):
        r.tree(sx * 3.6, 5.5, 3.6, "#57BE82", sx); r.tree(sx * 5.2, 11, 4.4, "#74CE8C", 1 + sx); r.tree(sx * 7.6, 17, 5.0, "#49AD78", 2)
        for i in range(5): x = sx * (2.4 + (i % 2) * 0.5); r.cyl(x, 2.0 + i * 0.9, 0, 0.42, 0.02, "#49AD78", n=6, edge=0); r.sph(x, 2.0 + i * 0.9, 0.5, 0.13, G[i % 4], n=12)
    for i, (x, y, z, k) in enumerate(((-6, 40, 17, 1.8), (7, 42, 23, 2.1), (-10, 44, 27, 2.2), (2, 46, 30, 1.7))): r.cloud(x, y, z, k, 0.9, i * 1.7)
    # Fahrrad-Kurier / kleiner Bus fährt vorbei
    with r.part(("loop", (26, 0, 0), 5.0, 0.0)): r.box(-15, -12.2, 18.6, 19.8, 0.4, 1.9, "#F9BE2C"); r.window_grid(-14.8, -12.4, 18.55, 1.0, 1.75, 4, 1, "#DDF3FF", 0.2, 0.1); [r.cyl(x, 0.42, 18.5, 18.7, 0.36, "#3a3d49", axis="y", n=20) for x in (-14.3, -12.9)]


@room("galerie", top="#FFD7A6", bot="#FFF6E6", gnd="#F6DDBC", tile=1.8, line="#E2BF92")
def galerie(r):
    for sx in (-1, 1):
        r.box(*sorted((sx * 5.6, sx * 6)), 1, 30, 0, 12, "#F2A97E"); r.box(*sorted((sx * 5.3, sx * 5.6)), 1, 30, 0, 1.1, "#C96F4A")
        for i in range(5): r.box(*sorted((sx * 5.0, sx * 5.6)), 4 + i * 5.4, 5 + i * 5.4, 0, 12, "#E58F62")
        # Standuhren mit Pendel
        for j, y in enumerate((2.9, 8.2, 13.5)):
            x = sx * (3.35 + 0.35 * j); c = ["#B0623C", "#7C6BD6", "#3D9C8F"][j]; r.cb(x, y, 0, 1.3, 0.8, 0.35, c); r.cb(x, y, 0.35, 1.05, 0.7, 2.3, c); r.cb(x, y, 2.65, 1.35, 0.85, 1.35, c); r.poly([(x - 0.75, y - 0.43, 4.0), (x + 0.75, y - 0.43, 4.0), (x, y - 0.43, 4.6)], c)
            r.poly([(x - 0.34, y - 0.37, 0.6), (x + 0.34, y - 0.37, 0.6), (x + 0.34, y - 0.37, 2.4), (x - 0.34, y - 0.37, 2.4)], "#FFF0D2"); r.clock(x, y - 0.8, 3.32, 0.48, "#F6C33B", k=1 + j * 0.3)
            with r.part(("swing", "y", (x, y, 2.35), 15, 0.75, j)): r.box(x - 0.025, x + 0.025, y - 0.42, y - 0.4, 1.15, 2.35, "#F6C33B", 0.3); r.disc(x, y - 0.43, 1.1, 0.19, "#F6C33B", n=24)
    r.box(-6, 6, 30, 30.4, 0, 16, "#FFC793"); r.clock(0, 29.4, 9.2, 4.6, "#C96F4A", k=1.0)
    for x, z, q, c, sp in ((-4.6, 3.4, 1.9, "#F6C33B", 40), (-1.7, 2.1, 1.25, "#E2574C", -61), (0.95, 3.0, 1.55, "#3D9C8F", 49), (4.0, 2.9, 1.8, "#7C6BD6", -42)):
        with r.part(("zspin", (x, 29.2, z), sp / 60)): r.gear(x, 28.9, z, q, c, 10 if q > 1.5 else 8)
    for i in range(6):       # Kalenderblätter wehen
        with r.part(("loop", (-9 if i % 2 else 9, 0, 1.4), 3.4 + i * 0.3, i * 0.21), ("spin", "y", (4.5 if i % 2 else -4.5, 6 + i, 4.6 + (i % 3)), 130, i * 50)): x, y, z = (4.5 if i % 2 else -4.5), 6 + i, 4.6 + (i % 3); r.cb(x, y, z - 0.3, 0.5, 0.02, 0.6, "#FFFFFF", 0.8); r.cb(x, y - 0.02, z + 0.12, 0.5, 0.02, 0.18, "#E2574C", 0.6)


@room("fabrik", top="#A9D3F0", bot="#F2F8FC", gnd="#D8E3EC", tile=2.0, line="#B9CAD8")
def fabrik(r):
    r.box(-14, 14, 28, 28.4, 0, 16, "#9CC3E4"); r.box(-14, 14, 27.8, 28, 0, 1.4, "#F6C33B")
    for i in range(14): r.poly([(-14 + i * 2, 27.75, 0), (-13 + i * 2, 27.75, 0), (-12.2 + i * 2, 27.75, 1.4), (-13.2 + i * 2, 27.75, 1.4)], "#3a3d49", 0)
    for x in (-9, -3, 3, 9): r.poly([(x - 2, 27.9, 6), (x + 2, 27.9, 6), (x + 2, 27.9, 12.5), (x - 2, 27.9, 12.5)], "#E3F5FF"); r.ln((x, 27.85, 6), (x, 27.85, 12.5)); r.ln((x - 2, 27.85, 9.2), (x + 2, 27.85, 9.2))
    for x, z, q, c, sp in ((-5.6, 4.4, 1.7, "#FF8E72", 50), (-2.9, 3.2, 1.2, "#F6C33B", -70), (5.7, 4.2, 1.8, "#5CC9A7", -48), (2.95, 3.1, 1.15, "#7C8FF0", 74)):
        with r.part(("spin", "y", (x, 26, z), sp, 0)): r.gear(x, 25.6, z, q, c, 9)
    # Förderbänder links/rechts mit Wafern, Laufrichtung zur Kamera
    for sx in (-1, 1):
        x = sx * 3.0; r.box(x - 0.85, x + 0.85, 1.0, 25, 0.75, 1.0, "#59627A"); r.box(x - 0.95, x - 0.85, 1.0, 25, 0.65, 1.1, "#F6C33B"); r.box(x + 0.85, x + 0.95, 1.0, 25, 0.65, 1.1, "#F6C33B")
        for i in range(6): r.cb(x, 1.5 + i * 4.4, 0, 0.3, 0.3, 0.7, "#8894AE")
        for i in range(8):
            with r.part(("loop", (0, -24 * 1, 0), 9.6, i / 8)): r.cyl(x, 24.4, 1.02, 1.1, 0.66, "#B8A8F5" if i % 2 else "#8FE0D0", n=28); [r.box(x + a * 0.26 - 0.1, x + a * 0.26 + 0.1, 24.4 + b * 0.26 - 0.1, 24.4 + b * 0.26 + 0.1, 1.1, 1.13, "#FFE9A0", 0.35) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        # Roboterarme
        for j, y in enumerate((5.2, 12.5)):
            b = sx * (4.7 + 0.5 * j); g = -sx; r.cyl(b, y, 0, 0.8, 0.55, "#59627A", 0.45, n=24)
            with r.part(("swing", "y", (b, y, 0.9), 13, 0.42, j * 1.4 + sx)):
                r.pipe([(b, y, 0.8), (b + g * 0.5, y, 2.9)], 0.24, "#FF9F43"); r.sph(b, y, 0.95, 0.36, "#FFFFFF", n=16)
                with r.part(("swing", "y", (b + g * 0.5, y, 2.9), 22, 0.42, j * 1.4 + sx + 1.2)):
                    r.sph(b + g * 0.5, y, 2.9, 0.32, "#FFFFFF", n=16); r.pipe([(b + g * 0.5, y, 2.9), (b + g * 1.75, y, 2.35)], 0.18, "#FF9F43"); r.cyl(b + g * 1.75, y, 1.8, 2.35, 0.09, "#59627A", 0.2, n=14)
    for sx in (-1, 1):       # Kessel mit Dampf
        r.cyl(sx * 7.6, 19, 0, 5.2, 1.4, "#7FB2DA", n=32); r.sph(sx * 7.6, 19, 5.2, 1.4, "#7FB2DA", sz=0.5); r.cyl(sx * 7.6, 19, 5.6, 7.4, 0.35, "#59627A", n=16)
        for i in range(5):
            with r.part(("puff", (sx * 0.6, 0, 5), 3.0, i / 5, (sx * 7.6, 19, 7.6), 0.3, 1.6)): r.sph(sx * 7.6, 19, 7.6, 0.7, "#FFFFFF", n=16)
    r.box(-11, 11, 20, 20.7, 11, 11.7, "#F6C33B")
    with r.part(("bob", (3.2, 0, 0), 0.11, 0)): r.cb(0, 20.3, 10.2, 1.6, 1.2, 0.9, "#E2574C"); r.pipe([(0, 20.3, 10.2), (0, 20.3, 7.6)], 0.05, "#59627A"); r.cb(0, 20.3, 6.2, 1.9, 1.2, 1.4, "#7C8FF0")


@room("boerse", top="#86CFFF", bot="#FFF4DE", gnd="#F3E4CB", tile=2.2, line="#DFC9A4")
def boerse(r):
    for i in range(5): r.box(-10 + i * 0.35, 10 - i * 0.35, 13 + i * 0.6, 30, i * 0.3, (i + 1) * 0.3, "#FFF7E8" if i % 2 else "#F4E3C6")
    t = 1.5; r.box(-8.4, 8.4, 20, 30, t, 10.6, "#FFE3B0"); r.poly([(-1.3, 19.95, t), (1.3, 19.95, t), (1.3, 19.95, 6), (-1.3, 19.95, 6)], "#A8623C"); r.disc(0, 19.95, 6, 1.3, "#7FD4FF", a1=math.pi, n=20); r.ln((0, 19.9, t), (0, 19.9, 7.3))
    for i in range(6):
        x = -7.2 + i * 2.88; r.cb(x, 17.4, t, 1.3, 1.3, 0.35, "#F4E3C6"); r.cyl(x, 17.4, t + 0.35, 9.6, 0.5, "#FFFFFF", 0.42, n=24, ribs=8); r.cb(x, 17.4, 9.6, 1.25, 1.25, 0.4, "#F4E3C6")
    r.box(-8.9, 8.9, 16.6, 30, 10.0, 11.5, "#FFF7E8");
    P = [(-9.4, 16.4, 11.5), (9.4, 16.4, 11.5), (0, 16.4, 15.4)]; r.poly(P, "#FFE3B0"); r.poly([(-7.4, 16.35, 11.9), (7.4, 16.35, 11.9), (0, 16.35, 14.9)], "#7CC6A6")
    r.poly([(-9.4, 16.4, 11.5), (0, 16.4, 15.4), (0, 30, 15.4), (-9.4, 30, 11.5)], "#F29B7A"); r.poly([(9.4, 16.4, 11.5), (0, 16.4, 15.4), (0, 30, 15.4), (9.4, 30, 11.5)], "#F29B7A")
    r.cyl(0, 13.0, 16.2, 16.35, 0.85, "#F6C33B", axis="y", n=32); r.poly([(-0.5, 16.15, 12.7), (-0.15, 16.15, 13.1), (0.1, 16.15, 12.9), (0.55, 16.15, 13.45), (0.1, 16.15, 13.15), (-0.15, 16.15, 13.35)], "#FFFFFF", 0.6)
    for sx, cs in ((-1, "#FFB8A8"), (1, "#B8D6FF")):
        r.box(*sorted((sx * 11, sx * 19)), 22, 32, 0, 13, cs); r.window_grid(*sorted((sx * 11.3, sx * 18.7)), 21.95, 1, 12.5, 4, 5, ["#FFFFFF", "#FFF2C2"], 0.35, 0.35)
        r.flag(sx * 3.7 if sx < 0 else 3.2, 4.4, 3.9, 1.5 if sx > 0 else 1.3, 1.0, ["#35B98A"] if sx < 0 else ["#F05A6E"], amp=0.22); r.flag(sx * 6.4, 10, 5.6, 1.9, 1.25, ["#F6C33B"], amp=0.3)
    # Kurs-Laufband: Pfeile laufen über der Treppe
    r.box(-6.2, 6.2, 12.4, 12.6, 1.9, 3.0, "#39406B")
    for i in range(9):
        up = i % 3 != 2; x = -6.0
        with r.part(("loop", (12, 0, 0), 5.4, i / 9)): c = "#5CE0A6" if up else "#FF8A8A"; d = 1 if up else -1; z = 2.45; r.poly([(x - 0.24, 12.36, z - 0.16 * d), (x + 0.24, 12.36, z - 0.16 * d), (x, 12.36, z + 0.28 * d)], c, 0)
    for i in range(34):      # Konfetti rieselt
        x, y, z = ((i * 0.618) % 1 - 0.5) * 9, 3.5 + (i * 1.37) % 8, 9.5
        with r.part(("loop", (0.6 * (-1) ** i, 0, -9.6), 3.6 + (i % 5) * 0.35, (i * 0.283) % 1), ("spin", "yx"[i % 2], (x, y, z), 240, i * 40)): r.cb(x, y, z, 0.16, 0.02, 0.1, ["#35B98A", "#F6C33B", "#F05A6E", "#5E86F0", "#F48CC0"][i % 5], 0.4)
    for i, (x, y, z, k) in enumerate(((-9, 38, 21, 2.0), (8, 40, 25, 2.2), (0, 42, 29, 1.8))): r.cloud(x, y, z, k, 0.9, i * 1.9)


def fachwerk(r, x0, x1, y, h, roof, wall="#FFF6E3", beam="#8A5230", shop=None):
    m = (x0 + x1) / 2; w = x1 - x0; r.box(x0, x1, y, y + 6, 0, h, wall); f = y - 0.03
    bar = lambda a, b, q=0.13: r.poly([(a[0] - q * 0.7, f, a[1]), (a[0] + q * 0.7, f, a[1]), (b[0] + q * 0.7, f, b[1]), (b[0] - q * 0.7, f, b[1])] if abs(b[1] - a[1]) > abs(b[0] - a[0]) else [(a[0], f, a[1] - q), (b[0], f, b[1] - q), (b[0], f, b[1] + q), (a[0], f, a[1] + q)], beam, 0.5)
    z1 = 2.9
    for z in (z1, (z1 + h) / 2, h - 0.12): bar((x0, z), (x1, z))
    for i in range(5): xx = x0 + 0.1 + (w - 0.2) * i / 4; bar((xx, z1), (xx, h))
    for i in (0, 3): a, b = x0 + 0.1 + (w - 0.2) * i / 4, x0 + 0.1 + (w - 0.2) * (i + 1) / 4; bar((a, z1), (b, (z1 + h) / 2), 0.1); bar((b, (z1 + h) / 2), (a, h - 0.1), 0.1)
    for i in (1, 2):
        for k in (0, 1):
            a = x0 + (w) * i / 4 + 0.22; z = z1 + 0.3 + k * (h - z1) / 2; ww, hh = w / 4 - 0.44, (h - z1) / 2 - 0.6; r.poly([(a, f - 0.02, z), (a + ww, f - 0.02, z), (a + ww, f - 0.02, z + hh), (a, f - 0.02, z + hh)], "#9FDCF7", 0.8); r.ln((a + ww / 2, f - 0.03, z), (a + ww / 2, f - 0.03, z + hh), 0.6); r.box(a - 0.05, a + ww + 0.05, y - 0.28, y, z - 0.2, z, "#C96F4A", 0.6); [r.sph(a + ww * q, y - 0.18, z + 0.05, 0.13, "#F05A6E", n=10) for q in (0.15, 0.5, 0.85)]
    top = h + w * 0.55; r.poly([(x0 - 0.3, y - 0.3, h - 0.1), (x1 + 0.3, y - 0.3, h - 0.1), (m, y - 0.3, top)], wall); r.poly([(x0 - 0.35, y - 0.35, h - 0.15), (m, y - 0.35, top + 0.1), (m, y + 6, top + 0.1), (x0 - 0.35, y + 6, h - 0.15)], roof); r.poly([(x1 + 0.35, y - 0.35, h - 0.15), (m, y - 0.35, top + 0.1), (m, y + 6, top + 0.1), (x1 + 0.35, y + 6, h - 0.15)], roof)
    for s_ in (-1, 1): r.path([(m, y - 0.36, top + 0.1), ((x0 if s_ < 0 else x1) + s_ * 0.35, y - 0.36, h - 0.15)], 5, beam)
    r.disc(m, y - 0.33, h + w * 0.2, 0.4, "#9FDCF7", n=20)
    if not shop: r.poly([(m - 0.6, f, 0), (m + 0.6, f, 0), (m + 0.6, f, 2.2), (m - 0.6, f, 2.2)], "#3D9C8F")


@room("labor2", top="#8ED0FF", bot="#FFF3E2", gnd="#EFDCC0", tile=1.1, line="#D9BF98")
def markt(r):
    fachwerk(r, -3.6, 3.6, 17, 7.4, "#E2694C", shop=True)
    # Laden: Quantencomputer im Schaufenster, Markise, Schild
    r.poly([(-3.2, 16.9, 0.35), (3.2, 16.9, 0.35), (3.2, 16.9, 2.75), (-3.2, 16.9, 2.75)], "#DFF6FF"); 
    for x in (-2.1, 0, 2.1):
        with r.part(("spin", "z", (x, 16.2, 0), 40, x * 60)): r.kryo(x, 16.2, 2.6, 0.36)
    for i in range(12): x = -3.6 + i * 0.6; r.poly([(x, 16.95, 3.55), (x + 0.6, 16.95, 3.55), (x + 0.6, 15.3, 2.85), (x, 15.3, 2.85)], "#35B98A" if i % 2 else "#FFFFFF", 0.7); r.disc(x + 0.3, 15.28, 2.85, 0.3, "#35B98A" if i % 2 else "#FFFFFF", a0=math.pi, a1=TAU, n=10)
    r.box(-2.5, 2.5, 16.5, 16.8, 3.7, 4.55, "#39406B"); r.text("QUANTEN-LADEN", 0, 16.42, 4.12, 0.5, "#FFE27A", 0.06)
    fachwerk(r, -10.4, -4.2, 15, 6.2, "#7C8FF0", wall="#FFE9C9"); fachwerk(r, 4.2, 10.4, 15, 6.4, "#5CBFA0", wall="#FFF0F0")
    fachwerk(r, -15.5, -10.8, 11, 5.6, "#E2694C"); fachwerk(r, 10.8, 15.5, 11, 5.6, "#D98B4C", wall="#FFE9C9")
    # Kirchturm mit Uhr
    r.box(-8.4, -4.8, 30, 33.6, 0, 17, "#FFF1D8"); r.clock(-6.6, 29.5, 14.2, 1.25, "#C96F4A", mode="tick"); r.cyl(-6.6, 31.8, 17, 24.5, 2.6, "#5C9E93", 0.03, n=4 * 4); r.sph(-6.6, 31.8, 24.6, 0.25, "#F6C33B")
    # Laternen, Brunnen, Fahnenkette, Blumenkübel
    for sx in (-1, 1):
        r.cyl(sx * 3.1, 4.2, 0, 3.1, 0.07, "#39406B", n=10); r.cb(sx * 3.1, 4.2, 3.1, 0.42, 0.42, 0.55, "#FFE9A0"); r.cyl(sx * 3.1, 4.2, 3.65, 3.95, 0.36, "#39406B", 0.04, n=4 * 4)
        r.cyl(sx * 2.7, 2.2, 0, 0.55, 0.38, "#C96F4A", 0.5, n=22); [r.sph(sx * 2.7 + math.cos(a) * 0.26, 2.2 + math.sin(a) * 0.26, 0.72, 0.24, c, n=12) for a, c in ((0, "#F05A6E"), (2.1, "#FFD34E"), (4.2, "#F48CC0"))]
    for j, (y, z) in enumerate(((8.5, 6.4), (12.5, 8.2))):
        pt = [(-6 + i * 1.0, y, z - 1.0 * math.sin(math.pi * i / 12)) for i in range(13)]; r.path(pt, 1)
        for i in range(12):
            a, b = pt[i], pt[i + 1]; m = tuple((p + q) / 2 for p, q in zip(a, b))
            with r.part(("swing", "x", m, 16, 0.8, i * 0.6)): r.poly([(a[0] + 0.12, y, a[2]), (b[0] - 0.12, y, b[2]), (m[0], y, m[2] - 0.75)], ["#1F1F1F", "#E23A3A", "#FFCB1F"][i % 3], 0.7)
    for i, (x, y, z, k) in enumerate(((6, 40, 20, 2.0), (-1, 44, 25, 2.2), (-11, 40, 27, 1.8))): r.cloud(x, y, z, k, 0.9, i * 1.6)
    for i in range(3):
        with r.part(("loop", (22, 0, 1.5), 7.5, i * 0.07 + 0.1), ("bob", (0, 0, 0.25), 1.1, i)):
            x, y, z = -11 + i * 0.8, 14 - i, 11 + i * 0.5
            for s_ in (-1, 1):
                with r.part(("swing", "y", (x, y, z), 26, 2.6, i if s_ > 0 else i + math.pi)): r.poly([(x, y, z), (x + s_ * 0.55, y, z + 0.18), (x + s_ * 0.5, y, z - 0.02)], "#FFFFFF", 0.8)


@room("kuppel", top="#6FBEFF", bot="#EAF6FF", gnd="#B4E296", tile=0, line="#A3D586")
def kuppel(r):
    r.poly([(-2.1, -20, 0.012), (2.1, -20, 0.012), (2.1, 18, 0.012), (-2.1, 18, 0.012)], "#F7EEDD", 0.8)
    for i in range(5): r.box(-13 + i * 0.4, 13 - i * 0.4, 18 + i * 0.6, 38, i * 0.28, (i + 1) * 0.28, "#FFFFFF" if i % 2 else "#EDEFF8")
    r.box(-12.4, 12.4, 22.6, 38, 1.4, 7.4, "#FFFFFF"); r.box(-12.8, 12.8, 22.3, 38, 7.4, 8.0, "#E4E8F5")
    for sx in (-1, 1): r.window_grid(*sorted((sx * 4.8, sx * 12)), 22.55, 1.9, 7.0, 5, 2, "#A8D4F7", 0.5, 0.35)
    r.box(-4.4, 4.4, 20.8, 22.6, 6.8, 7.8, "#FFFFFF"); r.poly([(-4.6, 20.7, 7.8), (4.6, 20.7, 7.8), (0, 20.7, 9.6)], "#EDEFF8")
    for i in range(6): r.cyl(-3.75 + i * 1.5, 21.4, 1.4, 6.8, 0.3, "#FFFFFF", 0.26, n=18)
    r.cyl(0, 30, 8, 9.2, 5.0, "#E4E8F5", n=48); r.cyl(0, 30, 9.2, 12.6, 4.1, "#FFFFFF", n=48, ribs=18); r.cyl(0, 30, 12.6, 13.1, 4.5, "#E4E8F5", n=48)
    pr, pz = 4.1, 13.1
    for k in range(1, 8): t = k / 8 * math.pi / 2; q, z = 4.1 * math.cos(t), 13.1 + 5.0 * math.sin(t); r.cyl(0, 30, pz, z, pr, "#FFFFFF", q, n=40, edge=0, ribs=16); pr, pz = q, z
    r.cyl(0, 30, pz, pz + 1.6, 0.8, "#E4E8F5", n=20); r.cyl(0, 30, pz + 1.6, pz + 3.0, 0.75, "#F6C33B", 0.05, n=20)
    usf = ["#E23A4E", "#FFFFFF"] * 3 + ["#E23A4E"]
    for x, y, z, w, h in ((-3.9, 5.2, 4.3, 2.0, 1.25), (2.7, 9.5, 5.6, 2.3, 1.45)):
        r.flag(x, y, z, w, h, usf, amp=0.26); n = 4
        for i in range(n): u0, u1 = i * 0.1, (i + 1) * 0.1; r._put(r.flat, [(x + w * u0, y - 0.02, z + h * 0.43), (x + w * u1, y - 0.02, z + h * 0.43), (x + w * u1, y - 0.02, z + h), (x + w * u0, y - 0.02, z + h)], [(0, 1, 2), (0, 2, 3)], "#2F4BA0", wave=[0.26 * u0, 0.26 * u1, 0.26 * u1, 0.26 * u0])
    for sx in (-1, 1):
        r.tree(sx * 4.5, 8.0 + sx, 3.8, "#FFB3CE", sx, "#8A5A44"); r.tree(sx * 6.6, 14, 4.8, "#FF9FC0", 2 * sx, "#8A5A44"); r.tree(sx * 3.7, 2.6 if sx > 0 else 13, 2.6, "#FFC6DA", sx, "#8A5A44")
    for i in range(22):      # Kirschblüten
        x, y, z = ((i * 0.618) % 1 - 0.5) * 9, 1.5 + (i * 1.7) % 9, 6.5
        with r.part(("loop", (2.2, 0, -6.6), 4.6 + (i % 4) * 0.5, (i * 0.37) % 1), ("spin", "yx"[i % 2], (x, y, z), 150, i * 50)): r.disc(x, y, z, 0.09, "#FF9FC0", n=8, edge=0.4)
    for i, (x, y, z, k) in enumerate(((-8, 44, 20, 2.0), (9, 46, 24, 2.4), (-3, 50, 30, 2.0))): r.cloud(x, y, z, k, 1.0, i * 1.6)


@room("tresor", top="#F9D48E", bot="#FFF6E0", gnd="#F0DDB4", tile=1.8, line="#DCC289")
def tresor(r):
    Z, RO = 5.4, 4.3; r.box(-12, -4.9, 15, 16, 0, 15, "#8FA0C2"); r.box(4.9, 12, 15, 16, 0, 15, "#8FA0C2"); r.box(-4.9, 4.9, 15, 16, Z + 4.9, 15, "#8FA0C2"); r.box(-4.9, 4.9, 15, 16, 0, Z - 4.9 if Z > 4.9 else 0.02, "#8FA0C2")
    n = 48                    # runde Öffnung
    for i in range(n):
        a, b = TAU * i / n, TAU * (i + 1) / n; sq = lambda t: 4.9 / max(abs(math.cos(t)), abs(math.sin(t))); A, B = sq(a), sq(b)
        r.poly([(RO * math.cos(a), 14.98, Z + RO * math.sin(a)), (A * math.cos(a), 14.98, Z + A * math.sin(a)), (B * math.cos(b), 14.98, Z + B * math.sin(b)), (RO * math.cos(b), 14.98, Z + RO * math.sin(b))], "#8FA0C2", 0)
    r.torus(0, 14.95, Z, RO + 0.1, 0.24, "#F6C33B")
    # leerer Innenraum: ein Spinnennetz und eine letzte Münze
    r.box(-5, 5, 21, 21.4, 0, 11, "#FFE7B5"); [r.box(*sorted((sx * 4.6, sx * 5)), 16, 21, 0, 11, "#F2CF8C") for sx in (-1, 1)]
    for z in (3.2, 6.0): r.box(-3.8, 3.8, 20.2, 21, z, z + 0.16, "#C98B4C")
    for q in (0.6, 1.2, 1.8): r.path([(-4.4 + q * math.cos(a), 20.9, 9.4 - q * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)], 0.9, "#A98F5C")
    for a in np.linspace(0, math.pi / 2, 5): r.ln((-4.4, 20.9, 9.4), (-4.4 + 2.1 * math.cos(a), 20.9, 9.4 - 2.1 * math.sin(a)), 0.9, "#A98F5C")
    with r.part(("spin", "z", (1.4, 20.6, 0), 70, 0)): r.cyl(1.4, 3.75, 20.55, 20.65, 0.35, "#F6C33B", axis="y", n=24)
    # Tresortür schwingt auf
    with r.part(("turnto", "z", (-RO - 0.2, 14.7, 0), 0, -66, 0.1, 1.6)):
        r.cyl(0, Z, 14.0, 14.8, RO - 0.06, "#B9C6E2", axis="y", n=56); r.torus(0, 13.98, Z, RO - 0.5, 0.1, "#7D8DB2"); r.disc(0, 13.95, Z, RO - 0.9, "#D5DEF2")
        for i in range(12): a = TAU * i / 12; r.disc(math.cos(a) * (RO - 0.45), 13.9, Z + math.sin(a) * (RO - 0.45), 0.15, "#F6C33B", n=14)
        with r.part(("spin", "y", (0, 13.6, Z), -160, 0)):
            r.torus(0, 13.5, Z, 1.25, 0.11, "#F05A6E")
            for i in range(5): a = TAU * i / 5; r.pipe([(0, 13.5, Z), (1.6 * math.cos(a), 13.5, Z + 1.6 * math.sin(a))], 0.08, "#F05A6E"); r.sph(1.62 * math.cos(a), 13.5, Z + 1.62 * math.sin(a), 0.17, "#F6C33B", n=14)
    for sx in (-1, 1):        # Schließfächer
        r.box(*sorted((sx * 4.6, sx * 5.4)), 1.5, 15, 0, 9, "#9DB0D6")
        for i in range(8):
            for j in range(9):
                x = sx * 4.58; y, z = 1.7 + j * 1.45, 0.25 + i * 1.08; r.poly([(x, y, z), (x, y + 1.25, z), (x, y + 1.25, z + 0.9), (x, y, z + 0.9)], ["#C8D4EE", "#B7C6E8", "#F9DC9A"][(i * 5 + j * 3) % 3], 0.7); r.disc_x = None
                r.poly([(x - sx * 0.02, y + 0.95, z + 0.35), (x - sx * 0.02, y + 1.1, z + 0.35), (x - sx * 0.02, y + 1.1, z + 0.55), (x - sx * 0.02, y + 0.95, z + 0.55)], "#C98B14", 0)
        # umgekippter Geldsack + Motten
        r.sph(sx * 2.8, 3.4, 0.42, 0.55, "#C98B4C", sz=0.78); r.cyl(sx * 2.8 + sx * 0.0, 3.4, 0.76, 1.05, 0.2, "#A8703F", 0.32, n=16); r.disc(sx * 2.8, 2.83, 0.45, 0.22, "#FFE9A0", n=18)
        for i in range(2):
            c = (sx * 2.8, 3.2, 1.7)
            with r.part(("orbit", c, 0.55, 0.45, 0.35 + 0.1 * i, i * 3 + sx)): r.poly([(c[0], c[1], c[2]), (c[0] - 0.13, c[1], c[2] + 0.12), (c[0] - 0.13, c[1], c[2] - 0.05)], "#8C7BE8", 0.5); r.poly([(c[0], c[1], c[2]), (c[0] + 0.13, c[1], c[2] + 0.12), (c[0] + 0.13, c[1], c[2] - 0.05)], "#8C7BE8", 0.5)
    for x in (-7.5, 7.5): r.box(x - 0.5, x + 0.5, 6, 6.6, 11.6, 12.0, "#FFFFFF")


@room("achterbahn", top="#FFB79A", bot="#FFF1DA", gnd="#C9E6A2", tile=0, line="#A3D586")
def achterbahn(r):
    prof = lambda x: 13.5 - 0.0 if x < -7 else 13.5 - 11.8 * (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x + 7) / 11))) + (2.6 * math.sin((x - 4) * 0.75) if x > 4 else 0)
    X = np.arange(-16, 18.1, 0.8); Y = 17
    for dy, c in ((-0.5, "#F05A6E"), (0.5, "#F05A6E")): r.pipe([(x, Y + dy, prof(x)) for x in X], 0.13, c)
    r.pipe([(x, Y, prof(x) - 0.55) for x in X], 0.17, "#7C6BD6")
    for i, x in enumerate(X):
        z = prof(x); r.ln((x, Y - 0.5, z), (x, Y, z - 0.55), 2); r.ln((x, Y + 0.5, z), (x, Y, z - 0.55), 2)
        if i % 3 == 0: r.cyl(x, Y, 0, z - 0.55, 0.12, "#FFFFFF", n=10, edge=0); 
        if i % 3 == 0 and i + 3 < len(X): 
            z2 = prof(X[i + 3]); h = 0
            while h < min(z, z2) - 1.2: r.ln((x, Y, h), (X[i + 3], Y, min(h + 2.6, z2 - 0.6)), 1.6, "#9AA3BE"); r.ln((X[i + 3], Y, h), (x, Y, min(h + 2.6, z - 0.6)), 1.6, "#9AA3BE"); h += 2.6
    for i in range(3):       # Zug stürzt hinab
        with r.part(("ride", -11, 17, i * 1.35, 3.4)):
            r.box(-0.55, 0.55, Y - 0.6, Y + 0.6, 0.15, 0.95, ["#FFD34E", "#5CC9C0", "#FF9F6E"][i]); [r.cyl(x, 0.12, Y - 0.72, Y - 0.6, 0.18, "#39406B", axis="y", n=14) for x in (-0.35, 0.35)]; r.sph(0, Y - 0.1, 1.25, 0.3, "#FFF6E3", n=14)
    # Riesenrad
    c = (5.2, 24, 9.5)
    with r.part(("spin", "y", c, 16, 0)):
        for dy in (-0.3, 0.3): r.torus(c[0], c[1] + dy, c[2], 6.2, 0.1, "#5E86F0", n=64)
        for i in range(12): a = TAU * i / 12; r.ln(c, (c[0] + 6.2 * math.cos(a), c[1], c[2] + 6.2 * math.sin(a)), 2.4, "#5E86F0")
    for i in range(12):
        a = 360 * i / 12
        with r.part(("wheel", c, 6.2, 16, a)): r.box(-0.55, 0.55, c[1] - 0.6, c[1] + 0.4, -1.3, -0.35, ["#FFD34E", "#F05A6E", "#5CC9A7", "#F48CC0"][i % 4]); r.ln((-0.5, c[1], -0.35), (0, c[1], 0)); r.ln((0.5, c[1], -0.35), (0, c[1], 0))
    r.pipe([(c[0] - 3, 23.4, 0), (c[0], 23.4, c[2]), (c[0] + 3, 23.4, 0)], 0.17, "#39406B")
    for sx in (-1, 1):       # Zelte + Ballons
        x, y = sx * 5.0, 8.5; r.cyl(x, y, 0, 2.3, 1.7, "#FFFFFF", n=16); [r.poly([(x + 1.72 * math.cos(a), y + 1.72 * math.sin(a), 0), (x + 1.72 * math.cos(a + TAU / 16), y + 1.72 * math.sin(a + TAU / 16), 0), (x + 1.72 * math.cos(a + TAU / 16), y + 1.72 * math.sin(a + TAU / 16), 2.3), (x + 1.72 * math.cos(a), y + 1.72 * math.sin(a), 2.3)], "#F05A6E" if sx < 0 else "#5E86F0", 0.4) for a in [TAU * i / 8 for i in range(8)]]; r.cyl(x, y, 2.3, 4.2, 2.05, "#FFD34E", 0.04, n=16, ribs=8); r.flag(x, y, 4.2, 0.8, 0.4, ["#F05A6E"], pole=False, amp=0.12)
        for i, col in enumerate(("#F05A6E", "#FFD34E", "#5CC9A7")):
            with r.part(("swing", "y", (sx * 3.1, 4.2, 0.6), 7, 0.4, i * 1.4 + sx)): bx = sx * 3.1 + (i - 1) * 0.55; r.ln((sx * 3.1, 4.2, 0.6), (bx, 4.2, 2.6 + (i % 2) * 0.4), 1); r.sph(bx, 4.2, 3.0 + (i % 2) * 0.4, 0.4, col, sz=1.2, n=18)
        r.cb(sx * 3.1, 4.2, 0, 0.5, 0.5, 0.6, "#7C6BD6")
    for i, (x, y, z, k) in enumerate(((-7, 38, 20, 2.0), (8, 40, 25, 2.2), (0, 44, 29, 2.0))): r.cloud(x, y, z, k, 1.0, i * 1.6, "#FFF6EC")


@room("buehne", top="#83D6EC", bot="#FFF7E3", gnd="#D9F0C4", tile=0, line="#A3D586")
def buehne(r):
    r.cyl(0, 0, 0.0, 0.02, 3.2, "#FFE9A8", n=60); r.cyl(0, 0, 0.02, 0.03, 2.7, "#FFF6D6", n=60)
    for i in range(3): a = math.radians(-40 + 40 * i)
    for i, (x, y, h, c) in enumerate(((-9, 34, 5, "#A8DC9A"), (6, 38, 7, "#8FCF9C"), (15, 36, 5, "#B9E3A0"), (-17, 40, 8, "#8FCF9C"), (0, 44, 6, "#9ED8A8"))): r.sph(x, y, -1, h * 1.3, c, sz=0.75, n=36)
    # Boom: Rakete startet links
    r.cyl(-3.9, 9, 0, 0.35, 1.7, "#8894AE", n=32); r.box(-6.3, -5.8, 9, 9.5, 0, 6.2, "#F05A6E"); [r.path([(-6.3, 8.98, z), (-5.8, 8.98, z + 0.9)], 1.5) for z in np.arange(0, 5.4, 0.9)]
    with r.part(("launch", 1.0)): rakete(r, -3.9, 9, 1.0, 1.35)
    for i in range(12):
        a = i * 2.4
        with r.part(("puff", (math.cos(a) * 2.0, 0.4 * math.sin(a), 0.9), 1.9, (i * 0.31) % 1, (-3.9, 9, 0.6), 0.3, 1.5)): r.sph(-3.9, 9, 0.6, 0.62, "#FFFFFF" if i % 3 else "#FFE3C2", n=16)
    # Blase: Seifenblasen rechts aus der Maschine
    r.cb(3.6, 6.5, 0, 1.4, 1.1, 1.0, "#F48CC0"); r.cyl(3.6, 6.5, 1.0, 1.6, 0.25, "#FFD34E", 0.5, n=20)
    for i in range(12):
        s_ = 0.35 + 0.16 * (i % 4)
        with r.part(("puff", ((-1) ** i * (0.5 + 0.3 * (i % 3)), 0.3 * (i % 3), 7.5), 4.4, i / 12, (3.6, 6.5, 1.7), 0.35, 1.0)): r.sph(3.6, 6.5, 1.7, s_, ["#FFC2E0", "#C6E9FF", "#E2D4FF"][i % 3], n=20); r.sph(3.6 - s_ * 0.38, 6.5 - s_ * 0.75, 1.7 + s_ * 0.38, s_ * 0.2, "#FFFFFF", n=10)
    for i, (x, y, z, k, cs) in enumerate(((-6.5, 26, 12, 2.1, ("#F05A6E", "#FFE9A8")), (6.8, 28, 15, 2.4, ("#7C6BD6", "#FFD34E")), (0.8, 40, 21, 2.2, ("#35B98A", "#FFFFFF")))):       # Heißluftballons
        with r.part(("bob", (0.5, 0, 0.7), 0.12, i * 2)):
            r.sph(x, y, z, k, cs[0], sz=1.12, n=32)
            for j in range(6): a = TAU * j / 6 + 0.26; P = [(x + 1.015 * k * math.sin(t) * math.cos(a + d), y + 1.015 * k * math.sin(t) * math.sin(a + d), z + 1.137 * k * math.cos(t)) for d in (-0.24, 0.24) for t in np.linspace(0.08, 2.75, 12)]; r._put(r.flat, P, [q for t in range(11) for q in ((t, t + 1, 12 + t + 1), (t, 12 + t + 1, 12 + t))], cs[1])
            [r.ln((x + d * k * 0.35, y, z - k * 0.98), (x + d * k * 0.2, y, z - k * 1.55), 1) for d in (-1, 1)]; r.cb(x, y, z - k * 1.95, k * 0.5, k * 0.4, k * 0.4, "#B0733F")
    for sx in (-1, 1): r.tree(sx * 6.6, 15, 4.2, "#6CC98C", sx); r.tree(sx * 9.5, 20, 5.0, "#57BE82", 2 * sx)
    for j, (y, z) in enumerate(((20, 9.4), )):
        pt = [(-10.8 + i * 1.8, y, z - 1.4 * math.sin(math.pi * i / 12)) for i in range(13)]; r.path(pt, 1)
        for i in range(12):
            a, b = pt[i], pt[i + 1]; m = tuple((p + q) / 2 for p, q in zip(a, b))
            with r.part(("swing", "x", m, 16, 0.8, i * 0.6)): r.poly([(a[0] + 0.2, y, a[2]), (b[0] - 0.2, y, b[2]), (m[0], y, m[2] - 1.3)], ["#35B98A", "#FFD34E", "#F05A6E", "#5E86F0"][i % 4], 0.7)
    for i, (x, y, z, k) in enumerate(((-10, 46, 24, 2.2), (10, 48, 22, 2.2), (-2, 50, 32, 2.4))): r.cloud(x, y, z, k, 1.0, i * 1.6)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--only"); ap.add_argument("--blend", action="store_true"); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True)
    mp = out / "worlds.json"; meta = json.loads(mp.read_text()) if a.only and mp.exists() else {}
    for n, (f, st) in R.items():
        if a.only and n not in a.only.split(","): continue
        r = Room(); f(r); cat = lambda l: np.concatenate(l) if l else np.zeros((0, 14), "f4")
        np.savez(out / f"{n}.npz", flat=cat(r.flat), smooth=cat(r.smooth), line=cat(r.line)); meta[n] = dict(style=st, parts=[[[*o] for o in p] for p in r.parts])
        print(n, len(r.parts), "Teile", sum(map(len, r.flat)) // 3, sum(map(len, r.smooth)) // 3, sum(map(len, r.line)) // 3)
        if a.blend:            # zum Ansehen in Blender: ein Objekt je Ort mit Farben
            v = np.concatenate([cat(r.flat), cat(r.smooth)]); me = bpy.data.meshes.new(n); me.from_pydata(v[:, :3].tolist(), [], np.arange(len(v)).reshape(-1, 3).tolist()); ca = me.color_attributes.new("Farbe", "FLOAT_COLOR", "POINT"); ca.data.foreach_set("color", np.hstack([v[:, 6:9] ** 2.2, np.ones((len(v), 1), "f4")]).ravel()); bpy.context.collection.objects.link(bpy.data.objects.new(n, me))
    mp.write_text(json.dumps(meta, default=float))
    if a.blend: bpy.ops.wm.save_as_mainfile(filepath=str(out / "welten.blend"))


if __name__ == "__main__":
    main()
