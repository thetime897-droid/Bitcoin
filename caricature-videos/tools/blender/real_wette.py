"""Szenen „Die Wette: Indexfonds gegen Hedgefonds“ auf der weißen Bühne. Drei Dinge tragen das ganze Video: Wettschein, blauer Block aus 500 Würfeln (500 Firmen), schwarz-goldene Kiste (Hedgefonds).
Start: python real_wette.py ZIEL szene[,…]|alle [--skala .6] [--proben 24]"""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
import real as r  # noqa: E402
import real_burger as b  # noqa: E402
import real_steuer as st  # noqa: E402
import chart  # noqa: E402
from weiss import buehne  # noqa: E402
import bpy  # noqa: E402
from real import stoff, kasten, dreh, rohr, flaeche, kugel  # noqa: E402
B = r.REAL / "bild_wette"; S = {}; TAU = math.tau
INDEX = [100, 63.0, 79.8, 91.8, 93.7, 108.7, 143.8, 163.4, 165.7, 185.4, 225.8]        # S&P-500-Indexfonds, 2008 bis 2017, Jahresenden
PROFIS = {0: 100, 1: 76.1, 8: 121.9, 10: 136.3}                                        # Schnitt der fünf Fonds, nur veröffentlichte Stände
PROFIS08 = (-23.9,) * 5                                                               # nur der Schnitt ist belegt, deshalb fünf gleich hohe Balken


def szene(**k):
    def d(f): S[f.__name__] = (f, k); return f
    return d


BLAU = lambda i=0: stoff(f"indexblau{i}", ("#1F5FD0", "#2A6FE4", "#1850B4")[i], .26, relief=0, fleck=0, lack=.6)
LACK = lambda: stoff("schwarzlack", "#0E1014", .22, relief=0, fleck=0, lack=.9); GOLD = lambda: stoff("kistengold", "#F0B73F", .20, 1.0, relief=.04, fleck=.08)
NL = dict(c=(0, -.83, .235, 90, 0), blende=.0020, fokus=(0, -.02, .15)); HK = dict(c=(0, -.50, .40, 60, 0), blende=.0030, fokus=(0, -.10, .0), vorn=.72)


def kopien(vor, orte):
    """gleiche Netze vielfach: orte = [(Ort, Drehung)]"""
    vor["ebene"] = "vorlage"; vor.location = (0, 0, -9)
    for p, d in orte: o = vor.copy(); bpy.context.scene.collection.objects.link(o); o["ebene"] = "fest"; o.location = p; o.rotation_euler = d


def block(x, y, z, b_=.2, weg=0, dr=0., saat=4):
    """Indexfonds: genau 500 Würfel (10 × 10 × 5), je Firma einer; weg = so viele sind herausgebrochen und liegen davor"""
    q = np.random.default_rng(saat); g = b_ / 10; w = g * .90; vor = [kasten(-w / 2, w / 2, -w / 2, w / 2, -w / 2, w / 2, BLAU(i), w * .10) for i in range(3)]; c, s = math.cos(math.radians(dr)), math.sin(math.radians(dr)); L = [(i, j, k) for k in range(10) for j in range(5) for i in range(10)]
    H = lambda i, j, k: k * 1.0 + .85 * i + 1.1 * (4 - j) * .4 + q.normal(0, .55); L.sort(key=lambda t: H(*t)); bleib, fall = L[:500 - weg], L[500 - weg:]; O = [[], [], []]
    for i, j, k in bleib: u, v = (i - 4.5) * g, (j - 2) * g; O[q.integers(3)].append(((x + u * c - v * s, y + u * s + v * c, z + (k + .5) * g), (0, 0, math.radians(dr))))
    for n in range(len(fall)): t = n / max(1, len(fall)); luft = t > .78; a = q.uniform(-.3, 1.0) * math.pi; R = b_ * (.35 + .95 * q.random() ** .7); O[q.integers(3)].append(((x + b_ * .30 + R * math.cos(a) * .95, y - b_ * .42 - R * abs(math.sin(a)) * .62, w / 2 + (q.uniform(.1, .9) * b_ + z if luft else (q.random() < .18) * w)), tuple(q.uniform(-1.5, 1.5, 3)) if luft else (0, 0, q.uniform(0, 1.5))))
    [kopien(v, o) for v, o in zip(vor, O)]


