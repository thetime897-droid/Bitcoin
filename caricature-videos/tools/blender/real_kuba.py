"""Szenen „Kuba-Angriff, echt“: fotorealistische Platten (Hintergrund + Tiefe) und Freisteller für tools/realcomp.py.

    REAL=/tmp/claude-0/real /tmp/claude-0/bpyenv/bin/python tools/blender/real_kuba.py ZIEL szene[,szene] [entwurf|fertig] [--nur fest,jet]
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import real as r  # noqa: E402
import bpy  # noqa: E402

ebene, stoff, kasten, zyl, rohr, kugel, dreh, netz, flaeche, gruppe, kopie, TEX, REAL = r.ebene, r.stoff, r.kasten, r.zyl, r.rohr, r.kugel, r.dreh, r.netz, r.flaeche, r.gruppe, r.kopie, r.TEX, r.REAL
B = REAL / "bild"; SAT = REAL / "sat"; S = {}


def szene(name, **k):
    def d(f): S[name] = (f, k); return f
    return d


# ------------------------------------------------------------------------------------------------ gemeinsame Kulissen
def terrasse(y1=2.6, x=9, z=0.0, tex="concrete_floor_worn_001"):
    """Betonkante im Vordergrund, auf der der Panda steht"""
    C = stoff("terrasse", "#A29D95", 0.75, 0, tex=tex, hell=2.7, skala=0.22, relief=0.35, fleck=0.25); kasten(-x, x, -9, y1, z - 1.2, z, C, 0.05)
    for i in range(-3, 4): kasten(i * 2.4 - .012, i * 2.4 + .012, -9, y1 + .001, z - .001, z + .002, stoff("fuge", "#4B4843", 0.9, 0, relief=0), 0)


def relief(farbe, wasser, hoehe, x0, x1, y0, z0, laenge, steil0, steil1, quer=0.012, k=0.10, wolke=0.0, saat=1, n=(900, 760), glanz=0.16, links=0.0):
    """Satellitenbild als gewölbtes Relief: unten steil, oben flach bis zum Horizont. Liefert ort(u, v) mit u, v in 0…1 (v = Süd → Nord)"""
    import bpy; H = np.load(SAT / f"{hoehe}.npy"); nx, ny = n; m = 400; T = np.radians(np.interp(np.linspace(0, 1, m), [0, .45, 1], [steil0, steil0 * .55 + steil1 * .45, steil1])); d = laenge / (m - 1); Y = y0 + np.concatenate([[0], np.cumsum(np.cos(T[1:]) * d)]); Z = z0 + np.concatenate([[0], np.cumsum(np.sin(T[1:]) * d)])
    def ort(u, v, h=0.0): a = np.interp(v, np.linspace(0, 1, m), T); X = x0 + (x1 - x0) * u; return np.stack([np.broadcast_to(X, np.shape(a)), np.interp(v, np.linspace(0, 1, m), Y) - np.sin(a) * h, np.interp(v, np.linspace(0, 1, m), Z) + np.cos(a) * h - quer * X * X], -1)
    def gitter(nx, ny, hoch, mat):
        u, v = np.meshgrid(np.linspace(-links, 1, nx), np.linspace(0, 1, ny)); P = ort(u, v, hoch(u, v)).reshape(-1, 3); a = (np.arange(ny - 1)[:, None] * nx + np.arange(nx - 1)).ravel(); f = np.stack([a, a + 1, a + nx + 1, a + nx], -1)
        me = bpy.data.meshes.new("relief"); me.vertices.add(len(P)); me.vertices.foreach_set("co", P.ravel().astype("f4")); me.loops.add(f.size); me.loops.foreach_set("vertex_index", f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set("loop_start", np.arange(0, f.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", np.ones(len(f), bool)); l = me.uv_layers.new(); l.data.foreach_set("uv", np.stack([u.ravel(), v.ravel()], -1)[f.ravel()].ravel().astype("f4")); o = bpy.data.objects.new("relief", me); bpy.context.scene.collection.objects.link(o); return r.leg(o, mat)
    def hoch(u, v): j = np.clip(((1 - v) * (H.shape[0] - 1)).astype(int), 0, H.shape[0] - 1); i = np.clip((u * (H.shape[1] - 1)).astype(int), 0, H.shape[1] - 1); return np.minimum(H[j, i], 1600) / 1600 * k
    M = bpy.data.materials.new("relief"); q = r.K(M)
    def bild(p, col): t = q.n("TexImage", interpolation="Cubic", extension="EXTEND"); t.image = bpy.data.images.load(str(p)); t.image.colorspace_settings.name = "sRGB" if col else "Non-Color"; return t.outputs[0]
    c, w = bild(SAT / f"{farbe}.png", True), bild(SAT / f"{wasser}.png", False); gm = q.n("Gamma", _Gamma=1.25); q.v(c, gm.inputs[0]); q.v(q.mix(1.0, gm.outputs[0], (.62, .62, .62, 1), "MULTIPLY"), q.b.inputs["Base Color"]); ra = q.n("MapRange", _To_Min=0.95, _To_Max=glanz + .14); q.v(w, ra.inputs[0]); q.v(ra.outputs[0], q.b.inputs["Roughness"]); sp = q.n("MapRange", _To_Min=0.15, _To_Max=0.22); q.v(w, sp.inputs[0]); q.v(sp.outputs[0], q.b.inputs["Specular IOR Level"])
    b = q.n("Bump", _Strength=0.35, _Distance=0.03); q.v(c, b.inputs["Height"]); co = q.n("TexCoord"); wn = q.n("TexNoise", _Scale=26.0, _Detail=6.0); q.v(co.outputs["Object"], wn.inputs[0]); b2 = q.n("Bump", _Strength=0.10, _Distance=0.02); q.v(wn.outputs[0], b2.inputs["Height"]); q.v(b.outputs[0], b2.inputs["Normal"]); q.v(b2.outputs[0], q.b.inputs["Normal"]); gitter(nx, ny, hoch, M)
    if wolke:                                                                                  # lockere Wolken mit eigenem Schatten
        W = bpy.data.materials.new("wolken"); q = r.K(W); co = q.n("TexCoord"); mp = q.n("Mapping", _Location=(saat * 7.3, saat * 3.1, 0), _Scale=(1, 1.25, 1)); q.v(co.outputs["Object"], mp.inputs[0]); a = q.n("TexNoise", _Scale=0.42, _Detail=2.0); e = q.n("TexNoise", _Scale=2.1, _Detail=12.0, _Roughness=0.62, _Distortion=0.25)
        for n_ in (a, e): q.v(mp.outputs[0], n_.inputs[0])
        s = q.n("Math", operation="MULTIPLY"); q.v(q.rampe(a.outputs[0], (.50, 0.0), (.72, 1.0)), s.inputs[0]); q.v(q.rampe(e.outputs[0], (.50, 0.0), (.70, 1.0)), s.inputs[1]); t = q.n("Math", operation="MULTIPLY"); q.v(s.outputs[0], t.inputs[0]); t.inputs[1].default_value = wolke; q.v(t.outputs[0], q.b.inputs["Alpha"]); q.b.inputs["Base Color"].default_value = (.93, .94, .96, 1); q.b.inputs["Roughness"].default_value = 1; q.b.inputs["Specular IOR Level"].default_value = 0; gitter(160, 140, lambda u, v: np.full(np.shape(u), .30), W)
    return ort


def dunstband(y, z, b, h, kraft=0.8, farbe=(.78, .88, .98)):
    """weicher Atmosphärenschein am Horizont: durchsichtige Leuchtfläche"""
    m = bpy.data.materials.new("dunst"); q = r.K(m); co = q.n("TexCoord"); sx = q.n("SeparateXYZ"); q.v(co.outputs["UV"], sx.inputs[0]); e = q.n("Emission"); e.inputs[0].default_value = (*farbe, 1); e.inputs[1].default_value = 1.0; t = q.n("BsdfTransparent"); x = q.n("MixShader"); ml = q.n("Math", operation="MULTIPLY"); q.v(q.rampe(sx.outputs[1], (0.0, 0.0), (.22, .30), (.45, .92), (.55, .92), (.78, .22), (.90, .04), (1.0, 0.0)), ml.inputs[0]); ml.inputs[1].default_value = kraft; q.v(ml.outputs[0], x.inputs[0]); q.v(t.outputs[0], x.inputs[1]); q.v(e.outputs[0], x.inputs[2]); q.v(x.outputs[0], q.o.inputs[0]); o = flaeche([(-b, y, z - h / 2), (b, y, z - h / 2), (b, y, z + h / 2), (-b, y, z + h / 2)], m); o["ebene"] = "fest"; return o


def schreibtisch(hinten=9.5, lampe_an=True):
    """Holztisch vor unscharfem Büro mit Fenster; der Panda steht auf dem Tisch"""
    H = stoff("holz", "#8A5E3C", 0.38, 0, tex="wood_table_001", hell=2.7, satt=1.0, ton="#FFD2A0", tonf=1.0, skala=0.16, relief=0.18, fleck=0.15, lack=0.25); kasten(-14, 14, -10, hinten, -.8, 0, H, 0.12)
    W = stoff("wand", "#D9D3C8", 0.9, 0, tex="painted_plaster_wall", hell=1.35, satt=.6, skala=0.10, relief=0.2, fleck=0.08); Y = 34; kasten(-60, -9, Y, Y + 1, -30, 95, W, 0); kasten(12, 60, Y, Y + 1, -30, 95, W, 0); kasten(-9, 12, Y, Y + 1, -30, 1, W, 0); kasten(-9, 12, Y, Y + 1, 27, 95, W, 0); R = stoff("fensterrahmen", "#EDEAE4", 0.4, 0, relief=0.03)
    for x in (-9, 1.5, 12): kasten(x - .5, x + .5, Y - .6, Y + .3, 1, 27, R, 0.08)
    for z in (1, 15, 27): kasten(-9.5, 12.5, Y - .7, Y + .3, z - .45, z + .45, R, 0.08)
    kasten(-10.5, 13.5, Y - 2.4, Y + .3, .2, .8, R, 0.1); G = stoff("regal", "#5B4331", 0.5, 0, tex="wood_table_001", hell=2.3, satt=.8, skala=0.12, relief=0.1); z0 = np.random.default_rng(5)
    for s, x0, x1 in ((0, -24, -13), (1, 16, 27)):                                             # Bücherregale
        for z in range(-6, 30, 6):
            kasten(x0, x1, Y - 4, Y, z - .3, z, G, 0.05); x = x0 + .3
            while x < x1 - 1.2:
                b, h = z0.uniform(.45, 1.1), z0.uniform(3.2, 4.9)
                if z0.random() < .86: c = z0.choice(["#7A2F2B", "#2F4B6B", "#C9B68E", "#3E5B45", "#E3DDCF", "#38383D", "#A66A3A", "#6B7F94"]); kasten(x, x + b * .94, Y - 3.6, Y - .6, z, z + h, stoff("buch" + c, c, 0.65, 0, relief=0.05), 0.04)
                x += b
        for x in (x0, x1): kasten(x - .2, x + .2, Y - 4, Y, -14, 30, G, 0.05)
    flaeche([(-14, Y + 6, -6), (16, Y + 6, -6), (16, Y + 6, 32), (-14, Y + 6, 32)], r.bildstoff("draussen", B / "draussen.png", .9, 1.15)); r.himmel(30, 160, 0.32, 0.0); r.lampe((-13, 2, 15), (0, 5, 1), 8, 4600, "#FFE9CC"); r.lampe((13, -6, 10), (0, 5, 2), 9, 1300, "#F2F4FF"); r.lampe((4, 18, 15), (0, 5, 3), 5, 1100, "#FFFFFF")


def tischpflanze(x, y, k=1.0):
    P = stoff("topf", "#C9C2B6", 0.6, 0, relief=0.2, fleck=0.15); L = stoff("blatt", "#3F6E35", 0.4, 0, relief=0.1, fleck=0.3, koernung=3); dreh([(.7 * k, 0), (.95 * k, 1.5 * k), (1.0 * k, 1.55 * k), (.9 * k, 1.55 * k), (.85 * k, 1.3 * k)], x, y, 0, P); q = np.random.default_rng(3)
    for i in range(34):
        a, e, l = q.uniform(0, math.tau), q.uniform(.35, 1.35), k * q.uniform(1.7, 3.0); v, f = [], []; c = np.array([x, y, 1.4 * k])
        for j in range(9): t = j / 8; p = c + np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e) - .55 * t]) * l * t; s = np.array([-math.sin(a), math.cos(a), 0]) * k * .24 * math.sin(math.pi * min(1, .06 + t * .94)) ** .8; v += [tuple(p - s), tuple(p + s)]
        netz(v, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(8)], L, glatt=True)


# ------------------------------------------------------------------------------------------------ 1 Karte: Jet über echtem Satellitenrelief
KLON, KLAT = (-86, -73), (19, 29)
def kuv(lon, lat): return (lon + 86) / 13, (lat - 19) / 10


@szene("karte", blicke=[(.15, 2.2, 3.6, 94, -2), (.1, -2.4, 4.3, 94, -1), (0, -7.6, 5.0, 94, 0)], frei={"jet": 2}, blende=0.0, rand=1.5, licht=.8)
def karte():
    terrasse(2.4); ort = relief("k_farbe", "k_farbe_w", "k_farbe_h", -5.6, 12.8, 4.2, -2.6, 15.5, 74, 2, wolke=.75, saat=4, k=.22, links=.5, n=(1200, 760))
    r.himmel(40, -150, 1.25, .9, "himmel_puresky"); r.sonne(42, -38, 3.6); dunstband(16.5, 8.4, 40, 4.2, .5)
    with ebene("jet"):
        with gruppe() as g: r.jet()
        g.setz((.35, 6.0, 4.4), (68, -14, -24), .92)
    o = ort(*kuv(-82.35, 23.14), .03); return {"havanna": o.tolist(), "florida": ort(*kuv(-81.3, 26.3), .05).tolist(), "kubaort": ort(*kuv(-78.9, 21.6), .05).tolist(), "usaort": ort(*kuv(-81.6, 27.9), .05).tolist()}


# ------------------------------------------------------------------------------------------------ 2 Post: Smartphone auf dem Schreibtisch
@szene("post", blicke=[(0, -7.2, 4.4, 94.5, 0)], frei={"handy": 1.25, "drohne": 1.4, "rakete": 1.4}, bilder={"handy": ["schirm1", "schirm2", "schirm3"]}, fokus=("handy", .10), rand=1.5)
def post():
    schreibtisch(); tischpflanze(6.4, 11.5, 1.25); kasten(-7.6, -4.4, 8.4, 9.2, 0, .5, stoff("b1", "#2F4B6B", .6, 0, relief=.05), .04); kasten(-7.4, -4.6, 8.3, 9.1, .5, .95, stoff("b2", "#C9B68E", .6, 0, relief=.05), .04)
    with ebene("handy"):
        with gruppe() as g: r.telefon(B / "schirm1.png", 3.9, 7.9)
        g.setz((1.25, 6.4, .08), (-6, 0, -7)); kasten(.35, 2.15, 6.4, 7.6, 0, .30, stoff("staender", "#2B2C30", .35, .6, relief=.03), .05)
    with ebene("drohne"):
        with gruppe() as g: r.drohne()
        g.setz((-1.75, 4.6, 7.2), (-14, 6, 20), 1.0)
    with ebene("rakete"):
        with gruppe() as g: r.rakete()
        g.setz((2.35, 4.4, 3.0), (10, 16, 0), .98)
    return {}


# ------------------------------------------------------------------------------------------------ 3 Hafen: echte Bucht von Havanna, Hallen
@szene("hafen", blicke=[(-.2, -7.4, 5.0, 95.5, 0)], frei={"jet1": 1.2, "jet2": 1.2}, rand=1.5, licht=.8, blende=0.0)
def hafen():
    terrasse(2.2); ort = relief("h_farbe", "h_farbe_w", "h_farbe_h", -11.5, 11.0, 3.6, -3.2, 17.0, 62, 3, quer=.008, k=.35, wolke=.35, saat=9, n=(900, 700), glanz=.2)
    r.himmel(34, -150, 1.25, .9, "himmel_puresky"); r.sonne(36, -48, 3.6, 1.2); dunstband(18.5, 6.6, 46, 3.4, .5)
    A = ort(.535, .655); X, Y, Z = A; q = .62
    kasten(X - 2.75, X + 2.75, Y - .55, Y + 3.0, Z - 1.6, Z + .02, stoff("kai", "#A39E94", .8, 0, tex="concrete_floor_worn_001", hell=2.6, skala=.4, relief=.3, fleck=.3), .03)
    with gruppe() as g: r.halle(2.05, 4.0, 1.55, .72)
    e = g.setz((X - 1.98, Y, Z), k=q); [kopie(e, (X - 1.98 + 1.32 * i, Y, Z), k=q) for i in (1, 2, 3)]
    with gruppe() as g: r.kran(5.4, 3.0)
    e = g.setz((X + 2.5, Y + .9, Z), (0, 0, 12), .52); kopie(e, (X - 2.6, Y + 1.3, Z), (0, 0, 175), .48); z0 = np.random.default_rng(2)
    for i in range(16): a, b = X + z0.uniform(-2.5, 2.4), Y - .42 + z0.uniform(0, .12); c = z0.choice(["#8E3B2C", "#2F5E7A", "#B98A33", "#6C7378", "#3F6B4F"]); h = z0.integers(1, 3); [kasten(a - .16, a + .16, b - .07, b + .07, Z + .02 + .14 * j, Z + .155 + .14 * j, stoff("cont" + c, c, .55, .2, relief=.2, fleck=.35), .006) for j in range(h)]
    for i, (a, c) in enumerate(((-1.6, 8.0), (.7, 8.9))):
        with ebene(f"jet{i + 1}"):
            with gruppe() as g: r.jet()
            g.setz((a, 9.0, c - .6), (0, 24, -72), .62)
    return {"hallen": [[X - 1.98 + 1.32 * i, Y + 1.1, Z + 1.25] for i in range(4)], "havanna": ort(.39, .60, .05).tolist(), "kai": [X, Y, Z]}


# ------------------------------------------------------------------------------------------------ 4 Beweis: Werkhalle, Seedrohne auf dem Wagen, leerer Karton
def karton(b=2.0, t=1.5, h=1.35):
    C = stoff("pappe", "#B08A5B", .85, 0, tex="cardboard", skala=.35, relief=.15, fleck=.12, koernung=16); I = stoff("pappeinnen", "#8B6A43", .9, 0, relief=.1, fleck=.15); d = .035; x, y = b / 2, t / 2
    kasten(-x, x, -y, y, 0, d, I, .005); kasten(-x, x, -y, -y + d, 0, h, C, .008); kasten(-x, x, y - d, y, 0, h, C, .008); kasten(-x, -x + d, -y, y, 0, h, C, .008); kasten(x - d, x, -y, y, 0, h, C, .008)
    def klappe(p, q, n, w): p, q, n = map(np.array, (p, q, n)); a = math.radians(w); v = n * math.cos(a) * t * .47 + np.array([0, 0, math.sin(a) * t * .47]); e = np.cross(q - p, v); e = e / np.linalg.norm(e) * d; netz([tuple(z) for z in (p, q, q + v, p + v, p + e, q + e, q + v + e, p + v + e)], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], C, fase=.006)
    klappe((-x, -y, h), (x, -y, h), (0, -1., 0), 4); klappe((x, y, h), (-x, y, h), (0, 1., 0), 48); klappe((-x, y, h), (-x, -y, h), (-1., 0, 0), 8); klappe((x, -y, h), (x, y, h), (1., 0, 0), -14)
    flaeche([(-b * .42, -y - .004, h * .07), (b * .42, -y - .004, h * .07), (b * .42, -y - .004, h * .62), (-b * .42, -y - .004, h * .62)], r.bildstoff("etikett", B / "beweise.png", .7)); T = stoff("klebeband", "#C9A86A", .3, 0, relief=.05, lack=.4); kasten(-.10, .10, -y - .003, -y, h * .68, h, T, 0)


@szene("beweis", blicke=[(0, -7.0, 4.5, 95, 0)], frei={"karton": 1.3, "drohne": 1.3}, schatten=["karton"], fokus=((0, 6.5, 2), .07), rand=1.5, licht=.45)
def beweis():
    F = stoff("hallenboden", "#8D8A84", .5, 0, tex="concrete_floor_worn_001", hell=2.6, skala=.16, relief=.25, fleck=.35); flaeche([(-30, -12, 0), (30, -12, 0), (30, 30, 0), (-30, 30, 0)], F); W = stoff("hallenwand", "#A9ACA8", .55, .15, tex="corrugated_iron_02", hell=2.6, satt=.6, skala=.30, relief=.6, fleck=.35); Y = 15; n = 300; v = []
    for i in range(n + 1): x = -15 + 30 * i / n; q = .09 * (1 if (i // 2) % 2 else -1); v += [(x, Y + q, 1.4), (x, Y + q, 19)]
    netz(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], W); kasten(-15, 15, Y - .3, Y + .3, 0, 1.45, stoff("sockelwand", "#8E8B85", .8, 0, tex="concrete_wall_008", hell=1.5, satt=.55, skala=.2, relief=.3, fleck=.3), .03); T = stoff("traeger", "#5C6467", .45, .5, relief=.12, fleck=.3)
    for x in (-9, -3, 3, 9): kasten(x - .22, x + .22, Y - .75, Y - .15, 0, 18.6, T, .02); kasten(x - .06, x + .06, Y - .68, Y - .22, 0, 18.6, T, .01)
    kasten(-30, 30, -14, Y + 1, 18.6, 19, W, 0); [kasten(-30, 30, y - .2, y + .2, 17.6, 18.0, T, .02) for y in (4, 9, 13.5)]; [r.rohr([(-24 + 3 * i, y, 17.8 if i % 2 else 16.6), (-21 + 3 * i, y, 16.6 if i % 2 else 17.8)], .07, T, 8) for y in (9, 13.5) for i in range(16)]; [kasten(-30, 30, y - .16, y + .16, 16.4, 16.65, T, .02) for y in (9, 13.5)]
    for x in (-6, 0, 6):                                                                       # hohe Fenster, Lichtstrahlen fallen herein
        kasten(x - 1.9, x + 1.9, Y - .16, Y - .02, 7.6, 12.2, T, .02); flaeche([(x - 1.75, Y - .18, 7.75), (x + 1.75, Y - .18, 7.75), (x + 1.75, Y - .18, 12.05), (x - 1.75, Y - .18, 12.05)], r.leucht("fensterlicht", "#EAF2FF", 5.5)); [kasten(x - .04 + d, x + .04 + d, Y - .24, Y - .18, 7.75, 12.05, T, 0) for d in (-.87, 0, .87)]; [kasten(x - 1.75, x + 1.75, Y - .24, Y - .18, z - .04, z + .04, T, 0) for z in (9.2, 10.6)]
    S1 = stoff("seedrohne", "#59646C", .34, .2, relief=.05, fleck=.2, lack=.35); O = stoff("orange", "#C65A1E", .45, 0, relief=.05); G = stoff("gummi", "#1C1C1D", .8, 0, relief=.3); X, Yb, Z = 1.6, 8.0, 1.35
    R = []
    for i in range(33): t = i / 32; w = .62 * min(1, (t / .42) ** .7) * (1 - .25 * max(0, (t - .8) / .2)); a = X - 2.7 + 5.4 * t; R.append([(a, Yb + w * c, Z + .08 + z * (1 + .35 * max(0, 1 - t / .4))) for c, z in ((-1, .16), (-.86, .30), (-.5, .37), (0, .40), (.5, .37), (.86, .30), (1, .16), (.8, -.08), (.4, -.30), (0, -.42), (-.4, -.30), (-.8, -.08))])
    r.loft(R, S1, unter=1); kasten(X + .3, X + 1.5, Yb - .26, Yb + .26, Z + .44, Z + .66, S1, .06); zyl(X + .75, Yb, Z + .66, Z + 1.25, .035, T); kugel(X + .75, Yb, Z + 1.32, .11, stoff("kugelweiss", "#E3E4E3", .25, 0, relief=.02, lack=.5)); zyl(X - .2, Yb, Z + .44, Z + .60, .12, G); kugel(X - .2, Yb, Z + .63, .11, stoff("sensor", "#0B1626", .03, .2, relief=0, fleck=0, lack=1)); kasten(X + 2.0, X + 2.25, Yb - .635, Yb - .60, Z, Z + .3, O, .01); rohr([(X + 1.2, Yb, Z + .66), (X + 1.2, Yb, Z + 1.7)], .012, T)
    for x in (X - 1.5, X + 1.5): kasten(x - .1, x + .1, Yb - .75, Yb + .75, .62, .74, T, .02); [kasten(x - .08, x + .08, Yb + s * .5 - .08, Yb + s * .5 + .08, .74, 1.12, G, .03) for s in (-1, 1)]; [zyl(x, .27, Yb + s * .72 - .07, Yb + s * .72 + .07, .27, G, achse="y", fase=.05) for s in (-1, 1)]; [zyl(x, .27, Yb + s * .72 - .08, Yb + s * .72 + .08, .12, T, achse="y") for s in (-1, 1)]
    for s in (-1, 1): kasten(X - 2.0, X + 2.0, Yb + s * .5 - .05, Yb + s * .5 + .05, .5, .62, T, .015)
    H = stoff("werkbank", "#7D5B3C", .6, 0, tex="wood_table_001", hell=2.3, satt=.8, skala=.25, relief=.2); kasten(-7.4, -2.6, 11.6, 13.4, 1.95, 2.1, H, .02); [kasten(x - .08, x + .08, y - .08, y + .08, 0, 1.95, T, .01) for x in (-7.2, -2.8) for y in (11.8, 13.2)]; kasten(-6.9, -5.8, 12, 13, 2.1, 2.75, stoff("kiste", "#4D5B48", .6, .1, relief=.1, fleck=.3), .03); zyl(-4.6, 12.4, 2.1, 2.9, .28, O); [kasten(5.6 + .1 * i, 7.9 - .1 * i, 11.8, 13.6, .9 * i, .9 * i + .86, stoff("palette", "#8B6A45", .75, 0, tex="wood_table_001", hell=5.0, satt=.45, skala=.3, relief=.3), .03) for i in range(3)]
    with ebene("drohne"):
        with gruppe() as g: r.drohne()
        g.setz((1.7, 7.0, 4.7), (-6, 0, 16), .85)
    with ebene("karton"):
        with gruppe() as g: karton()
        g.setz((1.25, 3.3, .0), (0, 0, 7), 1.12)
    r.himmel(30, 160, .5, 0.0); r.lampe((-10, 5, 13), (1, 7, 1), 5, 5200, "#FFEBD0"); r.lampe((10, -5, 12), (0, 8, 2), 9, 3000, "#FFF6EA"); r.lampe((0, 8, 16), (1, 10, 0), 8, 2600, "#FFFFFF"); return {"karton": [1.25, 3.3, 1.3]}


# ------------------------------------------------------------------------------------------------ 5 Nähe: Meerenge mit Maßband
@szene("naehe", blicke=[(.1, -7.4, 5.0, 94, 0)], frei={"rolle": 1.4, "band": 1.4, "haken": 1.4}, rand=1.5, licht=.8, blende=0.0)
def naehe():
    terrasse(2.2); ort = relief("s_farbe", "s_farbe_w", "s_farbe_h", -16.4, 16.5, 3.6, -3.4, 14.8, 72, 3, wolke=.45, saat=6, k=.12, quer=.004, n=(1100, 700), glanz=.18); uv = lambda lo, la: ((lo + 86) / 7, (la - 22) / 4)
    r.himmel(38, -150, 1.25, .9, "himmel_puresky"); r.sonne(40, -40, 3.6); dunstband(16.0, 7.6, 40, 3.8, .5)
    A_, B_ = np.array(uv(-81.78, 24.60)), np.array(uv(-82.33, 23.17)); Wg = np.array([ort(*(A_ + (B_ - A_) * i / 30), .16) for i in range(31)]); a, b = Wg[0], Wg[-1]; BB = .30; Tg = np.gradient(Wg, axis=0); Tg /= np.linalg.norm(Tg, axis=1)[:, None]; n = np.cross(Tg, [0, -.55, .83]); n /= np.linalg.norm(n, axis=1)[:, None]; auf = np.cross(n, Tg)[0]; d = Tg[0]
    with ebene("band"): o = netz([tuple(p + q * e * BB) for p, q in zip(Wg, n) for e in (-1, 1)], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(30)], r.bildstoff("bandbild", B / "massband.png", .4, lack=.3), glatt=True); l = o.data.uv_layers.new(); [setattr(l.data[c.index], "uv", (c.vertex_index // 2 / 30, 1 - c.vertex_index % 2)) for c in o.data.loops]
    with ebene("haken"): c = b + Tg[-1] * .03; q = stoff("hakenstahl", "#C9CCD0", .25, .95, relief=.03); n1, a1, d1 = n[-1], np.cross(n[-1], Tg[-1]), Tg[-1]; netz([tuple(c + n1 * e * (BB + .02) + a1 * h + d1 * t) for h, t in ((.03, -.10), (.03, .03), (-.10, .03)) for e in (-1, 1)], [(0, 1, 3, 2), (2, 3, 5, 4)], q)
    with ebene("rolle"):
        Yl = stoff("rollengelb", "#C27E00", .35, 0, relief=.08, fleck=.08, lack=.5); Bk = stoff("rollenschwarz", "#1B1C1E", .55, 0, relief=.25); Ch = stoff("chrom", "#D5D8DC", .15, 1.0, relief=.02)
        with gruppe() as g: kasten(-.62, .62, -.30, .30, -.62, .62, Yl, .16, teile=5); zyl(0, 0, -.335, .335, .43, Bk, achse="y", fase=.04); zyl(0, 0, -.35, .35, .27, Ch, achse="y", fase=.03); kasten(-.5, .3, -.31, .31, .56, .68, Bk, .05); kasten(-.72, -.55, -.24, .24, -.66, -.40, Bk, .04)
        c = a - d * .62 + auf * .30; g.setz(tuple(c), (-12, -math.degrees(math.atan2(d[2], -d[0])) * 0 + 62, 0), .92)
    return {"weg": Wg.tolist(), "florida": ort(*uv(-81.2, 25.7), .05).tolist(), "kubaort": ort(*uv(-82.02, 22.88), .05).tolist()}


# ------------------------------------------------------------------------------------------------ 6 Schiffe: offenes Meer (Wasser rechnet realcomp.py)
@szene("schiffe", blicke=[(0, -7.4, 4.5, 95.5, 0)], frei={"tanker": 1.2, "bojen": 1.2, "kriegsschiff": 1.3, "jet1": 1.3, "jet2": 1.3, "jet3": 1.3}, wasser=True, rand=1.5, licht=.8, blende=0.0)
def schiffe():
    C = stoff("pier", "#9A958C", .75, 0, tex="concrete_floor_worn_001", hell=2.6, skala=.22, relief=.4, fleck=.35); kasten(-9, .75, -9, 3.6, -1.4, 0, C, .06); P = stoff("poller", "#33373B", .5, .6, relief=.3, fleck=.3); dreh([(.30, 0), (.26, .06), (.17, .12), (.16, .42), (.26, .52), (.28, .62), (.20, .70), (.0, .72)], .15, 2.9, 0, P); Rz = stoff("rost", "#6B4430", .8, .3, relief=.4, fleck=.5); [kasten(.75, .80, y, y + .12, -1.2, -.05, Rz, .01) for y in (-2, 0, 2)]; r.rohr([(.3, 2.9, .3), (.75, 3.0, .12), (1.0, 3.2, -.5), (1.2, 3.4, -1.3)], .045, stoff("tau", "#B79E72", .9, 0, relief=.8, koernung=30))
    r.himmel(34, -150, 1.25, .9, "himmel_puresky"); r.sonne(36, -45, 3.6)
    with ebene("tanker"):
        with gruppe() as g: r.tanker()
        g.setz((1.1, 21, -.55), (0, 0, -7), 1.02)
    with ebene("bojen"): r.sperre([(.7 + .46 * i, 15.6 - .10 * i + .30 * math.sin(i * .55)) for i in range(17)], .50)
    with ebene("kriegsschiff"):
        with gruppe() as g: r.kriegsschiff()
        g.setz((2.0, 12.0, -.5), (0, 0, -13), 1.02)
    for i, (a, c) in enumerate(((.6, 8.3), (2.9, 9.2), (-1.5, 9.1))):
        with ebene(f"jet{i + 1}"):
            with gruppe() as g: r.jet()
            g.setz((a, 13, c), (-6, 20, -62), .62)
    return {}


# ------------------------------------------------------------------------------------------------ 7 Kuba kontert: Hauswand in Havanna, Steintafel, Fahne
def tafel(teil):
    """Steintafel „VÖLKERRECHT“, längs gebrochen: teil −1 links, +1 rechts, 0 ganz"""
    D = stoff("stein", "#B9B1A2", .75, 0, tex="concrete_wall_008", hell=1.5, satt=.55, skala=.35, relief=.35, fleck=.2); q = np.random.default_rng(7); H, b, t = 3.3, 1.35, .42; z = np.linspace(0, H, 34); riss = .10 * np.sin(z * 1.3 + .6) + np.interp(z, np.linspace(0, H, 9), q.uniform(-.24, .24, 9)) + q.uniform(-.035, .035, 34)
    oben = lambda x: H - .10 * (abs(x) / b) ** 8
    def koerper(li, re):
        v, f = [], []; n = len(z)
        for y in (-t / 2, t / 2):
            for i in range(n): v += [(li[i], y, min(z[i], oben(li[i]))), (re[i], y, min(z[i], oben(re[i])))]
        # Vorder- und Rückseite in Streifen, damit die Rundung oben sauber bleibt
        v, f = [], []; m = 14
        for y in (-t / 2, t / 2):
            for i in range(n):
                for j in range(m + 1): x = li[i] + (re[i] - li[i]) * j / m; v.append((x, y + (q.uniform(-.004, .004) if 0 < j < m else 0), min(z[i], oben(x))))
        w = m + 1; G = n * w
        for i in range(n - 1):
            for j in range(m): a = i * w + j; f += [(a, a + 1, a + w + 1, a + w), (G + a, G + a + w, G + a + w + 1, G + a + 1)]
            a = i * w; f += [(a, a + w, G + a + w, G + a), (a + m, G + a + m, G + a + m + w, a + m + w)]
        for j in range(m): a = (n - 1) * w + j; f += [(a, a + 1, G + a + 1, G + a), (j, G + j, G + j + 1, j + 1)]
        o = netz(v, f, D); me = o.data; l = me.uv_layers.new(); [setattr(l.data[c.index], "uv", (me.vertices[c.vertex_index].co.x / (2 * b) + .5, me.vertices[c.vertex_index].co.z / H)) for c in me.loops]; o.data.materials.append(r.bildstoff("tafelbild", B / "tafel.png", .75, relief=(18, .5)))
        for p in me.polygons:
            if p.normal.y < -.9: p.material_index = 1
    if teil <= 0: koerper(np.full(34, -b), riss)
    if teil >= 0: koerper(riss, np.full(34, b))


@szene("kontert", blicke=[(0, -7.0, 4.5, 95.5, 0)], frei={"fahne": 1.2, "links": 1.3, "rechts": 1.3, "w1": 1.2, "w2": 1.2, "w3": 1.2}, folge={"fahne": 16}, schatten=["links", "rechts"], fokus=((0, 8.0, 3), .035), rand=1.5, licht=.95)
def kontert():
    P = stoff("gehweg", "#A69F92", .8, 0, tex="cobblestone_floor_04", skala=.22, relief=.6, fleck=.2); flaeche([(-20, -10, 0), (20, -10, 0), (20, 11, 0), (-20, 11, 0)], P); Y = 10.0; W = stoff("putz", "#D9A441", .9, 0, tex="painted_plaster_wall", hell=1.35, skala=.13, relief=.6, fleck=.35, ton="#E3A93F", tonf=1.0); kasten(-24, 24, Y, Y + 1, .9, 30, W, 0); kasten(-20, 20, Y - .12, Y + .1, 0, .9, stoff("sockelh", "#7C8C86", .85, 0, tex="concrete_wall_008", hell=1.5, satt=.55, skala=.2, relief=.4, fleck=.3), .02)
    BL = stoff("laden", "#2C7A86", .55, 0, relief=.18, fleck=.30, koernung=14); St = stoff("gesims", "#E4DCCB", .8, 0, relief=.25, fleck=.25)
    for x in (-6.6, 6.2):                                                                      # Fenster mit Holzläden
        kasten(x - 1.35, x + 1.35, Y - .14, Y + .1, 2.2, 7.4, St, .04); kasten(x - 1.5, x + 1.5, Y - .32, Y + .1, 1.95, 2.2, St, .04); kasten(x - 1.5, x + 1.5, Y - .36, Y + .1, 7.4, 7.75, St, .05)
        for s in (-1, 1): kasten(x + s * .58 - .52, x + s * .58 + .52, Y - .22, Y - .1, 2.35, 7.25, BL, .02); [kasten(x + s * .58 - .42, x + s * .58 + .42, Y - .27, Y - .2, 2.6 + .16 * i, 2.70 + .16 * i, BL, .015) for i in range(28)]
    kasten(-20, 20, Y - .30, Y + .1, 10.6, 11.0, St, .05); r.rohr([(4.25, Y - .1, 11), (4.25, Y - .1, .2)], .08, stoff("fallrohr", "#8D9695", .5, .6, relief=.2, fleck=.4)); kasten(-20, 20, 7.6, 7.85, 0, .16, stoff("bordstein", "#8C8881", .8, 0, relief=.4), .03)
    r.mast(-3.75, 7.0, 0, 8.9, .07); St2 = stoff("podest", "#A8A192", .8, 0, tex="concrete_wall_008", hell=1.5, satt=.55, skala=.3, relief=.4, fleck=.25); kasten(.0, 3.4, 5.4, 6.9, 0, .5, St2, .05)
    for i in range(16):
        with ebene(f"fahne.{i}"): o = r.fahne(B / "kuba.png", 2.75, 1.5, i / 16, name="kuba"); o.location = (-3.68, 7.0, 7.1)
    for n, s in (("links", -1), ("rechts", 1)):
        with ebene(n):
            with gruppe() as g: tafel(s)
            g.setz((1.7, 6.1, .5), (0, 0, -4), .92)
    for n, t, z, h, c in (("w1", "wort1", 7.75, 1.05, 0), ("w2", "wort2", 6.75, .72, 0), ("w3", "wort3", 5.55, 1.25, 0)):
        with ebene(n): m = r.bildstoff(t, B / f"{t}.png", .85); q = r.K(m); i = next(x for x in q.t.nodes if x.type == "TEX_IMAGE"); q.v(i.outputs[1], q.b.inputs["Alpha"]); flaeche([(-.35, Y - .012, z - h / 2), (3.65, Y - .012, z - h / 2), (3.65, Y - .012, z + h / 2), (-.35, Y - .012, z + h / 2)], m)
    r.himmel(38, -150, 1.25, .9, "himmel_puresky"); r.sonne(44, -46, 3.4, 1.0); r.palme(-7.8, -2.5, 9.5, 2, 1.3); return {"tafel": [1.7, 6.0, 2.2]}


# ------------------------------------------------------------------------------------------------ 8 Kreml im Winter
@szene("kreml", blicke=[(0, -7.2, 4.4, 98, 0)], frei={"fahne": 1.2}, folge={"fahne": 16}, rand=1.5, fokus=((0, 15, 5), .02))
def kreml():
    M = stoff("ziegel", "#8E3B30", .8, 0, tex="red_brick_03", hell=1.5, satt=1.55, ton="#F0A090", tonf=1.0, skala=.62, relief=.5, fleck=.25); W = stoff("weissstein", "#DAD4C8", .75, 0, relief=.2, fleck=.15); Sn = stoff("schnee", "#EEF2F7", .85, 0, tex="snow_02", hell=1.45, satt=.5, skala=.12, relief=.5, fleck=.04); G = stoff("dachgruen", "#2F5E4E", .45, .2, relief=.15, fleck=.25); Go = stoff("gold", "#D9A33A", .22, 1.0, relief=.02, fleck=.05); D = stoff("tordunkel", "#3A241E", .7, 0, relief=.3); Y = 15.0
    n = 90; q = np.random.default_rng(4); h = lambda x, y: .06 * math.sin(x * .7 + 1) * math.cos(y * .5) + .03 * math.sin(x * 2.3 + y * 1.7); netz([(-22 + 44 * i / n, -10 + 26 * j / n, h(-22 + 44 * i / n, -10 + 26 * j / n) * (0 if (-10 + 26 * j / n) < 3 else 1)) for j in range(n + 1) for i in range(n + 1)], [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], Sn, glatt=True)
    kasten(-26, 26, Y, Y + 1.4, 0, 3.9, M, .02); kasten(-26, 26, Y - .07, Y + 1.45, 3.62, 3.8, W, .02); kasten(-26, 26, Y - .10, Y + .1, .5, .62, W, .01)
    for i in range(-22, 23):                                                                   # Schwalbenschwanz-Zinnen mit Schneehauben
        x = i * 1.12
        if abs(x - 1.5) < 2.0: continue
        netz([(x + a, y, z) for y in (Y, Y + .45) for a, z in ((-.40, 3.9), (.40, 3.9), (.40, 5.05), (.20, 5.12), (0, 4.74), (-.20, 5.12), (-.40, 5.05))], [(0, 1, 2, 3, 4, 5, 6)[::1], (13, 12, 11, 10, 9, 8, 7), *[(j, j + 7, (j + 1) % 7 + 7, (j + 1) % 7) for j in range(7)]], M, fase=.01); [r.leg(k, None) for k in ()]; [setattr(kugel(x + s * .29, Y + .22, 5.10, .15, Sn, .42, 16), "rotation_euler", (0, 0, 0)) for s in (-1, 1)]
    x = 1.5; kasten(x - 1.75, x + 1.75, Y - 1.1, Y + 2.3, 0, 7.2, M, .03)
    for z, a in ((.7, .06), (4.5, .10), (7.1, .16)): kasten(x - 1.75 - a, x + 1.75 + a, Y - 1.1 - a, Y + 2.3 + a, z, z + .22, W, .02)
    for s in (-1, 1): kasten(x + s * 1.45 - .22, x + s * 1.45 + .22, Y - 1.22, Y - 1.08, .9, 7.0, M, .02); [kasten(x + s * .85 - .18, x + s * .85 + .18, Y - 1.14, Y - 1.05, z, z + .95, D, .01) for z in (5.2,)]; [kasten(x + s * .85 - .26, x + s * .85 + .26, Y - 1.17, Y - 1.05, z, z + .1, W, .01) for z in (5.08, 6.18)]
    bogen = lambda b, z, d, mat: netz([(x + a * b, Y - d, c) for a, c in [(-1, 0), (1, 0)] + [(math.cos(t), z + b * math.sin(t)) for t in np.linspace(0, math.pi, 22)]], [tuple(range(24))], mat); bogen(1.02, 2.5, 1.125, W); bogen(.82, 2.5, 1.14, D)
    for i in range(5): kasten(x - .7 + .32 * i, x - .64 + .32 * i, Y - 1.17, Y - 1.14, .1, 2.9, stoff("torgitter", "#1E1512", .5, .5, relief=.1), 0)
    for i in range(9): a = x - 1.78 + 3.56 * (i + .5) / 9; kasten(a - .11, a + .11, Y - 1.24, Y - 1.0, 7.32, 7.78, W, .02); kugel(a, Y - 1.12, 7.82, .10, Sn, .5, 12)
    kasten(x - 1.35, x + 1.35, Y - .75, Y + 1.95, 7.3, 10.1, M, .03); kasten(x - 1.47, x + 1.47, Y - .87, Y + 2.07, 10.0, 10.22, W, .02)
    for s in (-1, 1): dreh([(.17, 0), (.17, .9), (.24, .95), (.24, 1.05), (.03, 1.75)], x + s * 1.55, Y - .9, 7.32, W, 20)
    zyl(x, 8.65, Y - .92, Y - .74, 1.08, Go, achse="y", fase=.04); zyl(x, 8.65, Y - .95, Y - .9, .95, stoff("zifferblatt", "#14161B", .3, 0, relief=.02, lack=.4), achse="y")
    for i in range(12): a = math.tau * i / 12; w = .11 if i % 3 else .17; r.rohr([(x + math.sin(a) * (.86 - w), Y - .965, 8.65 + math.cos(a) * (.86 - w)), (x + math.sin(a) * .86, Y - .965, 8.65 + math.cos(a) * .86)], .026, Go, 6)
    for a, l, w in ((50, .48, .035), (-22, .74, .025)): a = math.radians(a); r.rohr([(x, Y - .985, 8.65), (x + math.sin(a) * l, Y - .985, 8.65 + math.cos(a) * l)], w, Go, 6)
    kasten(x - 1.0, x + 1.0, Y - .4, Y + 1.6, 10.2, 11.5, W, .03); [kasten(x + a - .16, x + a + .16, Y - .43, Y - .38, 10.4, 11.3, D, .01) for a in (-.55, 0, .55)]; dreh([(1.22, 0), (1.18, .08), (.52, 2.1), (.12, 3.5), (.05, 3.7)], x, Y + .6, 11.5, G, 8, glatt=False); dreh([(1.25, -.02), (1.24, .06), (1.0, .55), (.98, .5)], x, Y + .6, 11.5, Sn, 8) if False else None
    st = [(x + e * math.sin(i * math.pi / 5), Y + .6, 15.7 + e * math.cos(i * math.pi / 5)) for i in range(10) for e in ((.55 if i % 2 == 0 else .23),)]; netz([(a, b - .09, c) for a, b, c in st] + [(x, Y + .42, 15.7), (x, Y + .78, 15.7)], [(i, 10, (i + 1) % 10) for i in range(10)] + [(i, (i + 1) % 10, 11) for i in range(10)], stoff("rubin", "#B3121E", .12, .1, relief=0, fleck=0, lack=1))
    def kuppel(X, Yk, z, k): zyl(X, Yk, 0, z + .5 * k, .80 * k, W); [kasten(X + math.sin(a) * .8 * k - .09 * k, X + math.sin(a) * .8 * k + .09 * k, Yk - math.cos(a) * .8 * k - .03, Yk - math.cos(a) * .8 * k + .03, z - .9 * k, z + .2 * k, D, .01) for a in (-.6, 0, .6)]; dreh([(.84 * k, 0), (.90 * k, .08 * k), (.62 * k, .18 * k), (.80 * k, .45 * k), (.98 * k, .80 * k), (.96 * k, 1.12 * k), (.72 * k, 1.52 * k), (.36 * k, 1.86 * k), (.10 * k, 2.2 * k), (.03 * k, 2.5 * k)], X, Yk, z + .5 * k, Go, 56, unter=1); r.rohr([(X, Yk, z + 2.9 * k), (X, Yk, z + 3.7 * k)], .035 * k, Go, 6); r.rohr([(X - .22 * k, Yk, z + 3.4 * k), (X + .22 * k, Yk, z + 3.4 * k)], .03 * k, Go, 6)
    kuppel(-7.6, Y + 7, 5.6, 1.6); kuppel(-10.6, Y + 9, 4.6, 1.3); kuppel(8.4, Y + 7, 6.6, 1.7); kuppel(5.9, Y + 9.5, 5.4, 1.2); kasten(-12.4, -5.8, Y + 6, Y + 11, 0, 5.4, W, .05); kasten(4.8, 11, Y + 6, Y + 12, 0, 6.2, W, .05)
    T = stoff("tanne", "#26402F", .8, 0, relief=.6, fleck=.4, koernung=20)
    for X, Yt, hh in ((-8.4, Y - 2.6, 4.6), (-6.4, Y - 1.7, 3.7), (5.4, Y - 2.0, 4.1), (7.5, Y - 2.8, 5.0)):
        zyl(X, Yt, 0, .5, .12, D)
        for i in range(9):
            zz = .35 + hh * .92 * i / 9; rr = hh * .27 * (1 - i / 9.6); v, f = [(X, Yt, zz + hh * .22)], []; N = 34
            for j in range(N): a = math.tau * j / N; e = rr * (1 if j % 2 == 0 else .72) * q.uniform(.86, 1.08); v.append((X + e * math.cos(a), Yt + e * math.sin(a), zz - .10 * hh * .3 * (1 if j % 2 == 0 else .4)))
            f = [(0, 1 + j, 1 + (j + 1) % N) for j in range(N)]; netz(v, f, T); netz([(X + (a - X) * .72, Yt + (b - Yt) * .72, c + .055 + (.03 if m else 0)) for m, (a, b, c) in enumerate(v)], f, Sn, glatt=True)
    r.mast(-3.3, Y - 2.4, 0, 9.6, .075)
    for i in range(16):
        with ebene(f"fahne.{i}"): o = r.fahne(B / "russland.png", 3.0, 1.95, i / 16, name="russland"); o.location = (-3.22, Y - 2.4, 7.4)
    r.himmel(16, -140, .72, .5, "himmel_winter"); r.sonne(20, -52, 2.6, 2.0, "#FFE3C2"); return {}


# ------------------------------------------------------------------------------------------------ 9 Drohung: Staffel über der Startbahn
@szene("drohung", blicke=[(0, -7.8, 4.4, 97, 0)], frei={**{f"jet{i}": 1.3 for i in range(9)}}, rand=1.5, licht=.7, blende=0.0)
def drohung():
    A = stoff("asphalt", "#4B4C4E", .85, 0, tex="asphalt_02", hell=.9, skala=.14, relief=.5, fleck=.25); flaeche([(-60, -12, 0), (60, -12, 0), (60, 260, 0), (-60, 260, 0)], stoff("wiese", "#6F7A45", .95, 0, tex="leafy_grass", ton="#A9C46A", tonf=1.0, hell=1.3, skala=.22, relief=.5, fleck=.35)); flaeche([(-60, -12, .005), (60, -12, .005), (60, 5.2, .005), (-60, 5.2, .005)], stoff("platte", "#8F8C86", .8, 0, tex="concrete_floor_worn_001", hell=2.6, skala=.10, relief=.3, fleck=.3)); flaeche([(-5.4, 5.2, .01), (7.8, 5.2, .01), (7.8, 240, .01), (-5.4, 240, .01)], A); L = stoff("markierung", "#D9D8D2", .75, 0, relief=.4, fleck=.3, koernung=20)
    for i in range(10): flaeche([(1.05, 13 + 11 * i, .016), (1.4, 13 + 11 * i, .016), (1.4, 19 + 11 * i, .016), (1.05, 19 + 11 * i, .016)], L)
    for i in range(8): x = -4.4 + 1.55 * i + (.0 if i < 4 else .35); flaeche([(x, 6.2, .016), (x + .62, 6.2, .016), (x + .62, 10.8, .016), (x, 10.8, .016)], L)
    for s in (-5.1, 7.5): flaeche([(s - .08, 5.6, .016), (s + .08, 5.6, .016), (s + .08, 220, .016), (s - .08, 220, .016)], L); [(zyl(s + (.45 if s > 0 else -.45), 8 + 6 * i, 0, .22, .07, stoff("lampfuss", "#D9A21F", .4, .2, relief=.05)), kugel(s + (.45 if s > 0 else -.45), 8 + 6 * i, .27, .08, r.leucht("randlicht", "#FFE2A8", 6))) for i in range(18)]
    H = stoff("hangar", "#A9B0B3", .5, .4, tex="corrugated_iron_02", hell=2.6, satt=.6, skala=.18, relief=.5, fleck=.25); HT = stoff("hangartor", "#6C767B", .5, .4, relief=.2, fleck=.3)
    for i, X in enumerate((-26, -17.2)):
        n = 40; R = [[(X + 4 * math.cos(math.pi * j / n), y, 5.0 * math.sin(math.pi * j / n) ** .85 + .01) for j in range(n + 1)] for y in (44, 62)]; netz([p for q in R for p in q], [(j, j + 1, n + 2 + j, n + 1 + j) for j in range(n)] + [tuple(range(n + 1))[::-1]], H, glatt=True); [kasten(X - 2.8 + 1.4 * j + .04, X - 1.4 + 1.4 * j - .04, 43.8, 44, 0, 3.6, HT, .03) for j in range(4)]
    B_ = stoff("turm", "#D6D3CC", .7, 0, tex="concrete_wall_008", hell=1.5, satt=.55, skala=.15, relief=.25, fleck=.15); X, Yt = 15.5, 46; dreh([(1.7, 0), (1.25, 1.2), (1.15, 9.6), (2.2, 10.6)], X, Yt, 0, B_, 40); dreh([(2.2, 0), (2.75, 1.9)], X, Yt, 10.6, stoff("turmglas", "#3C5663", .06, .3, relief=0, fleck=.05, lack=1), 24, glatt=False); dreh([(2.95, 0), (3.0, .35), (1.4, .8)], X, Yt, 12.5, B_, 40); zyl(X, Yt, 13.2, 16.5, .07, HT); kasten(X - 8, X + 6, Yt + 3, Yt + 10, 0, 4.2, B_, .05); r.fenster(X - 7.6, X + 5.6, Yt + 2.98, 1.2, 1.5, 14, stoff("fensterdunkel", "#22313A", .08, .1, relief=0, lack=1)); z0 = np.random.default_rng(8)
    T = stoff("baum", "#3E5A33", .85, 0, relief=.8, fleck=.45, koernung=5)
    for i in range(420): a = z0.uniform(-95, 95); b = z0.uniform(150, 180); o = kugel(a, b, z0.uniform(.8, 4.2), z0.uniform(.9, 2.3), T, z0.uniform(.7, 1.2), 8)
    for i, (a, c) in enumerate(((0, 0), (-2.9, 1.0), (2.9, 1.0), (-1.5, 2.9), (1.5, 2.9), (-4.3, 3.2), (4.3, 3.2), (-2.9, 5.0), (2.9, 5.0))):
        with ebene(f"jet{i}"):
            with gruppe() as g: r.jet()
            g.setz((1.0 + a, 13.5 + .5 * i, 5.0 + c), (-20, 0, 0), .84 if i else 1.0)
    r.himmel(26, -150, 1.25, .9, "himmel_puresky"); r.sonne(28, -48, 3.8, 1.0, "#FFE8C8"); return {}


# ------------------------------------------------------------------------------------------------ 10 Waage: Messing auf Holz, Telefon gegen Jet
def telefon_alt():
    R = stoff("bakelit", "#A3161C", .12, 0, relief=.02, fleck=.04, lack=1); C = stoff("chrom", "#D5D8DC", .12, 1, relief=.02); N = stoff("ziffern", "#EFE9DA", .4, 0, relief=.02)
    ring = lambda z, a, b, y: [(math.copysign(abs(math.cos(t)) ** .55, math.cos(t)) * a, y + math.copysign(abs(math.sin(t)) ** .55, math.sin(t)) * b, z) for t in np.linspace(0, math.tau, 40, endpoint=False)]; r.loft([ring(0, .74, .60, 0), ring(.05, .78, .64, 0), ring(.14, .76, .62, 0), ring(.36, .60, .46, .06), ring(.60, .46, .28, .14), ring(.66, .43, .24, .15)], R, unter=1)
    with gruppe() as g:
        zyl(0, 0, 0, .05, .40, C); zyl(0, 0, .05, .08, .37, N); zyl(0, 0, .09, .11, .355, C); zyl(0, 0, .11, .13, .15, R)
        for i in range(10): a = math.radians(-50 + 29 * i); zyl(.26 * math.cos(a), .26 * math.sin(a), .108, .114, .050, stoff("loch", "#2B2A29", .6, 0, relief=0))
    g.setz((0, -.30, .33), (52, 0, 0), .98); [rohr([(s * .36, .16, .6), (s * .36, .16, .80)], .035, C) for s in (-1, 1)]
    r.rohr([(-.66, .16, .80), (-.5, .16, .93), (0, .16, .97), (.5, .16, .93), (.66, .16, .80)], .085, R, 24); [zyl(s * .70, .16, .62, .84, .19, R, .15, fase=.03) for s in (-1, 1)]; pts = [(-.66 + .02 * math.cos(i) - .2 * (i / 60) , .5 + .05 * math.sin(i * 1.0), .10 + .02 * math.cos(i)) for i in range(60)]


@szene("waage", blicke=[(0, -7.2, 4.5, 95.5, 0)], frei={"balken": 1.3, "schaleL": 1.3, "schaleR": 1.3}, fokus=((.6, 7, 5), .10), rand=1.5)
def waage():
    schreibtisch(); Me = stoff("messing", "#C08A33", .20, 1.0, relief=.03, fleck=.12, koernung=12); Me2 = stoff("messingalt", "#8E6526", .32, 1.0, relief=.08, fleck=.3); X, Y, ZB = 1.0, 7.0, 6.9
    kasten(X - 1.35, X + 1.35, Y - .95, Y + .95, 0, .30, stoff("mahagoni", "#4A2418", .25, 0, tex="wood_table_001", hell=2.3, satt=.8, skala=.3, relief=.1, lack=.7), .08); dreh([(.85, 0), (.85, .10), (.62, .20), (.30, .34), (.20, .55), (.26, .75), (.17, .95), (.12, 1.3), (.105, 4.9), (.20, 5.1), (.14, 5.3), (.16, 5.9), (.24, 6.05), (.20, 6.35), (.05, 6.55)], X, Y, .30, Me, 64); kugel(X, Y + .02, ZB + .32, .19, Me)
    with ebene("balken"):
        L = 2.25; n = 40
        for s in (1, -1): r.loft([[(X + (t * 2 - 1) * L, Y - .12 + a, ZB + s * 0 + .28 * (1 - abs(t * 2 - 1) ** 1.6) * s * .55 + b * (.055 + .05 * (1 - abs(t * 2 - 1)))) for a, b in ((-.05, -1), (.05, -1), (.05, 1), (-.05, 1))] for t in np.linspace(0, 1, n)], Me, glatt=True)
        zyl(X, ZB, Y - .25, Y + .02, .20, Me, achse="y", fase=.03); zyl(X, ZB, Y - .28, Y - .24, .09, Me2, achse="y"); rohr([(X, Y - .22, ZB), (X, Y - .22, ZB - 1.25)], .022, Me2, rund=False); [kugel(X + s * L, Y - .12, ZB, .095, Me) for s in (-1, 1)]
    for s, n in ((-1, "schaleL"), (1, "schaleR")):
        with ebene(n):
            cx, zs = X + s * L, ZB - 2.75; [rohr([(cx, Y - .12, ZB - .06), (cx + .98 * math.cos(a), Y - .12 + .98 * math.sin(a), zs + .12)], .013, Me2, 6, rund=False) for a in (math.pi / 2 + math.tau * i / 3 for i in range(3))]; dreh([(.0, 0), (.45, .015), (.85, .07), (1.0, .16), (1.03, .16), (.87, .03), (.45, -.03), (.0, -.045)], cx, Y - .12, zs, Me, 64); rohr([(cx, Y - .12, ZB), (cx, Y - .12, ZB - .12)], .04, Me)
            with gruppe() as g: telefon_alt() if s < 0 else r.jet()
            g.setz((cx, Y - .12, zs + .02) if s < 0 else (cx, Y - .12, zs + .42), (0, 0, 14) if s < 0 else (0, 0, 38), .86 if s < 0 else .50)
            if s > 0: zyl(cx, Y - .12, zs, zs + .30, .05, Me2)
    for x, y, f, k in ((-4.35, 8.6, "usa", 1), (4.95, 8.6, "kuba", 1)): zyl(x, y, 0, .22, .42, Me2, .30); r.mast(x, y, .2, 5.6, .045); o = r.fahne(B / f"{f}.png", 1.75, 1.05, .3, .8, name=f + "t"); o.location = (x + .04, y, 4.45)
    return {"dreh": [X, Y - .12, ZB], "arm": 2.25}


# ------------------------------------------------------------------------------------------------ 11 Schluss: das Handy, Beitrag folgt auf Beitrag
@szene("ende", blicke=[(0, -7.2, 4.4, 94.5, 0)], frei={"handy": 1.25}, bilder={"handy": ["feed0", "feed1", "feed2", "feed3"]}, fokus=("handy", .10), rand=1.5)
def ende():
    schreibtisch(); tischpflanze(-6.6, 11.5, 1.2); zyl(5.2, 7.6, 0, 1.5, .75, stoff("tasse", "#E9E6DF", .25, 0, relief=.02, lack=.8), .80, fase=.08); zyl(5.2, 7.6, 1.42, 1.52, .66, stoff("kaffee", "#1E0F08", .08, 0, relief=0, lack=1))
    with ebene("handy"):
        with gruppe() as g: r.telefon(B / "feed0.png", 3.9, 7.9)
        g.setz((1.45, 6.4, .08), (-6, 0, 7)); kasten(.55, 2.35, 6.4, 7.6, 0, .30, stoff("staender", "#2B2C30", .35, .6, relief=.03), .05)
    return {}


# ------------------------------------------------------------------------------------------------ Ausgabe
def schirmecken(ra, W, H, name):
    """Ecken der Bildschirmfläche im Freisteller (oben links, oben rechts, unten rechts, unten links): Inhalt kommt gestochen scharf im Zusammenbau dazu"""
    import bpy_extras; from mathutils import Vector; s = bpy.context.scene; o = next(o for o in bpy.data.objects if o.get("ebene") == name and o.data and o.data.materials and o.data.materials[0].name == "schirm"); P = [v.co for v in o.data.vertices]; x0, x1, z0, z1 = min(p.x for p in P), max(p.x for p in P), min(p.z for p in P), max(p.z for p in P); y = P[0].y
    q = [bpy_extras.object_utils.world_to_camera_view(s, s.camera, o.matrix_world @ Vector(p)) for p in ((x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0))]; return [[(a.x - ra[0]) * W, (ra[3] - a.y) * H] for a in q]


def ecken(name):
    """Bildrahmen und Mitte einer Ebene in der aktiven Kamera"""
    import bpy_extras; s = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get(); P = []
    for o in bpy.data.objects:
        if o.get("ebene") != name or o.type in ("EMPTY", "LIGHT"): continue
        e = o.evaluated_get(dg)
        try: me = e.to_mesh()
        except RuntimeError: continue
        n = len(me.vertices); v = np.empty(n * 3, "f4"); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)[::max(1, n // 3000)]; W = np.array(e.matrix_world); P.append(v @ W[:3, :3].T + W[:3, 3]); e.to_mesh_clear()
    P = np.concatenate(P); c = (P.min(0) + P.max(0)) / 2; from mathutils import Vector; q = np.array([bpy_extras.object_utils.world_to_camera_view(s, s.camera, Vector(p)) for p in P[::max(1, len(P) // 4000)]]); q = q[q[:, 2] > .05]; d = .012; return (max(0, q[:, 0].min() - d), min(1, q[:, 0].max() + d), max(0, q[:, 1].min() - d), min(1, q[:, 1].max() + d)), c.tolist()


def exr_npy(p):
    """Tiefe als NumPy-Datei (OpenCV hier ohne EXR)"""
    b = bpy.data.images.load(str(p)); b.colorspace_settings.name = "Non-Color"; w, h = b.size; a = np.empty(w * h * 4, "f4"); b.pixels.foreach_get(a); np.save(Path(p).with_suffix(".npy"), a.reshape(h, w, 4)[::-1, :, 0].astype("f4")); bpy.data.images.remove(b); Path(p).unlink()


def himmelbild(pfad):
    """ganzer Himmel als Rundumbild (Breite = 360°), damit sich das gerechnete Meer darin spiegelt"""
    s = bpy.context.scene; k = bpy.data.cameras.new("rund"); o = bpy.data.objects.new("rund", k); s.collection.objects.link(o); o["ebene"] = "licht"; o.location = (0, 0, 60); o.rotation_euler = (math.pi / 2, 0, 0); k.type = "PANO"; k.panorama_type = "EQUIRECTANGULAR"; s.camera = o; s.render.resolution_x, s.render.resolution_y = 4096, 2048; n = s.cycles.samples; s.cycles.samples = 4; r.sichtbar(lambda e: (False, False)); r.rendern(pfad); s.cycles.samples = n


def main():
    ziel = Path(sys.argv[1]); entwurf = "entwurf" in sys.argv; nur = sys.argv[sys.argv.index("--nur") + 1].split(",") if "--nur" in sys.argv else None; faden = int(sys.argv[sys.argv.index("--faden") + 1]) if "--faden" in sys.argv else 2
    for n in sys.argv[2].split(","):
        f, k = S[n]; r.neu(); anker = f() or {}; Z = ziel / n; Z.mkdir(parents=True, exist_ok=True); sk, pr = (.34, 24) if entwurf else (.76, 48); r.werte(pr, k.get("licht", .55), faden=faden); bpy.context.view_layer.update(); meta = json.loads((Z / "meta.json").read_text()) if nur and (Z / "meta.json").exists() else {}
        meta.update(rand=k["rand"], blicke=k["blicke"], anker=anker, wasser=bool(k.get("wasser")), skala=sk); meta.setdefault("frei", {}); schatten = k.get("schatten", []); basis = k["blicke"][-1]; fk = k.get("fokus")
        def fok(c):
            if not fk: return None, 0
            p = ecken(fk[0])[1] if isinstance(fk[0], str) else fk[0]; a = math.radians(c[4]); return abs((p[1] - c[1]) * math.cos(a) - (p[0] - c[0]) * math.sin(a)), fk[1]
        teil = lambda e: e.split(".")[0]
        for i, c in enumerate(k["blicke"]):
            if nur and "fest" not in nur: break
            r.kamera(c, k["rand"], skala=sk); fo, bl = fok(c); r.kamera(c, k["rand"], fo, bl, sk)
            for v, an in enumerate([[], schatten] if schatten else [[]]):
                r.sichtbar(lambda e: (e == "fest", e == "fest" or teil(e) in an or (e not in k["frei"] and False) or (e in k["frei"] and e not in schatten and not e.startswith("jet") and n in ("post", "ende", "waage")))); r.rendern(Z / f"fest_{i}_{v}.png", durchsichtig=bool(k.get("wasser")))
            r.sichtbar(lambda e: (e == "fest", e == "fest")); r.tiefe(Z / f"fest_{i}_z.exr"); exr_npy(Z / f"fest_{i}_z.exr")
        if k.get("wasser") and (not nur or "fest" in nur): himmelbild(Z / "himmel.png")
        c = basis; r.kamera(c, k["rand"], skala=sk)
        for e, fein in k["frei"].items():
            if nur and e not in nur: continue
            fl = k.get("folge", {}).get(e); q = fein if not entwurf else 1.0; r.kamera(c, k["rand"], skala=sk * q); names = [f"{e}.{i}" for i in range(fl)] if fl else [e]; rm = [ecken(x) for x in names]; ra = (min(a[0][0] for a in rm), max(a[0][1] for a in rm), min(a[0][2] for a in rm), max(a[0][3] for a in rm)); s = bpy.context.scene.render; W, H = s.resolution_x, s.resolution_y; ra = (round(ra[0] * W) / W, round(ra[1] * W) / W, round(ra[2] * H) / H, round(ra[3] * H) / H)
            meta["frei"][e] = dict(rahmen=[round(ra[0] * W), round((1 - ra[3]) * H)], voll=[W, H], blick=list(c), mitte=rm[0][1], folge=fl, bilder=len(k.get("bilder", {}).get(e, [])) or None)
            for j, x in enumerate(names):
                if k.get("bilder", {}).get(e): meta["frei"][e]["schirm"] = schirmecken(ra, W, H, e); meta["frei"][e]["inhalt"] = k["bilder"][e]
                for b in (0,):
                    bpy.context.scene.cycles.samples = pr if not fl else max(16, pr // 2); r.sichtbar(lambda y: (y == x, y == x or y == "fest")); r.rendern(Z / (f"{e}_{j}.png" if fl else f"{e}_{b}.png"), True, ra)
        (Z / "meta.json").write_text(json.dumps(meta)); print("fertig", n, flush=True)


if __name__ == "__main__": main()
