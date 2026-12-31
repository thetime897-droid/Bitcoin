"""„Der 1-Euro-Burger“ als Film auf der weißen Bühne: je Station eine Funktion (Aufruf über film.py)."""
import math
import numpy as np
import bpy
import real as r
import real_burger as b
import real_tank as T
import chart
import bruch
from weiss import buehne
from film import sm, klemm, aus3, ein3, feder
from real import stoff, kasten, zyl, rohr, kugel
from mathutils import Quaternion, Vector
TAU = math.tau; modell = T.modell; JA = b.JAHRE
neue = lambda f: (lambda alt: (f(), [o for o in bpy.data.objects if o not in alt])[1])(set(bpy.data.objects))
wackel = lambda u, a=1., hz=5., d=6.: a * math.exp(-d * u) * math.sin(TAU * hz * u) if u > 0 else 0.


def trennen(L):
    """Burger-Teile → (unten, Deckel mit Sesam)"""
    top = [o for o in L if o.data.materials and o.data.materials[0].name.startswith("sesam")]; br = [o for o in L if o.data.materials and o.data.materials[0].name.startswith("broetchen")]; top.append(br[-1]); return [o for o in L if o not in top], top


# ---------------------------------------------------------------- Einstieg: das Preisschild schlägt ins Brötchen
def hook(F):
    buehne(pult=.34); tb, tk = .12, .34; L = b.burger(0, 1.6, 230)
    for o in L: o.rotation_mode = "XYZ"
    G = r.verschmelz(L); G.location = (.002, 0, 0); G.rotation_euler[2] = .3; bpy.context.view_layer.update(); unten, oben = trennen(L); f = b.faehnchen("fahne1", .012, -.012, .062, .056, .037, .040, 6)
    B = F.teil([G]); sto = lambda t, a, k: k * math.exp(-9 * (t - a)) * math.cos(TAU * 3.6 * (t - a)) * klemm((t - a) / .02) if t > a else 0.; st = lambda t: 1 - sto(t, tb, .20) - sto(t, tk, .12); fa_ = lambda t: .062 * (1 - klemm(t / tb) ** 2)           # der Burger fällt auf den Tisch und federt, dann schlägt das Schild ein
    B.bewegt(lambda t: ((0, 0, fa_(t)), (-7 * (1 - klemm(t / tb)), 5 * (1 - klemm(t / tb)), 0), (1 + (1 - st(t)) * .55, 1 + (1 - st(t)) * .55, st(t)))); FA = F.obj(f)
    FA.bewegt(lambda t: ((.075 * (1 - klemm(t / tk)), 0, .11 * (1 - ein3(t / tk)) + (.0664 * (st(t) - 1) if t > tk else 0)), (0, 16 * (1 - klemm(t / tk)) + 11 * wackel(t - tk, 1, 4.2, 4.5), 3 * wackel(t - tk, 1, 3, 3)), (1, 1, 1)))
    q = np.random.default_rng(5); SE = stoff("sesamflug", "#EBD9AE", .5, relief=.05); KR = b.essen("broetchen", .42, 700, .22, .10, .10)
    for i in range(110):                                                              # Sesam und Krümel fliegen auf Wurfbahnen, das Gesicht des Pandas bleibt frei
        w = q.uniform(0, TAU); d = q.uniform(.004, .022); se = i % 5 < 3; o = kugel(0, 0, 0, .0017 if se else q.uniform(.0007, .0017), SE if se else KR, .7, 10)
        if not se: b.farben(o, lambda *_: b.mi(b.C["hell"], b.C["gold"], q.random()))
        o.scale = (1.5, 1, .6) if se else (1, .8, .7); p0 = np.array((.012 + d * math.cos(w), -.012 + d * math.sin(w), .067)); v = np.array((math.cos(w) * q.uniform(.08, .42), math.sin(w) * q.uniform(.05, .28) - .04, q.uniform(.25, .95))); w_ = q.uniform(-18, 18, 3); t0 = (tb if i % 2 else tk) + q.uniform(0, .03); S = np.array(o.scale); z = lambda u: p0[2] + v[2] * u - 4.9 * u * u; te = (v[2] + math.sqrt(v[2] ** 2 + 19.6 * (p0[2] - .001))) / 9.81
        def bb(t, p0=p0, v=v, w_=w_, t0=t0, te=te, S=S):
            u = t - t0
            if u < 0: return None
            m = min(u, te); p = p0 + v * m; p[2] = p0[2] + v[2] * m - 4.905 * m * m
            if u > te: k = min(u - te, .12); p = p + (v[0] * .4 * k, v[1] * .4 * k, 0); p[2] = .001 + max(0, .35 * k - 4.9 * k * k)
            return p, w_ * m, S
        F.obj(o).b = bb
    b.kruemel(-.10, .10, -.11, -.03, 0, 34)


