"""Regie-Liste „Börsenbeben“ (Aufnahme 02.01.2027, nur der Nachrichtenteil bis 44,7 s): eine große Welt wie film_tipps: python3 tools/regie_film_boerse.py → examples/boerse.json"""
import json, re
from film_cfg import baue, worte
import beben as bb
R = [dict(w, w=w["w"].strip()) for w in json.load(open("/tmp/claude-0/boerse/w.json")) if w["s"] < 44.7]
for i in range(len(R) - 1, 0, -1):
    if R[i]["w"].startswith("$"): R[i - 1] = dict(R[i - 1], w=R[i - 1]["w"] + " " + R[i]["w"], e=R[i]["e"]); del R[i]
W = worte(R, {"Nestec": "Nasdaq", "-2,": "−2,", "-3,": "−3,", "-5%.": "−5 %.", "wird": "wird’s", "erstmal": "erst mal"}, {"10 %": "zehn Prozent", "−2": "minus zwei", "−3": "minus drei", "−5 %": "minus fünf Prozent", "2026": "zweitausendsechsundzwanzig", "2025": "zweitausendfünfundzwanzig", "4": "vier", "12 %": "zwölf Prozent", "3": "drei", "2": "zwei", "90 $": "neunzig Dollar", "73": "dreiundsiebzig", "100 $": "hundert Dollar", "$": "Dollar", "USA": "U Es A", "DAX": "Dax"})
X = dict(start=0, karte=.85, hormus=1.66, markt=2.50, stopp=3.22, dax=4.02, juni=4.92, preis=5.72, ende=6.60); TH = .40
def ort(n, dy=0, dz=0, dx=0): return (X[n] + .030 + dx, -1.05 + dy, .160 + dz, 90, 0)
TI, TE = (0, -.50, TH + .150, 88, 0), (X["ende"] - .0, -.50, TH + .150, 88, 0)
k = lambda t, c, dy=0, dz=0, dx=0: [t, c[0] + dx, c[1] + dy, c[2] + dz, *c[3:]]
halt = lambda n, a, *m, e: [k(a, ort(n, -.02)), *[k(t, ort(n, d)) for t, d in m], k(e, ort(n))]
WEGE = [("tote+0.36", "genau+0.10"), ("welt+0.34", "börse+0.18"), ("n5+0.95", "jetzt2+0.05"), ("an2+0.22", "ende+0.38"), ("drin+0.26", "juni+0.06"), ("vorbei+0.34", "jetzt3+0.02")]
EV = {re.sub(r"[^a-zäöüß0-9]", "", w["w"].lower()): w["s"] for w in reversed(W)}; EV["n10"] = EV.pop("10")
CAM = [*[[f"am+{t:.3f}", 0, -1.0, z, 90, 0] for t, z in bb.kamera(EV) if t < bb.t_ab(EV) + bb.AB], *halt("karte", "usa+0.20", ("iran", .10), ("schwerste", .08), e=WEGE[0][0]), *halt("hormus", WEGE[0][1], ("fünftel", .09), e=WEGE[1][0]), *halt("markt", WEGE[1][1], ("n3", .03), ("n5+0.3", .08), e=WEGE[2][0]),
       *halt("stopp", WEGE[2][1], ("stopp", .12), e=WEGE[3][0]), *halt("dax", WEGE[3][1], ("verliert", .0), ("n12", .09), ("knapp", .0), ("alles2", .08), e=WEGE[4][0]), *halt("juni", WEGE[4][1], ("n22", .08), e=WEGE[5][0]), *halt("preis", WEGE[5][1], ("n90", .06), ("experten", .0), ("n100+0.3", .09), e="möglich+0.38"), k("dann2+0.42", TE), k("bitter+0.6", TE, .03)]
G = dict(mass=.11, dist=.75, blende=.0022, cam=CAM); ob = lambda n, **q: dict(room=n, bild=[1, 960, 710], fokus_welt=(X[n], 0, .15), enter="", **G, **q)
S = [dict(room="start", bild=[1, 960, 960], tisch=True, vorn=1, fokus_welt=(0, 0, .3), enter="", **G, panda=[0, -.06, 0], panda_m=.44, traegt=dict(modul="beben", weg="fuss")), ob("karte", ab="die+0.06"),
     *[ob(n, ab=re.sub(r"\+.*", "", a) + f"+{float(a.split('+')[1]) + .20:.2f}") for n, (a, b) in zip(("hormus", "markt", "stopp", "dax", "juni", "preis"), WEGE)],
     dict(room="ende", bild=[1, 960, 960], tisch=True, vorn=1, ab="dann2-0.06", fokus_welt=(X["ende"], 0, TH + .05), enter="", **G, brett=(500, 1480, 1.06), ref="richtig", auf=.215, hubtisch=["dann2", -.05, .50, .62, .187, TH + .0045, X["ende"] - .62])]
