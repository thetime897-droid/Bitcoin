"""„Die Millionen-Wette“ als Film auf der weißen Bühne: je Station eine Funktion (Aufruf über film.py)."""
import math
import numpy as np
import bpy
import real as r
import real_wette as w
import real_burger as rb
import real_steuer as st
import chart
import bruch
import stadt
from weiss import buehne
from film import sm, klemm, aus3, ein3, feder
from real import stoff, kasten, zyl, rohr, kugel, schrift
TAU = math.tau
from mathutils import Euler, Vector
NOTE = .0656  # Tiefe eines Scheins
STEIN = lambda: stoff("bodenbruch", "#E9ECF1", .55, relief=.25, koernung=260, fleck=.06)


# ---------------------------------------------------------------- einer gegen die gesamte Wall Street
def wall(F):
    E = F.E; buehne(.42); V = bruch.brocken(STEIN(), .0075, 3); B = F.teil(lambda: w.block(.075, -.13, 0, .105, dr=-14), um=(.075, -.13, 0)); B.fall(E["buffett"] - .12, .42, .22, .07)
    # (x, y, Breite, Höhe, Stil, Zeit): erst fern und klein, dann immer näher und höher, bis sie über dem Block stehen
    L = [(-.10, 1.15, .13, .52, "stufen", E["forderte"] + .16), (.20, 1.05, .13, .46, "schlank", E["n2007"] + .02), (.02, .95, .11, .62, "flach", E["n2007"] + .40),
         (-.255, .74, .13, .70, "schlank", E["die"] - .16), (.300, .72, .14, .78, "stufen", E["die"] + .02), (-.095, .62, .115, .60, "flach", E["die"] + .18), (.150, .56, .115, .66, "schlank", E["gesamte"] - .02),
         (.315, .34, .135, .84, "flach", E["gesamte"] + .16), (-.285, .36, .140, .92, "stufen", E["gesamte"] + .32), (.020, .34, .150, 1.02, "stufen", E["wall"] - .04), (.250, .13, .120, .80, "schlank", E["street"] - .04), (-.235, .12, .115, .76, "flach", E["street"] + .10)]
    for i, (x, y, b, h, stil, t) in enumerate(L):
        o = stadt.turm(x, y, b, h, 20 + i, stil, gold=i % 3 != 1); T = F.teil([o], um=(x, y, 0)); d = .42 + .10 * h
        T.bewegt(lambda q, t=t, d=d, h=h: ((0, 0, -(h * 1.28) * (1 - feder((q - t) / d, .95, 5.2))), (0, 0, 0), (1, 1, 1))).an(t - .04)
        T.dreh(lambda q, i=i, y=y, x=x: ((5.0 if y < .5 else 3.0) * sm((q - E["heraus"] + .10) / .55), 0, (3 * math.sin(i * 2.3)) * (1 - sm((q - E["heraus"] + .1) / .55))))   # zum Schluss beugen sie sich über den Kleinen
        k = 1 + 1.1 * max(0, y); bruch.spritzer(F, V, t, [(x, y, b * .62)], 12 if y < .6 else 7, (.15, .75), (.7, 1.9), saat=40 + i, gr=(.5 * k, 1.8 * k))
    stadt.licht([(0, .2), (E["street"], .25), (E["street"] + .10, 3.2), (E["street"] + .22, .8), (E["heraus"], 3.4), (99, 3.4)])


# ---------------------------------------------------------------- 2008: die Börse kracht zusammen
def krater(F, x, y, t, rad=.085, n=11, saat=3):
    """Bodenplatten brechen beim Einschlag auf und stellen sich schräg"""
    q = np.random.default_rng(saat); w0 = 0
    for i in range(n):
        a0, a1 = TAU * (i + q.uniform(-.2, .2)) / n, TAU * (i + .92 + q.uniform(-.2, .1)) / n; r0, r1 = rad * .72, rad * q.uniform(1.15, 1.75); d = .009; P = [(r0 * math.cos(a0), r0 * math.sin(a0)), (r1 * math.cos(a0), r1 * math.sin(a0)), (r1 * 1.06 * math.cos((a0 + a1) / 2), r1 * 1.06 * math.sin((a0 + a1) / 2)), (r1 * math.cos(a1), r1 * math.sin(a1)), (r0 * math.cos(a1), r0 * math.sin(a1))]; m = len(P); am = (a0 + a1) / 2; c = np.array((r1 * math.cos(am), r1 * math.sin(am)))
        V = [(p[0] - c[0], p[1] - c[1], z) for z in (-d, 0) for p in P]; o = r.netz(V, [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(k, (k + 1) % m, m + (k + 1) % m, m + k) for k in range(m)], STEIN(), fase=.0008); o.location = (x + c[0], y + c[1], .0004); g = q.uniform(10, 26)
        T = F.teil([o], um=(x + c[0], y + c[1], .0004)); T.an(t).bewegt(lambda z, am=am, g=g: ((0, 0, .004 * klemm((z - t) / .06)), (g * math.sin(am) * -1 * feder((z - t) / .30, 1, 5), g * math.cos(am) * feder((z - t) / .30, 1, 5), 0), (1, 1, 1)))


