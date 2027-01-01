"""„0 € Gewinn, 527 € Steuer“ als Film auf der weißen Bühne: je Station eine Funktion (Aufruf über film.py)."""
import math
import numpy as np
import bpy
import real as r
import real_steuer as st
import real_burger as b
import chart
import bruch
from weiss import buehne
from film import sm, klemm, aus3, ein3, feder
from film_burger import neue, wackel
from real import stoff, kasten, zyl, rohr, schrift
from mathutils import Euler
TAU = math.tau; B = st.B


def muenzen(F, orte, t, saat=1, hoch=(.45, 1.0), weg=None):
    """Münzen liegen auf dem Tisch, hüpfen zur Zeit t und rutschen auf Wunsch ab „weg“ nach rechts davon"""
    M = b.muenze_(); q = np.random.default_rng(saat)
    for i, (x, y) in enumerate(orte):
        o = b.kop(M, (x, y, .0036), q.uniform(0, TAU)); v = q.uniform(*hoch); te = 2 * v / 9.81; dx, dy = q.uniform(-.018, .018, 2); w = np.array((q.choice((-1, 1)) * TAU, 0, q.uniform(-3, 3))); p0 = np.array(o.location); r0 = np.array(o.rotation_euler); S = np.array(o.scale); a = q.uniform(0, .25)
        def bb(z, v=v, te=te, dx=dx, dy=dy, w=w, p0=p0, r0=r0, S=S, a=a):
            u = klemm((z - t) / te) if z > t else 0.; p = p0 + (dx * u, dy * u, max(0, v * u * te - 4.905 * (u * te) ** 2)); R = r0 + w * u
            if u >= 1: h = z - t - te; p = p + (0, 0, max(0, .3 * v * h - 4.905 * h * h))
            if weg and z > weg + a: k = z - weg - a; p = p + (1.1 * k * k + .1 * k, .02 * k, 0)
            return p, R, S
        F.obj(o).b = bb


def stempeln(F, t, gummi="#8E0F16", frei=(.165, .010, .108), ende=(.180, .020, .060)):
    """Stempel holt aus, knallt zur Zeit t aufs Blatt und hebt wieder ab"""
    s = st.stempel(0, 0, 0, (0, 0, 0), gummi); s.rotation_mode = "XYZ"; T = F.obj(s); a0, a1, a2 = (np.array(x) for x in (frei, (0., -.090, .0045), ende)); w0, w1, w2 = (np.radians(x) for x in ((-12, 16, -18), (0, 0, 4), (-16, 20, -24))); S = np.ones(3)
    def bb(z):
        if z < t: u = klemm((z - t + .17) / .17); k = ein3(u) * .35 + .65 * u * u; auf = .03 * math.sin(math.pi * klemm((z - t + .45) / .28)); return a0 + (a1 - a0) * k + (0, 0, auf + .003 * math.sin(3 * z)), w0 + (w1 - w0) * sm(u), S
        u = sm((z - t - .13) / .42); return a1 + (a2 - a1) * u + (0, 0, .035 * math.sin(math.pi * u) + .004 * u * math.sin(2.6 * z)), w1 + (w2 - w1) * u + u * np.array((.02 * math.sin(2 * z), .02 * math.sin(1.7 * z), 0)), S * (1, 1, 1 - .05 * math.exp(-14 * (z - t)))
    T.b = bb; return T


def zittern(T, t, h=.006): return T.bewegt(lambda z: ((0, 0, h * math.sin(math.pi * klemm((z - t) / .16)) if z > t else 0), (2.4 * wackel(z - t, 1, 4.5, 8), 1.2 * wackel(z - t, 1, 3.5, 8), 0), (1, 1, 1)))
RAND = [(-.245, -.10), (-.262, -.045), (-.240, .01), (.245, -.13), (.262, -.075), (.248, -.02), (-.262, -.16), (.236, .045), (-.232, .06), (.280, .02), (-.285, -.02), (.285, -.12)]