M, NAH, VOR = (500, 1085, .70), (500, 1085, .88), (610, 1085, .70); plus = lambda w, d: (lambda m: f"{m[1]}{float(m[2] or 0) + d:+.2f}")(re.match(r"(\w+?)([+-][\d.]+)?$", w))
FAHRT = [("hoch+0.03", plus("usa+0.20", .14)), *[(plus(a, -.12), plus(b, .16)) for a, b in WEGE], (plus("möglich+0.38", -.08), plus("dann2+0.42", .18))]
FLUSS = [["am", *M, .1], *[q for a, b in WEGE for q in ([plus(a, -.08), *VOR, .5], [plus(b, -.24), *M, .62])], ["verkaufen+0.1", *NAH, .4], ["an2+0.1", *M, .4], ["ein2-0.1", *NAH, .5], ["diesmal+0.1", *M, .5]]
ton = lambda w, f, g=.045, p=0: [w, "blase", g, p, dict(f=f)]; licht = lambda w, g=.022, p=0: [w, "glanz", g, p]; tropf = lambda w, f, g=.022, p=0: [w, "tropfen", g, p, dict(f=f)]
KLANG = [ton("am+0.02", 620, .05), *[tropf(f"am+{.05 + .04 * i:.2f}", 820 - 70 * i, .024, -.4 + .16 * i) for i in range(6)], ton("börsenbeben+0.02", 430, .055), *[tropf(f"börsenbeben+{.05 + .05 * i:.2f}", 700 - 60 * i, .022, .4 - .16 * i) for i in range(5)], ton("börsenbeben+0.42", 400, .035, -.4), ton("börsenbeben+0.60", 380, .04, .4), ton("öl-0.03", 540, .05), ton("schießt", 700, .055), licht("n10", .024), ton("iran-0.1", 400, .05), *[tropf(f"greifen+{.65 + .22 * i:.2f}", 560 + 30 * i, .016) for i in range(6)],
         *[tropf(f"floss+{-.05 + .11 * i:.2f}", 620 + 50 * i, .02, .3) for i in range(5)], ton("fünftel", 560, .05, .3), ton("nasdaq", 460, .045, -.3), ton("nvidia", 420, .045), ton("bitcoin", 370, .05, .3), ton("stopp", 480, .05), *[tropf(f"verliert+{.45 * i:.2f}", 620 - 60 * i, .02, -.3 + .05 * i) for i in range(4)], ton("n12", 350, .05),
         *[tropf(f"und3+{.2 + .24 * i:.2f}", 480 + 45 * i, .018, -.1 + .05 * i) for i in range(9)], licht("drin", .028, .3), ton("juni", 500, .045, -.3), ton("spuk", 540, .045), ton("n22", 600, .05, .3), ton("n90-0.1", 430, .05, .3), ton("statt", 520, .04, -.3), ton("n100", 400, .055, .3), ton("tanke", 380, .05)]
if __name__ == "__main__":
    P = lambda n, i, z: [X[n] + i, -.03, z]
    E = baue("boerse", "Börsenbeben: Nachrichtenteil der Aufnahme, eine weiße Welt (film_boerse.py)", W, S, voice="/tmp/claude-0/boerse/stimme.wav", date="2. Januar 2027", boden={"start": -1},
             anker={"oel": dict(modul="beben", weg="schild"), "oel100": [X["ende"] + .084, -.088, TH + .085], **{f"m{i}": P("markt", -.165 + i * .165, .262 - p * .0435) for i, p in enumerate((1.9, 2.9, 5.0))}, **{f"n{i}": P("markt", -.165 + i * .165, .262) for i in range(3)},
                    "tief": P("dax", -.129, .272 - 11.8 * .019), "d0": P("dax", -.258, .272), **{f"j{i}": P("juni", -.17 + i * .17, p * .0030) for i, p in enumerate((77, 71.5, 67.1))}, **{f"k{i}": P("juni", -.17 + i * .17, 0) for i in range(3)}, "p90": P("preis", .10, .12), "p73": P("preis", -.12, .12), "isr": [X["karte"] - .165, -.02, .124], "usa": [X["karte"] + .150, -.02, .042], "l100": P("preis", -.20, .265)},
             fluss=FLUSS, cap_worte=2, cap_zeichen=15, cap_ab={"DIE USA": 4.32}, cap_bis={"möglich": 42.42, "MÖGLICH": 42.42}, klang=KLANG, bild_dauer=1.0, fps=60, mund=True, fahrt=FAHRT, stoss=[["am+0.03", .35], ["börsenbeben+0.02", .4], ["öl", .2], ["n5-0.02", .3]])