def crash(F):
    E = F.E; t0 = F.t0; tk = E["kracht"] + .03; buehne(.38); H = np.array([.130, .175, .225, .280, .335, .385]); X = [-.105 + i * .070 for i in range(6)]; bb = .056; los = []; G = stoff("gruenbruch", "#1FBF70", .35, relief=.15, koernung=300, fleck=.1, lack=.3); y0 = .02; wer = []
    for i, (x, h) in enumerate(zip(X, H)):
        t = bruch.zerlege(chart.balken(x, .0004, h, bb, chart.GRUEN, y0, bb, .0018), int(14 + 85 * h), G, 7 + i, .36); los += t; wer += [i] * len(t)
    # rote Kerze: schlägt senkrecht ein, bleibt im Krater stehen. Zwei unsichtbare Druckwellen schieben die Trümmer nach außen und nach vorn
    bx, bh, rh = .105, .104, .43; hoch = .40; v = 5.; tb = hoch / v
    R = F.teil(lambda: kasten(bx - bh / 2, bx + bh / 2, y0 - bh / 2, y0 + bh / 2, 0, rh, chart.ST(chart.ROT), .004), um=(bx, y0, 0)); zr = lambda s: hoch - v * s if s < tb else .010 * math.exp(-9 * (s - tb)) * abs(math.sin(26 * (s - tb)))
    # Druckwelle: was unter der roten Kerze steht, platzt von oben nach unten weg; die Nachbarn werden nach außen und nach vorn umgeworfen, den Rest macht die Schwerkraft
    q = np.random.default_rng(12); start = []
    for o, i in zip(los, wer):
        x, y, z = o.location; d = x - bx; n = lambda m, s_: float(q.normal(m, s_))
        if i == 3: a = q.uniform(0, TAU); c = q.uniform(.5, 1.5); start.append(((c * math.cos(a), c * math.sin(a) - .25, n(.25, .45)), tuple(q.normal(0, 9, 3)), max(0, (hoch - z) / v)))
        else: k = math.copysign(1, d); e = math.exp(-abs(d) / .11); start.append(((k * (1.5 * e + .18 + .9 * z) * q.uniform(.7, 1.25), n(-.22, .30), n(.10 + .5 * e, .22)), tuple(q.normal(0, 5, 3)), .035 + abs(d) * .42 + max(0, .16 - z) * .22))
    P = [(tk - .001, 0.), (tk + .05, .070), (tk + .50, .125), (tk + .95, .27), (tk + 1.6, .62), (tk + 2.8, 1.75)]; tempo = lambda t: float(np.interp(t, *zip(*P)))
    A = F.physik(los, tempo=tempo, dauer=1.8, reib=.62, prall=.22, form="CONVEX_HULL", start=start)
    for i, T in enumerate([T for T in F.T if T.b]):                                             # vorher: Balken wachsen nacheinander (Bruchstücke liegen noch dicht zusammen)
        def b(t, g=T.b, k=wer[i], a=A[0, i].copy(), S0=np.array(T.o.scale)):
            if t >= tk: return g(t)
            u = feder((t - t0 - .02 - k * .17) / .42, 1., 5.4)
            if u <= .002: return None
            p = a[:3].copy(); p[2] *= u; return p, a[3:], S0 * (1, 1, max(.002, u))
        T.b = b
    R.an(tk - .30).bahn(lambda q: (0, 0, zr(tempo(q)) + (0 if q >= tk else 9.0 * (tk - q) * (.35 + 1.2 * (tk - q)))))
    krater(F, bx, y0, tk + .045); V = bruch.brocken(chart.ST("#16B368"), .0055, 5); bruch.spritzer(F, V, tk + .01, [(bx, y0, .05), (bx, 0, .09)], 55, (.3, 2.2), (.6, 2.6), saat=9, langsam=.40, gr=(.35, 1.5)); V2 = bruch.brocken(STEIN(), .0055, 6); bruch.spritzer(F, V2, tk + .05, [(bx, y0, .07)], 60, (.3, 1.5), (.4, 1.9), saat=10, langsam=.40)
    chart.linien((0, 1, 2, 3), -.29, .29, .07, .10, .16)