# ---------------------------------------------------------------- der Burger frisst den Hunderter
def biss(F):
    E = F.E; buehne(pult=.16); L = b.burger(0, 1.2, 230); G = r.verschmelz(L, k=1.12); bpy.context.view_layer.update(); unten, oben = trennen(L); fa = b.faehnchen("fahne1", .010 / 1.12, -.010, .070, .062, .041, .042, 6)
    Z = [E["zeigt"] + .12, E["deinem"] + .10, E["geld"] + .16, E["passiert"] + .22]; BI = [(1.0, .80, .023), (.93, .42, .022), (1.03, .10, .019), (.80, .66, .023)]; P = (-.075, -.135); ke, dr, k = np.array((.115, -.09)), math.radians(7), 1.35
    auf = lambda t: max([0.] + [sm((t - z + .30) / .20) if t < z - .05 else max(0., 1 - (t - z + .05) / .07) for z in Z if z - .30 < t < z + .1]); ran = lambda t: sum((lambda u: math.sin(math.pi * klemm(u)) ** 1.4)((t - z + .28) / .56) * .030 for z in Z); nah = lambda t: .012 * sum(sm((t - z - .1) / .3) for z in Z)
    # Deckel klappt hinten hoch wie ein Maul und schnappt zu
    for o in oben + [fa]: o.parent = None; o.matrix_parent_inverse.identity() if False else None
    bpy.context.view_layer.update()
    for o in oben: o.scale = [s * 1.12 for s in o.scale]; o.location = [x * 1.12 for x in o.location]
    bpy.context.view_layer.update(); D = F.teil(oben + [fa], um=(.050, 0, .044)); D.dreh(lambda t: (0, 27 * auf(t), 0)); U = F.teil([G, D.o], um=(0, 0, 0)); U.o.rotation_mode = "XYZ"
    U.bewegt(lambda t: ((ke[0] - ran(t) - nah(t), ke[1] - .4 * ran(t), .010 * auf(t)), (0, 0, 0), (1 + .05 * wackel(max([-1.] + [t - z for z in Z if t > z]), 1, 4, 9), 1, 1 - .07 * wackel(max([-1.] + [t - z for z in Z if t > z]), 1, 4, 9))))
    V = bruch.brocken(b.bild_papier() if hasattr(b, "bild_papier") else stoff("papierfetzen", "#9CC7A6", .8, relief=.2, koernung=500, fleck=.3), .0055, 4)
    for v in V: v.scale[2] = .08
    for i in range(5):
        o = b.schein((*P, .0005), 7, BI[:i], k); X = F.obj(o); X.an(Z[i - 1] if i else -9)
        if i < 4: X.aus(Z[i])
        X.bewegt(lambda t: ((0, 0, .002 * sum(math.exp(-9 * (t - z)) for z in Z if t > z)), (0, 0, sum(1.6 * wackel(t - z, 1, 6, 9) for z in Z)), (1, 1, 1)))
    for i, (u, v, _) in enumerate(BI): x, y = (u - .5) * .147 * k, (v - .5) * .082 * k; bruch.spritzer(F, V, Z[i], [(P[0] + x * math.cos(dr) - y * math.sin(dr), P[1] + x * math.sin(dr) + y * math.cos(dr), .010)], 13, (.05, .42), (.35, 1.0), saat=30 + i, gr=(.4, 1.3))
    b.kruemel(.0, .15, -.20, -.10, 0, 40, 2)


