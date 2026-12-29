"""Bildflächen fürs Tank-Video: Anzeige, Kalenderblatt, Tankuhr, Preismast, Autobahnschild, Kassenbon (alles selbst gezeichnet, keine Marken)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
import numpy as np, math, os, sys
B = "/tmp/claude-0/real/bild_tank/"; os.makedirs(B, exist_ok=True); I = os.path.join(os.path.dirname(__file__), "../../remotion/public/fox/inter.otf"); LB = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"; MO = "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf"; F = lambda p, s: ImageFont.truetype(p, s)
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg", "-": "g", " ": "", "–": "g"}


def sieben(d, t, x, y, h, an, aus=None, dick=.15, schraeg=.10):
    """echte Siebensegment-Anzeige"""
    b = h * .56; q = h * dick; f = lambda px, py: (x + px + (h - py) * schraeg, y + py)
    for c in t:
        if c in ",.":
            if not an: x += q * 1.5; continue
            d.ellipse([*f(-q * .2, h - q), *(np.array(f(-q * .2, h - q)) + q * 1.05)], fill=an); c == "," and d.polygon([f(q * .75, h - q * .4), f(-q * .35, h + q * 1.1), f(-q * .05, h - q * .3)], fill=an); x += q * 1.5; continue
        P = dict(a=((0, 0), (b, 0)), b=((b, 0), (b, h / 2)), c=((b, h / 2), (b, h)), d=((0, h), (b, h)), e=((0, h / 2), (0, h)), f=((0, 0), (0, h / 2)), g=((0, h / 2), (b, h / 2)))
        for s, (p, r) in P.items():
            col = an if s in SEG[c] and an else aus
            if not col: continue
            p, r = np.array(p, float), np.array(r, float); v = (r - p) / np.linalg.norm(r - p); n = np.array((-v[1], v[0])); p, r = p + v * q * .12, r - v * q * .12; k = q / 2; d.polygon([f(*p), f(*(p + v * k + n * k)), f(*(r - v * k + n * k)), f(*r), f(*(r - v * k - n * k)), f(*(p + v * k - n * k))], fill=col)
        x += b + q * 1.75
    return x


def breite(t, h, dick=.15): return sum(h * dick * 1.5 if c in ",." else h * .56 + h * dick * 1.75 for c in t) - h * dick * .75


def glueh(im, r=14, k=1.0): return ImageChops.add(im, im.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * k)))


def lcd(name, z=(("LITER", "50,00"), ("RABATT CENT/L", "16,7"), ("ERSPARNIS EURO", "8,35")), leer=False):                                                               # Zapfsäulen-Display
    im = Image.new("RGB", (1460, 1100), "#0B1016"); d = ImageDraw.Draw(im)
    for i, (a, b) in enumerate(z):
        y = 40 + i * 350; g = i == 2; d.rounded_rectangle((40, y, 1420, y + 320), 22, fill="#C9D8C2" if not g else "#F3D36B"); d.text((78, y + 24), a, font=F(LB, 52), fill="#27302A"); h = 196; w = breite(b, h); sieben(d, b, 1340 - w, y + 92, h, None if leer else "#10150F", "#B9C8B2" if not g else "#E4C45E", .16, .06)
    im.save(B + name + ".png")


def mast(name, zeilen, kopf, h=2600, leer=False):
    im = Image.new("RGB", (1240, h), "#0D2540"); d = ImageDraw.Draw(im); k = F(I, 150); d.text((620, 130), kopf, font=k, fill="#F6F8FA", anchor="mm"); d.rectangle((60, 235, 1180, 243), fill="#6E88A6"); n = len(zeilen); q = (h - 300) / n; L = Image.new("RGB", im.size, 0); l = ImageDraw.Draw(L)
    for i, (a, b, c) in enumerate(zeilen):
        y = 275 + i * q; d.rounded_rectangle((60, y, 1180, y + q - 34), 26, fill="#05080C"); d.text((100, y + 34), a, font=F(I, 92), fill="#E9EEF3"); hh = min(q - 290, 300); w = breite(b, hh) + (hh * .42 if c else 0); x = sieben(l, b, 1130 - w - 20, y + 195, hh, None if leer else "#FF7A1F", "#140A05", .15, .07); c and sieben(l, c, x + 6, y + 190, hh * .45, None if leer else "#FF7A1F", "#140A05", .17, .07)
    L = np.array(L).astype("f4"); r = (np.add.outer(np.arange(h) % 12 < 9, np.arange(1240) % 12 < 9) == 2)[..., None]; L = Image.fromarray((L * (.55 + .45 * r)).astype("u1")); im = ImageChops.add(im, glueh(L, 16, .55)); im.save(B + name + ".png")


def kalender(tag="30", wort="Mittwoch", name="kalender"):
    im = Image.new("RGB", (1240, 1560), "#F3EEE3"); d = ImageDraw.Draw(im); a = np.random.default_rng(1).normal(0, 3, (1560, 1240, 1)); d.rectangle((0, 0, 1240, 250), fill="#A8231F"); d.text((620, 128), "DEZEMBER", font=F(I, 150), fill="#FBF6EC", anchor="mm"); d.text((620, 760), tag, font=F(I, 860), fill="#1B1B1D", anchor="mm"); d.text((620, 1270), wort, font=F(I, 190), fill="#A8231F", anchor="mm"); d.text((620, 1450), "2026", font=F(I, 88), fill="#7C766B", anchor="mm")
    Image.fromarray(np.clip(np.array(im) + a, 0, 255).astype("u1")).save(B + name + ".png")


def tacho():
    n = 1600; im = Image.new("RGB", (n, n), "#07080A"); L = Image.new("RGB", (n, n), 0); d = ImageDraw.Draw(L); c = (800, 995)
    for i in range(33):
        w = math.radians(150 - 120 * i / 32); g = i % 8 == 0; a, b = 640, 640 - (110 if g else 70 if i % 4 == 0 else 42); col = "#FF3A22" if i < 4 else "#EAF2FF"; d.line((c[0] + a * math.cos(w), c[1] - a * math.sin(w), c[0] + b * math.cos(w), c[1] - b * math.sin(w)), fill=col, width=16 if g else 8)
    d.arc((c[0] - 662, c[1] - 662, c[0] + 662, c[1] + 662), 210, 330, fill="#5B6B80", width=5)
    for t, i in (("0", 0), ("½", 16), ("1", 32)): w = math.radians(150 - 120 * i / 32); q = 760 if i == 16 else 440; d.text((c[0] + q * math.cos(w), c[1] - q * math.sin(w)), t, font=F(I, 170), fill="#F2F6FF", anchor="mm")
    x, y = 800, 1290; d.rounded_rectangle((x - 78, y - 100, x + 40, y + 100), 14, outline="#FFB52E", width=18); d.rectangle((x - 46, y - 66, x + 8, y - 16), fill="#FFB52E"); d.line((x - 104, y + 104, x + 66, y + 104), fill="#FFB52E", width=18); d.line((x + 40, y - 6, x + 78, y - 6, x + 78, y + 60, x + 112, y + 60, x + 112, y - 50, x + 74, y - 92), fill="#FFB52E", width=14, joint="curve")
    ImageChops.add(im, glueh(L, 18, .5)).save(B + "tacho.png")


def abschild():
    im = Image.new("RGB", (1000, 1000), "#1257A8"); d = ImageDraw.Draw(im); d.rounded_rectangle((26, 26, 974, 974), 60, outline="#F4F6F8", width=22); w = "#F4F6F8"; d.rounded_rectangle((330, 170, 590, 610), 26, fill=w); d.rounded_rectangle((372, 215, 548, 350), 14, fill="#1257A8"); d.rectangle((285, 600, 635, 640), fill=w); d.line((590, 380, 680, 380, 680, 520, 745, 520, 745, 290, 665, 205), fill=w, width=30, joint="curve"); d.text((500, 800), "1000 m", font=F(I, 210), fill=w, anchor="mm"); im.save(B + "abschild.png")


def bon():
    im = Image.new("RGB", (900, 1650), "#F8F6F0"); d = ImageDraw.Draw(im); m = lambda t, y, s, f=MO, c="#1C1C20": d.text((450, y), t, font=F(f, s), fill=c, anchor="mm"); m("VERSTOSS GEGEN", 130, 66); m("SPRITPREISDECKEL", 215, 66); m("- " * 17, 310, 40); m("Bußgeld", 440, 120, I); m("bis zu", 590, 100, I); m("100.000", 790, 215, I, "#B3201C"); m("EURO", 990, 170, I, "#B3201C"); m("- " * 17, 1130, 40); m("Beispiel, kein echter Beleg", 1210, 44)
    q = np.random.default_rng(3); x = 170
    while x < 730: b = int(q.choice([5, 8, 13])); d.rectangle((x, 1310, x + b, 1470), fill="#1C1C20"); x += b + int(q.choice([6, 9, 14]))
    im.save(B + "bon.png")


def film():
    """leere Anzeigen (Ziffern kommen im Zusammenbau dazu) + das Blatt vom 29."""
    lcd("lcd_leer", leer=True); kalender("29", "Dienstag", "kalender29"); mast("mast12", [("Super E5", "8,88", "9"), ("Super E10", "8,88", "9"), ("Diesel", "8,88", "9")], "TANKEN", leer=True); mast("mastab_leer", [("Super E5", "8,88", "9"), ("Super E10", "8,88", "9"), ("Diesel", "8,88", "9")], "AUTOBAHN", leer=True); mast("tafel_leer", [("Super E10", "8,88", "9")], "TANKEN", 780, True)


if "film" in sys.argv: film()
elif __name__ == "__main__":
    lcd("lcd"); lcd("lcd_klein", (("EURO", "0,00"), ("LITER", "0,00"), ("EURO/LITER", "2,069"))); kalender(); tacho(); abschild(); bon()
    Z = [("Super E5", "2,06", "9"), ("Super E10", "2,00", "9"), ("Diesel", "2,18", "9")]; mast("mast", Z, "TANKEN"); mast("mast12", [("Super E5", "2,19", "9"), ("Super E10", "2,13", "9"), ("Diesel", "2,31", "9")], "TANKEN"); mast("mast_ab", [("Super E5", "2,51", "9"), ("Super E10", "2,45", "9"), ("Diesel", "2,73", "9")], "AUTOBAHN")
    b = [Image.open(B + f"{n}.png").resize((int(700 * Image.open(B + f"{n}.png").width / Image.open(B + f"{n}.png").height), 700)) for n in ("lcd", "mast", "kalender", "tacho", "abschild", "bon")]; s = Image.new("RGB", (sum(i.width for i in b), 700)); x = 0
    for i in b: s.paste(i, (x, 0)); x += i.width
    s.save("/tmp/claude-0/real/a.jpg")