# ---------------------------------------------------------------- Helfer: Geldscheine
def flatter(F, o, t, p0, v, w, art=0., g=2.6, k=2.6, boden=None, r0=(0, 0, 0), saat=1, bis=None):
    """Papier fliegt: schneller Anfang, die Luft bremst, dann schaukelt es herunter; boden = Höhe, auf der es liegen bleibt"""
    q = np.random.default_rng(saat); ph, a = q.uniform(0, TAU), q.uniform(.012, .03); S = np.array(o.scale); p0, v, w, r0 = (np.array(x, float) for x in (p0, v, w, np.radians(r0))); vs = g / k
    def ort(u): e = (1 - math.exp(-k * u)) / k; return p0 + v * e + np.array((a * math.sin(5.2 * u + ph) * min(1, u * 2), 0, -vs * (u - e)))
    ende = 9.
    if boden is not None:
        u = 0.05
        while u < 9 and not (ort(u)[2] < boden and u > .15): u += .01
        ende = u
    def b(z):
        u = z - t
        if u < 0 or (bis and z > bis): return None
        m = min(u, ende); p = ort(m); f = sm(min(1, (ende - m) / .22)) if boden is not None else 1.; R = r0 + w * ((1 - math.exp(-1.6 * m)) / 1.6) + (.35 * math.sin(5.2 * m + ph), .25 * math.cos(4.1 * m + ph), 0); R = np.array((R[0] * f, R[1] * f, R[2]))
        if u > ende: p = p.copy(); p[2] = boden; d = min(1, (u - ende) / .25); p[0] += v[0] * .02 * aus3(d); p[1] += v[1] * .02 * aus3(d)
        return p, R, S
    T = F.obj(o); T.b = b; return T


def stapel(F, x, y, n0, n1, d, k, ta, t0, t1, saat=1, fall=.34):
    """n0 Scheine mit Banderole fallen zur Zeit ta als Bündel, danach regnen n1 − n0 einzelne darauf (t0 bis t1)"""
    q = np.random.default_rng(saat); B = F.teil(lambda: w.geldstapel(x, y, n0, .0, d, k=k, saat=saat), um=(x, y, 0)); B.fall(ta, .40, .24, .05)
    w_, h_ = .147 * k, NOTE * k; m = [stoff("notenrand" + str(i), f, .75, relief=.3, koernung=500, fleck=.12) for i, f in enumerate(("#C9D5BC", "#A9BD9F"))]; vor = [kasten(-w_ / 2, w_ / 2, -h_ / 2, h_ / 2, 0, d * .94, a, 0) for a in m]; zeit = []
    for a in vor: a["ebene"] = "vorlage"; a.location = (0, 0, -9)
    G = [w.dollar((0, 0, -9), 0, k) for _ in range(8)]                                       # acht fliegende Scheine reichen, sie werden immer wieder benutzt
    n = n1 - n0; T = [t0 + (t1 - t0) * (i / max(1, n - 1)) ** .85 for i in range(n)]; P = [(x + q.normal(0, .0017), y + q.normal(0, .0014), math.radians(q.normal(0, .8))) for _ in range(n)]
    for i in range(n - 1):
        o = vor[i % 2].copy(); bpy.context.scene.collection.objects.link(o); o["ebene"] = "fest"; o.location = (P[i][0], P[i][1], (n0 + i) * d); o.rotation_euler = (0, 0, P[i][2]); F.obj(o).an(T[i])
    O = w.dollar((x, y, 0), 0, k); S = np.array(O.scale); zt = lambda t: sum(1 for a in T if a <= t); To = F.obj(O); To.b = lambda t: (np.array((*P[max(0, zt(t) - 1)][:2], (n0 + zt(t) - 1) * d + .0002)), np.array((0, 0, P[max(0, zt(t) - 1)][2])), S) if zt(t) else None
    Z = {j: [i for i in range(n) if i % 8 == j] for j in range(8)}
    for j, o in enumerate(G):
        sx, sy, dr = q.uniform(-.05, .05), q.uniform(-.03, .03), q.uniform(-.7, .7)
        def b(t, L=Z[j], sx=sx, sy=sy, dr=dr, S=np.array(o.scale)):
            for i in L:
                u = (T[i] - t) / fall
                if 0 < u <= 1: return np.array((P[i][0] + sx * u, P[i][1] + sy * u, (n0 + i) * d + .36 * (1 - (1 - u) ** 2))), np.array((.5 * u * (1 if i % 3 else -1), .4 * u, P[i][2] + dr * u)), S
            return None
        F.obj(o).b = b
    return B


