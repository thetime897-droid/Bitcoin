"""Bildflächen fürs Burger-Video: Preisfähnchen, 100er-Schein (eigene Zeichnung, kein echter Schein), Leuchttafel, Münze, Weltkarte"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import json, math, os, sys
import numpy as np
B = "/tmp/claude-0/real/bild_burger/"; os.makedirs(B, exist_ok=True); I = os.path.join(os.path.dirname(__file__), "../../remotion/public/fox/inter.otf"); F = lambda s: ImageFont.truetype(I, s)


def fahne(name, t, farbe="#C8202B", s=330):
    im = Image.new("RGB", (900, 560), farbe); d = ImageDraw.Draw(im); d.rounded_rectangle((26, 26, 874, 534), 34, outline="#FFFFFF", width=12); d.text((450, 285), t, font=F(s), fill="#FFFFFF", anchor="mm"); im.save(B + name + ".png")


def schein():
    w, h = 1470, 820; q = np.random.default_rng(3); y, x = np.mgrid[0:h, 0:w].astype("f4"); g = np.stack([150 + 45 * np.sin(x / 260), 186 + 26 * np.sin(x / 260 + 1), 140 + 34 * np.cos(x / 210)], -1)
    for k in range(9): g -= (16 * (np.abs(np.sin((y + 60 * np.sin(x / (90 + 14 * k) + k)) / 15 + k)) < .16))[..., None] * np.array([1, .55, 1], "f4")
    im = Image.fromarray(np.clip(g + q.normal(0, 3, (h, w, 1)), 0, 255).astype("u1")); d = ImageDraw.Draw(im); K = "#1C4A2F"; d.rectangle((0, 0, w - 1, h - 1), outline="#E7EDE2", width=26)
    for i in range(7): r = 250 - i * 26; d.arc((930 - r, 420 - r, 930 + r, 420 + r), 180, 360, fill=K, width=9); d.line((930 - r, 420, 930 - r, 690), fill=K, width=9); d.line((930 + r, 420, 930 + r, 690), fill=K, width=9)
    d.line((650, 694, 1210, 694), fill=K, width=16); d.text((90, 250), "100", font=F(300), fill=K, anchor="lm"); d.text((100, 440), "EURO", font=F(110), fill=K, anchor="lm"); d.text((1380, 110), "100", font=F(120), fill=K, anchor="rm"); d.text((100, 730), "Spielgeld für dieses Video", font=F(38), fill=K, anchor="lm")
    d.rectangle((560, 26, 610, h - 26), fill="#C9D8D2"); [d.rectangle((566, j, 604, j + 34), fill="#8FB0A6") for j in range(40, h - 60, 70)]; im.save(B + "schein.png")


def tafel(name, preis, jahr):
    im = Image.new("RGB", (1600, 900), "#FFF6E3"); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1600, 190), fill="#B3202A"); d.text((800, 98), jahr, font=F(130), fill="#FFF6E3", anchor="mm"); d.text((90, 360), "Cheeseburger", font=F(132), fill="#2A1A14", anchor="lm"); d.text((1510, 620), preis, font=F(310), fill="#B3202A", anchor="rm")
    for i, a in enumerate(("Pommes", "Getränk", "Eis")): d.text((90, 540 + i * 110), a, font=F(66), fill="#8B7A6C", anchor="lm")
    im.save(B + name + ".png")


def muenze():
    s = 1024; im = Image.new("L", (s, s), 90); d = ImageDraw.Draw(im); d.ellipse((12, 12, s - 12, s - 12), fill=200); d.ellipse((50, 50, s - 50, s - 50), fill=110); d.ellipse((190, 190, s - 190, s - 190), fill=150); d.text((430, 520), "1", font=F(560), fill=235, anchor="mm"); d.text((650, 600), "EURO", font=F(110), fill=235, anchor="mm")
    for i in range(12): a = i * math.tau / 12; d.regular_polygon((512 + 405 * math.cos(a), 512 + 405 * math.sin(a), 26), 5, fill=220)
    im.filter(ImageFilter.GaussianBlur(3)).save(B + "muenze.png")


def welt(pfad):
    """Landmaske (weiß) und Standorte aus world-atlas (Natural Earth, gemeinfrei)"""
    t = json.load(open(pfad)); sk, tr = t["transform"]["scale"], t["transform"]["translate"]; A = []
    for a in t["arcs"]:
        x = y = 0; p = []
        for dx, dy in a: x += dx; y += dy; p.append((x * sk[0] + tr[0], y * sk[1] + tr[1]))
        A.append(p)
    w, h = 4096, 2048; im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); P = lambda q: ((q[0] + 180) / 360 * w, (90 - q[1]) / 180 * h); o = t["objects"].get("land") or t["objects"]["countries"]
    for g in o["geometries"]:
        for poly in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
            for k, ring in enumerate(poly):
                L = []
                for i in ring: s = A[i] if i >= 0 else A[~i][::-1]; L += s if not L else s[1:]
                d.polygon([P(q) for q in L], fill=0 if k else 255)
    im.save(B + "welt.png"); np.save(B + "welt.npy", np.asarray(im) > 128); print("Land", (np.asarray(im) > 128).mean())


fahne("fahne1", "1 €"); fahne("fahne250", "2,50 €", s=235); fahne("plus150", "+150 %", s=205); fahne("plus50", "+50 %", "#1F5FD0", s=235); fahne("j2027", "2027 ?", "#1F5FD0", s=205); fahne("j2036", "2036 ?", "#1F5FD0", s=205); fahne("j2046", "2046 ?", "#1F5FD0", s=205); fahne("frage", "1 € ?", "#1F5FD0", s=290); schein(); tafel("tafel06", "1,00 €", "2006"); muenze()
if len(sys.argv) > 1: welt(sys.argv[1])
