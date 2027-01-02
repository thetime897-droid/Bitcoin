"""„Börsenbeben“: EINE große weiße Welt (Vorbild film_tipps.py). Tisch → Karte → Lupe auf Hormus → Kurse → Handy → DAX 2026 → Juni 2025 → Ölpreis → Tisch.
Öl ist immer dieselbe Säule mit dem Fass obendrauf, Börse sind immer Balken an derselben Nulllinie: so erzählt jedes Bild das nächste mit. Grenzen: Natural Earth (gemeinfrei, world-atlas)."""
import json, math
from pathlib import Path
import numpy as np
import bpy
import real as r
import beben as bb
import real_tank as rt
from weiss import buehne
from film import sm, klemm, aus3
from film_burger import neue
from film_steuer import klar, bk, strich, waechst
from film_tipps import tisch, TH, TI
from real import kasten, schrift, zyl, rohr
B = Path("/tmp/claude-0/real/bild_boerse"); rt.B = B; GEO = Path("/tmp/claude-0/geo/package/countries-10m.json")
X = dict(start=0, karte=.85, hormus=1.66, markt=2.50, stopp=3.22, dax=4.02, juni=4.92, preis=5.72, ende=6.60)
GR, RO, BL, OEL, GO = "#0C8A4C", "#C4161C", "#1F5FD0", "#2A3242", "#E0A526"
DAX = [(0, -6.5), (1, -7.1), (2, -11.5), (3, -11.8), (4, -8.3), (5, -5.8), (6, -2.5), (7, -4.5), (8, -4.3), (9, -3.3), (10, -5.1), (11, -1.6), (12, .4)]    # Wochenschluss gegen 27.02.2026 (25.284): 20.03. 22.380, 27.03. 22.301, 25.05. 25.389 belegt, der Rest aus dem Chart des Nutzers abgelesen


# ------------------------------------------------------------------------------------------------ Karte
def laender():
    if not hasattr(laender, "d"):
        t = json.load(open(GEO)); s, o = t["transform"]["scale"], t["transform"]["translate"]; A = [np.cumsum(np.array(a), 0) * s + o for a in t["arcs"]]
        ring = lambda R: np.concatenate([(A[i] if i >= 0 else A[~i][::-1])[(0 if k == 0 else 1):] for k, i in enumerate(R)])
        laender.d = [(g["properties"]["name"], [ring(p[0]) for p in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]])]) for g in t["objects"]["countries"]["geometries"] if g.get("arcs")]
    return laender.d


def schnitt(P, K):
    """Vieleck P an konvexem Rand K (gegen den Uhrzeiger) abschneiden"""
    P = [tuple(p) for p in P]
    for a, b in zip(K, K[1:] + K[:1]):
        innen = lambda p: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= 0; Q = []
        for p, q in zip(P, P[1:] + P[:1]):
            i, j = innen(p), innen(q)
            if i != j: u = ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])); v = ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0])); w = u / (u - v); s = (p[0] + (q[0] - p[0]) * w, p[1] + (q[1] - p[1]) * w); Q += [p, s] if i else [s]
            elif i: Q.append(p)
        P = Q
        if len(P) < 3: return []
    return P


def scheibe(R, x, y, z, d, farbe):
    """flaches Vieleck (Meter in der Kartenebene) als stehende Platte der Dicke d, Vorderseite bei y"""
    c = bpy.data.curves.new("land", "CURVE"); c.dimensions = "2D"; c.fill_mode = "BOTH"; c.extrude = d / 2; c.bevel_depth = .0005
    for P in R: s = c.splines.new("POLY"); s.points.add(len(P) - 1); s.points.foreach_set("co", np.c_[np.array(P), np.zeros(len(P)), np.ones(len(P))].ravel()); s.use_cyclic_u = True
    o = bpy.data.objects.new("land", c); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, y + d / 2, z); c.materials.append(klar(farbe)); return o