# ---------------------------------------------------------------- Einstieg: der Wettschein knallt auf den Tisch, das Geld fliegt
def hook(F):
    E = F.E; q = np.random.default_rng(11); st.unterlage(); tk = .17; G = F.teil(lambda: w.geldstapel(-.01, -.09, 46, .0036, band=0, k=1.05, dr=6), um=(-.01, -.09, 0)); G.aus(tk - .012)
    S = F.teil([w.schein_wette("wette_offen")], um=(0, -.055, .0036)); S.bewegt(lambda t: ((-.01 * (1 - klemm(t / tk)), -.020 * (1 - klemm(t / tk)), .155 * (1 - klemm(t / tk) ** 1.6) + (.012 * math.sin(math.pi * klemm((t - tk) / .14)) if t > tk else 0)), (24 * (1 - klemm(t / tk) ** 1.4) - 3.0 * math.sin(math.pi * klemm((t - tk) / .16)), -13 * (1 - klemm(t / tk)), -11 * (1 - klemm(t / tk))), (1, 1, 1)))
    for i in range(34):                                                                       # zur Seite und nach hinten, das Gesicht des Pandas bleibt frei
        a = TAU * i / 34 + q.normal(0, .1); s = 1 if math.cos(a) > 0 else -1; v = (s * q.uniform(.7, 1.9), q.uniform(-.15, .75), q.uniform(.9, 2.5)); ld = i % 5 == 0
        if ld: v = (s * q.uniform(.45, .75), q.uniform(.05, .35), q.uniform(.7, 1.1))
        flatter(F, w.dollar((0, 0, 0), 0, .62), tk, (s * q.uniform(.02, .10), -.09 + q.uniform(-.03, .06), .02 + .0011 * i), v, tuple(q.uniform(-7, 7, 2)) + (q.uniform(-4, 4),), boden=.0042 + .0003 * i, r0=(0, 0, q.uniform(-20, 20)), saat=i)
    # „dein Geld“: drei Scheine rutschen zum Wettschein
    for i, (x, y, dr) in enumerate(((-.34, .02, 30), (.34, -.02, -25), (.30, .10, 70))): D = w.dollar((x * .60, y, .012 + .0006 * i), (0, 0, dr), .62); T = F.obj(D); T.rein(E["dein"] - .05 + .13 * i, .5, (x * .9, .02, 0), (0, 0, dr * 1.5), schwung=False)


# ---------------------------------------------------------------- einfach gegen teuer
def wuerfel(F, x, y, z, b_, t0, t1, dr=0., saat=4, hoch=.42):
    """genau 500 Würfel (je Firma einer) regnen Schicht für Schicht zum Block zusammen"""
    alt = set(bpy.data.objects); w.block(x, y, z, b_, dr=dr, saat=saat); L = sorted((o for o in bpy.data.objects if o not in alt and o["ebene"] == "fest"), key=lambda o: round(o.location.z, 5)); q = np.random.default_rng(saat); H = b_ / 10
    for o in L:
        k = round((o.location.z - z) / H - .5); t = t0 + (t1 - t0 - .3) * (k + q.uniform(0, 1.6)) / 11.6; h = hoch * q.uniform(.7, 1.1); T = F.obj(o); sx, sy = q.normal(0, .035, 2); w_ = q.uniform(-160, 160, 3); d = q.uniform(.24, .32)
        T.an(t).bewegt(lambda z_, t=t, h=h, sx=sx, sy=sy, w_=w_, d=d: (lambda u: ((sx * (1 - u), sy * (1 - u), h * (1 - u * u)), tuple(w_ * (1 - u)), (1, 1, 1)))(klemm((z_ - t) / d)))
    return L