# ---------------------------------------------------------------- Einstieg: der Stempel knallt aufs Blatt
def hook(F):
    E = F.E; st.unterlage(); tk = .17; A = F.obj(st.blatt("abrechnung_leer", 0, -.055, .0036, .328, .246, -2)); A.aus(tk + .10); zittern(F.obj(st.blatt("abrechnung", 0, -.055, .0036, .328, .246, -2)).an(tk + .10), tk); stempeln(F, tk); muenzen(F, RAND, tk, 3, weg=E["zahlst"] + .02)


# ---------------------------------------------------------------- Gesetzbuch, Paragraf und drei Ziffern
def gesetz(F):
    E = F.E; buehne(pult=.22); F.teil(neue(lambda: st.gesetzbuch((.055, -.06, 0))), um=(.055, -.06, 0)).fall(F.t0 - .05, .42, .26, .03, 8)
    P = F.teil([r.schrift("§", .065, -.06, .190, .27, st.ME(), (90, 0, 9), tief=.016)], um=(.065, -.06, .073)); t = E["recht"] - .26; P.fall(t, .40, .26, .05).dreh(lambda z: (0, 9 * wackel(z - t - .26, 1, 2.6, 4), (0 if z < t else 26 * math.exp(-1.2 * (z - t)) * math.sin(4 * (z - t)))))
    for i in range(3): x = -.045 + i * .105; t = E["diese"] - .16 + .14 * i; F.teil([r.schrift(str(i + 1), x, -.245, .034, .072, st.ME(), (90, 0, 0), tief=.010)], um=(x, -.245, .008)).fall(t, .34, .24, .06).dreh(lambda z, t=t: (0, 12 * wackel(z - t - .24, 1, 3, 5), 0))


# ---------------------------------------------------------------- saubere Balken (Nutzer, 01.01.2027: „Balkenanimation cleaner“): matte Flächen, ruhiger Boden ohne Linien, kein Nachfedern, keine Trümmer
def klar(f): return stoff("klar" + f[1:], f, .46, relief=0, fleck=0, lack=.18)
def bk(x, z0, z1, b_, f, y=0., tief=.055): return kasten(x - b_ / 2, x + b_ / 2, y - tief / 2, y + tief / 2, z0, z1, klar(f), min(.0035, (z1 - z0) * .3))
def strich(z, x0=-.29, x1=.29): return kasten(x0, x1, -.036, .036, z - .0028, z + .0028, klar("#1E2430"), .001)
def grund(): buehne(.35, kachel=0, sonne=1.05, hoehe=70, hell=.92)


def glas(x, z0, z1, b_, f="#F4D3D7", tief=.050):
    """was einmal da war: zarte, blasse Fläche ohne Kanten"""
    return kasten(x - b_ / 2 + .0015, x + b_ / 2 - .0015, -tief / 2, tief / 2, z0 + .0015, z1 - .0015, klar(f), .0025)


def waechst(T, t, d=.6): return T.an(t).hoehe(lambda q: max(.003, aus3((q - t) / d)))
def zieht(T, t, d=.35): return T.bewegt(lambda q: ((0, 0, 0), (0, 0, 0), (max(.002, aus3((q - t) / d)), 1, 1)))


def verlust(F):
    E = F.E; grund(); k, z0 = .0031, .035; D = chart.beispielkurs(12, 100, 10, 5, .085); chart.linien((0, 25, 50, 75, 100), -.28, .28, z0, k); ta, tb = F.t0 + .05, E["n3000"] - .10; n = len(D)
    for i, (a, h, l, c) in enumerate(D):
        x = -.245 + i * .0425; f = chart.GRUEN if c >= a else chart.ROT; t = ta + (tb - ta) * i / (n - 2) if i < n - 1 else E["n3000"] + .10; u, o = sorted((z0 + a * k, z0 + c * k)); o = max(o, u + .0025)
        F.teil(lambda: (bk(x, u, o, .030, f, tief=.030), zyl(x, 0, z0 + l * k, z0 + h * k, .0013, klar(f), n=16)), um=(x, 0, z0 + a * k)).an(t).hoehe(lambda q, t=t: max(.003, aus3((q - t) / .30)))