def karte_(x, z, mitte, k, rand, y=0., rot="Iran"):
    """→ (ort(lon, lat), Objekt des roten Landes); rand = konvexes Vieleck in Metern um die Mitte"""
    c = math.cos(math.radians(mitte[1])); um = lambda P: [((a - mitte[0]) * c * k, (b - mitte[1]) * k) for a, b in P]; W = []
    for n, L in laender():
        R = [q for q in (schnitt(um(p), rand) for p in L if p[:, 0].max() > mitte[0] - 30 and p[:, 0].min() < mitte[0] + 30 and p[:, 1].max() > mitte[1] - 20 and p[:, 1].min() < mitte[1] + 20) if q]
        if R and n == rot: W = R
        elif R: scheibe(R, x, y - .004, z, .004, "#F3F5F8")
    return lambda lo, la: (x + (lo - mitte[0]) * c * k, y, z + (la - mitte[1]) * k), W


def bogen(F, a, b, t, d=.55, hoch=.05, farbe=RO):
    """Flugweg von a nach b, wächst in 16 Stücken, davor fliegt ein heller Punkt"""
    w = lambda u: (a[0] + (b[0] - a[0]) * u, -.021 - hoch * 4 * u * (1 - u), a[2] + (b[2] - a[2]) * u + .020 * 4 * u * (1 - u)); n = 16
    for i in range(n): F.teil([rohr([w((i + q / 4) / n) for q in range(5)], .0017, klar("#1E2430"), 8, False)]).an(t + d * i / n)
    zk = F.teil([zyl(0, 0, -.0011, .0011, .0090, klar("#FFFFFF"), n=40)], um=(0, 0, 0)); zk.an(t + d).bewegt(lambda q: ((b[0], -.0215, b[2]), (90, 0, 0), (min(1, aus3((q - t - d) / .25)),) * 2 + (1,)))
    rg = F.teil([r.dreh([(.9, -.05), (1, -.05), (1, .05), (.9, .05)], 0, 0, 0, klar("#FFFFFF"), 48)], um=(0, 0, 0)); rg.an(t + d).aus(t + d + .8).bewegt(lambda q: ((b[0], -.0218, b[2]), (90, 0, 0), ((.008 + .020 * aus3((q - t - d) / .8)),) * 2 + (.01,)))


def karte(F, e):
    x, z, w, h = X["karte"], .158, .238, .142; kasten(x - w - .006, x + w + .006, .0, .014, z - h - .006, z + h + .006, klar("#1E2430"), .003); kasten(x - w, x + w, -.002, .004, z - h, z + h, klar("#BFD6EC"), .001)
    for s in (-1, 1): kasten(x + s * .16 - .018, x + s * .16 + .018, -.045, .055, 0, .010, klar("#1E2430"), .003)
    o, R = karte_(x, z, (47.9, 31.3), .0176, [(-w, -h), (w, -h), (w, h), (-w, h)]); I = F.teil(lambda: (scheibe(R, x, -.006, z, .006, "#D8333B"), schrift("IRAN", *(lambda p: (p[0], -.0075, p[2]))(o(55.5, 33.3)), .042, klar("#FFFFFF"), (90, 0, 0), tief=.002)))
    I.bewegt(lambda q: ((0, -.010 * sm((q - e["iran"] + .1) / .35), 0), (0, 0, 0), (1, 1, 1)))
    s = o(34.9, 31.3); u = o(60.3, 24.6)
    for i, (a, b) in enumerate(((s, (46.3, 38.1)), (u, (56.3, 27.3)), (s, (51.4, 35.7)), (u, (51.7, 32.6)), (s, (48.3, 31.4)), (u, (59.6, 36.3)))): bogen(F, a, o(*b), e["greifen"] + .1 + i * .22)


def fass(x, y, z, h=.070, farbe=OEL, wort=None, rr=.335):
    """Ölfass mit Sicken, auf Wunsch mit aufgelegter Schrift (folgt der Rundung)"""
    R = h * rr; P = [(0, 0), (R * .94, 0), (R, .02 * h), (R, .06 * h), (R * .97, .08 * h)]
    for s in (.35, .66): P += [(R * .97, (s - .03) * h), (R * 1.015, s * h), (R * .97, (s + .03) * h)]
    P += [(R * .97, .92 * h), (R, .94 * h), (R, .985 * h), (R * .95, h), (R * .90, h), (R * .89, .965 * h), (0, .965 * h)]; r.dreh(P, x, y, z, r.stoff("fass" + farbe, farbe, .52, .05, relief=.02, fleck=.03, lack=.12), 72); zyl(x + R * .5, y - R * .2, z + .965 * h, z + .985 * h, R * .13, klar("#9AA3B2"))
    if wort:
        o = schrift(wort, 0, 0, 0, h * .25, klar("#FFFFFF"), (90, 0, 0), tief=.0004); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); m = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); M = o.matrix_world; c = [M @ v.co for v in m.vertices]; bpy.data.objects.remove(o); ym = min(v.y for v in c)
        for v, p in zip(m.vertices, c): a = p.x / R; q = R * 1.004 + (.0006 if p.y < ym + .0002 else 0); v.co = (x + q * math.sin(a), y - q * math.cos(a), z + .505 * h + p.z)
        n = bpy.data.objects.new("wort", m); bpy.context.scene.collection.objects.link(n); m.materials.clear(); m.materials.append(klar("#FFFFFF"))