def kiste(x, y, z, b_=.2, h=None, t=None, name=True, schlitz=False):
    """Hedgefonds: schwarzer Lack, goldene Kanten; man sieht nicht hinein"""
    h, t = h or b_, t or b_ * .5; e = b_ * .013; kasten(x - b_ / 2, x + b_ / 2, y - t / 2, y + t / 2, z, z + h, LACK(), b_ * .008); X, Y, Z = (x - b_ / 2, x + b_ / 2), (y - t / 2, y + t / 2), (z + e * .6, z + h)
    for u in X: [rohr([(u, v, Z[0]), (u, v, Z[1])], e, GOLD(), 12, False) for v in Y]; [rohr([(u, Y[0], w), (u, Y[1], w)], e, GOLD(), 12, False) for w in Z]
    for v in Y: [rohr([(X[0], v, w), (X[1], v, w)], e, GOLD(), 12, False) for w in Z]
    [kugel(u, v, w, e * 1.5, GOLD(), 1, 20) for u in X for v in Y for w in Z]
    if name: r.schrift("HEDGE", x, y - t / 2 - .0015, z + h * .60, b_ * .19, GOLD(), (90, 0, 0), tief=.003); r.schrift("FONDS", x, y - t / 2 - .0015, z + h * .36, b_ * .19, GOLD(), (90, 0, 0), tief=.003)
    if schlitz: kasten(x - b_ * .40, x + b_ * .40, y - .011, y + .011, z + h, z + h + .0035, GOLD(), .001); kasten(x - b_ * .37, x + b_ * .37, y - .006, y + .006, z + h, z + h + .0040, stoff("schlitz", "#020203", .9, relief=0), 0)


def dollar(ort, dr, k=1.0): o = b.schein(ort, dr, (), k, .006, "dollar", B / "dollar.png"); o.scale[1] = k * .80; return o


def geldstapel(x, y, n, z=0., d=.00112, band=100, k=1.0, saat=1, dr=0.):
    """n Hunderter genau gezählt; die ersten 100 (10.000 $) tragen die Banderole"""
    q = np.random.default_rng(saat); w, h = .147 * k, .0656 * k; m = [stoff("notenrand" + str(i), f, .75, relief=.3, koernung=500, fleck=.12) for i, f in enumerate(("#C9D5BC", "#A9BD9F"))]; vor = [kasten(-w / 2, w / 2, -h / 2, h / 2, 0, d * .94, a, 0) for a in m]; O = [[], []]; a = math.radians(dr)
    for i in range(n - 1): s = .0007 if i < band else .0017; O[i % 2].append(((x + q.normal(0, s), y + q.normal(0, s * .8), z + i * d), (0, 0, a + q.normal(0, .004 if i < band else .014))))
    [kopien(v, o) for v, o in zip(vor, O)]; dollar((x, y, z + (n - 1) * d), dr, k)
    if band and n >= band: H = (min(band, n - 1) - .5) * d - .0006; W = stoff("banderole", "#FFFFFF", .55, relief=.1, fleck=.03); u = .052 * k; v = h / 2 + .0028; e = [kasten(-u, u, -v, v, .0002, H, W, .0006), flaeche([(-u, -v - .0004, .0002), (u, -v - .0004, .0002), (u, -v - .0004, H), (-u, -v - .0004, H)], r.bildstoff("band", B / "band.png", .5, 0))]; r.verschmelz(e, (x, y, z), (0, 0, dr))


def wirbel(n, saat, mitte, weit, k=.62):
    q = np.random.default_rng(saat)
    for i in range(n): a = i * TAU / n + q.normal(0, .12); dollar((mitte[0] + weit[0] * math.cos(a) * q.uniform(.92, 1.1), mitte[1] + weit[1] * q.uniform(-1, 1), mitte[2] + weit[2] * (math.sin(a) + q.uniform(-.12, .12))), tuple(q.uniform(-70, 70, 2)) + (q.uniform(0, 360),), k * q.uniform(.85, 1.1))


def schein_wette(n, z=.0036, neig=None, ort=(0, -.055)):
    o = b.r.netz; p = st.B; st.B = B; o = st.blatt(n, *ort, z, .328, .246, -2); st.B = p
    if neig: o.rotation_euler = [math.radians(a) for a in neig]
    return o


