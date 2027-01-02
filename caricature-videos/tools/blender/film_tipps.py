"""„5 Geldtipps für 2027“: EINE große weiße Welt. Tisch, Übersichtstafel und alle Orte stehen auf demselben Boden, so dicht, dass beim Fahren nie ein leeres Bild entsteht.
Die Kamera fährt zur Tafel mit den fünf Tipps und schwenkt von dort in Tipp 5. Keine Nummern an den Orten: die Nummer sagt der Sprecher. Jede Station baut dieselbe Welt."""
import math
import numpy as np
import bpy
import real as r
import real_burger as b
import real_steuer as st
from mathutils import Vector
from pathlib import Path
from weiss import buehne
from film import sm, klemm, aus3, ein3
from film_burger import neue
from film_steuer import klar, bk, strich, glas, waechst, zieht
from real import kasten, schrift
B = Path("/tmp/claude-0/real/bild_tipps"); X = dict(start=0, liste=.85, t5=1.70, t4=2.55, t3=3.40, t2=4.25, t1=5.10, app=5.85, ende=6.75); TH = .40
GR, RO, BL, TI, GO = "#0C8A4C", "#C4161C", "#1F5FD0", "#1E2430", "#E0A526"
wert = lambda j, q, m=200: m * ((1 + q) ** j - 1) / ((1 + q) ** (1 / 12) - 1) * (1 + q) ** (1 / 12)
bild = lambda n: r.bildstoff("t_" + n, B / f"{n}.png", .5, 0)


def handy(n, x, d, k=.0365, y=0.):
    def f():
        with r.gruppe() as g: r.telefon(B / f"{n}.png"); m = r.M.pop("schirm"); next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .74
        g.setz((x, y, .002), (0, 0, d), k)
    return neue(f)


def platte(n, x, y, z, w, h): kasten(x - w / 2 - .004, x + w / 2 + .004, y, y + .010, z - .004, z + h + .004, klar("#DDE2EA"), .002); q = r.flaeche([(x - w / 2, y - .0012, z), (x + w / 2, y - .0012, z), (x + w / 2, y - .0012, z + h), (x - w / 2, y - .0012, z + h)], bild(n)); return q
def rauf(T, t, d=.5, h=.55): return T.an(t).bewegt(lambda q: ((0, 0, -h * (1 - aus3((q - t) / d))), (0, 0, 0), (1, 1, 1)))     # steigt aus dem Boden
def runter(T, t, d=.4, h=.55): return T.aus(t + d).bewegt(lambda q: ((0, 0, -h * ein3((q - t) / d)), (0, 0, 0), (1, 1, 1)))


def tisch(x, v=-.26, li=.44): kasten(x - li + .02, x + .42, v + .02, .17, .0, TH - .022, klar("#F3F5F8"), .012); kasten(x - li, x + .44, v, .185, TH - .022, TH, klar("#FAFBFC"), .006); kasten(x - li, x + .44, v - .0005, .1855, TH - .026, TH - .021, klar("#232833"), .001); kasten(x - li, x + .44, .176, .187, TH - .030, TH + .0045, klar("#232833"), .0015)
TUERME = [(-.132, 9), (-.100, 15), (.050, 22), (.082, 29)]; SCHLUSS = [(-.060, 9), (-.024, 15), (.050, 22), (.082, 29)]; HOCH = (.118, 46); YT = -.055


def tuerme(F, x0, kippt, weg):
    """fünf Münztürme = fünf Tipps; der höchste (Tipp 1) kippt im ersten Moment um"""
    M = b.muenze_(); T0 = F.teil(lambda: (tisch(x0, -.26 if kippt else -.36), [b.stapel(M, n, x0 + x, YT, TH, i, .0003) for i, (x, n) in enumerate(TUERME if kippt else SCHLUSS)]), um=(x0, 0, 0)).bewegt(lambda t: ((0, 0, -.62 * weg(t)), (0, 0, 0), (1, 1, 1)))
    alt = set(bpy.data.objects); b.stapel(M, HOCH[1], x0 + HOCH[0], YT, TH, 7, .0003); los = [o for o in bpy.data.objects if o not in alt]
    if not kippt: [F.obj(o).bewegt(lambda t: ((0, 0, -.62 * weg(t)), (0, 0, 0), (1, 1, 1))) for o in los]; return
    start = [None if i < 7 else ((-.018 * (i - 6) / 1.6, -.004 * (i - 6) / 1.6, .002 * i), (0, -1.1 * (i / 46), 0)) for i in range(len(los))]
    F.physik(los, start=start, tempo=lambda t: max(0, t) * 1.25 + .02, dauer=2.2, boden=TH, reib=.5, prall=.2, form="CONVEX_HULL", schlaf=False)
    for T in F.T[-len(los):]:
        def b_(t, f=T.b): p, q, k = f(t); return p - np.array((0, 0, .62 * weg(t))), q, k
        T.b = b_