LUPE = [(-.140 * math.cos(-a), -.140 * math.sin(a)) for a in np.linspace(0, math.tau, 72, endpoint=False)]
WEG = [(53.9, 25.9), (54.9, 25.85), (55.7, 26.15), (56.25, 26.52), (56.62, 26.38), (56.85, 25.9), (57.25, 25.3), (58.0, 24.9)]


def hormus(F, e):
    """die Meerenge als runde Lupe, Tanker fahren hindurch; daneben fünf Fässer, eines davon kam hier durch"""
    x, z, ra = X["hormus"] - .115, .152, .140; 
    for R_, y0, y1, f in ((ra + .007, .0, .014, "#1E2430"), (ra, -.002, .004, "#BFD6EC")): o = zyl(0, 0, 0, y1 - y0, R_, klar(f), n=128); o.rotation_euler = (math.pi / 2, 0, 0); o.location = (x, y1, z)
    o_, R = karte_(x, z, (56.25, 26.35), .060, LUPE[::-1] if (LUPE[1][0] - LUPE[0][0]) * (0 - LUPE[0][1]) - (LUPE[1][1] - LUPE[0][1]) * (0 - LUPE[0][0]) < 0 else LUPE); scheibe(R, x, -.008, z, .008, "#D8333B")
    schrift("IRAN", *(lambda p: (p[0], -.0095, p[2]))(o_(56.3, 27.95)), .030, klar("#FFFFFF"), (90, 0, 0), tief=.002); schrift("OMAN", *(lambda p: (p[0], -.0050, p[2]))(o_(56.3, 24.75)), .024, klar("#3C424E"), (90, 0, 0), tief=.001)
    kasten(x - .07, x + .07, -.03, .04, 0, .010, klar("#1E2430"), .003); W = np.array([(o_(*p)[0], o_(*p)[2]) for p in WEG]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(W, axis=0).T))]; fein = np.linspace(0, L[-1], 200); G = np.c_[np.interp(fein, L, W[:, 0]), np.interp(fein, L, W[:, 1])]; kn = np.hanning(33); kn /= kn.sum(); V = np.pad(G, ((16, 16), (0, 0)), "edge"); G = np.c_[np.convolve(V[:, 0], kn, "valid"), np.convolve(V[:, 1], kn, "valid")]
    for i in range(0, 200, 7): rohr([(G[i][0], -.0035, G[i][1]), (G[min(i + 3, 199)][0], -.0035, G[min(i + 3, 199)][1])], .0009, klar("#5E88B5"), 6, False)
    def schiff():
        with r.gruppe() as g: r.tanker()
        g.setz((0, 0, 0), (90, 0, 0), .0042)
    for i in range(4):
        T = F.teil(schiff, um=(0, 0, 0))
        def weg(q, i=i): u = .16 + .235 * i + (q - e["genau"]) * .030; u = min(.995, max(.005, u)); k = u * 198; a = int(k); p = G[a] + (G[a + 1] - G[a]) * (k - a); b_, c_ = G[max(0, a - 6)], G[min(199, a + 7)]; w = math.degrees(math.atan2(c_[1] - b_[1], c_[0] - b_[0])); return (p[0], -.006, p[1]), (0, 180 - w, 0), (1, 1, 1)
        T.bewegt(weg)
    fx = X["hormus"] + .165; h = .098; R_ = h * .345; P = [(-2 * R_, 0), (0, 0), (2 * R_, 0), (-R_, h * 1.0), (R_, h * 1.0)]
    for i, (a, b) in enumerate(P):
        t = e["floss"] - .1 + i * .11; g = i == 4; T = F.teil(lambda: fass(fx + a, -.01, b, h, OEL), um=(fx + a, -.01, b)); T.an(t).bewegt(lambda q, t=t: ((0, 0, .07 * (1 - aus3((q - t) / .30))), (0, 0, 0), (1, 1, 1)))
        if g: t2 = e["fünftel"]; T.aus(t2); F.teil(lambda: fass(fx + a, -.01, b, h, GO), um=(fx + a, -.01, b + h / 2)).an(t2).bewegt(lambda q: ((0, -.045 * sm((q - t2) / .35), 0), (0, 0, 0), (1 + .07 * math.exp(-7 * max(0, q - t2)) * math.sin(16 * max(0, q - t2)),) * 3))


