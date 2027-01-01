"""Regie-Liste „0 € Gewinn, 527 € Steuer“ (Aktienverluste, Karlsruhe): python3 tools/regie_film_steuer.py → examples/steuer.json"""
import json
from film_cfg import baue, worte
ZAHL = {"0": "null", "500": "fünfhundert", "3": "drei", "3.000": "dreitausend", "527": "fünfhundertsiebenundzwanzig", "2027": "zweitausendsiebenundzwanzig", "ETFs": "E Te Effs"}
R = []
for w in json.load(open("/tmp/claude-0/d/w.json")):
    t = w["w"].strip()
    if t == "Gewinne." and R[-1]["w"].strip() == "Aktien": R[-1] = dict(R[-1], w="Aktiengewinne.", e=w["e"]); continue
    R.append(dict(w, w=t))
W = worte(R, {"Klink": "Klingt", "Verrückt": "verrückt", "gelbendes": "geltendes", "Gerecht": "gerecht", "Sperren": "Sperre", "Abzocke.": "Abzocke?"}, ZAHL)
NL = (0, -.83, .235, 90, 0); HK = (0, -.60, .47, 60, 0); f = lambda t, c, dy=0, dz=0, dx=0, dp=0, dg=0: [t, c[0] + dx, c[1] + dy, c[2] + dz, c[3] + dp, c[4] + dg]
G = dict(mass=.11, dist=.75, blende=.0018, fokus_welt=(0, 0, .15)); T = dict(mass=.05, dist=.42, blende=.0024, fokus_welt=(0, -.09, .01))
fern = lambda c, k, z=(0, -.10, .05): (*(a + (b - a) / k for a, b in zip(z, c)), *c[3:]); M, NAH = (500, 1085, .70), (500, 1085, .88)
S = [
    dict(room="hook", bild=[1, 900, 1180], tisch=True, vorn=1, **T, brett=(500, 1400, 1.08), ref=1.3, auf=.23, cam=[f(0, HK, .085, -.055), f(.42, HK, .078, -.050), f(1.3, HK), f("zahlst", HK, .01, -.005), f("euro2", HK, .045, -.03)]),
    dict(room="gesetz", bild=[1, 1100, 620], ab="klingt-0.05", enter="tief", mass=.09, dist=.75, blende=.0030, fokus_welt=(.05, -.12, .12), brett=(235, 1500, .95), ref="n3", auf=.27, cam=[f(0, fern((0, -.86, .35, 81, 0), .60)), f("recht", fern((.01, -.80, .33, 82, 0), .60)), f("n3", fern((0, -.80, .335, 81, 0), .60)), f("wissen+0.3", fern((.0, -.75, .33, 80, 0), .60))]),
    dict(room="verlust", bild=[.70, 1000, 730], ab="stell-0.05", enter="schwenk+", **G, brett=(262, 1765, .76), ref="n3000", cam=[f(0, NL, .02, .02, -.05), f("verlierst", NL), f("euro3", NL, .02, -.010, .008), f("aktien+0.4", NL, .03, -.012, .010)]),
    dict(room="null", bild=[.72, 1060, 735], ab="gleichzeitig-0.05", enter="hoch", **G, brett=(285, 1800, .58), ref="strich", cam=[f(0, NL, -.02, .02), f("n30002", NL, .02, .01, -.02), f("unterm", NL), f("verdient+0.4", NL, .05, -.01)]),
    dict(room="sperre", bild=[.72, 1060, 735], ab="doch-0.05", enter="schwenk-", **G, brett=(285, 1800, .58), ref="zählen", cam=[f(0, NL, .02, .01), f("moment", NL), f("zählen", NL, .05, -.02, .03), f("nur", NL), f("aktiengewinne+0.4", NL, .02)]),
    dict(room="bon", bild=[.66, 1120, 698], ab="also2-0.04", enter="tief", **G, brett=(766, 1284, .60), ref="n527", auf=0., cam=[f(0, NL, .01, -.01, .03), f("selbst", NL, .0, 0, -.01), f("rund", NL), f("n527", NL), f("euro5+0.4", NL, .06, -.02, .035)]),
    dict(room="gericht", bild=[.48, 965, 735], ab="aber2-0.04", enter="schwenk+", mass=.48, dist=3.2, blende=.005, fokus_welt=(0, 0, 1.3), brett=(215, 1790, .60), ref="diese2", cam=[f(0, (0, -3.62, 1.02, 91, 0)), f("bundesverfassungsgericht", (0, -3.55, 1.06, 90.5, 0)), f("diese2", (0, -3.5, 1.10, 90, 0)), f("verfassungswidrig+1.0", (.02, -3.38, 1.10, 90.2, 0))]),
    dict(room="fonds", bild=[.54, 1020, 735], ab="denn-0.05", enter="hoch", **G, brett=(540, 1815, .52), ref="diese3", cam=[f(0, NL, -.02), f("gibt", NL, .0, 0, .015), f("diese3", NL), f("gericht", NL, -.01, 0, -.01), f("grund+0.4", NL, .03)]),
    dict(room="kalender", bild=[.44, 1080, 760], ab="und4-0.05", enter="tief", mass=.15, dist=1.0, blende=.004, fokus_welt=(.06, 0, 1.5), brett=(185, 1790, .60), ref="gilt", cam=[f(0, (-.02, -1.12, 1.55, 90, 0)), f("gilt", (0, -1.05, 1.57, 90, 0)), f("ende", (.02, -.98, 1.58, 90, 0)), f("n2027+0.9", (.03, -.93, 1.585, 90, 0))]),
    dict(room="frei", bild=[1, 974, 1190], tisch=True, ab="bis2-0.05", enter="schwenk-", vorn=1, **T, brett=(500, 1400, 1.08), ref="besten", auf=.23, cam=[f(0, HK, -.03, .02), f("gesetz", HK), f("fällt", HK, .03, -.02), f("weg", HK, .01, -.005)]),
    dict(room="etf", bild=[.52, 1020, 765], ab="im2-0.05", enter="hoch", **G, brett=(540, 1815, .52), ref="fall2", cam=[f(0, NL, -.02), f("bald", NL), f("etfs+0.3", NL, .06, -.01, .03)]),
    dict(room="vortrag", bild=[.56, 1000, 690], ab="ja-0.05", enter="tief", **G, brett=(214, 1826, .49), ref="nicht2", cam=[f(0, NL, .06, -.02, -.05), f("sind", NL, .02, 0, -.02), f("weiter2", NL), f("aktiengewinnen", NL), f("kannst+0.3", NL, .02, 0, .01)]),
    dict(room="meinung", bild=[1, 955, 1190], tisch=True, ab="ich-0.05", enter="schwenk+", vorn=1, **T, brett=(500, 1400, 1.08), ref="meinung", auf=.23, cam=[f(0, HK, -.03, .02), f("meinung", HK), f("abzocke", HK, .045, -.03), f("abzocke+0.7", HK, .06, -.04)]),
]
FLUSS = [["du", *M, .1], ["diese-0.05", *NAH, .5], ["du2-0.05", *M, .5], ["aber2-0.05", *NAH, .5], ["das2-0.05", *M, .5], ["und4-0.05", *NAH, .5], ["die-0.05", *M, .5], ["ja-0.05", *NAH, .5], ["sie2-0.05", *M, .5]]
KLANG = [
    ["du+0.15", "riss", .075, 0, dict(d=.11, seed=3)], ["du+0.17", "blase", .075, 0, dict(f=540)], ["du+0.20", "flattern", .04, [-.3, .3], dict(d=.6, seed=4)], ["du+0.24", "led", .018, .3], ["zahlst+0.05", "krume", .035, [0, .6], dict(d=.8, n=40, seed=5)],
    ["klingt+0.18", "blase", .055, 0, dict(f=330)], ["recht-0.05", "blase", .055, .1, dict(f=520)], ["recht+0.0", "glanz", .022, .1], *[[f"diese+{.08 + .14 * i:.2f}", "blase", .045, -.2 + .2 * i, dict(f=440 + 70 * i)] for i in range(3)],
    *[[f"stell+{.05 + .16 * i:.2f}", "tropfen", .020, -.5 + .08 * i, dict(f=1250 - 62 * i)] for i in range(11)], ["n3000+0.34", "blase", .06, .4, dict(f=340)], ["n3000+0.36", "krume", .045, .3, dict(d=.6, n=50, seed=6)],
    ["gleichzeitig+0.12", "tropfen", .02, 0, dict(f=700)], ["bekommst-0.02", "blase", .05, .3, dict(f=360)], ["n30002+0.05", "blase", .055, -.3, dict(f=520)], ["nichts", "tropfen", .024, 0, dict(f=760)],
    ["moment-0.02", "blase", .045, 0, dict(f=440)], ["zählen-0.02", "krume", .085, .3, dict(d=1.0, n=110, seed=7)], ["zählen+0.0", "riss", .045, .3, dict(d=.25, seed=8)], ["nur+0.1", "blase", .045, -.3, dict(f=400)],
    ["also2+0.05", "blase", .05, .4, dict(f=360)], ["zahlst2+0.15", "blase", .045, -.5, dict(f=430)], ["freibetrag", "blase", .045, -.2, dict(f=490)], ["rund-0.1", "blase", .045, .1, dict(f=550)], ["n527", "blase", .055, .4, dict(f=400)], ["n527+0.1", "glanz", .018, .4],
    ["achtung-0.02", "krume", .085, 0, dict(d=.9, n=90, seed=9)], ["achtung", "blase", .06, 0, dict(f=320)], ["verfassungswidrig", "glanz", .028, 0],
    ["denn+0.12", "blase", .045, -.4, dict(f=430)], ["aktienfonds-0.02", "blase", .045, .4, dict(f=510)], ["nicht", "tropfen", .024, .4, dict(f=1100)],
    ["und4+0.14", "blase", .05, .2, dict(f=330)], ["der-0.02", "blase", .05, .2, dict(f=420)], *[[f"weiter+{.10 + .135 * i:.2f}", "flattern", .030, [.1, .5 if i % 2 else -.4], dict(d=.35, seed=20 + i)] for i in range(12)], ["n2027-0.1", "blase", .05, .2, dict(f=560)],
    ["neues", "flattern", .045, [-.5, .1], dict(d=.8, seed=33)], ["fällt-0.02", "riss", .06, 0, dict(d=.11, seed=34)], ["fällt", "blase", .065, 0, dict(f=560)], ["fällt+0.35", "glanz", .032, 0],
    ["im2+0.12", "blase", .04, -.3, dict(f=430)], ["auch", "flattern", .045, .4, dict(d=.6, seed=35)], ["etfs", "blase", .055, .4, dict(f=350)],
    ["deine-0.02", "blase", .045, -.4, dict(f=360)], ["sie2", "flattern", .024, [-.4, 0], dict(d=.6, seed=36)], ["vorgetragen", "tropfen", .024, 0, dict(f=900)], ["du4", "flattern", .024, [0, .4], dict(d=.6, seed=37)], ["aktiengewinnen+0.1", "tropfen", .024, .4, dict(f=1100)], ["verrechnen", "tropfen", .024, .4, dict(f=1300)], ["verrechnen+0.2", "glanz", .022, .4],
    ["hab-0.02", "blase", .045, -.4, dict(f=480)], ["dazu+0.05", "blase", .045, .4, dict(f=540)], ["gerecht", "blase", .05, -.4, dict(f=560)], ["abzocke", "blase", .055, .4, dict(f=440)]]
if __name__ == "__main__":
    E = baue("steuer", "0 € Gewinn, 527 € Steuer: Aufnahme des Nutzers ungeschnitten, weiße Bühne, echte 3D-Animation (film_steuer.py)", W, S, voice="/tmp/claude-0/story/steuer/stimme.wav", date="1. Januar 2027",
             boden={"x": 0}, anker=dict(marke=[.25, 0, .044], plus=[-.115, -.04, .193], minus=[.115, -.04, .187], b1=[-.24, -.036, 0], b2=[-.08, -.036, 0], b3=[.08, -.036, 0], b4=[.24, -.036, 0], h1=[-.124, -.01, .075], h2=[.124, -.01, .075], j26=[-.172, -.036, .06], j27=[0, -.036, .06], j28=[.172, -.036, .06], g27=[0, -.036, .29], g28=[.172, -.036, .34]),
             fluss=FLUSS, cap_worte=2, cap_zeichen=15, klang=KLANG, stoss=[[.17, .55], ["n3000+0.36", .5], ["achtung", 1.0], ["fällt", .5]], zoom=[540, 900, [["n527-0.2", 1.0, .2], ["n527+0.1", 1.03, .2], ["aber2-0.3", 1.0, .3]]])