def steht(o): bpy.context.view_layer.update(); o.location.z -= min((o.matrix_world @ Vector(c)).z for c in o.bound_box); return o


def liste(F, e):
    """Übersichtstafel: fünf drehbare Zeilen zwischen zwei schmalen Pfosten. Zeilen klappen nacheinander auf, „264“ dreht Zeile 1 auf Grün, vor Tipp 5 dreht Zeile 5 auf Blau"""
    x = X["liste"]; w, h, D, Y = .62, .078, .007, .30; DU = klar("#232833")
    for s in (-1, 1): kasten(x + s * (w / 2 + .010) - .005, x + s * (w / 2 + .010) + .005, Y - .006, Y + .006, 0, .447, DU, .002); kasten(x + s * (w / 2 + .010) - .016, x + s * (w / 2 + .010) + .016, Y - .06, Y + .06, 0, .008, DU, .003)
    for i, n in enumerate((5, 4, 3, 2, 1)):
        z = .018 + .039 + (4 - i) * .086; t = e["n2027"] + .86 + i * .10; d = {5: e["steuern"] + .16, 1: e["n264"] - .22}.get(n)
        def bau(n=n, z=z, d=d):
            kasten(x - w / 2, x + w / 2, Y - D + .0008, Y + D - .0008, z - h / 2, z + h / 2, klar("#E9EDF2"), .002); V = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; r.flaeche([(x + a, Y - D, z + b) for a, b in V], bild(f"r{n}"))
            if d: r.flaeche([(x + a, Y + D, z - b) for a, b in V], bild(f"r{n}b"))
        def weg(q, t=t, d=d, n=n): v = sm((q - d) / .42) if d else 0; l = sm((q - e["letzte"] + .1) / .3) * .035 if n == 1 else 0; return (0, -l - .03 * math.sin(math.pi * v), 0), (-88 * (1 - aus3((q - t) / .45)) - 180 * v, 0, 0), (1, 1, 1)
        F.teil(bau, um=(x, Y, z)).bewegt(weg)


def kosten(F, e):
    """teurer und günstiger ETF als Steckbrief, dann wächst aus jedem 30 Jahre lang ein Balken (200 € im Monat, 7 % vor Kosten); das rote Stück fehlt dem teuren"""
    x = X["t5"]; k = .29 / wert(30, .068); g = e["nach"] - .05; jahr = lambda q: 30 * (1 - (1 - klemm((q - e["nach"]) / .95)) ** 2.2); T = F.teil([strich(-.002, x - .27, x + .27)], um=(x, 0, 0)); T.an(e["sind"])
    for px, q_, B_, ta, tz in ((x - .135, .055, ("teuer0", "teuer"), -9., e["n15"] - .03), (x + .135, .068, ("billig",), e["statt"] + .02, None)):
        for n in B_:
            P = F.teil(lambda: platte(n, px, -.012, 0, .205, .259), um=(px, 0, 0)); P.an(ta)
            if len(B_) > 1: P.aus(tz) if n == "teuer0" else P.an(tz)
            def weg(t, ta=ta, tz=tz or ta + .45): u = aus3((t - ta) / .55); v = sm((t - e["sind"] + .05) / .5); w = 1 + .045 * math.exp(-8 * max(0, t - tz)) * math.sin(20 * max(0, t - tz)); m = (1 - .56 * v) * w; return (0, -.085 * v, -.40 * (1 - u)), (0, 0, 0), (m, m, m)
            P.bewegt(weg)
        waechst_ = F.teil([bk(px, 0, .29, .155, GR)], um=(px, 0, 0)).an(g); waechst_.hoehe(lambda t, q_=q_: max(.003, wert(jahr(t), q_) * k / .29))
    u = wert(30, .055) * k; waechst(F.teil([bk(x - .135, u + .0006, .29, .155, RO)], um=(x - .135, 0, u)), e["n48000"] - .08, .5)