# ------------------------------------------------------------------------------------------------ Börse
def gestell(x, z, b):
    """Nulllinie auf zwei schmalen Pfosten: alles, was darunter hängt, ist Verlust"""
    D = klar("#1E2430"); kasten(x - b, x + b, -.030, .030, z - .003, z + .003, D, .001)
    for s in (-1, 1): kasten(x + s * (b - .004) - .004, x + s * (b - .004) + .004, .016, .024, 0, z, D, .0015); kasten(x + s * (b - .004) - .014, x + s * (b - .004) + .014, -.03, .07, 0, .007, D, .002)


def markt(F, e):
    x, z, k = X["markt"], .262, .0435; gestell(x, z, .27)
    for i, (p, t) in enumerate(((1.9, e["nasdaq"]), (2.9, e["nvidia"]), (5.0, e["bitcoin"]))): px = x - .165 + i * .165; waechst(F.teil([bk(px, z - .0035 - p * k, z - .0035, .115, RO)], um=(px, 0, z - .0035)), t - .05, .7)


def stopp(F, e):
    x = X["stopp"]; t = e["stopp"] - .05
    def handy(n):
        def f():
            with r.gruppe() as g: r.telefon(B / f"{n}.png"); m = r.M.pop("schirm"); next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .74
            g.setz((x, 0, .002), (0, 0, 6), .0365)
        return neue(f)
    A, N = F.teil(handy("verkaufen"), um=(x, 0, .15)), F.teil(handy("stopp"), um=(x, 0, .15)); m = t + .16; A.aus(m); N.an(m)                       # dreht sich bei „Stopp“ einmal um, danach ist der Knopf grau
    A.bewegt(lambda q: ((0, 0, 0), (0, 0, 90 * klemm((q - t) / .16) ** 1.5), (1 + .025 * max(0, math.sin((q - e["schnell"]) * 14)) * (e["schnell"] < q < e["verkaufen"] + .4),) * 3)); N.bewegt(lambda q: ((0, 0, 0), (0, 0, -90 * (1 - aus3((q - m) / .35))), (1, 1, 1)))


def dax(F, e):
    """13 Wochen nach dem Angriff: jeder Balken gleitet aus dem vorigen, rot bis zum Tief, grün zurück bis zur Linie"""
    x, z, k = X["dax"], .272, .0190; gestell(x, z, .29); px = lambda i: x - .258 + i * .0430; b_ = .034; a0, a1 = e["verliert"], e["n12"] + .1; b0, b1 = e["und3"] + .05, e["alles2"] + .35
    for i, p in DAX:
        t = a0 + (a1 - a0) * i / 3.4 if i < 4 else b0 + (b1 - b0) * (i - 4) / 8.; f = RO if i < 4 else GR
        if p < 0: waechst(F.teil([bk(px(i), z - .0035 + p * k, z - .0035, b_, f)], um=(px(i), 0, z - .0035)), t, .40)
        else: waechst(F.teil([bk(px(i), z + .0035, z + .0035 + .020, b_, f)], um=(px(i), 0, z + .0035)), t, .40)