# ---------------------------------------------------------------- Einstieg: drei Bilder der ersten Sekunde
@szene(**HK)
def hook0(): st.unterlage(); geldstapel(-.01, -.09, 46, .0036, band=0, k=1.05, dr=6); schein_wette("wette_offen", .118, (24, -13, -11), (.130, .000)).scale = (.62,) * 3


@szene(**HK)
def hook1(): st.unterlage(); schein_wette("wette_offen", .006); wirbel(15, 8, (.0, .085, .165), (.215, .04, .150), .56)


@szene(**HK)
def hook():
    st.unterlage(); schein_wette("wette_offen"); wirbel(5, 3, (.05, .10, .25), (.19, .03, .05), .55); [dollar((x, y, .006), (0, 0, d), .62) for x, y, d in ((-.185, .085, 24), (.185, .095, -31), (.215, -.10, 72), (-.235, -.12, 95))]


# ---------------------------------------------------------------- die Wette
def turm(x, y, b_, h): kiste(x, y, 0, b_, h, b_ * .9, False)


@szene(**NL)
def wall():
    buehne(.35); [turm(*t) for t in ((-.245, .20, .085, .30), (-.150, .13, .080, .37), (-.055, .20, .090, .45), (.045, .13, .080, .345), (.140, .20, .090, .42), (.235, .12, .080, .30), (-.33, .30, .10, .36), (.33, .30, .10, .37))]; block(.075, -.13, 0, .105, dr=-14)


def podest(x, h=.10, b_=.23): kasten(x - b_ / 2, x + b_ / 2, -.085, .085, 0, h, stoff("podest", "#DDE1E8", .35, relief=0, fleck=0, lack=.3), .004)


@szene(**NL)
def einfach(): buehne(.35); podest(-.132); podest(.132); block(-.132, -.015, .10, .19, dr=8); kiste(.132, -.010, .10, .19, .19, .12)


@szene(c=(0, -.43, .40, 57, 0), blende=.0030, fokus=(0, -.10, .0))
def gilt():
    st.unterlage(); schein_wette("wette_gilt"); F = [dreh([(.0004, 0), (.0030, .014), (.0052, .020), (.0056, .075), (.0062, .079), (.0062, .084), (.0054, .087), (.0050, .138), (.0030, .145), (.0004, .146)], 0, 0, 0, LACK(), 48), dreh([(.0064, .0785), (.0067, .080), (.0067, .083), (.0064, .0845)], 0, 0, 0, GOLD(), 48), dreh([(.0002, -.007), (.0012, .000), (.0031, .0135), (.0002, .0135)], 0, 0, 0, GOLD(), 32), kasten(-.0012, .0012, .0056, .0074, .086, .128, GOLD(), .0004)]; r.verschmelz(F, (.050, -.168, .020), (52, 28, 8), 1.05)


@szene(**NL)
def fuenf():                                                                           # fünf Dachfonds, darin je 45 kleine Kisten: zusammen 225, also „über 200“
    buehne(.35); g, w = .0315, .0275; v = kasten(-w / 2, w / 2, -w / 2, w / 2, -w / 2, w / 2, LACK(), .0018); d = kasten(-w / 2 - .0006, w / 2 + .0006, -w / 2 - .0006, w / 2 + .0006, -.0014, .0014, GOLD(), .0004); X = [(i - 2) * .118 for i in range(5)]; O = [(x + (i - 1) * g, (j - 1) * g, .062 + (k + .5) * g) for x in X for i in range(3) for j in range(3) for k in range(5)]
    kopien(v, [(o, (0, 0, 0)) for o in O]); kopien(d, [((a, b_, c + .0062), (0, 0, 0)) for a, b_, c in O]); [(kasten(x - .053, x + .053, -.053, .053, .050, .062, GOLD(), .002), kasten(x - .050, x + .050, -.050, .050, 0, .050, LACK(), .003), r.schrift(str(i + 1), x, -.0515, .025, .034, GOLD(), (90, 0, 0), tief=.002)) for i, x in enumerate(X)]


# ---------------------------------------------------------------- Runde 1
@szene(**NL)
def bruch(): buehne(.35); block(-.055, .06, 0, .29, weg=185, dr=-9)                     # −37 % von 500 Würfeln = 185


