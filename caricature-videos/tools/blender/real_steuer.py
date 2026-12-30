"""Steuer-Video (Aktienverluste, Karlsruhe), Echt-Look: Standbilder fürs Storyboard. Aufruf wie real_burger.py"""
import math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import real as r  # noqa: E402
import real_burger as b  # noqa: E402
import chart  # noqa: E402
from weiss import buehne  # noqa: E402
import real_schnee as sn  # noqa: E402
import real_tank as T  # noqa: E402
import bpy  # noqa: E402
stoff, kasten, zyl, rohr, kugel, dreh, netz, flaeche, leucht, modell, kop, TAU, fb = r.stoff, r.kasten, r.zyl, r.rohr, r.kugel, r.dreh, r.netz, r.flaeche, r.leucht, T.modell, b.kop, math.tau, b.fb
B = r.REAL / "bild_steuer"; S = {}


def szene(**k):
    def d(f): S[f.__name__] = (f, k); return f
    return d


ME = lambda: stoff("messing", "#E2B566", .24, 1.0, relief=.05, fleck=.15); ST = lambda: stoff("stahl", "#8E9296", .32, 1.0, relief=.08, fleck=.2, koernung=60)
def bild(n, rau=.5, **k): return r.bildstoff("b_" + n, B / f"{n}.png", rau, 0, **k)
def tafel(n, x, y, z, w, h, mat=None): kasten(x - w / 2 - .004, x + w / 2 + .004, y, y + .006, z - h / 2 - .004, z + h / 2 + .004, mat or ST(), .001); flaeche([(x - w / 2, y - .0006, z - h / 2), (x + w / 2, y - .0006, z - h / 2), (x + w / 2, y - .0006, z + h / 2), (x - w / 2, y - .0006, z + h / 2)], bild(n, .45, lack=.3))