# ---------------------------------------------------------------- Plus und Minus an einer ruhigen Nulllinie
Z, BX, BB = .19, .135, .135
def null(F):
    E = F.E; grund(); tr, tg = E["gleichzeitig"] + .10, E["n30002"] - .06; zieht(F.teil(lambda: strich(Z), um=(0, 0, Z)), F.t0 - .12)
    waechst(F.teil(lambda: bk(BX, Z - .153, Z - .003, BB, chart.ROT), um=(BX, 0, Z - .003)), tr, .65); waechst(F.teil(lambda: bk(-BX, Z + .003, Z + .153, BB, chart.GRUEN), um=(-BX, 0, Z + .003)), tg, .65)


def sperre(F):
    """der rote Balken läuft leer: zurück bleibt Glas, der grüne steht allein da"""
    E = F.E; grund(); tb = E["zählen"] - .04; strich(Z); bk(-BX, Z + .003, Z + .153, BB, chart.GRUEN); F.teil(lambda: glas(BX, Z - .153, Z - .003, BB), um=(BX, 0, Z - .003)).an(tb)
    F.teil(lambda: bk(BX, Z - .153, Z - .003, BB, chart.ROT), um=(BX, 0, Z - .003)).aus(tb + .62).hoehe(lambda q: max(.003, 1 - sm((q - tb) / .62)))


# ---------------------------------------------------------------- die Steuerrechnung: jeder Balken löst sich aus dem vorigen
def bon(F):
    E = F.E; grund(); k = .0001; X = (-.255, -.085, .085, .255); waechst(F.teil(lambda: bk(X[0], 0, 3000 * k, .125, chart.GRUEN), um=(X[0], 0, 0)), E["zahlst2"] + .02, .7)
    for n, a, e, f, von, t, d in ((1, 2000, 3000, "#A3ACB9", 0, E["freibetrag"] - .06, .50), (2, 0, 2000, chart.BLAU, 0, E["rund"] - .30, .55), (3, 0, 527.5, chart.ROT, 2, E["n527"] - .04, .50)):
        F.teil(lambda: bk(X[n], a * k, e * k, .1255, f, -.0012 * n), um=(X[n], 0, a * k)).an(t).bahn(lambda q, t=t, d=d, w=X[von] - X[n]: (w * (1 - sm((q - t) / d)), 0, 0))


# ---------------------------------------------------------------- Karlsruhe: die Steintafel schlägt auf der Bühne ein
def gericht(F):
    E = F.E; L = neue(st.S["gericht"][0]); li = [o for o in L if o.type == "LIGHT"]; T = F.teil([o for o in L if o not in li and o.get("ebene") != "boden"], um=(0, .13, 0)); t = E["achtung"] - .30
    T.an(t).bewegt(lambda q: ((0, 0, 3.4 * (1 - klemm((q - t) / .30) ** 2) + .05 * math.sin(math.pi * klemm((q - t - .30) / .16))), (1.3 * wackel(q - t - .30, 1, 3, 5), 0, 0), (1, 1, 1)))
    V = bruch.brocken(stoff("bodenbruch", "#E9ECF1", .55, relief=.25, koernung=260, fleck=.06), .035, 3); bruch.spritzer(F, V, t + .30, [(-1.0, -.12, .08), (-.5, -.16, .1), (0, -.16, .1), (.5, -.16, .1), (1.0, -.12, .08)], 16, (.4, 1.7), (1.0, 3.4), saat=8)
    for o in li: F.obj(o).dreh(lambda q: (0, 0, 26 * sm((q - F.t0) / (F.t1 - F.t0)) - 13))                                          # das Licht wandert über die Gravur


