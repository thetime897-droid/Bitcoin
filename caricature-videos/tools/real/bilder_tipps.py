"""Bildflächen für „5 Geldtipps für 2027“: App-Schritte, Freistellungsauftrag, Kalenderblatt (alles selbst gezeichnet, kein echter Anbieter)"""
import os
from PIL import Image, ImageDraw, ImageFont
B = "/tmp/claude-0/real/bild_tipps/"; os.makedirs(B, exist_ok=True); I = os.path.join(os.path.dirname(__file__), "../../remotion/public/fox/inter.otf")
def F(s):
    f = ImageFont.truetype(I, s)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    return f
K, GR, G, BL = "#12151B", "#7A8291", "#0C8A4C", "#1F5FD0"


def handy(name, kopf, zeilen, knopf, farbe=BL, schalter=None, schritt=0):
    """eine große Sache je Bildschirm, damit man sie auch klein lesen kann (eigene Gestaltung, kein echter Anbieter)"""
    w, h = 1000, 2114; im = Image.new("RGB", (w, h), "#FFFFFF"); d = ImageDraw.Draw(im); m = lambda y, t, s, c=K: d.text((500, y), t, font=F(s), fill=c, anchor="mm"); m(330, kopf, 120, GR)
    if schalter is not None: d.rounded_rectangle((150, 850, 850, 1200), 175, fill=G if schalter else "#C9CFD9"); x = 675 if schalter else 325; d.ellipse((x - 140, 885, x + 140, 1165), fill="#FFFFFF"); m(1390, "AN" if schalter else "AUS", 300, G if schalter else GR)
    for i, z in enumerate(zeilen): m((600 if schalter is not None else 980) + (i - (len(zeilen) - 1) / 2) * 230, z, min(210, int(1480 / len(z))))
    if schritt: [d.rounded_rectangle((110 + i * 200, 470, 290 + i * 200, 510), 20, fill=G if i < schritt else "#DDE1E8") for i in range(4)]
    if schritt == 4: d.ellipse((270, 1200, 730, 1660), fill=G); d.line(((380, 1440), (470, 1530), (625, 1330)), fill="#FFFFFF", width=62, joint="curve")
    d.rounded_rectangle((70, 1700, 930, 1970), 80, fill=farbe); d.text((500, 1835), knopf, font=F(150), fill="#FFFFFF", anchor="mm"); im.save(B + name + ".png")


def etf(name, wort, kosten, farbe, hell):
    """Steckbrief eines Beispiel-ETFs (kein echter Anbieter): beide zeigen denselben Kurs, nur die Kosten sind anders"""
    w, h = 850, 1075; im = Image.new("RGB", (w, h), "#FFFFFF"); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 300), fill=farbe); d.text((w / 2, 155), wort, font=F(150 if len(wort) < 11 else 118), fill="#FFFFFF", anchor="mm"); P = [(70 + i * 79, 560 - i * 17 - 26 * ((i * 5) % 4 - 1.5)) for i in range(10)]
    d.polygon(P + [(P[-1][0], 620), (P[0][0], 620)], fill=hell); d.line(P, fill=farbe, width=16, joint="curve"); d.text((w / 2, 705), "Kosten im Jahr", font=F(84), fill=GR, anchor="mm"); d.rounded_rectangle((50, 775, w - 50, 1030), 60, fill=farbe); kosten and d.text((w / 2, 900), kosten, font=F(215), fill="#FFFFFF", anchor="mm"); im.save(B + name + ".png")


def reihe(name, nr, wort, feld="#FFFFFF", tinte=K, marke=BL, mz="#FFFFFF"):
    """eine Zeile der Übersichtstafel: Nummer links, Thema rechts"""
    w, h = 1590, 200; im = Image.new("RGB", (w, h), feld); d = ImageDraw.Draw(im); d.rectangle((0, 0, 200, h), fill=marke); d.text((100, 102), str(nr), font=F(138), fill=mz, anchor="mm"); d.text((250, 102), wort, font=F(112), fill=tinte, anchor="lm"); im.save(B + name + ".png")


def auftrag():
    w, h = 1400, 1900; im = Image.new("RGB", (w, h), "#FCFBF8"); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 40), fill=G); d.text((110, 220), "Freistellungs-", font=F(165), fill=K, anchor="lm"); d.text((110, 400), "auftrag", font=F(165), fill=K, anchor="lm")
    for i, b in enumerate((1180, 1040, 1120)): d.rounded_rectangle((110, 560 + i * 105, 110 + b, 596 + i * 105), 18, fill="#DDE1E8")
    d.text((110, 1010), "Steuerfrei im Jahr", font=F(92), fill=GR, anchor="lm"); d.rounded_rectangle((90, 1090, w - 90, 1480), 60, fill=G); d.text((w / 2, 1285), "1.000 €", font=F(300), fill="#FFFFFF", anchor="mm"); d.line((110, 1740, 700, 1740), fill="#AEB5C1", width=8)
    d.line([(150 + i * 26, 1690 - 46 * ((i * 7) % 5 - 2) / 2) for i in range(18)], fill="#26336B", width=11, joint="curve"); im.save(B + "auftrag.png")


def kalender():
    im = Image.new("RGB", (1200, 1400), "#FAF8F3"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1200, 330), fill="#B51E28"); d.text((600, 172), "Januar", font=F(210), fill="#FFFFFF", anchor="mm"); d.text((600, 830), "4", font=F(900), fill="#17191E", anchor="mm"); im.save(B + "kal4.png")


handy("z_aus", "Konto", ["Zinsen"], "0 €", GR, False); handy("z_an", "Konto", ["Zinsen"], "+250 €", G, True)
for i, (z, k, f) in enumerate(((["Bank-", "App"], "Öffnen", BL), (["Steuern"], "Weiter", BL), (["Freistel-", "lungs-", "auftrag"], "Weiter", BL), (["1.000 €"], "Fertig", G)), 1): handy(f"s{i}", f"Schritt {i}", z, k, f, schritt=i)
for n, z in ((5, "Kosten killen"), (4, "Zinsen einschalten"), (3, "Sparplan laufen lassen"), (2, "Altersvorsorgedepot"), (1, "Der wichtigste")): reihe(f"r{n}", n, z)
reihe("r5b", 5, "Kosten killen", BL, "#FFFFFF", "#17499F"); reihe("r1b", 1, "bis zu 264 € sparen", G, "#FFFFFF", "#086339"); auftrag(); kalender(); etf("teuer0", "Teurer ETF", "? %", "#C4161C", "#F7DDDF"); etf("teuer", "Teurer ETF", "1,5 %", "#C4161C", "#F7DDDF"); etf("billig", "Günstiger ETF", "0,2 %", G, "#DDF1E6")