def einfach(F):
    E = F.E; buehne(.35); PL = F.teil(lambda: w.podest(-.132), um=(-.132, 0, 0)).auf(F.t0 - .05, .5); PR = F.teil(lambda: w.podest(.132), um=(.132, 0, 0)).auf(F.t0 + .08, .5)
    L = wuerfel(F, -.132, -.015, .10, .19, E["ansage"], E["indexfonds"] + .05, 8); K = F.teil(lambda: w.kiste(.132, -.010, .10, .19, .19, .12), um=(.132, -.010, .10)); K.fall(E["teuren"] - .10, .45, .24, .06)
    # „schlägt“: das Podest des Blocks fährt hoch; „nach allen Kosten“: aus der Kiste fliegen Scheine heraus
    hub = lambda t: .045 * feder((t - E["schlägt"]) / .45, 1, 5); PL.hoehe(lambda t: 1 + hub(t) / .10)
    for T in F.T:
        if T.o in L: T.bahn(lambda t: (0, 0, hub(t)))
    q = np.random.default_rng(3)
    for i in range(9): s = -1 if i % 2 else 1; flatter(F, w.dollar((0, 0, 0), 0, .55), E["nach"] + .09 * i, (.132, -.01, .285), (s * q.uniform(.15, .75) + .25, q.uniform(-.35, .3), q.uniform(.9, 1.5)), tuple(q.uniform(-6, 6, 3)), boden=.002 + .0004 * i, r0=(80, 0, 0), saat=20 + i)


# ---------------------------------------------------------------- die Wette gilt: der Füller unterschreibt
def gilt(F):
    E = F.E; st.unterlage(); w.schein_wette("wette_gilt" if False else "wette_offen"); W, H = .328, .246; ta, tb = E["ein2"] - .02, E["an"] + .22; X0, X1, Y0, Y1 = 1138, 1800, 1085, 1254; n = 70; mat = st.bild if False else None
    p = st.B; st.B = w.B; G = st.blatt("wette_gilt", 0, 0, -9, W, H); m = G.data.materials[0]; st.B = p; bpy.data.objects.remove(G); zf = lambda u, v: .0008 + .004 * (.5 + .5 * math.sin(u * 3 + v * 5)) * abs(u - .5) * 2; sig = lambda t: klemm((t - ta) / (tb - ta))
    c, s = math.cos(math.radians(-2)), math.sin(math.radians(-2)); welt = lambda u, v, h=0.: (lambda a, b: (a * c - b * s, -.055 + a * s + b * c, .0036 + zf(u, v) + h))((u - .5) * W, (v - .5) * H)
    for i in range(n):                                                                        # Tinte erscheint streifenweise genau unter der Feder
        a, b = X0 + (X1 - X0) * i / n, X0 + (X1 - X0) * (i + 1) / n; u0, u1, v0, v1 = a / 2000, b / 2000, 1 - Y1 / 1500, 1 - Y0 / 1500; o = r.flaeche([welt(u0, v0, .00025), welt(u1, v0, .00025), welt(u1, v1, .00025), welt(u0, v1, .00025)], m, 1, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))); F.obj(o).an(ta + (tb - ta) * (i + .5) / n)
    L, GO = w.LACK(), w.GOLD(); T = F.teil(lambda: [r.dreh([(.0004, 0), (.0030, .014), (.0052, .020), (.0056, .075), (.0062, .079), (.0062, .084), (.0054, .087), (.0050, .138), (.0030, .145), (.0004, .146)], 0, 0, 0, L, 48), r.dreh([(.0064, .0785), (.0067, .080), (.0067, .083), (.0064, .0845)], 0, 0, 0, GO, 48), r.dreh([(.0002, -.007), (.0012, .000), (.0031, .0135), (.0002, .0135)], 0, 0, 0, GO, 32), kasten(-.0012, .0012, .0056, .0074, .086, .128, GO, .0004)])
    def b(t):
        x = sig(t); px = 1160 + 560 * x + 38 * math.sin(x * 61); py = 1190 - 62 * math.exp(-3 * x) * math.sin(x * 50) - 24 * math.sin(x * 71 + 1160); ab = 1 - sm((t - ta + .55) / .5); weg = sm((t - tb) / .35); q = welt(px / 2000, 1 - py / 1500, .0005 + .09 * ab + .055 * weg); R = Euler((math.radians(50 + 3 * math.sin(x * 25)), math.radians(27 + 2.5 * math.sin(x * 33 + 1)), math.radians(8))); sp = R.to_matrix() @ Vector((0, 0, -.007 * 1.05))
        return np.array((q[0] - sp.x + .10 * ab + .035 * weg, q[1] - sp.y - .05 * ab - .02 * weg, q[2] - sp.z)), np.array(R), np.ones(3) * 1.05
    T.b = b


