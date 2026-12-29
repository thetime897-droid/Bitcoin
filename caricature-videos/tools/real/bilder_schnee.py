"""Bildflächen fürs Schnee-Video: Schneepegel, Zeitung, Thermometer, Glätteschild (alles selbst gezeichnet, keine Marken)"""
from PIL import Image, ImageDraw, ImageFont
import math, os
import numpy as np
B = "/tmp/claude-0/real/bild_schnee/"; os.makedirs(B, exist_ok=True); I = os.path.join(os.path.dirname(__file__), "../../remotion/public/fox/inter.otf"); S = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"; F = lambda p, s: ImageFont.truetype(p, s)


def pegel():                                                                          # 1,40 m hoch, 0,14 m breit: 20 Punkte je cm
    im = Image.new("RGB", (280, 2800), "#F2C21B"); d = ImageDraw.Draw(im)
    for c in range(0, 141):
        y = 2800 - c * 20; l = 150 if c % 10 == 0 else 95 if c % 5 == 0 else 55; d.rectangle((0, y - 2, l, y + 2), fill="#15161A")
        if c % 10 == 0 and c: d.text((270, y - 14 if c < 140 else 104), str(c), font=F(I, 118 if c < 100 else 92), fill="#C4161C" if c == 30 else "#15161A", anchor="rs")
    im.save(B + "pegel.png")


def pegel_gross():                                                                    # breite Latte mit großen Zahlen: im Film auch von weitem lesbar (1,40 × 0,24 m)
    im = Image.new("RGB", (480, 2800), "#F2C21B"); d = ImageDraw.Draw(im)
    for c in range(0, 141, 2):
        y = 2800 - c * 20; l = 200 if c % 10 == 0 else 80; d.rectangle((0, y - (5 if c % 10 == 0 else 3), l, y + (5 if c % 10 == 0 else 3)), fill="#15161A")
        if c % 10 == 0 and 0 < c < 140: d.text((466, y + 62), str(c), font=F(I, 168 if c < 100 else 126), fill="#C4161C" if c == 30 else "#15161A", anchor="rs")
    im.save(B + "pegel_gross.png")


def zeitung():
    im = Image.new("RGB", (1500, 2000), "#E9E4D8"); d = ImageDraw.Draw(im); q = np.random.default_rng(2); k = "#1B1A18"; d.text((750, 130), "Winterpost", font=F(S, 190), fill=k, anchor="mm"); d.line((70, 255, 1430, 255), fill=k, width=5); d.text((750, 292), "Beispielausgabe      Wetter      Dezember 2026", font=F(S, 40), fill=k, anchor="mm"); d.line((70, 330, 1430, 330), fill=k, width=3)
    d.text((750, 480), "30 Zentimeter", font=F(S, 210), fill=k, anchor="mm"); d.text((750, 690), "Neuschnee?", font=F(S, 210), fill="#A3171B", anchor="mm")
    x = Image.new("L", (840, 620)); px = np.linspace(0, 1, 840)[None] * 30 + 120; a = np.repeat(np.repeat(px, 620, 0)[..., None], 3, 2); yy, xx = np.mgrid[0:620, 0:840]
    for i, (h, g) in enumerate(((330, 168), (400, 140), (480, 215))): m = yy > h - 60 * np.sin(xx / (150 + 40 * i) + i * 2) - 22 * np.sin(xx / 47 + i); a[m] = g
    im.paste(Image.fromarray(np.clip(a + q.normal(0, 14, a.shape), 0, 255).astype("u1")), (70, 860)); d = ImageDraw.Draw(im)
    for sp, y0 in ((950, 860), (70, 1530), (510, 1530), (950, 1530)):
        for i in range(int(((1480 if y0 == 860 else 1950) - y0) / 24)): d.rectangle((sp, y0 + i * 24, sp + (480 if sp == 950 else 400) * (1 if i % 9 != 8 else q.uniform(.3, .8)) - 0, y0 + i * 24 + 7), fill="#6B675F")
    im.save(B + "zeitung.png")


def thermometer():                                                                    # Skala −20 bis +40, 15 Punkte je Grad; Säule kommt im Film aus der Regie
    im = Image.new("RGB", (420, 1300), "#F3F0E6"); d = ImageDraw.Draw(im); d.rounded_rectangle((8, 8, 412, 1292), 40, outline="#1F3A5F", width=10); d.text((210, 80), "°C", font=F(I, 90), fill="#1F3A5F", anchor="mm"); y = lambda g: 1080 - (g + 20) * 15.4
    for g in range(-20, 41, 1):
        l = 58 if g % 10 == 0 else 38 if g % 5 == 0 else 22; c = "#1F5FD0" if g < 0 else "#1B1C20"; [d.rectangle((210 + s * 34 - (l if s < 0 else 0), y(g) - 2, 210 + s * 34 + (l if s > 0 else 0), y(g) + 2), fill=c) for s in (-1, 1)]
        if g % 10 == 0: [d.text((210 + s * 145, y(g)), str(abs(g)), font=F(I, 58), fill=c, anchor="mm") for s in (-1, 1)]
    im.save(B + "thermometer.png")


def schild():
    im = Image.new("RGBA", (1200, 1060), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = lambda k: [(600 + math.cos(a) * 640 * k, 690 + math.sin(a) * 640 * k) for a in (-math.pi / 2, math.pi / 6, math.pi * 5 / 6)]; d.polygon(P(1), fill="#C1121F"); d.polygon(P(.76), fill="#F6F6F4")
    for i in range(6):
        a = i * math.pi / 3 + math.pi / 6; e = lambda l, w=0, r0=0: (600 + math.cos(a) * r0 + math.cos(a + w) * l, 700 + math.sin(a) * r0 + math.sin(a + w) * l); d.line((600, 700, *e(210)), fill="#111", width=26)
        for w in (-.8, .8): d.line((*e(0, 0, 120), *e(70, w, 120)), fill="#111", width=20)
    im.save(B + "schild.png")


pegel(); pegel_gross(); zeitung(); thermometer(); schild()