def blatt(n, x, y, z, w, h, dr=0, welle=.004, roll=0.):
    """Papier auf dem Tisch, leicht gewellt; roll hebt das hintere Ende"""
    p, q = 40, 60; V = [((u - .5) * w, (v - .5) * h, .0008 + welle * (.5 + .5 * math.sin(u * 3 + v * 5)) * abs(u - .5) * 2 + roll * max(0, v - .8) ** 2 * 25) for j in range(q + 1) for i in range(p + 1) for u, v in [(i / p, j / q)]]; o = netz(V, [(j * (p + 1) + i, j * (p + 1) + i + 1, (j + 1) * (p + 1) + i + 1, (j + 1) * (p + 1) + i) for j in range(q) for i in range(p)], bild(n, .7, relief=(500, .08), durch=.1), glatt=True); l = o.data.uv_layers.new()
    for s in o.data.loops: i = s.vertex_index; l.data[s.index].uv = ((i % (p + 1)) / p, (i // (p + 1)) / q)
    o.location = (x, y, z); o.rotation_euler[2] = math.radians(dr); return o


def glas_topf(x, y, z=0., R=.055, H=.15, schildname=None, muenzen=0, M=None, liegt=False, saat=1, deckel=True, sch=(.082, .051), quer=False):
    """Einmachglas mit Schild und Münzen"""
    alt = set(bpy.data.objects); dreh([(.001, .004), (R * .92, .004), (R, .012), (R, H * .80), (R * .80, H * .92), (R * .80, H), (R * .84, H), (R * .84, H * .93), (R * 1.05, H * .81), (R * 1.05, .008), (R * .95, 0), (.001, 0)], 0, 0, 0, sn.klarglas("topfglas"), 96)
    if deckel: dreh([(.001, H + .012), (R * .86, H + .012), (R * .90, H + .008), (R * .90, H - .010), (R * .86, H - .010), (R * .86, H + .002), (.001, H + .002)], 0, 0, 0, ME(), 72)
    if schildname:
        n = 24; w, h = sch; V = [((R * 1.06) * math.sin(a), -(R * 1.06) * math.cos(a), H * .42 + s * h / 2) for s in (-1, 1) for a in np.linspace(-w / 2 / R, w / 2 / R, n + 1)]
        if quer: V = [((R * 1.06) * math.sin(a), -(R * 1.06) * math.cos(a), H * .40 + (u - .5) * w) for s in (-1, 1) for u in np.linspace(0, 1, n + 1) for a in (-s * h / 2 / R - .25,)]
        o = netz(V, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], bild(schildname, .6), glatt=True); l = o.data.uv_layers.new()
        for s in o.data.loops: i = s.vertex_index; l.data[s.index].uv = ((i % (n + 1)) / n, i // (n + 1))
    e = r.verschmelz([o for o in bpy.data.objects if o not in alt], (x, y, z)); q = np.random.default_rng(saat)
    for i in range(muenzen): a, d = q.uniform(0, TAU), (R - .014) * q.random() ** .5; o = kop(M, (x + d * math.cos(a), y + d * math.sin(a), z + .008 + i * .0150 * (.050 / R) ** 2 / 5.2), q.uniform(0, TAU)); o.rotation_euler[0], o.rotation_euler[1] = q.normal(0, .22, 2)
    return e


def stempel(x, y, z, neig=(0, 0, 0), gummi="#8E0F16"):
    alt = set(bpy.data.objects); H = stoff("stempelholz", tex="oak_veneer_01", skala=6, hell=.62, satt=1.2, relief=.1, lack=.6); kasten(-.062, .062, -.032, .032, .006, .024, H, .004); kasten(-.060, .060, -.030, .030, 0, .006, stoff("stempelgummi", gummi, .6, relief=.1), .001); dreh([(.016, .022), (.013, .034), (.012, .050), (.020, .070), (.025, .092), (.021, .112), (.010, .120), (.001, .121)], 0, 0, 0, H, 64); return r.verschmelz([o for o in bpy.data.objects if o not in alt], (x, y, z), neig)




@szene(c=(0, -.50, .40, 60, 0), blende=.0030, fokus=(0, -.10, .0), vorn=.72)
def hook(): buehne(pult=.17); kasten(-.21, .21, -.215, .100, 0, .0035, stoff("unterlage", "#1E2430", .55, relief=.2, koernung=300, fleck=.05), .0015); blatt("abrechnung", 0, -.055, .0036, .328, .246, -2); stempel(.110, .035, .085, (-16, 20, -24))


@szene(c=(0, -.44, .36, 60, 0), blende=.0030, fokus=(0, -.10, .0), vorn=.66)
def hook0(): buehne(pult=.17); kasten(-.21, .21, -.215, .100, 0, .0035, stoff("unterlage", "#1E2430", .55, relief=.2, koernung=300, fleck=.05), .0015); blatt("abrechnung_leer", 0, -.055, .0036, .328, .246, -2); stempel(.112, .010, .108, (-12, 16, -18))


@szene(c=(0, -.44, .36, 60, 0), blende=.0030, fokus=(0, -.10, .0), vorn=.66)
def hook1(): buehne(pult=.17); kasten(-.21, .21, -.215, .100, 0, .0035, stoff("unterlage", "#1E2430", .55, relief=.2, koernung=300, fleck=.05), .0015); blatt("abrechnung_leer", 0, -.055, .0036, .328, .246, -2); stempel(.0, -.090, .002, (0, 0, 4))


def gesetzbuch(ort, dr=7, k=1.0):
    P = stoff("papierkante", "#E9DFC6", .8, relief=.5, koernung=400, fleck=.15); L = stoff("leder", "#7A1620", .45, relief=.3, koernung=120, fleck=.12, lack=.15); alt = set(bpy.data.objects)
    kasten(-.150, .150, -.105, .105, .005, .068, P, .002); kasten(-.156, .156, -.112, .110, 0, .005, L, .002); kasten(-.156, .156, -.112, .110, .068, .073, L, .002); kasten(-.156, .156, -.116, -.110, 0, .073, L, .003); flaeche([(-.154, -.1166, .003), (.154, -.1166, .003), (.154, -.1166, .070), (-.154, -.1166, .070)], bild("ruecken", .45)); r.verschmelz([o for o in bpy.data.objects if o not in alt], ort, (0, 0, dr), k)


@szene(c=(0, -.80, .33, 82, 0), blende=.0032, fokus=(.05, -.12, .12), vorn=.92)
def gesetz():
    buehne(pult=.22); gesetzbuch((.055, -.06, 0))
    r.schrift("§", .065, -.06, .190, .27, ME(), (90, 0, 9), tief=.016)


@szene(c=(0, -.83, .235, 90, 0), blende=.0020, fokus=(0, 0, .2))
def verlust(): buehne(.35); chart.kerzen(chart.beispielkurs(12, 100, 10, 5, .085), -.235, .0385, .035, .0031, .70); chart.linien((0, 25, 50, 75, 100), -.29, .27, .035, .0031)


@szene(c=(0, -.83, .235, 90, 0), blende=.0020, fokus=(0, 0, .1), vorn=.80)
def bon():                                                                             # Steuerrechnung als Balken: 3.000 − 1.000 = 2.000, davon 26,375 %
    buehne(.35); k = .0001; [chart.balken(x, a * k, e * k, .082, f, tief=.07, fase=.003) for x, a, e, f in ((-.215, 0, 3000, chart.GRUEN), (-.100, 2000, 3000, chart.GRAU), (.015, 0, 2000, chart.BLAU), (.130, 0, 527.5, chart.ROT))]; L = stoff("linie", "#8A93A1", .5, relief=0, fleck=0); [rohr([(x, -.036, z * k), (x + .033, -.036, z * k)], .0008, L, 8, False) for x, z in ((-.174, 3000), (-.059, 2000))]


@szene(c=(0, -3.5, 1.10, 90, 0), blende=.005, fokus=(0, 0, 1.3))
def gericht():
    """Gravur im Stein: Wortlaut Art. 3 Abs. 1 GG; die Steintafel steht frei auf der Bühne"""
    buehne(richtung=-58, hoehe=48); m = stoff("sandstein", tex="marble_01", skala=.55, hell=1.75, satt=.35, relief=.12, ton="#FFF6E6", tonf=.6); n = m.copy(); r.M["gravur"] = n; k = r.K(n); u = k.n("TexCoord"); i, j = (k.n("TexImage", extension="EXTEND") for _ in range(2)); i.image = bpy.data.images.load(str(B / "wand.png")); j.image = bpy.data.images.load(str(B / "wand_maske.png")); i.image.colorspace_settings.name = j.image.colorspace_settings.name = "Non-Color"; k.v(u.outputs["UV"], i.inputs[0]); k.v(u.outputs["UV"], j.inputs[0]); f = k.b.inputs["Base Color"].links[0].from_socket; k.v(k.mix(j.outputs[0], (.055, .035, .018), f), k.b.inputs["Base Color"]); bp = k.n("Bump", _Strength=1.0, _Distance=.03); k.v(i.outputs[0], bp.inputs["Height"]); k.v(bp.outputs[0], k.b.inputs["Normal"])
    flaeche([(-.90, -.012, .74), (.90, -.012, .74), (.90, -.012, 1.97), (-.90, -.012, 1.97)], n); kasten(-1.0, 1.0, -.010, .28, .14, 2.10, m, .02); kasten(-1.10, 1.10, -.10, .36, 0, .14, m, .015); kasten(-1.06, 1.06, -.05, .32, 2.10, 2.20, m, .015)


@szene(c=(0, -1.05, 1.57, 90, 0), blende=.004, fokus=(.06, 0, 1.5))
def kalender():
    buehne(.45, z=1.2315); gesetzbuch((.10, 0, 1.2315), 0, 1.35); P = stoff("papierkante", "#EDE6D6", .8, relief=.5, koernung=400, fleck=.15); x = .10; kasten(x - .17, x + .17, -.045, .018, 1.36, 1.80, P, .002); kasten(x - .185, x + .185, -.02, .02, 1.33, 1.86, stoff("brett", tex="oak_veneer_01", skala=3, hell=.7, relief=.15, lack=.3), .004); flaeche([(x - .168, -.0462, 1.362), (x + .168, -.0462, 1.362), (x + .168, -.0462, 1.782), (x - .168, -.0462, 1.782)], bild("kalender", .7)); [zyl(x + d, -.047, 1.802, 1.812, .006, ME()) for d in (-.1, .1)]  # der Kalender steht auf dem Gesetz: gilt bis zu diesem Tag


NL = dict(c=(0, -.83, .235, 90, 0), blende=.0020, fokus=(0, 0, .15)); HK = dict(c=(0, -.50, .40, 60, 0), blende=.0030, fokus=(0, -.10, .0), vorn=.72)
def unterlage(): buehne(pult=.17); kasten(-.21, .21, -.215, .100, 0, .0035, stoff("unterlage", "#1E2430", .55, relief=.2, koernung=300, fleck=.05), .0015)


def konto(zaehlt):
    """Nulllinie: Zinsen und Dividenden nach oben, Aktienverlust nach unten; zählt der Verlust nicht, wird er durchsichtig"""
    buehne(.35); chart.nulllinie(.19); chart.balken(-.115, .193, .343, .115, chart.GRUEN, tief=.08, fase=.003); (chart.balken if zaehlt else chart.geist)(.115, .037, .187, .115, chart.ROT, tief=.08)


@szene(**NL)
def null(): konto(True)


@szene(**NL)
def sperre(): konto(False)


def handys(a, c):
    buehne(.35)
    for x, n, d in ((-.124, a, 5), (.124, c, -5)):
        with r.gruppe() as g: r.telefon(B / f"h_{n}.png"); m = r.M.pop("schirm"); next(q for q in m.node_tree.nodes if q.type == "BSDF_PRINCIPLED").inputs["Emission Strength"].default_value = .74
        g.setz((x, 0, .002), (0, 0, d), .0562)


@szene(**NL)
def fonds(): handys("aktien", "fonds")


@szene(**NL)
def etf(): handys("aktien", "etf")


@szene(**HK)
def frei(): unterlage(); blatt("abrechnung_frei", 0, -.055, .0036, .328, .246, -2); stempel(.130, .035, .085, (-16, 20, -24), "#0E5A2E")


@szene(**NL)
def vortrag():                                                                         # Verlust 3.000 € → 2027 mit 1.000 € Aktiengewinn verrechnet → 2028 mit 2.000 €
    buehne(.35); Z, k = .235, .00005; chart.nulllinie(Z); u, o = Z - .003, Z + .003; b_, t_ = .098, .07; chart.balken(-.172, u - 3000 * k, u, b_, chart.ROT, tief=t_, fase=.003); chart.balken(0, u - 2000 * k, u, b_, chart.ROT, tief=t_, fase=.003); chart.geist(0, u - 3000 * k, u - 2000 * k - .001, b_, tief=t_); chart.geist(.172, u - 2000 * k, u, b_, tief=t_)
    chart.balken(0, o, o + 1000 * k, b_, chart.GRUEN, tief=t_, fase=.003); chart.balken(.172, o, o + 2000 * k, b_, chart.GRUEN, tief=t_, fase=.003)


@szene(**HK)
def meinung(): unterlage(); blatt("abrechnung", 0, -.055, .0036, .328, .246, -2); [b.faehnchen(str(B / n), x, .135, .0, .135, .069, .085, d) for n, x, d in (("f_gerecht", -.212, 4), ("f_abzocke", .080, -4))]


if __name__ == "__main__": b.lauf(S)