# ---------------------------------------------------------------- fünf Fonds, dahinter viele Hedgefonds
def fuenf(F):
    E = F.E; buehne(.35); g, wb = .0315, .0275; X = [(i - 2) * .118 for i in range(5)]; q = np.random.default_rng(5); GO, LA = w.GOLD(), w.LACK()
    for i, x in enumerate(X): F.teil(lambda: [kasten(x - .053, x + .053, -.053, .053, .050, .062, GO, .002), kasten(x - .050, x + .050, -.050, .050, 0, .050, LA, .003), schrift(str(i + 1), x, -.0515, .025, .034, GO, (90, 0, 0), tief=.002)], um=(x, 0, 0)).fall(E["wählte"] - .12 + .11 * i, .40, .22, .08)
    v = kasten(-wb / 2, wb / 2, -wb / 2, wb / 2, -wb / 2, wb / 2, LA, .0018); d = kasten(-wb / 2 - .0006, wb / 2 + .0006, -wb / 2 - .0006, wb / 2 + .0006, .0048, .0076, GO, .0004); v["ebene"] = d["ebene"] = "vorlage"; v.location = d.location = (0, 0, -9)
    for a, x in enumerate(X):
        for k in range(5):
            for i in range(3):
                for j in range(3):
                    o = v.copy(); p = d.copy(); [bpy.context.scene.collection.objects.link(y) for y in (o, p)]; o["ebene"] = p["ebene"] = "fest"; p.parent = o; o.location = (x + (i - 1) * g, (j - 1) * g, .062 + (k + .5) * g); p.location = (0, 0, 0); t = E["dahinter"] + .15 + (E["n200"] + .45 - E["dahinter"]) * (k * .9 + a * .25 + q.uniform(0, .8)) / 6.1
                    T = F.obj(o); T.an(t).bewegt(lambda z, t=t, i=i, j=j, k=k: (lambda u: (((1 - i) * g * (1 - u) * .7, (1 - j) * g * (1 - u) * .7, -(.03 + .02 * k) * (1 - u) + .03 * math.sin(math.pi * klemm((z - t) / .34))), (0, 0, 80 * (1 - u)), (max(.02, u),) * 3))(feder((z - t) / .42, 1., 5.2)))
    # am Ende hebt es alles einmal kurz an, wie ein Atemzug


# ---------------------------------------------------------------- Runde 1
def runde1(F):
    E = F.E; buehne(.35); Z, k = .375, .0076; N = F.teil(lambda: chart.nulllinie(Z), um=(0, 0, Z)); N.bewegt(lambda t: ((0, 0, 0), (0, 0, 0), (max(.002, aus3((t - F.t0 + .12) / .35)), 1, 1)))
    lang = lambda t0, d: (lambda t: feder((t - t0) / d, 1., 5.4)); B = F.teil(lambda: chart.balken(-.205, Z - .003 - 37 * k, Z - .003, .098, chart.BLAU, tief=.07, fase=.003), um=(-.205, 0, Z - .003)); B.an(F.t0 + .04).hoehe(lang(F.t0 + .04, .55))
    for i, p in enumerate(w.PROFIS08): x = -.075 + i * .076; t = E["n52"] + .02 + .13 * i; F.teil(lambda: w.kiste(x, 0, Z - .003 + p * k, .056, -p * k, .05, False), um=(x, 0, Z - .003)).an(t).hoehe(lang(t, .45))
    for T in F.T[1:]: x = T.o.location.x; T.dreh(lambda t, x=x: (0, 1.6 * math.exp(-1.2 * max(0, t - F.t0 - .4)) * math.sin(5.5 * (t - F.t0) + 9 * x), 0))       # hängen und pendeln leicht aus


