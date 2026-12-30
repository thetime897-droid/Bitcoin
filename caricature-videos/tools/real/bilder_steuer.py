"""Bildflächen fürs Steuer-Video (Aktienverluste): Abrechnung mit Stempel, Gesetzbuch, Kassenbon, Verfassungswand, Kalender, Schilder (alles selbst gezeichnet)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import numpy as np
B = "/tmp/claude-0/real/bild_steuer/"; os.makedirs(B, exist_ok=True); I = os.path.join(os.path.dirname(__file__), "../../remotion/public/fox/inter.otf"); S = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"; M = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"; F = lambda s, p=I: ImageFont.truetype(p, s)


def schild(name, t, c="#FFFFFF", f="#15181E", w=900, h=300, s=150, rand=None):
    im = Image.new("RGB", (w, h), c); d = ImageDraw.Draw(im); L = t.split("\n"); d.rounded_rectangle((12, 12, w - 12, h - 12), 26, outline=rand or f, width=9); [d.text((w / 2, h / 2 + (i - (len(L) - 1) / 2) * s * 1.12), z, font=F(s), fill=f, anchor="mm") for i, z in enumerate(L)]; im.save(B + name + ".png")


def abrechnung():
    im = Image.new("RGB", (2000, 1500), "#F7F5F0"); d = ImageDraw.Draw(im); K = "#1B1D22"; d.text((120, 130), "Beispiel, ledig, ohne Kirchensteuer", font=F(58), fill="#6B707A", anchor="lm"); d.text((120, 370), "Gewinn", font=F(260), fill=K, anchor="lm"); d.text((1880, 370), "0 €", font=F(330), fill=K, anchor="rm"); d.line((120, 570, 1880, 570), fill=K, width=12); q = np.random.default_rng(4)
    im.save(B + "abrechnung_leer.png"); st = Image.new("L", (1560, 700), 0); e = ImageDraw.Draw(st); e.rounded_rectangle((18, 18, 1542, 682), 64, outline=255, width=34); e.text((780, 185), "STEUER", font=F(190), fill=255, anchor="mm"); e.text((780, 450), "527 €", font=F(370), fill=255, anchor="mm"); g = np.asarray(st).astype("f4"); n = np.asarray(Image.fromarray((q.random((175, 390)) * 255).astype("u1")).resize((1560, 700), Image.BICUBIC).filter(ImageFilter.GaussianBlur(3))).astype("f4"); g *= np.clip((n - 62) / 40, .25, 1); st = Image.fromarray(g.astype("u1")).rotate(4, expand=True, resample=Image.BICUBIC); im.paste(Image.new("RGB", st.size, "#C4161C"), (205, 660), st); im.save(B + "abrechnung.png")


def buch():
    im = Image.new("RGB", (1400, 1000), "#7A1620"); d = ImageDraw.Draw(im); G = "#E3C27A"; d.rounded_rectangle((50, 50, 1350, 950), 20, outline=G, width=10); d.text((700, 250), "Einkommensteuergesetz", font=F(104, S), fill=G, anchor="mm"); d.text((700, 560), "§ 20", font=F(330, S), fill=G, anchor="mm"); d.text((700, 820), "Verluste aus Aktien", font=F(84, S), fill=G, anchor="mm"); im.save(B + "buch.png")
    im = Image.new("RGB", (1400, 260), "#7A1620"); d = ImageDraw.Draw(im); d.text((700, 130), "Einkommensteuergesetz", font=F(118, S), fill=G, anchor="mm"); [d.rectangle((x, 0, x + 12, 260), fill=G) for x in (40, 1348)]; im.save(B + "ruecken.png")


def bon():
    im = Image.new("RGB", (900, 1500), "#FAF8F2"); d = ImageDraw.Draw(im); K = "#23252B"; z = lambda y, a, b, s=62, c=K: (d.text((60, y), a, font=F(s, M), fill=c, anchor="lm"), d.text((840, y), b, font=F(s, M), fill=c, anchor="rm")); st = lambda y: d.text((450, y), "-" * 21, font=F(62, M), fill=K, anchor="mm")
    d.text((450, 110), "BEISPIELRECHNUNG", font=F(74, M), fill=K, anchor="mm"); st(190); z(290, "Zinsen und", "", 56); z(365, "Dividenden", "3.000,00 €", 56); z(480, "Freibetrag", "-1.000,00 €", 56); st(570); z(660, "Zu versteuern", "2.000,00 €", 56); z(780, "x 26,375 %", "", 62); d.text((60, 850), "(Steuer und Soli)", font=F(46, M), fill="#5C606A", anchor="lm"); st(930); d.text((60, 1040), "STEUER", font=F(104, M), fill="#C4161C", anchor="lm"); d.text((840, 1190), "527,50 €", font=F(168, M), fill="#C4161C", anchor="rm"); st(1310); d.text((450, 1390), "Aktienverlust: zählt nicht", font=F(50, M), fill=K, anchor="mm"); im.save(B + "bon.png")


def wand():
    """Gravur als Höhenbild: Artikel 3 Absatz 1 Grundgesetz (Wortlaut)"""
    im = Image.new("L", (2048, 1400), 255); d = ImageDraw.Draw(im); d.text((1024, 220), "Artikel 3", font=F(200, S), fill=0, anchor="mm"); d.line((760, 375, 1288, 375), fill=0, width=12)
    for i, t in enumerate(("Alle Menschen", "sind vor dem", "Gesetz gleich.")): d.text((1024, 560 + i * 245), t, font=F(238, S), fill=0, anchor="mm")
    d.text((1024, 1300), "Grundgesetz", font=F(96, S), fill=0, anchor="mm"); im.save(B + "wand_maske.png"); im.filter(ImageFilter.GaussianBlur(5)).save(B + "wand.png")


def kalender():
    im = Image.new("RGB", (1200, 1500), "#FAF8F3"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1200, 330), fill="#B51E28"); d.text((600, 175), "Dezember", font=F(190), fill="#FFFFFF", anchor="mm"); d.text((600, 800), "31", font=F(760), fill="#17191E", anchor="mm"); d.text((600, 1310), "2027", font=F(260), fill="#B51E28", anchor="mm"); im.save(B + "kalender.png")


abrechnung(); buch(); bon(); wand(); kalender()
R, G, BL = "#C4161C", "#15713A", "#1F5FD0"
schild("aktien", "Aktien", BL, "#FFFFFF", s=190); schild("fonds", "Aktienfonds", BL, "#FFFFFF", s=145); schild("minus", "Aktien\n−3.000 €", "#FFFFFF", R, 900, 560, 185); schild("plus", "Zinsen, Dividenden\n+3.000 €", "#FFFFFF", G, 900, 560, 185) if False else None
im = Image.new("RGB", (900, 560), "#FFFFFF"); d = ImageDraw.Draw(im); d.rounded_rectangle((12, 12, 888, 548), 26, outline=G, width=9); d.text((450, 165), "Zinsen, Dividenden", font=F(88), fill=G, anchor="mm"); d.text((450, 360), "+3.000 €", font=F(185), fill=G, anchor="mm"); im.save(B + "plus.png")
schild("etf", "ETFs", BL, "#FFFFFF", s=190); schild("null", "0 €", "#15181E", "#FFFFFF", 700, 400, 270); schild("verlust", "Verlust\n3.000 €", "#FFFFFF", R, 900, 560, 185); [schild(f"j{j}", str(j), "#15181E", "#FFFFFF", 700, 260, 180) for j in (2026, 2027, 2028)]; schild("gerecht", "Gerecht", G, "#FFFFFF", s=180); schild("abzocke", "Abzocke", R, "#FFFFFF", s=170)
