"""Regie-Liste „Die Millionen-Wette“ (Indexfonds gegen Hedgefonds): python3 tools/regie_film_wette.py → examples/wette.json"""
import json
from film_cfg import baue, worte
ZAHL = {"2007": "zweitausendsieben", "2008": "zweitausendacht", "10": "zehn", "5": "fünf", "200": "zweihundert", "36 %": "sechsunddreißig Prozent", "126 %": "einhundertsechsundzwanzig Prozent", "10.000": "zehntausend", "13.600": "dreizehntausendsechshundert", "22.600": "zweiundzwanzigtausendsechshundert", "$": "Dollar", "1": "eins", "ETF": "E Te Eff"}
W = worte(json.load(open("/tmp/claude-0/e/w.json")), {"Buffets": "Buffetts", "126%.": "126 %.", "gebühren.": "Gebühren.", "$.": "$.", "den": "den"}, ZAHL)
for i, w in enumerate(W):
    if w["w"] == "den" and W[i - 1]["w"] == "du" and W[i + 1]["w"] == "Geld": w["w"] = "dein"
    if w["w"] == "Kosten": w["w"] = "Kosten,"
NL = (0, -.83, .235, 90, 0); HK = (0, -.50, .40, 60, 0); f = lambda t, c, dy=0, dz=0, dx=0, dp=0, dg=0: [t, c[0] + dx, c[1] + dy, c[2] + dz, c[3] + dp, c[4] + dg]
G = dict(mass=.11, dist=.75, blende=.0018, fokus_welt=(0, -.02, .15))
S = [
    dict(room="hook", bild=[1, 970, 1100], tisch=True, vorn=.8, mass=.05, dist=.42, blende=.0022, fokus_welt=(0, -.09, .01), brett=(500, 1424, 1.12), ref=1.25, auf=.23, cam=[f(0, HK, .125, -.075), f(.42, HK, .115, -.070), f(1.25, HK), f("irgendjemandem", HK, .03, -.02), f("gibst", HK, .055, -.035, 0, .3)]),
    dict(room="wall", bild=[1, 1290, 960], ab="warren-0.10", enter="hoch", mass=.10, dist=.55, blende=.0012, fokus_welt=(.07, -.15, .10), cam=[f(0, (.03, -.66, .115, 90, 0)), f("forderte", (.02, -.67, .110, 90.3, 0)), f("die", (0, -.70, .104, 91, 0)), f("wall", (0, -.75, .098, 92.6, 0)), f("heraus+0.35", (0, -.735, .088, 93.6, 0))]),
    dict(room="einfach", bild=[.62, 780, 545], ab="seine-0.06", enter="hoch", **G, cam=[f(0, NL, -.06, .03), f("stinknormaler", NL, .02, 0, -.012), f("schlägt", NL), f("hedgefonds+0.3", NL, .02, 0, .012), f("und", NL, .06, -.012)]),
    dict(room="gilt", bild=[1, 1050, 490], ab="und-0.02", enter="schwenk+", mass=.05, dist=.42, blende=.0030, fokus_welt=(.06, -.115, .005), cam=[f(0, (-.03, -.47, .43, 57, 0)), f("street2", (0, -.44, .41, 57, 0)), f("nimmt", (.035, -.40, .335, 56, 0)), f("er-0.05", (.045, -.385, .315, 56, 0))]),
    dict(room="fuenf", bild=[.95, 930, 520], ab="er-0.04", enter="tief", **G, cam=[f(0, NL, -.02, -.02), f("dahinter", NL, -.07, -.01), f("hedgefonds2+0.4", NL, -.09, 0)]),
    dict(room="crash", bild=[.78, 480, 500, 1080, 1080], rand=22.30, ab="runde-0.05", enter="schwenk-", mass=.11, dist=.65, blende=.0018, fokus_welt=(0, -.02, .15), cam=[f(0, (0, -.90, .20, 91, 0)), f("börse", (0, -.89, .185, 92, 0)), f("kracht+0.05", (0, -.885, .178, 92.3, 0)), f("und2", (0, -.865, .180, 92, 0)), f("hinten", (0, -.865, .195, 91.4, 0)), f("alle", (0, -.88, .21, 90.8, 0))]),
    dict(room="runde1", bild=[.62, 610, 565], ab="alle-0.02", enter="hoch", **G, cam=[f(0, NL, -.03, .02), f("besser", NL), f("nach2", NL, .03, 0)]),
    dict(room="kurse", bild=[.70, 620, 518], ab="nach2-0.02", enter="schwenk+", **G, cam=[f(0, NL, -.02, -.05, -.05), f("fest", NL, -.05, -.03, -.02), f("n36", NL, -.08, -.02, .012), f("buffetts", NL, -.09, -.01, .008), f("n126", NL, -.12, 0, .008), f("heißt", NL, -.10, .01, .012)]),
    dict(room="geld", bild=[.52, 690, 575], ab="heißt-0.06", enter="tief", **G, cam=[f(0, NL, .10, -.06), f("wurden", NL, .08, -.055), f("n13600", NL, .04, -.02, -.02), f("beim", NL, .01, -.01, 0), f("n22600", NL), f("ein3", NL, .03, .01, .01)]),
    dict(room="gebuehr", bild=[.52, 680, 555], ab="ein3-0.04", enter="schwenk-", **G, cam=[f(0, NL, -.03, 0, -.015), f("zahlst", NL), f("läuft", NL, .015, .004, .010)]),
    dict(room="vorsicht", bild=[.6, 690, 520], ab="aber2-0.02", enter="hoch", **G, cam=[f(0, NL, .10, .02, -.05), f("kann", NL, .02, 0, -.01), f("abstürzen+0.4", NL, .07, -.03, -.035), f("gezeigt+0.3", NL)]),
    dict(room="zukunft", bild=[.57, 540, 520], ab="und3-0.04", enter="schwenk+", **G, cam=[f(0, NL, .03, 0, -.03), f("sind2", NL), f("also", NL, -.03, .01, .008)]),
    dict(room="wem", bild=[1, 1010, 1110], tisch=True, ab="also-0.04", enter="tief", vorn=.8, vorn_ab=1.04, mass=.06, dist=.55, blende=.0026, fokus_welt=(0, -.12, .05), brett=(500, 1325, .98), ref="geld2", auf=.24, cam=[f(0, (0, -.68, .38, 67, 0)), f("dein2", (0, -.62, .36, 68, 0)), f("etf+0.5", (0, -.565, .335, 68, 0))]),
]
M, NAH = (500, 1085, .70), (500, 1085, .88)                                # Panda: Grundplatz in der Mitte, bei Sätzen an den Zuschauer groß nach vorn (Kopf bleibt auf derselben Höhe)
FLUSS = [["diese", *M, .1], ["seine", *NAH, .5], ["ein+0.1", *M, .5], ["aber-0.05", *NAH, .5], ["nach2-0.1", *M, .5], ["heißt-0.05", *NAH, .5], ["aus-0.05", *M, .5], ["ein3-0.05", *NAH, .5], ["die6-0.1", *M, .5], ["aber2-0.05", *NAH, .5], ["auch2-0.1", *M, .5], ["kein-0.1", *NAH, .5], ["also", *M, .5]]
KLANG = [
    ["diese+0.15", "riss", .075, 0, dict(d=.12, seed=3)], ["diese+0.17", "blase", .07, 0, dict(f=520)], ["diese+0.18", "flattern", .06, [-.5, .5], dict(d=1.3, seed=4)], ["dein-0.05", "flattern", .03, [-.4, .1], dict(d=.6, seed=6)],
    ["buffett+0.08", "blase", .06, .2, dict(f=470)], *[[z, "krume", g, p, dict(d=.42, n=46, seed=10 + i)] for i, (z, g, p) in enumerate((("forderte+0.2", .030, -.2), ("n2007+0.05", .030, .2), ("die-0.1", .045, -.4), ("gesamte", .055, .3), ("gesamte+0.35", .060, -.4), ("wall", .065, 0), ("street+0.08", .060, .3)))], ["street+0.10", "glanz", .030],
    *[[f"ansage+{.10 + .115 * i:.2f}", "tropfen", .016, (-.4 if i % 2 else -.2), dict(f=1100 + 60 * i)] for i in range(11)], ["schlägt", "blase", .055, -.3, dict(f=560)], ["teuren+0.12", "blase", .06, .3, dict(f=390)], ["nach", "flattern", .035, [.1, .5], dict(d=.9, seed=8)],
    ["ein2-0.02", "riss", .028, .3, dict(d=.7, seed=12)], ["an+0.2", "blase", .05, .2, dict(f=560)],
    *[[f"wählte+{.08 + .11 * i:.2f}", "blase", .045, -.5 + .25 * i, dict(f=400 + 35 * i)] for i in range(5)], *[[f"dahinter+{.2 + .15 * i:.2f}", "tropfen", .017, (-.5, .1, .5, -.2, .3)[i % 5], dict(f=1000 + 70 * i)] for i in range(12)],
    *[[f"runde+{.0 + .17 * i:.2f}", "blase", .040, -.2 + .12 * i, dict(f=420 + 45 * i)] for i in range(6)], ["kracht-0.24", "whoosh", .09, 0, dict(d=.42, lo=420, hi=5200, peak=.8, seed=9)], ["kracht+0.03", "krume", .15, 0, dict(d=1.0, n=150, seed=31)], ["kracht+0.05", "riss", .08, .1, dict(d=.3, seed=32)], ["zusammen+0.2", "krume", .10, [-.4, .4], dict(d=1.5, n=170, seed=33)],
    ["alle+0.02", "blase", .05, -.4, dict(f=330)], *[[f"n52+{.02 + .13 * i:.2f}", "blase", .036, -.1 + .12 * i, dict(f=430)] for i in range(5)], ["n36", "blase", .055, .3, dict(f=480)], *[[f"langweiliger+{.15 * i:.2f}", "tropfen", .020, -.4 + .09 * i, dict(f=900 + 95 * i)] for i in range(10)], ["n126+0.25", "glanz", .030, .3],
    ["heißt+0.33", "blase", .05, -.3, dict(f=430)], ["wurden+0.1", "flattern", .040, -.3, dict(d=1.4, seed=14)], ["n13600+0.5", "blase", .05, -.3, dict(f=470)], ["beim+0.12", "blase", .05, .3, dict(f=430)], ["indexfonds3+0.25", "flattern", .050, .3, dict(d=2.0, seed=15)], ["n22600+0.7", "glanz", .030, .3],
    ["ein3+0.4", "blase", .05, .3, dict(f=380)], *[[f"die6+{.74 + .27 * i:.2f}", "tropfen", .018, .3, dict(f=1250 - 40 * i)] for i in range(10)], ["die6", "flattern", .034, [-.3, .3], dict(d=2.9, seed=16)],
    ["aber2+0.2", "blase", .045, -.3, dict(f=460)], ["abstürzen", "krume", .075, -.3, dict(d=.5, n=60, seed=17)], ["abstürzen+0.06", "blase", .055, -.3, dict(f=340)], *[[f"gezeigt+{-.1 + .14 * i:.2f}", "tropfen", .020, .1 + .2 * i, dict(f=1000 + 120 * i)] for i in range(3)], *[[f"sind2+{.05 + .2 * i:.2f}", "tropfen", .018, .2 + .08 * i, dict(f=1300 - 60 * i)] for i in range(5)],
    ["also+0.02", "blase", .045, -.3, dict(f=400)], ["also+0.18", "blase", .045, .3, dict(f=480)], ["dein2-0.02", "blase", .05, 0, dict(f=440)], ["profis2+0.3", "blase", .04, -.4, dict(f=400)], ["einfachen+0.3", "blase", .045, .4, dict(f=520)]]