# ---------------------------------------------------------------- zehn Jahre: goldene Linie, dann zieht der Indexfonds vorbei
def kurse(F):
    E = F.E; buehne(.35); RX, RD, RK, RZ, zh = w.RX, w.RD, w.RK, w.RZ, w.zh; alt = set(bpy.data.objects); chart.linien((100, 150, 200), -.29, .222, RZ, RK, text=lambda v: ("0 %" if v == 100 else f"+{v - 100} %"), h=.026)
    P = [(RX - RD / 2 + i * RD, -.032, zh(v)) for i, v in w.PROFIS.items()]; J = list(w.PROFIS); ta, tb = E["nach2"] + .1, E["rund"] + .25; an = lambda jahr: ta + (tb - ta) * jahr / 10; nn = 90
    for a, b_, j0, j1 in zip(P, P[1:], J, J[1:]):
        m = max(2, int(nn * (j1 - j0) / 10)); L = [tuple(np.array(a) + (np.array(b_) - a) * i / m) for i in range(m + 1)]
        for i in range(m): F.teil([rohr([L[i], tuple(np.array(L[i + 1]) + (np.array(b_) - a) / m * .15)], .0062, w.GOLD(), 14, False)], um=L[i]).an(an(j0 + (j1 - j0) * i / m))
    for p, j in zip(P, J): F.teil(lambda: [kugel(*p, .0115, w.LACK(), 1, 32), kugel(p[0], p[1] - .0070, p[2], .0072, w.GOLD(), 1, 24)], um=p).auf(an(j) - .02, .35, "xyz")
    ka, kb = E["langweiliger"] - .05, E["n126"] + .35
    for i, (a, b_) in enumerate(zip(w.INDEX, w.INDEX[1:])): t = ka + (kb - ka) * i / 10.5; x = RX + i * RD; F.teil(lambda: chart.balken(x, RZ + a * RK, RZ + b_ * RK, .66 * RD, chart.GRUEN if b_ >= a else chart.ROT, 0., .030), um=(x, 0, RZ + a * RK)).an(t).hoehe(lambda q, t=t: feder((q - t) / .30, 1., 5.2))


# ---------------------------------------------------------------- in echtem Geld
def geld(F):
    E = F.E; buehne(.35); stapel(F, -.128, -.02, 100, 136, .00150, 1.35, E["heißt"] + .12, E["wurden"] + .1, E["n13600"] + .65, 2); stapel(F, .128, -.02, 100, 226, .00150, 1.35, E["beim"] - .10, E["indexfonds3"] + .25, E["n22600"] + .95, 3)


# ---------------------------------------------------------------- Gebühren: jedes Jahr ein Schein in die Kiste
def gebuehr(F):
    E = F.E; buehne(.35); S = F.teil(lambda: w.geldstapel(-.150, -.01, 90, .0, .00150, band=0, k=1.25, saat=5), um=(-.15, -.01, 0)).fall(F.t0 + .0, .35, .24, .05); K = F.teil(lambda: w.kiste(.150, .0, 0, .20, .20, .13, True, True), um=(.15, 0, 0)).fall(F.t0 + .22, .45, .24, .06); n = 10; ta, tb = E["die6"] + .02, E["läuft"] - .28; Z = [ta + (tb - ta) * i / (n - 1) for i in range(n)]; d = .72
    S.hoehe(lambda t: 1 - .012 * sum(sm((t - z) / .2) for z in Z)); K.bewegt(lambda t: ((0, 0, 0), (0, 0, 0), (1 + .012 * sum(math.sin(math.pi * klemm((t - z - d) / .22)) for z in Z), 1, 1 - .018 * sum(math.sin(math.pi * klemm((t - z - d) / .22)) for z in Z))))
    for i, z in enumerate(Z):
        o = w.dollar((0, 0, 0), 0, .74); S0 = np.array(o.scale)
        def b(t, z=z, i=i, S0=S0):
            u = (t - z) / d
            if u < 0 or u > 1.22: return None
            s = sm(min(1, u / .86)); x, y = -.150 + .300 * s, -.01 + .010 * s - .05 * math.sin(math.pi * s); h = .135 + .115 * s + .62 * s * (1 - s) if u < .86 else .250 - .17 * ((u - .86) / .36) ** 1.3
            return np.array((x, y, h)), np.array((math.radians(90 * sm(u / .75)), math.radians(16 * math.sin(math.pi * s) * (1 if i % 2 else -1)), math.radians(14 * math.sin(2.6 * math.pi * s + i) * (1 - s)))), S0
        F.obj(o).b = b