@szene(**NL)
def runde1():
    buehne(.35); Z, k = .375, .0076; chart.nulllinie(Z); chart.balken(-.205, Z - .003 - 37 * k, Z - .003, .098, chart.BLAU, tief=.07, fase=.003)
    for i, p in enumerate(PROFIS08): x = -.075 + i * .076; z0 = Z - .003 + p * k; kiste(x, 0, z0, .056, -p * k, .05, False)


# ---------------------------------------------------------------- zehn Jahre
RX, RD, RK, RZ = -.232, .0455, .0019, -.075; zh = lambda w: RZ + w * RK


def rennen(profis=True, index=10, geister=False):
    chart.linien((100, 150, 200), -.29, .222, RZ, RK, text=lambda w: ("0 %" if w == 100 else f"+{w - 100} %"), h=.026)
    if index: chart.kerzen(list(zip(INDEX, INDEX[1:]))[:index], RX, RD, RZ, RK, .66, tief=.030)
    if profis: P = [(RX - RD / 2 + i * RD, -.032, zh(w)) for i, w in PROFIS.items()]; rohr(P, .0062, GOLD(), 14, False); [kugel(*p, .0115, LACK(), 1, 32) for p in P]; [kugel(p[0], p[1] - .0070, p[2], .0072, GOLD(), 1, 24) for p in P]


@szene(**NL)
def profis(): buehne(.35); rennen(True, 0)


@szene(**NL)
def index(): buehne(.35); rennen(True, 10)


# ---------------------------------------------------------------- Geld
@szene(**NL)
def geld1(): buehne(.35); geldstapel(-.128, -.02, 136, .0, .00150, k=1.35, saat=2)


@szene(**NL)
def geld2(): buehne(.35); geldstapel(-.128, -.02, 136, .0, .00150, k=1.35, saat=2); geldstapel(.128, -.02, 226, .0, .00150, k=1.35, saat=3)


@szene(**NL)
def gebuehr():                                                                         # zehn Scheine = zehn Jahre, einer nach dem anderen in die Kiste
    buehne(.35); geldstapel(-.150, -.01, 90, .0, .00150, band=0, k=1.25, saat=5); kiste(.150, .0, 0, .20, .20, .13, True, True); P = lambda t: (-.150 + .300 * t, -.005, .150 + .06 * t + .85 * t * (1 - t))
    for i in range(10): t = .05 + .93 * i / 9; x, y, z = P(t); s = .3 - .85 * (2 * t - 1) * 1.0; dollar((x, y - .006 * i, z), (66 + 10 * math.sin(i * 2.1), -math.degrees(math.atan2(s, 1)) * .75 + 9 * math.sin(i * 1.7), 14 * math.sin(i * 3.0)), .56)


# ---------------------------------------------------------------- Vorsicht
@szene(**NL)
def rot(): buehne(.35); k = .0052; z0 = -.215; chart.kerzen(list(zip(INDEX, INDEX[1:]))[:4], -.165, .125, z0, k, .66, tief=.07); chart.linien((70, 80, 90, 100), -.30, .285, z0, k)


@szene(**NL)
def zukunft():
    buehne(.35); k, z0, dx = .00165, -.025, .0305; chart.kerzen(list(zip(INDEX, INDEX[1:])), -.255, dx, z0, k, .70, tief=.022); chart.linien((100, 200), -.29, .29, z0, k); x = -.255 + 10 * dx + .012; hoch, tief_ = 225.8, 225.8
    for i, (a, c) in enumerate(((34, 30), (-14, 42), (40, 30), (28, 38), (30, 26))): X = x + i * .045; chart.geist(X, z0 + hoch * k, z0 + (hoch + a * .62) * k, .026, chart.GRUEN, tief=.022); hoch += a * .62; chart.geist(X, z0 + tief_ * k, z0 + (tief_ - c) * k, .026, chart.ROT, tief=.022); tief_ -= c


@szene(c=(0, -.62, .36, 68, 0), blende=.0030, fokus=(0, -.10, .05), vorn=.80)
def wem(): buehne(pult=.17); kiste(-.188, .03, 0, .122, .122, .08); block(.188, .03, 0, .122, dr=-6); geldstapel(0, -.15, 100, 0, .00060, k=1.0, saat=9)


if __name__ == "__main__": b.lauf(S)
