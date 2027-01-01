"""Regie-Liste „5 Geldtipps für 2027“: eine einzige große Welt, die Kamera fährt von Ort zu Ort: python3 tools/regie_film_tipps.py → examples/tipps.json"""
import json, re
from film_cfg import baue, worte
ZAHL = {"5": "fünf", "4": "vier", "3": "drei", "2": "zwei", "2027": "zweitausendsiebenundzwanzig", "264": "zweihundertvierundsechzig", "1,5": "eins Komma fünf", "0,2 %": "null Komma zwei Prozent", "30": "dreißig", "48.000": "achtundvierzigtausend", "10.000": "zehntausend", "2,5 %": "zwei Komma fünf Prozent", "250": "zweihundertfünfzig", "150": "hundertfünfzig", "540": "fünfhundertvierzig", "65": "fünfundsechzig", "1.000": "tausend", "2.000": "zweitausend", "ETFs": "E Te Effs"}
R = []
for w in json.load(open("/tmp/claude-0/e/w.json")):
    t = w["w"].strip()
    if re.match(r"^[.,]\d", t): R[-1] = dict(R[-1], w=R[-1]["w"] + t, e=w["e"]); continue
    if t in ("Kostenkillen", "Nichtzum."): a, b = {"Kostenkillen": ("Kosten", "killen."), "Nichtzum.": ("Nichtstun.", None)}[t]; m = round((w["s"] + w["e"]) / 2, 2); R += [dict(w=a, s=w["s"], e=m if b else w["e"])] + ([dict(w=b, s=m, e=w["e"])] if b else []); continue
    R.append(dict(w, w=t))
for a, b in zip(R, R[1:]):
    if a["w"] == "Altersvorsorge" and b["w"] == "depur": a["w"] = "Altersvorsorge-"; b["w"] = "Depot"
    if a["w"] == "der" and b["w"] == "Start": b["w"] = "Staat"
    if a["w"] == "du" and b["w"] == "nun": b["w"] = "nur"
    if a["w"] == "und" and b["w"] == "machst": b["w"] = "mach’s"
    if a["w"] == "am" and b["w"] == "4.": b["w"] = "vierten"
W = worte(R, {"ihr": "dir", "steuern.": "Steuern.", "standen": "statt", "Anteil.": "Anteile.", "vierten": "4."}, {**ZAHL, "4.": "vierten"})
X = dict(start=0, t5=1.55, t4=2.85, t3=4.15, t2=5.45, t1=6.75, app=7.85, ende=9.05); TH = .40
def ort(n, dy=0, dz=0, dx=0): return (X[n] + .030 + dx, -1.05 + dy, .160 + dz, 90, 0)
TI, TE = (0, -.50, TH + .150, 88, 0), (X["ende"] - .02, -.58, TH + .165, 88, 0); flug, flug2 = (-.10, -1.50, .78, 74, -54), (.02, -1.42, .75, 74, -63)
k = lambda t, c, dy=0, dz=0, dx=0: [t, c[0] + dx, c[1] + dy, c[2] + dz, *c[3:]]
halt = lambda n, a, *m, e: [k(a, ort(n, -.02)), *[k(t, ort(n, d)) for t, d in m], k(e, ort(n))]
CAM = [k("diese", TI, .05), k("geldtipps", TI), k("n2027+0.9", TI, -.03), k("letzte+0.2", flug), k("n264+0.3", flug2), k("euro+0.05", flug2, .02),
       *halt("t5", "n52+0.1", ("gebühren", .0), ("n48000", .10), e="euro2+0.15"), *halt("t4", "n4+0.15", ("aktivieren", .08), ("bekommst", .0), ("n250", .10), e="nichtstun+0.35"), *halt("t3", "n3+0.15", ("keine", .0), ("automatisch", .10), e="anteile+0.1"),
       *halt("t2", "n2+0.15", ("n150", .0), ("n540", .10), ("haken", .0), e="n65+0.5"), *halt("t1", "wichtigste", ("freistellungsauftrag", .08), ("ohne2", .0), ("steuerfrei", .08), e="euro10+0.1"), *halt("app", "app+0.05", ("freistellungsauftrag2", .10), e="fertig+0.15"), k("direkt+0.25", TE), k("am", TE), k("etfs2+0.5", TE, .025)]
G = dict(mass=.11, dist=.75, blende=.0022, cam=CAM); ob = lambda n, **q: dict(room=n, bild=[1, 960, 710], fokus_welt=(X[n], 0, .15), enter="", **G, **q)
S = [dict(room="start", bild=[1, 960, 960], tisch=True, vorn=1, fokus_welt=(0, 0, TH + .05), enter="", **G, brett=(500, 1480, 1.06), ref="du", auf=.215),
     dict(room="flug", bild=[1, 960, 800], ab="und+0.05", fokus_welt=(1.6, .1, .2), enter="", **G),
     ob("t5", ab="tipp-0.15"), ob("t4", ab="tipp2-0.12"), ob("t3", ab="tipp3-0.12"), ob("t2", ab="tipp4-0.12"), ob("t1", ab="und5-0.02"), ob("app", ab="und6-0.02"),
     dict(room="ende", bild=[1, 960, 960], tisch=True, vorn=1, ab="direkt-0.25", fokus_welt=(X["ende"], 0, TH + .05), enter="", **G, brett=(500, 1480, 1.06), ref="am", auf=.215)]
M, NAH = (500, 1085, .70), (500, 1085, .88)
FLUSS = [["diese", *M, .1], ["tipp", *M, .5], ["sonst-0.1", *NAH, .5], ["bei2-0.1", *M, .5], ["das2-0.1", *NAH, .5], ["sparplan-0.1", *M, .5], ["haken-0.1", *NAH, .5], ["geld", *M, .5], ["und5-0.05", *NAH, .5], ["dein", *M, .5]]
if __name__ == "__main__":
    E = baue("tipps", "5 Geldtipps für 2027: Aufnahme des Nutzers ungeschnitten, eine weiße Welt, Kamera fährt von Ort zu Ort (film_tipps.py)", W, S, voice="/tmp/claude-0/story/tipps/stimme.wav", date="1. Januar 2027", boden={"x": 0},
             anker={"c15": [X["t5"] - .12, 0, .115], "c02": [X["t5"] + .12, 0, .018], **{f"j{i}": [X["t5"] - .215 + i * .086, 0, 0] for i in range(6)}, **{f"p{i}": [X["t3"] - .233 + i * .138, 0, p * .0022] for i, p in enumerate((100, 67, 50, 40))}, **{f"a{i}": [X["t3"] - .180 + i * .138, 0, n * .049] for i, n in enumerate((2, 3, 4, 5))},
                    "e2": [X["t2"] - .02, -.05, .10], "z2": [X["t2"] - .02, -.05, .24], "u1": [X["t1"] - .17, 0, 0], "w1": [X["t1"] + .17, 0, 0]},
             fluss=FLUSS, cap_worte=2, cap_zeichen=15, klang=[], stoss=[["diese+0.16", .5], ["n42-0.02", .4]])