def zinsen(F, e):
    x = X["t4"]; A = F.teil(handy("z_aus", x - .13, 8), um=(x - .13, 0, 0)); N = F.teil(handy("z_an", x - .13, 8), um=(x - .13, 0, 0)); t = e["einschalten"] + .25; A.aus(t); N.an(t); w = lambda q: ((0, 0, 0), (0, 0, 0), (1 + .05 * math.exp(-9 * max(0, q - t)) * math.sin(22 * max(0, q - t)),) * 3); N.bewegt(w); M = b.muenze_(); S = 1.72
    for i in range(5):                                                                     # 5 Türme mit je 50 Münzen = 250 €
        px = x + .075 + i * .0455; F.teil([kasten(px - .019, px + .019, -.05, -.012, 0, .002, klar("#DDE2EA"), .001)], um=(px, 0, 0))
        for j in range(50): o = b.kop(M, (px + .0004 * math.sin(j * 2.1), -.031, .002 + j * .00232 * S), j * 1.3, S); F.obj(o).fall(e["n250"] - .15 + i * .07 + j * .009, .10, .12, .0)


PREIS, ANT = (100, 67, 50, 40), (2, 3, 4, 5)                                                 # 200 € je Monat, Beispielkurs


def sparplan(F, e):
    x = X["t3"]; strich(-.002, x - .28, x + .28); ta = (e["tipp3"] + .2, e["fällt"], e["der3"] + .1, e["kurs"] + .1); tg = (e["sparplan"] + .1, e["kaufst"], e["automatisch"], e["automatisch"] + .38)
    for i, (p, n) in enumerate(zip(PREIS, ANT)):
        px = x - .207 + i * .138; waechst(F.teil([bk(px - .026, 0, p * .00221, .046, RO)], um=(px - .026, 0, 0)), ta[i] - .1, .5)
        for j in range(n): waechst(F.teil([kasten(px + .004, px + .050, -.023, .023, j * .049, j * .049 + .046, klar(GR), .004)], um=(px + .027, 0, j * .049)), tg[i] + .06 + j * .07, .26)      # ein Anteil wächst aus dem anderen, nichts fällt durch den Titel


def depot(F, e):
    x = X["t2"]; k = .27 / 2340; h = 150 * k; px = x - .02; strich(-.002, x - .2, x + .16)
    for i in range(12): t = e["n150"] - .1 + i * .07; F.teil([bk(px, i * h + .0008, (i + 1) * h - .0008, .15, GR, tief=.10)], um=(px, 0, i * h)).an(t).bewegt(lambda q, t=t, i=i: ((0, 0, (.34 - i * h) * (1 - aus3((q - t) / .4))), (0, 0, 0), (1, 1, 1)))        # 12 Monate × 150 €, gleiten von oben hinein
    F.teil([bk(px, 12 * h + .001, 12 * h + 540 * k, .15, BL, tief=.10)], um=(px, 0, 12 * h)).an(e["n540"] - .3).bewegt(lambda q: ((0, 0, .32 * (1 - aus3((q - e["n540"] + .3) / .55))), (0, 0, 0), (1, 1, 1)))
    a, o, y_ = .096, .290, .064; R = klar("#6C7686")                                         # das Depot: gläserner Kasten, oben offen; beim Haken gleitet der Deckel darauf
    g = bpy.data.materials.new("scheibe"); K = r.K(g); tr, gl, mi = K.n("BsdfTransparent"), K.n("BsdfGlossy"), K.n("MixShader"); tr.inputs[0].default_value = (.95, .975, .99, 1); gl.inputs["Roughness"].default_value = .03; mi.inputs[0].default_value = .07; K.v(tr.outputs[0], mi.inputs[1]); K.v(gl.outputs[0], mi.inputs[2]); K.v(mi.outputs[0], K.o.inputs[0])
    for p in ([(-a, -y_), (a, -y_)], [(a, -y_), (a, y_)], [(-a, y_), (-a, -y_)]): q = r.flaeche([(px + p[0][0], p[0][1], 0), (px + p[1][0], p[1][1], 0), (px + p[1][0], p[1][1], o), (px + p[0][0], p[0][1], o)], g); q.visible_shadow = False
    for sx in (-1, 1): [kasten(px + sx * a - .002, px + sx * a + .002, sy * y_ - .002, sy * y_ + .002, 0, o, R, .0008) for sy in (-1, 1)]; kasten(px + sx * a - .002, px + sx * a + .002, -y_, y_, o - .002, o + .002, R, .0008)
    [kasten(px - a, px + a, sy * y_ - .002, sy * y_ + .002, o - .002, o + .002, R, .0008) for sy in (-1, 1)]; kasten(px - a - .004, px + a + .004, -y_ - .004, y_ + .004, 0, .006, klar(TI), .002)
    t = e["haken"] - .1; F.teil([kasten(px - a - .006, px + a + .006, -y_ - .006, y_ + .006, o + .002, o + .020, klar(TI), .004)], um=(px, 0, o)).an(t).bewegt(lambda q: ((.30 * (1 - aus3((q - t) / .55)), 0, .04 * (1 - aus3((q - t - .15) / .5))), (0, 0, 0), (1, 1, 1)))
    rauf(F.teil([steht(schrift("65", x + .195, -.02, 0, .15, klar(TI), (90, 0, 0), tief=.02))], um=(x + .2, 0, 0)), e["oder"], .4, .2)