# ---------------------------------------------------------------- zwei Depots
def telefon(n, x, d):
    def f():
        with r.gruppe() as g: r.telefon(B / f"h_{n}.png"); m = r.M.pop("schirm"); next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .74
        g.setz((x, 0, .002), (0, 0, d), .0562)
    return neue(f)


def fonds(F):
    E = F.E; buehne(.35)
    for n, x, d, t in (("aktien", -.124, 5, F.t0 - .02), ("fonds", .124, -5, E["aktienfonds"] - .22)): F.teil(telefon(n, x, d), um=(x, 0, 0)).an(t).bewegt(lambda q, t=t, x=x: (lambda u: ((0, 0, -.55 * (1 - u)), (0, 0, (150 if x < 0 else -150) * (1 - u)), (1, 1, 1)))(feder((q - t) / .8, .9, 5.)))
    F.T[1].bahn(lambda q: (0, 0, .018 * math.sin(math.pi * klemm((q - E["nicht"]) / .3))))


def etf(F):
    E = F.E; buehne(.35); t = E["auch"] - .02; d = .62; tm = t + d / 2; F.teil(telefon("aktien", -.124, 5), um=(-.124, 0, 0)); w = lambda q: 360 * sm((q - t) / d) if q > t else 0.
    F.teil(telefon("fonds", .124, -5), um=(.124, 0, 0)).aus(tm).dreh(lambda q: (0, 0, w(q))); F.teil(telefon("etf", .124, -5), um=(.124, 0, 0)).an(tm).dreh(lambda q: (0, 0, w(q) - 360)).bahn(lambda q: (0, 0, .018 * math.sin(math.pi * klemm((q - E["etfs"]) / .3))))


# ---------------------------------------------------------------- der Kalender steht auf dem Gesetz, Monat für Monat fällt
def kalender(F):
    E = F.E; z0 = 1.2315; buehne(.45, z=z0); x = .10; P = stoff("papierkante", "#EDE6D6", .8, relief=.5, koernung=400, fleck=.15); F.teil(neue(lambda: st.gesetzbuch((x, 0, z0), 0, 1.35)), um=(x, 0, z0)).fall(F.t0 - .05, .5, .26, .03, 6)
    K = F.teil(lambda: [kasten(x - .17, x + .17, -.045, .018, 1.36, 1.80, P, .002), kasten(x - .185, x + .185, -.02, .02, 1.33, 1.86, stoff("brett", tex="oak_veneer_01", skala=3, hell=.7, relief=.15, lack=.3), .004), *[zyl(x + d, -.047, 1.802, 1.812, .006, st.ME()) for d in (-.1, .1)]], um=(x, 0, 1.33)); tk = E["der"] - .26; fall = lambda q: .7 * (1 - klemm((q - tk) / .26) ** 2) + .02 * math.sin(math.pi * klemm((q - tk - .26) / .14)); K.an(tk).bahn(lambda q: (0, 0, fall(q)))
    blatt = lambda i, y: r.flaeche([(x - .168, y, 1.362), (x + .168, y, 1.362), (x + .168, y, 1.782), (x - .168, y, 1.782)], st.bild(f"kal{i:02d}", .7), 14); ta = E["weiter"] + .10; dt = .135; q_ = np.random.default_rng(4)
    for i in range(13):
        o = blatt(i, -.0462 - .0003 * (12 - i)); T = F.teil([o], um=(x, -.047, 1.782)); T.an(tk).bahn(lambda q: (0, 0, fall(q))); t = ta + dt * i
        if i == 12: continue
        s = 1 if i % 2 else -1; w = q_.uniform(.7, 1.3)                                       # Blatt klappt an der Bindung hoch und segelt davon
        T.aus(t + .70).bewegt(lambda q, t=t, s=s, w=w: (lambda u: ((s * (.75 * w * u + 1.3 * u * u) * sm(u / .25), -.05 * sm(u / .3) - .04 * u, .16 * u - 1.3 * u * u), (-105 * sm(u / .34) - 60 * u, s * 60 * u * u, s * 80 * u * u), (1, 1, 1)))(max(0., q - t)))