if __name__ == "__main__":
    E = baue("wette", "Die Millionen-Wette: Aufnahme des Nutzers ungeschnitten, weiße Bühne, echte 3D-Animation (film_wette.py)", W, S, voice="/tmp/claude-0/story/wette/stimme.wav", date="30. Dezember 2026",
             boden={"x": 0}, anker=dict(sockelL=[-.132, -.085, 0], sockelR=[.132, -.085, 0], rot=[.105, -.034, .30], unten1=[-.205, -.035, .0908], oben1=[-.205, -.035, .374], oben5=[.077, -.028, .374], unten5=[.077, -.028, .1904], gold=[.2003, -.032, .184], blau=[.1775, -.015, .354], j08=[-.232, 0, .0033], j17=[.1775, 0, .0033],
                                        stL=[-.128, -.02, .204], stR=[.128, -.02, .339], v37=[-.165, -.036, .215], v08=[-.165, 0, -.012], frage=[.222, 0, .262], z08=[-.255, 0, .012], z17=[.0195, 0, .012]),
             fluss=FLUSS, cap_worte=2, cap_zeichen=15, klang=KLANG, stoss=[[.17, .55], ["street+0.05", .25], ["kracht+0.03", 1.5]], zoom=[540, 900, [["n2007", 1.03, .2], ["die-0.1", 1.0, .4], ["n126", 1.03, .2], ["heißt-0.2", 1.0, .4]]])
    print(sorted(E))