def saeule(F, x, y, z0, hoehe, b, farbe, an=None, wort=None, fh=.060, wackelt=None):
    """Ölpreis: Säule mit Fass obendrauf; hoehe(t) in Metern"""
    w = wackelt or (lambda q: 0.); S = F.teil([kasten(x - b / 2, x + b / 2, y - b / 2, y + b / 2, z0, z0 + 1, klar(farbe), .0)], um=(x, y, z0)); S.hoehe(lambda q: max(.0016, hoehe(q))); T = F.teil(lambda: fass(x, y, z0, fh, OEL, wort), um=(x, y, z0)); T.bewegt(lambda q: ((w(q), 0, hoehe(q)), (0, 0, 0), (1, 1, 1)))
    if an is not None: S.an(an); T.an(an)
    return S, T


def juni(F, e):
    x, k = X["juni"], .0030; strich(-.002, x - .27, x + .27)
    for i, (p, t, f) in enumerate(((77, e["im"] - .5, RO), (71.5, e["spuk"] - .1, GO), (67.1, e["n22"] - .05, GR))):
        px = x - .17 + i * .17; saeule(F, px, 0, 0, lambda q, p=p, t=t: p * k * aus3((q - t) / .5), .092, f, t, None, .056)


def preis(F, e):
    x, k = X["preis"], .0023; strich(-.002, x - .27, x + .27); h = lambda q: k * (90 * aus3((q - e["aber"] - .15) / .6) + 10 * sm((q - e["n100"]) / .55))
    saeule(F, x + .10, 0, 0, h, .105, RO, e["aber"] + .15, None, .056); saeule(F, x - .12, 0, 0, lambda q: k * 73 * aus3((q - e["statt"] + .1) / .5), .105, "#8B93A1", e["statt"] - .1, None, .056)
    F.teil([kasten(x - .25 + i * .0215, x - .25 + i * .0215 + .013, -.060, -.057, 100 * k - .0013, 100 * k + .0013, klar("#1E2430"), .0004) for i in range(24)], um=(x - .25, 0, 0)).an(e["experten"]).bewegt(lambda q: ((0, 0, 0), (0, 0, 0), (max(.002, aus3((q - e["experten"]) / .5)), 1, 1)))


# ------------------------------------------------------------------------------------------------ Tisch
def ruck(q, t, h=.006): u = q - t; return h * math.exp(-5 * u) * math.sin(46 * u) if u > 0 else 0.
YT, SX = -.060, .084


