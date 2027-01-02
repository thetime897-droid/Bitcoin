"""Bildflächen für „Börsenbeben“: Depot-Handy (Beispiel) und Anzeige der Zapfsäule, alles selbst gezeichnet"""
import os
from PIL import Image, ImageDraw, ImageFont
B = "/tmp/claude-0/real/bild_boerse/"; os.makedirs(B, exist_ok=True); I = os.path.join(os.path.dirname(__file__), "../../remotion/public/fox/inter.otf")
def F(s):
    f = ImageFont.truetype(I, s)
    try: f.set_variation_by_axes([800])
    except Exception: pass
    return f
K, GR, RO = "#12151B", "#7A8291", "#C4161C"


def handy(name, knopf, farbe):
    w, h = 1000, 2114; im = Image.new("RGB", (w, h), "#FFFFFF"); d = ImageDraw.Draw(im); m = lambda y, t, s, c=K: d.text((500, y), t, font=F(s), fill=c, anchor="mm")
    m(320, "Beispiel-Depot", 104, GR); m(560, "−1,9 %", 250, RO); P = [(90 + i * 91, 830 + i * 44 + (46, -30, 24, -40, 10)[i % 5]) for i in range(10)]
    d.polygon(P + [(P[-1][0], 1480), (P[0][0], 1480)], fill="#F8DEE0"); d.line(P, fill=RO, width=26, joint="curve"); d.ellipse((P[-1][0] - 34, P[-1][1] - 34, P[-1][0] + 34, P[-1][1] + 34), fill=RO)
    d.rounded_rectangle((60, 1630, 940, 1950), 90, fill=farbe); d.text((500, 1790), knopf, font=F(146), fill="#FFFFFF", anchor="mm"); im.save(B + name + ".png")


def saeule():
    im = Image.new("RGB", (740, 520), "#0E1420"); d = ImageDraw.Draw(im); d.text((370, 150), "SUPER", font=F(130), fill="#FFFFFF", anchor="mm"); d.polygon([(370, 240), (530, 450), (210, 450)], fill="#FF4A4A"); im.save(B + "saeule.png")


handy("verkaufen", "Verkaufen", RO); handy("stopp", "Stopp", "#8B93A1"); saeule()