# ---------------------------------------------------------------- 2006 an der Theke
def theke(F):
    E = F.E; t0 = F.t0; buehne(); RO = stoff("thekenrot", "#C1202B", .30, relief=.02, fleck=.03, lack=.6); ST = stoff("rahmen", "#26282B", .4, .8, relief=.05)
    F.teil(lambda: [kasten(-.98, .98, -.02, .50, .05, .96, RO, .02), kasten(-.94, .94, .02, .46, 0, .05, stoff("sockel", "#24262B", .5), .004), kasten(-1.02, 1.02, -.06, .54, .96, 1.0, stoff("platte", tex="oak_veneer_01", skala=1.4, hell=.95, satt=1.0, relief=.1, lack=.4), .01)], um=(0, .2, 0)).auf(t0 - .30, .62)
    F.teil(lambda: [kasten(-.98, .78, .60, .66, 1.42, 2.42, ST, .015), r.flaeche([(-.945, .595, 1.445), (.745, .595, 1.445), (.745, .595, 2.395), (-.945, .595, 2.395)], r.bildstoff("tafel", b.B / "tafel06.png", .4)), *[zyl(x, .63, 0, 1.40, .022, ST) for x in (-.7, .5)]], um=(-.1, .63, 0)).rein(t0 - .05, .60, (0, 0, -2.6))
    F.teil(lambda: modell("CashRegister_01", (.74, .20, 1.0), -8, .80), um=(.74, .20, 1.0)).fall(E["du"] - .20, .9, .26, .06); e = r.verschmelz(b.burger(2, .7, 90), k=2.2); e.location = (-.50, .20, 1.0); f = b.faehnchen("fahne1", -.50, .18, 1.135, .13, .085, .09, 4); F.teil([e, f], um=(-.5, .2, 1.0)).fall(E["n2006"] + .18, .9, .26, .06)
    # der Hunderter fliegt vom Panda im Bogen auf die Theke
    o = b.schein((0, 0, 0), 0, (), 2.3); S = np.array(o.scale); ta, d = E["n100"] - .22, .62
    def bb(t):
        u = klemm((t - ta) / d)
        if t < ta: return None
        s = sm(u); x, y, z = -.62 + .72 * s, -.62 + .70 * s, .92 + .095 * s + .62 * 4 * s * (1 - s) * .55; a = np.radians((80 - 80 * sm(max(0, u - .45) / .55), 25 * math.sin(TAU * u), -40 + 46 * s)); return np.array((x, y, z)), a, S
    F.obj(o).b = bb


# ---------------------------------------------------------------- Regale: je Burger ein bewegliches Teil
def regal(x, reihen, voll, saat=0, vorl=None):
    """→ (Gestell, Burger [Objekte, von unten nach oben], Vorlagen)"""
    h = []; L = neue(lambda: h.append(b.regal(x, .30 if reihen == 10 else .12, reihen, voll, saat=saat, vorl=vorl))); V = h[0]; D = {v.data for v in V}; K = [o for o in L if o.get("ebene") == "fest" and o.data in D and o not in V]; K.sort(key=lambda o: (round(o.location.z, 3), o.location.x)); return [o for o in L if o not in K and o not in V], K, V