def freistellung(F, e):
    x = X["t1"]; k = .000142; a, c, bb = x - .17, x + .17, .105; strich(-.002, x - .27, x + .27)
    P = F.teil(lambda: platte("auftrag", x, .05, .0, .155, .210), um=(x, .05, 0)); t = e["freistellungsauftrag"] - .15; z = e["ohne2"] - .1
    P.an(t).bewegt(lambda q: ((0, -.16 * (1 - sm((q - z) / .5)), -.4 * (1 - aus3((q - t) / .5))), (0, 0, 0), (1.25 - .25 * sm((q - z) / .5),) * 3))
    an = e["und5"]; w = e["n2642"] - .1; waechst(F.teil([bk(a, 0, 1000 * k, bb, GR)], um=(a, 0, 0)), an, .6).aus(w); F.teil([bk(a, 0, 736 * k, bb, GR)], um=(a, 0, 0)).an(w)
    R = F.teil([bk(a, 736 * k + .0005, 1000 * k, bb, RO)], um=(a, 0, 736 * k)).an(w); R.bewegt(lambda q: ((0, 0, .055 * sm((q - w) / .5)), (0, 0, 0), (1, 1, 1)))
    waechst(F.teil([bk(c, 0, 1000 * k, bb, GR)], um=(c, 0, 0)), e["ihm"], .5); waechst(F.teil([bk(c, 1000 * k + .001, 2000 * k, bb, GR)], um=(c, 0, 1000 * k)), e["insgesamt"], .6)


def b_app(F, e):
    x = X["app"]; z = [e["app"] - .1, e["steuern3"] - .1, e["freistellungsauftrag2"] - .1, e["betrag"] - .1, 1e9]
    for i in range(4):
        T = F.teil(handy(f"s{i + 1}", x, 0), um=(x, 0, 0)); T.an(z[i] if i else -9).aus(z[i + 1]); t = z[i]
        if i: T.dreh(lambda q, t=t: (0, 0, 9 * math.exp(-7 * max(0, q - t)) * math.sin(16 * max(0, q - t))))


def b_ende(F, e):
    x = X["ende"]; tuerme(F, x, False, lambda q: 1 - sm((q - e["direkt"] + .12) / .48)); T = F.teil(lambda: platte("kal4", x - .152, .04, TH, .100, .118), um=(x - .152, .04, TH)); t = e["am"] - .25; T.an(t).bewegt(lambda q: ((0, 0, 0), (-86 * (1 - aus3((q - t) / .40)), 0, 0), (1, 1, 1)))                                                    # klappt vom Tisch auf


def welt(F, *nur):
    buehne(.35, kachel=0, sonne=1.05, hoehe=70, hell=.92); e = F.E
    if "start" in nur: tuerme(F, 0, True, lambda q: sm((q - e["n2027"] - .40) / .60))
    for n, f in (("liste", liste), ("t5", kosten), ("t4", zinsen), ("t3", sparplan), ("t2", depot), ("t1", freistellung), ("app", b_app), ("ende", b_ende)):
        if n in nur: f(F, e)


def start(F): welt(F, "start", "liste")
def flug(F): welt(F, "liste", "t5")
def t5(F): welt(F, "liste", "t5", "t4")
def t4(F): welt(F, "t5", "t4", "t3")
def t3(F): welt(F, "t4", "t3", "t2")
def t2(F): welt(F, "t3", "t2", "t1")
def t1(F): welt(F, "t2", "t1", "app")
def app(F): welt(F, "t1", "app", "ende")
def ende(F): welt(F, "app", "ende")