def b_start(F, e):
    """der erste Moment: Panda steht oben auf der Börse, sie bricht unter ihm weg und wird rot, dann schießt ihn das Ölfass nach oben (Bahn: beben.py)"""
    def saeulen(x, y, b, tief, hoch, kipp=None, bis=None):
        for f, rot in ((GR, False), (RO, True)):
            U = F.teil([kasten(x - b / 2, x + b / 2, y - tief / 2, y + tief / 2, 0, 1, klar(f), .0)], um=(x, y - (tief / 2 if kipp else 0), 0)); U.hoehe(hoch[0]); U.an(hoch[1]) if rot else U.aus(hoch[1])
            if bis: U.aus(bis)
            if kipp: U.dreh(kipp)
    b2 = e["börsenbeben"]
    def werte(x, y, top, name, W, g=1., bis=None):
        """Name und Wert stehen auf dem Balken und fallen mit ihm; W = [(ab, Text), …] springt weiter wie eine Kurstafel"""
        V = [F.teil([schrift(name, x, y - .0006, -.026 * g, .030 * g, klar("#FFFFFF"), (90, 0, 0), tief=.0006)], um=(x, y, 0))]
        for k, (a, tx) in enumerate(W):
            V.append(F.teil([schrift(tx, x, y - .0006, -.068 * g, .043 * g, klar("#FFFFFF"), (90, 0, 0), tief=.0006)], um=(x, y, 0)).an(a))
            if k + 1 < len(W): V[-1].aus(W[k + 1][0])
        for v in V:
            v.bahn(lambda q: (0, 0, top(q)))
            if bis: v.aus(bis)
    zz = lambda z: f"−{z:.1f} %".replace(".", ",") if z % 1 else f"−{z:.0f} %"
    lauf = lambda t, S: [(-1., "0 %"), *[(t + .07 + .085 * k, zz(z)) for k, z in enumerate(S[:3])], *[(b2 + .06 + .085 * k, zz(z)) for k, z in enumerate(S[3:])]]
    for i, (x, b, h, h1, h2, n, S) in enumerate(((-.305, .135, .31, .17, .130, "NASDAQ", (.4, .8, 1.1, 1.6, 2)), (-.163, .135, .37, .19, .118, "NVIDIA", (.5, 1.1, 1.6, 2.4, 3)), (.185, .145, .52, .24, .107, "BITCOIN", (.9, 1.9, 2.9, 4.1, 5)), (.335, .135, .66, .29, .06, None, None))):
        t = .01 + .045 * i; top = lambda q, h=h, h1=h1, h2=h2, t=t, i=i: max(.004, h - (h - h1) * bb.faellt(q, t, .26) - (h1 - h2) * bb.faellt(q, b2 - .02 + .03 * i, .24) + .002 * math.exp(-4 * q) * math.sin(50 * q + i))
        saeulen(x, .12, b, .09, (top, t + .07))
        if n: werte(x, .075, top, n, lauf(t, S))
    saeulen(0, -.01, .185, .11, (lambda q: max(.0016, bb.balken(q, e)), .10), bis=bb.t_oel(e) + .1)
    werte(0, -.065, lambda q: bb.balken(q, e), "DAX", [(-1., "26.585"), (.10, "−0,4 %"), (.19, "−0,6 %"), (.28, "−0,8 %"), (b2 + .06, "−1,0 %"), (b2 + .16, "−1,2 %")], 1.22, bis=bb.t_oel(e) + .08)
    for x, h, t, d in ((.315, .46, b2 + .02, .52),):                          # vorn kippt ein Balken auf den Zuschauer zu
        saeulen(x, -.20, .105, .09, (lambda q, h=h: h + .002 * math.exp(-4 * q) * math.sin(50 * q), .16 if x < 0 else .24), kipp=lambda q, t=t, d=d: (90 * bb.faellt(q, t, d, .045), 0, 0), bis=e["n10"])
    S = F.teil([kasten(-.075, .075, -.085, .065, -1, 0, klar(GR), .0)], um=(0, 0, 0)); T = F.teil(lambda: fass(0, -.01, 0, bb.FASS, OEL, "ÖL", .42), um=(0, 0, 0))
    for q, o in ((S, bb.FASS), (T, bb.FASS)): q.an(bb.t_oel(e) - .03).aus(bb.t_ab(e) + bb.AB).bewegt(lambda t, o=o: ((0, 0, bb.fass(t, e) - o), (0, 0, 0), (1, 1, 1)))


def b_ende(F, e):
    """wie am Anfang: dieselbe Ölsäule, jetzt bei 100 $, daneben die Zapfsäule"""
    x = X["ende"]; weg = lambda q: .62 * (1 - sm((q - e["dann2"] + .05) / .50)); t_ = lambda q: ((0, 0, -weg(q)), (0, 0, 0), (1, 1, 1)); F.teil(lambda: tisch(x, -.36, .62), um=(x, 0, 0)).bewegt(t_)
    S, T = saeule(F, x + SX, YT, TH, lambda q: .120 + .045 * aus3((q - e["tanke"]) / .6), .056, RO, None, "ÖL", .068); S.bewegt(t_); T.bewegt(t_)
    def pumpe():
        with r.gruppe() as g: rt.saeule(0, 0, "saeule"); kasten(-.55, .55, -.32, .32, 0, .15, klar("#1E2430"), .02)
        g.setz((x - .108, YT + .02, TH), (0, 0, 8), .058)
    P = F.teil(pumpe, um=(x - .108, YT, TH)); P.bewegt(t_).bewegt(lambda q: ((0, 0, 0), (0, 0, 0), (1 + .05 * math.exp(-6 * max(0, q - e["richtig"])) * math.sin(15 * max(0, q - e["richtig"])),) * 3))


TEILE = dict(start=b_start, karte=karte, hormus=hormus, markt=markt, stopp=stopp, dax=dax, juni=juni, preis=preis, ende=b_ende); NAMEN = list(TEILE)
def welt(F, n):
    buehne(.35, kachel=0, sonne=1.05, hoehe=70, hell=.92); i = NAMEN.index(n)
    for m in NAMEN[max(0, i - 1):i + 2]: TEILE[m](F, F.E)
for _n in NAMEN: globals()[_n] = (lambda n: lambda F: welt(F, n))(_n)                    # Stationsname → ganze Welt mit Nachbarn