def hundert(F):
    E = F.E; buehne(); G, K, _ = regal(0, 10, 100); F.teil(G).auf(F.t0 - .30, .62); q = np.random.default_rng(1); ta, tb = E["bekommst"] - .02, E["cheeseburger2"] + .02
    for i, o in enumerate(K): t = ta + (tb - ta) * (i // 10 + (i % 10) * .09 + q.uniform(0, .3)) / 10.2; F.obj(o).an(t).bewegt(lambda z, t=t: (lambda u, k: ((0, -.10 * (1 - k), .045 * math.sin(math.pi * klemm(u / .30))), (0, 0, 120 * (1 - k)), (max(.02, k),) * 3))(z - t, feder((z - t) / .34, 1., 5.)))


def vierzig(F):
    E = F.E; buehne(); G, K, _ = regal(0, 10, 100); q = np.random.default_rng(2); ta, tb = E["nur"] - .02, E["weg"] - .05
    for i, o in enumerate(K[40:]):                                                     # oberste Reihe zuerst: springt heraus und wird nach oben weggesaugt
        z0 = 5 - i // 10; t = ta + (tb - ta) * (z0 + (i % 10) * .085 + q.uniform(0, .06)) / 6.0; v = q.uniform(.85, 1.15); sx = q.uniform(-.25, .25); w = q.uniform(-260, 260, 3)
        F.obj(o).aus(t + 1.0).bewegt(lambda z, t=t, v=v, sx=sx, w=w: (lambda u: ((sx * u * u, -.16 * sm(u / .16) - .25 * u * u, 6.5 * v * max(0, u - .10) ** 2), tuple(w * u * u), (1, 1, 1)))(max(0, z - t)))


# ---------------------------------------------------------------- neuer Preis
def teuer(F):
    E = F.E; buehne(pult=.55); L = b.burger(1, 1.6, 230); e = r.verschmelz(L); e.rotation_euler[2] = -.6; b.kruemel(-.09, .09, -.10, -.03, 0, 50, 4); t = E["n250"] - .30; tm = t + .30
    w = lambda z: 1080 * sm((z - t) / .62) if z > t else 0.; A = F.obj(b.faehnchen("fahne1", -.028, -.012, .061, .056, .037, .040, -4)); A.aus(tm).dreh(lambda z: (0, 0, w(z)))
    N = F.obj(b.faehnchen("fahne250", -.028, -.012, .061, .072, .047, .046, -4)); N.an(tm).dreh(lambda z: (0, 6 * wackel(z - t - .62, 1, 3.2, 4), w(z) - 1080)).bewegt(lambda z: ((0, 0, 0), (0, 0, 0), (.80 + .20 * feder((z - tm) / .4, 1.2, 4.5),) * 3))
    F.teil([e]).bewegt(lambda z: ((0, 0, 0), (0, 0, 0), (1, 1, 1 + .05 * wackel(z - tm, 1, 4, 6)))); F.teil([], um=(0, 0, 0)) if False else None


# ---------------------------------------------------------------- unterm Kopfkissen
_K = {}
def kissen_zu(F):
    E = F.E; buehne(.35); K = b.kissen((.03, -.08, .075), (0, 0, -3), .33, .22); T_ = F.obj(K); ta = E["dein"] - .28; T_.an(ta).bewegt(lambda t: (lambda u, w: ((0, 0, .75 * (1 - klemm(u) ** 2)), (-14 * (1 - klemm(u)), 9 * (1 - klemm(u)), 0), (1 + .05 * wackel(w, 1, 2.6, 5), 1 + .05 * wackel(w, 1, 2.6, 5), 1 - .16 * wackel(w, 1, 2.6, 5))))((t - ta) / .32, t - ta - .32))
    S = F.obj(b.schein((-.13, -.33, .002), (4, -3, 14), (), 1.45)); S.rein(F.t0 - .05, .5, (-.5, -.1, .10), (0, 0, 60), schwung=False).bahn(lambda t: (.085 * sm((t - E["sicher"] + .1) / 1.0), .13 * sm((t - E["sicher"] + .1) / 1.0), 0))


def kissen_auf(F):
    E = F.E; buehne(.35); K = b.kissen((.03, -.08, .075), (0, 0, -3), .33, .22); ta = E["zumindest"] + .06; u = lambda t: feder((t - ta) / .75, .8, 4.6)
    F.obj(K).bewegt(lambda t: ((0, .20 * u(t), .13 * u(t) + .02 * math.sin(2.2 * (t - ta)) * klemm(t - ta)), (56 * u(t), 3 * math.sin(2 * (t - ta)) * klemm(t - ta), -2 * u(t)), (1, 1, 1)))
    b.schein((-.01, -.24, .004), (0, 0, 7), [(1.0, .82, .020), (.90, .45, .022), (1.02, .05, .020), (.72, 1.02, .017), (.60, -.02, .013)], 1.95, .006); b.kruemel(.06, .19, -.34, -.14, .001, 40, 7); V = bruch.brocken(stoff("papierfetzen", "#9CC7A6", .8, relief=.2, koernung=500, fleck=.3), .008, 4)
    for v in V: v.scale[2] = .06
    bruch.spritzer(F, V, ta + .10, [(.10, -.20, .05), (-.02, -.26, .05)], 14, (.1, .5), (.5, 1.3), saat=6, langsam=.8)


# ---------------------------------------------------------------- Inflation: Burger gegen Einkaufskorb
def korb(F):
    E = F.E; buehne(pult=.30); e = r.verschmelz(b.burger(0, 1.0, 180), k=1.15); e.location = (-.165, -.14, 0); B = F.teil([e], um=(-.165, -.14, 0)); B.fall(F.t0 - .05, .35, .24, .05); f = F.obj(b.faehnchen("plus150", -.165, -.15, .070, .088, .056, .055, 6)); f.rein(E["prinzip"] - .18, .16, (0, 0, .30), schwung=False).dreh(lambda t: (0, 10 * wackel(t - E["prinzip"] + .02, 1, 3.6, 4), 0))
    F.teil(neue(lambda: modell("wicker_basket_01", (.11, .02, 0), 10, .62)), um=(.11, .02, 0)).fall(F.t0 + .06, .4, .24, .05); t = F.t0 + .18
    for i, (n, p, d, k) in enumerate((("croissant", (.08, .0, .070), -20, 1.0), ("food_apple_01", (.16, .03, .068), 40, 1.0), ("food_apple_01", (.09, .06, .066), 90, .95), ("croissant", (.02, -.20, 0), 30, 1.0), ("food_apple_01", (.13, -.20, 0), 0, 1.0), ("food_apple_01", (.20, -.17, 0), 120, .95))): F.teil(neue(lambda: modell(n, p, d, k)), um=p).fall(t + .11 * i, .40, .24, .09, 50)
    f = F.obj(b.faehnchen("plus50", .105, -.03, .115, .10, .064, .08, -5)); f.rein(E["teurer"] - .18, .16, (0, 0, .30), schwung=False).dreh(lambda t: (0, 8 * wackel(t - E["teurer"] + .02, 1, 3.6, 4), 0))


# ---------------------------------------------------------------- Weltkugel als Spardose
def globus(F):
    E = F.E; buehne(.35); R, X, Z = .170, .085, .335; ne = math.radians(26); LI = r.leucht("firma", "#FFD36B", 3.0); alt = b.buehne; b.buehne = lambda *a, **k: None
    L = neue(b.S["globus"][0]); b.buehne = alt; kug = [o for o in L if o.data and o.data.materials and o.data.materials[0].name.startswith("weltkarte")]; li = [o for o in L if o.data and o.data.materials and o.data.materials[0].name.startswith("firma") and o.get("ebene") != "vorlage"]; sch = [o for o in L if o.data and o.data.materials and o.data.materials[0].name.startswith("schein")]
    um = (X, 0, Z); n = 26; li.sort(key=lambda o: o.location.x + .3 * math.sin(o.location.z * 60)); grp = []; ta, tb = E["über"] - .05, E["weltweit"] + .1
    for i in range(n): T_ = F.teil(li[i::n], um=um); T_.an(ta + (tb - ta) * i / n); grp.append(T_.o)
    G = F.teil(kug + grp, um=um); G.o.rotation_mode = "QUATERNION"; ach = Vector((0, -math.sin(ne), math.cos(ne))); G.R = np.array((1., 0, 0, 0)); win = lambda t: -.95 * (1 - aus3((t - F.t0) / 5.2)) + .10 * (t - F.t0 - 5.2) * 0 + .06 * (t - E["gelandet"]); one = np.ones(3); c0 = np.array(um)
    fuss = [o for o in L if o not in li and o not in kug and o not in sch and o.get("ebene") != "vorlage"]; hoch = lambda t: -.75 * (1 - feder((t - F.t0 + .20) / .7, .9, 5)); F.teil(fuss, um=(X, 0, 0)).bahn(lambda t: (0, 0, hoch(t))); G.b = lambda t: (c0 + (0, 0, hoch(t)), np.array(Quaternion(ach, win(t))), one)
    s = sch[0]; S0 = np.array(s.scale); p1 = np.array(s.location); a1 = np.array(s.rotation_euler); te = E["gelandet"]
    def bb(t):
        t1 = E["wenn"] - .15
        if t < t1: return None
        u = sm((t - t1) / (te - .12 - t1)); p = p1 + (.42 * (1 - u) ** 1.5, -.10 * (1 - u), .055 + .16 * (1 - u)); a = a1 + np.radians((0, 24 * math.sin(5 * (t - t1)) * (1 - u), 50 * (1 - u)));
        if t > te - .02: p[2] -= .16 * ein3((t - te + .02) / .36)
        return p, a, S0
    F.obj(s).b = bb


# ---------------------------------------------------------------- Chart: aus 100 werden 567
def aufstieg(F):
    E = F.E; buehne(.35); z0, k, dx = .05, .00062, .0233; chart.linien((100, 200, 300, 400, 500), -.29, .205, z0, k, text=lambda w: f"{w} €"); ta, tb = F.t0 + .10, E["euro6"] - .10
    for i, (a, c) in enumerate(JA): t = ta + (tb - ta) * i / 19; x = -.258 + i * dx; F.teil(lambda: chart.balken(x, z0 + a * k, z0 + c * k, .78 * dx, chart.GRUEN if c >= a else chart.ROT, 0.), um=(x, 0, z0 + a * k)).an(t).hoehe(lambda q, t=t: feder((q - t) / .34, 1., 5.))


# ---------------------------------------------------------------- das Burger-Hochhaus
def _schuss(F, G, K, x, t, d=.95, tief=2.75, welle=None):
    q = np.random.default_rng(3); hub = lambda z: -tief * (1 - feder((z - t) / d, .8, 5.)); F.teil(G, um=(x, 0, 0)).an(t - .02).bahn(lambda z: (0, 0, hub(z))); R = {}
    for i, o in enumerate(K): R.setdefault(i // 10, []).append(o)
    for j, L in R.items(): ph = q.uniform(-.02, .02); F.teil(L, um=(x, 0, L[0].location.z)).an(t - .02).bahn(lambda z, j=j, ph=ph: (0, 0, hub(z) + .014 * abs(wackel(z - t - .30 - .01 * j, 1, 3.2, 4)) + (.030 * math.sin(math.pi * klemm((z - welle - .032 * j + ph) / .24)) if welle else 0)))


def turm(F):
    E = F.E; buehne(); G, K, _ = regal(.28, 23, 226, 3); _schuss(F, G, K, .28, E["jetzt2"] - .02, 1.15, welle=E["n226"] - .05); V = bruch.brocken(stoff("bodenbruch", "#E9ECF1", .55, relief=.25, koernung=260, fleck=.06), .030, 3); bruch.spritzer(F, V, E["jetzt2"] + .0, [(-.36, -.02, .06), (.92, -.02, .06), (.28, -.10, .3)], 16, (.3, 1.3), (1.2, 3.2), saat=8)


def vergleich(F):
    E = F.E; buehne(); G, K, V = regal(-.72, 4, 40); F.teil(G + K, um=(-.72, 0, 0)).bewegt(lambda t: ((0, 0, 0), (0, 0, 0), (1, 1, 1))); G2, K2, _ = regal(.72, 23, 226, 3, V); _schuss(F, G2, K2, .72, E["oder"] - .02, 1.0, welle=E["n200"] + .05); q = bruch.brocken(stoff("bodenbruch", "#E9ECF1", .55, relief=.25, koernung=260, fleck=.06), .030, 3); bruch.spritzer(F, q, E["oder"] + .0, [(.08, -.02, .06), (1.36, -.02, .06), (.72, -.10, .3)], 14, (.3, 1.3), (1.2, 3.2), saat=9)


# ---------------------------------------------------------------- das schlimmste Jahr
def absturz(F):
    E = F.E; buehne(.35); k = .0078; z = lambda w: (w - 55) * k; chart.linien((60, 70, 80, 90, 100), -.30, .285, z(0), k); ts = E["ging"] - .06; tb = E["n38"] + .02
    def tief(t):                                                                       # erst zögert der Kurs, dann rauscht er durch
        u = klemm((t - ts) / (tb - ts)); return .16 * sm(u / .55) * (1 - u) + u ** 2.6 + (.045 * wackel(t - tb, 1, 5, 8) if t > tb else 0)
    for i, (a, c) in enumerate(JA[:4]):
        x = -.160 + i * .125; T_ = F.teil(lambda: chart.balken(x, z(a), z(c), .66 * .125, chart.GRUEN if c >= a else chart.ROT, 0., .07), um=(x, 0, z(a)))
        if i == 0: T_.auf(F.t0 + .1, .4)
        elif i == 1: T_.an(ts).hoehe(tief)
        else: t = E["n38"] + .56 + .22 * (i - 2); T_.an(t).hoehe(lambda q, t=t: feder((q - t) / .36, 1., 5.))
    V = bruch.brocken(chart.ST(chart.ROT), .0052, 5); bruch.spritzer(F, V, tb, [(-.035, -.01, .035)], 46, (.15, .9), (.4, 1.6), saat=5, langsam=.7, gr=(.4, 1.5))


# ---------------------------------------------------------------- keine Garantie: die Zukunft liegt im Nebel
def nebel(F):
    E = F.E; buehne(.35)
    for i, (a, c) in enumerate(JA[-5:]): x, z0, k = -.150 + i * .030, -.190, .00072; t = F.t0 - .15 + .07 * i; F.teil(lambda: chart.balken(x, z0 + a * k, z0 + c * k, .72 * .030, chart.GRUEN if c >= a else chart.ROT, 0.), um=(x, 0, z0 + a * k)).an(t).hoehe(lambda q, t=t: feder((q - t) / .36, 1., 5.))
    for i, (n, x, y, w) in enumerate((("j2027", .035, .10, "niemand2"), ("j2036", .085, .42, "garantiert"), ("j2046", -.03, .95, "dass"))):
        k = 1 + i * .55; o = F.teil(lambda: (zyl(x, y, 0, .004, .020 * k, stoff("messing", "#E2B566", .3, 1.0, relief=.05)), b.faehnchen(n, x, y, .0, .085 * k, .054 * k, .075 * k, 6)), um=(x, y, 0)); o.fall(E[w] - .25, .30 * k, .22, .05).dreh(lambda t, w=w, i=i: (0, 5 * wackel(t - E[w], 1, 2.6, 3) + 1.2 * math.sin(2.4 * t + i), 0))


# ---------------------------------------------------------------- was war bei dir ein Euro?
def frage(F):
    E = F.E; buehne(pult=.12); t = E["jetzt3"] - .20; hop = lambda z, a, h=.026: h * math.sin(math.pi * klemm((z - a) / .32))
    F.teil(neue(lambda: modell("croissant", (-.150, -.16, 0), 20, 1.0)), um=(-.15, -.16, 0)).fall(t, .32, .24, .06).bahn(lambda z: (0, 0, hop(z, E["früher"]))); F.teil(neue(lambda: modell("carrot_cake", (.140, -.13, 0), -20, .62)), um=(.14, -.13, 0)).fall(t + .13, .32, .24, .06).bahn(lambda z: (0, 0, hop(z, E["einen3"]))); e = r.verschmelz(b.burger(0, 1.2, 230), k=1.05); e.location = (0, -.23, 0)
    B = F.teil([e], um=(0, -.23, 0)).fall(t + .26, .32, .24, .05).bewegt(lambda z: ((0, 0, 0), (0, 0, 0), (1, 1, 1 - .10 * wackel(z - E["unbezahlbar"], 1, 3.6, 6)))); F.teil(neue(lambda: modell("food_apple_01", (-.075, -.03, 0), 0, 1.0)), um=(-.075, -.03, 0)).fall(t + .39, .32, .24, .08)
    ein = lambda f, z0: F.obj(f).rein(z0 - .16, .16, (0, 0, .26), schwung=False).dreh(lambda z: (0, 9 * wackel(z - z0, 1, 3.6, 4), 0)); ein(b.faehnchen("frage", -.165, -.16, .045, .066, .042, .045, 6), E["was3"]).bahn(lambda z: (0, 0, hop(z, E["früher"]))); ein(b.faehnchen("frage", .125, -.14, .062, .066, .042, .045, -6), E["was3"] + .16).bahn(lambda z: (0, 0, hop(z, E["einen3"])))
    ein(b.faehnchen("fahne250", .002, -.24, .066, .062, .040, .036, 4), E["heute2"] - .02).dreh(lambda z: (0, 0, 360 * sm((z - E["unbezahlbar"] - .02) / .6))); b.kruemel(-.18, .18, -.30, -.14, 0, 40, 9)