# ---------------------------------------------------------------- Vorsicht: der rote Balken von 2008 drückt den Indexfonds bis auf den Boden
def vorsicht(F):
    E = F.E; buehne(.35); k = .0052; z0 = -.215; x0, dx = -.165, .125; chart.linien((70, 80, 90, 100), -.30, .285, z0, k); h = .100; oben = z0 + 100 * k; unten = z0 + 63 * k; ts = E["abstürzen"] - .06; hub = (oben - unten); fall = lambda t: feder((t - ts) / .42, .9, 6.) if t < ts + .2 else feder((t - ts) / .42, .9, 6.); tief = lambda t: -hub * min(1.0, fall(t)) - (.0 if t < ts else 0)
    P = F.teil(lambda: w.podest(x0, oben - h, .125), um=(x0, 0, 0)); P.rein(F.t0 - .1, .5, (0, 0, -.30)).bahn(lambda t: (0, 0, tief(t)))
    B = F.teil(lambda: w.block(x0, 0, oben - h, h, dr=-8), um=(x0, 0, oben - h)); B.fall(F.t0 + .10, .30, .24, .06).bahn(lambda t: (0, 0, tief(t))).bewegt(lambda t: ((0, 0, 0), (0, 0, 0), (1, 1, 1 - .10 * math.sin(math.pi * klemm((t - ts - .12) / .30)))))
    for i, (a, b_) in enumerate(list(zip(w.INDEX, w.INDEX[1:]))[:4]):
        X = x0 + i * dx; T = F.teil(lambda: chart.balken(X, z0 + a * k, z0 + b_ * k, .66 * dx, chart.GRUEN if b_ >= a else chart.ROT, 0, .07), um=(X, 0, z0 + a * k))
        if i == 0: T.an(ts).hoehe(lambda t: min(1.0, fall(t)))
        else: t = E["gezeigt"] - .15 + .14 * i; T.an(t).hoehe(lambda q, t=t: feder((q - t) / .35, 1., 5.2))
    V = bruch.brocken(STEIN(), .0055, 8); bruch.spritzer(F, V, ts + .16, [(x0, 0, .075)], 34, (.2, .9), (.5, 1.4), saat=5)


# ---------------------------------------------------------------- kein Versprechen: offener Ausgang
def zukunft(F):
    E = F.E; buehne(.35); k, z0, dx = .00165, -.025, .0305; chart.linien((100, 200), -.29, .29, z0, k); x = -.255
    for i, (a, b_) in enumerate(zip(w.INDEX, w.INDEX[1:])): X = x + i * dx; t = F.t0 - .15 + .085 * i; F.teil(lambda: chart.balken(X, z0 + a * k, z0 + b_ * k, .70 * dx, chart.GRUEN if b_ >= a else chart.ROT, 0, .022), um=(X, 0, z0 + a * k)).an(t).hoehe(lambda q, t=t: feder((q - t) / .35, 1., 5.2))
    x = x + 10 * dx + .012; h, u = 225.8, 225.8
    for i, (a, c) in enumerate(((34, 30), (-14, 42), (40, 30), (28, 38), (30, 26))):
        X = x + i * .045; t = E["sind2"] + .02 + .20 * i
        for q0, q1, f in ((h, h + a * .62, chart.GRUEN), (u, u - c, chart.ROT)): F.teil(lambda: chart.geist(X, z0 + q0 * k, z0 + q1 * k, .026, f, tief=.022), um=(X, 0, z0 + q0 * k)).an(t).hoehe(lambda q, t=t: feder((q - t) / .40, 1., 5.2))
        h += a * .62; u -= c


# ---------------------------------------------------------------- wem vertraust du?
def wem(F):
    E = F.E; buehne(pult=.17); hop = lambda t, z, h=.030: h * math.sin(math.pi * klemm((t - z) / .34)) + h * .25 * math.sin(math.pi * klemm((t - z - .34) / .18))
    K = F.teil(lambda: w.kiste(-.188, .03, 0, .122, .122, .08), um=(-.188, .03, 0)).fall(F.t0 - .02, .30, .22, .06).bahn(lambda t: (0, 0, hop(t, E["profis2"])))
    B = F.teil(lambda: w.block(.188, .03, 0, .122, dr=-6), um=(.188, .03, 0)).fall(F.t0 + .14, .30, .22, .06).bahn(lambda t: (0, 0, hop(t, E["einfachen"]) + hop(t, E["etf"] + .02, .036)))
    # das Geld schwankt mit: erst zu den Profis, dann zum Indexfonds, am Ende bleibt es in der Mitte stehen
    x = lambda t: -.052 * sm((t - E["profis2"] + .1) / .5) + .104 * sm((t - E["lieber"]) / .6) - .052 * sm((t - E["etf"] - .10) / .45)
    G = F.teil(lambda: w.geldstapel(0, -.15, 100, 0, .00060, k=1.0, saat=9), um=(0, -.15, 0)).fall(E["dein2"] - .22, .30, .22, .05).bewegt(lambda t: ((x(t), 0, 0), (0, 0, -260 * (x(t + .03) - x(t - .03))), (1, 1, 1)))