# ---------------------------------------------------------------- bester Fall: neues Blatt, grüner Stempel
def frei(F):
    E = F.E; st.unterlage(); tw, tk = E["neues"], E["fällt"]
    F.obj(st.blatt("abrechnung", 0, -.055, .0036, .328, .246, -2)).raus(tw, .34, (-.75, .05, .04), (0, 0, 30)); A = F.obj(st.blatt("abrechnung_leer", 0, -.055, .0036, .328, .246, -2)); A.rein(tw + .18, .5, (.75, .06, .03), (0, 0, -30), schwung=False).aus(tk + .10); zittern(F.obj(st.blatt("abrechnung_frei", 0, -.055, .0036, .328, .246, -2)).an(tk + .10), tk); stempeln(F, tk, "#0E5A2E", ende=(.180, .020, .060)); muenzen(F, RAND, tk, 5, (.6, 1.3))


# ---------------------------------------------------------------- der Verlust wandert mit
def vortrag(F):
    """ein einziger roter Balken zieht von Jahr zu Jahr, jeder Aktiengewinn nimmt ihm ein Stück"""
    E = F.E; grund(); Z0, k, b_ = .235, .00005, .125; u, o = Z0 - .003, Z0 + .003; X = (-.195, 0., .195); zieht(F.teil(lambda: strich(Z0), um=(0, 0, Z0)), F.t0 - .12)
    t0, t1, g1, t2, g2 = E["deine"] - .05, E["sie2"], E["weiter2"] + .30, E["bis3"] + .02, E["aktiengewinnen"] + .08; aus = lambda q: sm((q - g1) / .55) / 3 + sm((q - g2) / .55) * 2 / 3
    F.teil(lambda: bk(X[0], u - 3000 * k, u, b_, chart.ROT), um=(X[0], 0, u)).an(t0).aus(g2 + .55).bahn(lambda q: (.195 * (sm((q - t1) / .6) + sm((q - t2) / .6)), 0, 0)).hoehe(lambda q: max(.003, aus3((q - t0) / .6) if q < t0 + .6 else 1 - aus(q)))
    for x, w, t in ((X[0], 3000, t1), (X[1], 3000, g1), (X[2], 2000, g2)): F.teil(lambda: glas(x, u - w * k, u, b_), um=(x, 0, u)).an(t)
    for x, w, t in ((X[1], 1000, g1), (X[2], 2000, g2)): waechst(F.teil(lambda: bk(x, o, o + w * k, b_, chart.GRUEN), um=(x, 0, o)), t, .55)


# ---------------------------------------------------------------- deine Meinung
def meinung(F):
    E = F.E; st.unterlage(); st.blatt("abrechnung", 0, -.055, .0036, .328, .246, -2); muenzen(F, RAND[:9], E["abzocke"] + .02, 7, (.3, .7))
    for n, x, d, t, w in (("f_gerecht", -.212, 4, E["hab"] + .12, "gerecht"), ("f_abzocke", .080, -4, E["dazu"] + .20, "abzocke")): f = F.obj(b.faehnchen(str(B / n), x, .135, .0, .135, .069, .085, d)); f.rein(t - .16, .16, (0, 0, .30), schwung=False).dreh(lambda q, t=t, w=w: (0, 9 * wackel(q - t, 1, 3.4, 4) + 13 * wackel(q - E[w], 1, 3., 3), 0)).bahn(lambda q, w=w: (0, 0, .034 * math.sin(math.pi * klemm((q - E[w]) / .30))))
