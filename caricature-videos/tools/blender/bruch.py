"""Bruch und Splitter: zerlegt gewölbte Körper in echte Bruchstücke (für F.physik) und wirft kleine Brocken auf Wurfbahnen."""
import math
import bmesh, bpy
import numpy as np
from mathutils import Vector
import real as r


def zerlege(o, n, innen, saat=1, unruhe=.35, richtung=None):
    """Körper → n gewölbte Bruchstücke, Drehpunkt im Schwerpunkt, frische Bruchflächen mit Material „innen“"""
    q = np.random.default_rng(saat); bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); L = [bm]; ma = list(o.data.materials) + [innen]
    def mass(b): a = np.array([v.co for v in b.verts]); return a.min(0), a.max(0)
    while len(L) < n:
        k = max(range(len(L)), key=lambda i: np.prod(np.subtract(*mass(L[i])[::-1]))); b = L.pop(k); lo, hi = mass(b); d = hi - lo; m = lo + d * q.uniform(.34, .66, 3); no = np.zeros(3); no[int(np.argmax(d * q.uniform(.75, 1.25, 3)))] = 1; no = no + q.normal(0, unruhe, 3); no = Vector(no / np.linalg.norm(no))
        for s in (1, -1):
            c = b.copy(); g = bmesh.ops.bisect_plane(c, geom=[*c.verts, *c.edges, *c.faces], plane_co=Vector(m), plane_no=no * s, clear_outer=True); e = [x for x in g["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
            if len(e) >= 3:
                f = bmesh.ops.contextual_create(c, geom=e)["faces"]
                for x in f: x.material_index = len(ma) - 1; x.smooth = False
            if len(c.verts) >= 4: L.append(c)
        b.free()
    R = []
    for i, b in enumerate(L):
        c = Vector(np.mean([v.co for v in b.verts], 0)); bmesh.ops.translate(b, verts=b.verts, vec=-c); bmesh.ops.recalc_face_normals(b, faces=b.faces); [setattr(x, "smooth", False) for x in b.faces]; me = bpy.data.meshes.new("stueck"); b.to_mesh(me); b.free(); [me.materials.append(x) for x in ma]; p = bpy.data.objects.new("stueck", me); bpy.context.scene.collection.objects.link(p); p.location = c; p["ebene"] = "fest"; R.append(p)
    bpy.data.objects.remove(o); bpy.context.view_layer.update(); return R


def brocken(mat, groesse, saat=1, arten=5):
    """kleine kantige Steinchen als Vorlage"""
    q = np.random.default_rng(saat); V = []
    for i in range(arten):
        o = r.kasten(-.5, .5, -.5, .5, -.5, .5, mat, 0); me = o.data
        for v in me.vertices: v.co = Vector((np.array(v.co) * q.uniform(.55, 1.15, 3) + q.normal(0, .10, 3)) * groesse * (1, .8, .55))
        o["ebene"] = "vorlage"; o.location = (0, 0, -9); V.append(o)
    return V


def spritzer(F, V, t, orte, n, tempo=(.5, 1.0), hoch=(.7, 1.5), g=9.81, saat=1, bleibt=True, langsam=1., gr=(.5, 1.6)):
    """n Brocken je Ort springen zur Zeit t heraus, fliegen echte Wurfbahnen, prallen einmal und bleiben liegen; langsam < 1 = Zeitlupe"""
    q = np.random.default_rng(saat)
    for (x, y, rad) in orte:
        for _ in range(n):
            o = V[q.integers(len(V))].copy(); bpy.context.scene.collection.objects.link(o); o["ebene"] = "fest"; a = q.uniform(0, math.tau); s = q.uniform(*gr); o.scale = (s,) * 3; p0 = np.array((x + rad * math.cos(a), y + rad * math.sin(a), .001)); v = np.array((math.cos(a), math.sin(a), 0)) * q.uniform(*tempo); v[2] = q.uniform(*hoch); w = q.uniform(-14, 14, 3); r0 = q.uniform(0, 6, 3); te = 2 * v[2] / g; t0 = t + q.uniform(0, .07); h0 = .3 * max(abs(np.array(o.dimensions))) if False else .0012 * s
            def b(z, p0=p0, v=v, w=w, r0=r0, te=te, t0=t0, S=np.array(o.scale), h0=h0):
                u = (z - t0) * langsam
                if u < 0: return None
                if u < te: return p0 + v * u - (0, 0, .5 * g * u * u) + (0, 0, h0), r0 + w * u, S
                k = u - te; e = te * .32; p = p0 + v * te; p[2] = h0; f = min(k, e)
                return p + np.array((v[0] * .45, v[1] * .45, 0)) * f + (0, 0, max(0, v[2] * .32 * f - .5 * g * f * f)), r0 + w * te + w * .5 * f, S
            T = F.obj(o); T.b = b
