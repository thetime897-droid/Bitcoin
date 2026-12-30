"""Hochhäuser mit echten Fenstern, Pfeilern und Dachaufbau (Wall Street): jedes Fenster eine eigene Scheibe, ein Teil ist erleuchtet."""
import math
import bpy
import numpy as np
import real as r


def _mat():
    if "turmrahmen" in r.M: return
    r.stoff("turmrahmen", "#15181F", .30, .55, relief=.03, fleck=.04, lack=.3); r.stoff("turmgold", "#EDB341", .22, 1.0, relief=.02, fleck=.05); r.stoff("scheibe0", "#2E3136", .07, .92, relief=0, fleck=0, lack=.6); r.stoff("scheibe1", "#4B4F56", .05, .92, relief=0, fleck=0, lack=.6); r.stoff("scheibe2", "#737880", .06, .92, relief=0, fleck=0, lack=.6)
    m = bpy.data.materials.new("fensterlicht"); r.M["fensterlicht"] = m; k = r.K(m); k.b.inputs["Base Color"].default_value = (.9, .6, .25, 1); k.b.inputs["Roughness"].default_value = .15; k.b.inputs["Emission Color"].default_value = (1, .68, .30, 1); k.b.inputs["Emission Strength"].default_value = 1.6


def licht(schluessel):
    """Fensterlicht über die Zeit: [(Sekunde, Stärke)]"""
    _mat(); n = next(x for x in r.M["fensterlicht"].node_tree.nodes if x.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    for t, v in schluessel: n.default_value = v; n.keyframe_insert("default_value", frame=t * 30)


def turm(x, y, b, h, saat=1, stil="stufen", gold=True, tief=None, unten=.12):
    """b = Breite, h = Höhe; unten = so viel steckt im Boden (zum Hochschießen)"""
    _mat(); q = np.random.default_rng(saat); t = tief or b; V, FL, MI = [], [], []; MA = [r.M[k] for k in ("turmrahmen", "turmgold", "scheibe0", "scheibe1", "scheibe2", "fensterlicht")]
    def box(x0, x1, y0, y1, z0, z1, m): n = len(V); V.extend((a, c, d) for a in (x0, x1) for c in (y0, y1) for d in (z0, z1)); FL.extend([tuple(n + i for i in f) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]); MI.extend([m] * 6)
    if stil == "stufen": E = [(1., 1., -unten, h * .50), (.80, .80, h * .50, h * .72), (.58, .58, h * .72, h * .86), (.34, .34, h * .86, h * .94)]
    elif stil == "schlank": E = [(1., 1., -unten, h * .80), (.84, .84, h * .80, h * .95)]
    else: E = [(1., 1., -unten, h * .97)]
    sp = .0100; et = .0088; pf = .0011
    for n, (kx, ky, z0, z1) in enumerate(E):
        X, Y = b * kx / 2, t * ky / 2; box(-X + .001, X - .001, -Y + .001, Y - .001, z0, z1, 0); nz = max(1, int((z1 - max(0, z0)) / et)); za = max(0, z0); dz = (z1 - za) / nz
        for seite, L in ((0, X), (1, X), (2, Y), (3, Y)):
            m = max(3, int(round(2 * L / sp))); du = 2 * L / m; P = (lambda u, w, a: (u, -Y - a, w)) if seite == 0 else (lambda u, w, a: (-u, Y + a, w)) if seite == 1 else (lambda u, w, a: (X + a, u, w)) if seite == 2 else (lambda u, w, a: (-X - a, -u, w)); etage = q.random(nz)
            for j in range(nz):
                w0, w1 = za + j * dz + dz * .16, za + (j + 1) * dz - dz * .10; quote = .42 if etage[j] < .07 else .055
                for i in range(m):
                    u0, u1 = -L + i * du + pf * .5, -L + (i + 1) * du - pf * .5; k = len(V); s, s2 = q.normal(0, .00016, 2); V.extend((P(u0, w0, -.0004 + s + s2), P(u1, w0, -.0004 - s + s2), P(u1, w1, -.0004 - s - s2), P(u0, w1, -.0004 + s - s2))); FL.append((k, k + 1, k + 2, k + 3)); MI.append(5 if q.random() < quote else int(q.choice([2, 3, 4], p=[.5, .33, .17])))
            for i in range(m + 1):                                                   # Pfeiler stehen vor der Fassade
                u = -L + i * du; g = gold and (i % 4 == 0 or i == m); w = pf * (1.0 if g else .62); a, c = P(u - w / 2, 0, -.0006), P(u + w / 2, 0, .0019 if g else .0011); box(min(a[0], c[0]), max(a[0], c[0]), min(a[1], c[1]), max(a[1], c[1]), z0, z1, 1 if g else 0)
        box(-X - .0016, X + .0016, -Y - .0016, Y + .0016, z1, z1 + .0032, 1 if gold else 0); box(-X + .003, X - .003, -Y + .003, Y - .003, z1 + .0032, z1 + .0036, 0)
    zt = E[-1][3]; X = b * E[-1][0] / 2
    if stil == "stufen": box(-X * .5, X * .5, -X * .5, X * .5, zt, zt + h * .025, 1)
    elif stil == "flach": box(-X * .6, X * .3, -X * .4, X * .4, zt, zt + .012, 0); box(X * .45, X * .75, -X * .3, X * .3, zt, zt + .007, 0)
    me = bpy.data.meshes.new("turm"); me.from_pydata(V, [], FL); [me.materials.append(m) for m in MA]; me.polygons.foreach_set("material_index", np.array(MI, "i4")); me.update(); o = bpy.data.objects.new("turm", me); bpy.context.scene.collection.objects.link(o); o.location = (x, y, 0); o["ebene"] = "fest"
    if stil != "flach": s = r.zyl(x, y, zt, zt + h * (.17 if stil == "stufen" else .10), .0022, r.M["turmgold"], .0003, 12); s.parent = o; s.matrix_parent_inverse = o.matrix_world.inverted() if False else __import__("mathutils").Matrix.Translation(-o.location)
    return o
