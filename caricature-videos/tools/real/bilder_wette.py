"""Bildflächen fürs Wett-Video (Indexfonds gegen Hedgefonds): 100-Dollar-Spielgeld (eigene Zeichnung), Wettschein offen und angenommen, Banderole"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import numpy as np
B = "/tmp/claude-0/real/bild_wette/"; os.makedirs(B, exist_ok=True); I = os.path.join(os.path.dirname(__file__), "../../remotion/public/fox/inter.otf"); S = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"; F = lambda s, p=I: ImageFont.truetype(p, s)


def dollar():
    w, h = 1560, 720; q = np.random.default_rng(5); y, x = np.mgrid[0:h, 0:w].astype("f4"); g = np.stack([196 + 12 * np.sin(x / 300), 211 + 9 * np.sin(x / 300 + 1), 184 + 12 * np.cos(x / 240)], -1)
    for k in range(7): g -= (15 * (np.abs(np.sin((y + 50 * np.sin(x / (110 + 16 * k) + k)) / 13 + k)) < .15))[..., None] * np.array([1, .6, 1], "f4")
    im = Image.fromarray(np.clip(g + q.normal(0, 3, (h, w, 1)), 0, 255).astype("u1")); d = ImageDraw.Draw(im); K = "#2C5A3C"; d.rectangle((22, 22, w - 22, h - 22), outline=K, width=12); d.rectangle((44, 44, w - 44, h - 44), outline=K, width=4)
    d.ellipse((580, 110, 980, 610), outline=K, width=12); d.ellipse((610, 140, 950, 580), outline=K, width=4); d.text((780, 360), "$", font=F(330), fill=K, anchor="mm"); [d.text((a, b), "100", font=F(150), fill=K, anchor=c) for a, b, c in ((90, 150, "lm"), (1470, 570, "rm"))]; [d.text((a, b), "100", font=F(84), fill=K, anchor=c) for a, b, c in ((1470, 120, "rm"), (90, 600, "lm"))]
    d.text((320, 360), "HUNDERT", font=F(82), fill=K, anchor="mm"); d.text((1240, 360), "DOLLAR", font=F(82), fill=K, anchor="mm"); d.text((780, 655), "Spielgeld für dieses Video", font=F(34), fill=K, anchor="mm"); d.rectangle((1010, 44, 1052, h - 44), fill="#6F9FC2"); im.save(B + "dollar.png")


def wette(name, gilt):
    im = Image.new("RGB", (2000, 1500), "#F8F6F0"); d = ImageDraw.Draw(im); K, GO, BL = "#16181D", "#B98A2A", "#1F5FD0"; d.rectangle((46, 46, 1954, 1454), outline=GO, width=12); d.rectangle((74, 74, 1926, 1426), outline=GO, width=4)
    d.text((1000, 235), "DIE WETTE", font=F(265), fill=K, anchor="mm"); d.text((1000, 425), "10 Jahre, nach allen Kosten", font=F(96), fill="#5C626D", anchor="mm")
    d.rounded_rectangle((150, 540, 900, 960), 44, fill=BL); d.text((525, 665), "1", font=F(200), fill="#FFFFFF", anchor="mm"); d.text((525, 850), "Indexfonds", font=F(112), fill="#FFFFFF", anchor="mm"); d.rounded_rectangle((1100, 540, 1850, 960), 44, fill="#14161B", outline=GO, width=14); d.text((1475, 665), "5", font=F(200), fill="#EBC15A", anchor="mm"); d.text((1475, 850), "Profi-Fonds", font=F(112), fill="#EBC15A", anchor="mm"); d.text((1000, 750), "vs", font=F(110), fill=K, anchor="mm")
    for x, t in ((180, "Herausforderer"), (1120, "Gegner")): d.line((x, 1260, x + 700, 1260), fill=K, width=7); d.text((x, 1325), t, font=F(60), fill="#5C626D", anchor="lm")
    q = np.random.default_rng(7)
    for x, an in ((210, True), (1160, gilt)):                                          # frei erfundene Kringel, keine echte Unterschrift
        if an: t = np.linspace(0, 1, 260); X = x + 560 * t + 38 * np.sin(t * (47 if x < 900 else 61)); Y = 1190 - 62 * np.exp(-3 * t) * np.sin(t * (39 if x < 900 else 50)) - 24 * np.sin(t * 71 + x); d.line(list(zip(X.tolist(), Y.tolist())), fill="#1B3A8C", width=11, joint="curve")
    im.save(B + name + ".png")


def band():
    im = Image.new("RGB", (1000, 640), "#FFFFFF"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1000, 46), fill="#1F5FD0"); d.rectangle((0, 594, 1000, 640), fill="#1F5FD0"); d.text((500, 235), "Start", font=F(130), fill="#5C626D", anchor="mm"); d.text((500, 420), "10.000 $", font=F(205), fill="#14161B", anchor="mm"); im.save(B + "band.png")


dollar(); wette("wette_offen", False); wette("wette_gilt", True); band()
