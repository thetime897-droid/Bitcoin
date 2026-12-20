"""Erzeugt die animierten Bildschirm-Inhalte für die 3D-Szene (Bildsequenzen).

build/seq_main/f_####.png   Hauptwand im Studio
build/seq_chart/f_####.png  Chart-Wand im Studio (links)
build/seq_board/f_####.png  Screen im Sitzungssaal
"""
import os, sys, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from common import *

D = CFG["data"]
_fc = {}


def font(path, size):
    k = (path, size)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(path, size)
    return _fc[k]


def text_c(d, xy, s, f, fill, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)


def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)


INK = COL["ink"]; MUTED = COL["muted"]; GREEN = COL["positive"]; RED = COL["negative"]
GOLD = COL["highlight"]; BLUE = COL["info"]
BG = (247, 248, 250, 255)


def bg_grid(im, t, tint=(226, 232, 240)):
    d = ImageDraw.Draw(im)
    W, H = im.size
    off = (t * 18) % 60
    for x in range(-60, W + 60, 60):
        d.line([(x + off, 0), (x + off, H)], fill=tint + (255,), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=tint + (255,), width=1)


# ------------------------------------------------------------------ Hauptwand
def main_screen(t):
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), BG)
    d = ImageDraw.Draw(im)
    sc = scene_at(t)["id"]
    if sc in ("gpu", "studio", "city"):
        bg_grid(im, t)
        k = ease_out(lin(t, 1.75, 2.4))
        # Kopfzeile
        rrect(d, (80, 70, 80 + int(600 * k), 150), 22, fill=(255, 255, 255, 255))
        if k > 0.6:
            text_c(d, (120, 110), "NVIDIA · NVDA", font(F_XB, 46), INK, "lm")
        # Zähler
        c = ease_out(lin(t, 2.6, 3.8), 4)
        val = D["change_pct"] * c
        col = GREEN
        s = "+" + de_num(val) + " %"
        pop = 1 + 0.08 * math.exp(-12 * max(0, t - 3.8)) if t > 3.8 else 1
        f = font(F_BLACK, int(250 * pop))
        a = int(255 * ease_out(lin(t, 2.0, 2.5)))
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        dl.text((W // 2, 470), s, font=f, fill=col[:3] + (a,), anchor="mm")
        im.alpha_composite(layer)
        # Pfeil + Sparkline
        p = ease_io(lin(t, 2.4, 3.9))
        pts = []
        for i in range(int(60 * p) + 1):
            x = 140 + i * 22
            y = 780 - (i / 60) ** 2.2 * 140 - 8 * math.sin(i * 0.7)
            pts.append((x, y))
        if len(pts) > 1:
            d.line(pts, fill=GREEN, width=8, joint="curve")
            ex, ey = pts[-1]
            d.ellipse((ex - 14, ey - 14, ex + 14, ey + 14), fill=GREEN)
        text_c(d, (W - 90, 110), "vorbörslich", font(F_MED, 34), MUTED, "rm")
    elif sc == "twist":
        tt = t - 13.8
        if t < 15.4:
            pulse = 0.5 + 0.5 * math.sin(tt * 9)
            im.paste((255, 245, 245, 255), (0, 0, W, H))
            d = ImageDraw.Draw(im)
            bw = int(10 + 10 * pulse)
            d.rectangle((0, 0, W, H), outline=RED, width=bw)
            k = ease_out_back(lin(t, 13.85, 14.25))
            sz = int(150 * k) + 1
            rrect(d, (W // 2 - 260, 150, W // 2 + 260, 330), 40, fill=RED)
            text_c(d, (W // 2, 240), "ABER", font(F_BLACK, max(8, sz)), (255, 255, 255, 255))
            k2 = ease_out(lin(t, 14.1, 14.6))
            text_c(d, (W // 2, 500 + 40 * (1 - k2)), "Untersuchung läuft weiter", font(F_XB, 92), INK[:3] + (int(255 * k2),))
            k3 = ease_out(lin(t, 14.4, 14.9))
            text_c(d, (W // 2, 620 + 30 * (1 - k3)), "Neuer Ausschuss für Exportkontrollen", font(F_SEMI, 56), MUTED[:3] + (int(255 * k3),))
        else:
            bg_grid(im, t)
            d = ImageDraw.Draw(im)
            k = ease_out_back(lin(t, 15.45, 15.95))
            # Kalender-Icon
            cx, cy = 430, 450
            s = 0.4 + 0.6 * k
            w, h = 300 * s, 330 * s
            rrect(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), 34, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=4)
            rrect(d, (cx - w / 2, cy - h / 2, cx + w / 2, cy - h / 2 + 90 * s), 34, fill=RED)
            text_c(d, (cx, cy - h / 2 + 45 * s), "DEZ", font(F_BLACK, max(8, int(60 * s))), (255, 255, 255, 255))
            text_c(d, (cx, cy + 45 * s), "1", font(F_BLACK, max(8, int(190 * s))), INK)
            k2 = ease_out(lin(t, 15.7, 16.2))
            text_c(d, (690 + 40 * (1 - k2), 380), "1. Dezember", font(F_BLACK, 110), INK[:3] + (int(255 * k2),), "lm")
            k3 = ease_out(lin(t, 16.6, 17.1))
            text_c(d, (690 + 40 * (1 - k3), 520), "Anhörung im Kongress", font(F_XB, 70), BLUE[:3] + (int(255 * k3),), "lm")
            text_c(d, (690 + 40 * (1 - k3), 610), "Huang muss aussagen", font(F_SEMI, 52), MUTED[:3] + (int(255 * k3),), "lm")
    else:  # outro + Rest: Senderlogo
        bg_grid(im, t)
        d = ImageDraw.Draw(im)
        k = ease_out_back(lin(t, 17.6, 18.2))
        sz = max(8, int(170 * k))
        text_c(d, (W // 2, 400), "BÖRSEN-NEWS", font(F_BLACK, sz), INK)
        sweep = lin(t, 17.9, 18.8)
        x1 = int(W * 0.2 + W * 0.6 * ease_io(sweep))
        d.rounded_rectangle((W * 0.2, 520, x1, 540), 10, fill=GREEN)
        k2 = ease_out(lin(t, 18.3, 18.8))
        text_c(d, (W // 2, 640), "Jeden Tag · Folgen", font(F_SEMI, 64), MUTED[:3] + (int(255 * k2),))
    return im


# ------------------------------------------------------------------ Chart-Wand
def chart_screen(t):
    W, H = 2100, 960
    im = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    d = ImageDraw.Draw(im)
    text_c(d, (90, 90), "NVIDIA · NVDA", font(F_XB, 64), INK, "lm")
    text_c(d, (W - 90, 90), "1 Monat", font(F_SEMI, 44), MUTED, "rm")
    vals = D["chart_month"]
    n = len(vals)
    vmin, vmax = 115, 170
    X0, X1, Y0, Y1 = 90, W - 240, 190, 760

    def P(i, v):
        return X0 + (X1 - X0) * i / (n - 1), Y1 - (Y1 - Y0) * (v - vmin) / (vmax - vmin)
    for k, v in enumerate((121, 133, 144, 156, 168)):
        y = P(0, v)[1]
        d.line([(X0, y), (X1, y)], fill=(236, 240, 245, 255), width=2)
        text_c(d, (X1 + 30, y), f"{v} $", font(F_MED, 36), MUTED, "lm")
    for k, lb in enumerate(D["chart_labels"]):
        x = X0 + (X1 - X0) * k / (len(D["chart_labels"]) - 1)
        text_c(d, (x, H - 60), lb, font(F_MED, 34), MUTED, "mm")
    # Fortschritt: bis Freitag 9.9->11.6, Spike 12.55->12.9
    p1 = ease_io(lin(t, 9.9, 11.6))
    p2 = ease_out_expo(lin(t, 12.55, 12.95))
    upto = p1 * (n - 2)
    pts = []
    i = 0
    while i <= upto + 1e-6:
        pts.append(P(i, vals[i])); i += 1
    if upto % 1 > 0 and int(upto) + 1 <= n - 2:
        a = int(upto); f = upto - a
        pts.append(P(upto, mix(vals[a], vals[a + 1], f)))
    if p2 > 0:
        a = n - 2
        pts.append(P(a + p2, mix(vals[a], vals[a + 1], p2)))
    # Volumen
    for i in range(n):
        if P(i, 0)[0] > (pts[-1][0] if pts else 0) + 1:
            break
        x = P(i, 0)[0]
        hgt = 30 + (i / n) ** 2 * 80 + (60 if i == n - 1 else 0)
        col = RED if i < n - 1 else GREEN
        d.rounded_rectangle((x - 14, Y1 + 120 - hgt, x + 14, Y1 + 120), 5, fill=col[:3] + (150,))
    if len(pts) > 1:
        # Fläche
        poly = pts + [(pts[-1][0], Y1), (pts[0][0], Y1)]
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(layer).polygon(poly, fill=GREEN[:3] + (46,))
        im.alpha_composite(layer)
        d = ImageDraw.Draw(im)
        d.line(pts, fill=GREEN, width=9, joint="curve")
        ex, ey = pts[-1]
        glow = 18 + 6 * math.sin(t * 12)
        d.ellipse((ex - glow, ey - glow, ex + glow, ey + glow), fill=GREEN[:3] + (60,))
        d.ellipse((ex - 11, ey - 11, ex + 11, ey + 11), fill=(255, 255, 255, 255), outline=GREEN, width=6)
    # Freitag-Tief Marker
    kf = ease_out_back(lin(t, 11.5, 11.9))
    if kf > 0:
        x, y = P(n - 2, vals[n - 2])
        d.line([(x, y - 18), (x, y - 110)], fill=RED, width=4)
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=RED)
        w = 200 * kf
        rrect(d, (x - w, y - 170, x + 10, y - 110), 16, fill=RED)
        if kf > 0.7:
            text_c(d, (x - w / 2 + 5, y - 140), D["friday_drop"], font(F_XB, 40), (255, 255, 255, 255))
    ks = ease_out_back(lin(t, 12.85, 13.25))
    if ks > 0:
        x, y = P(n - 1, vals[n - 1])
        rrect(d, (x - 100 * ks, y - 110, x + 100 * ks, y - 50), 16, fill=GREEN)
        if ks > 0.7:
            text_c(d, (x, y - 80), D["today_gain"], font(F_BLACK, 42), (255, 255, 255, 255))
            rrect(d, (x + 30, y - 25, x + 200, y + 30), 14, fill=INK)
            text_c(d, (x + 115, y + 2), D["today_price"], font(F_XB, 36), (255, 255, 255, 255))
    return im


# ------------------------------------------------------------------ Sitzungssaal
def board_screen(t):
    W, H = 1600, 900
    im = Image.new("RGBA", (W, H), BG)
    bg_grid(im, t)
    d = ImageDraw.Draw(im)
    text_c(d, (W // 2, 170), "VERWALTUNGSRAT · ABSTIMMUNG", font(F_BOLD, 52), MUTED)
    p = ease_io(lin(t, 7.2, 8.9))
    pct = int(round(100 * p))
    rrect(d, (160, 400, W - 160, 500), 50, fill=(226, 232, 240, 255))
    if p > 0.01:
        rrect(d, (160, 400, 160 + (W - 320) * p, 500), 50, fill=GREEN)
    text_c(d, (W // 2, 330), f"{pct} % dafür", font(F_XB, 86), GREEN if pct == 100 else INK)
    k = ease_out_back(lin(t, 8.95, 9.35))
    if k > 0:
        cx, cy, r = W // 2, 680, 110 * k
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN)
        if k > 0.5:
            d.line([(cx - r * 0.45, cy), (cx - r * 0.1, cy + r * 0.38), (cx + r * 0.5, cy - r * 0.35)],
                   fill=(255, 255, 255, 255), width=max(4, int(22 * k)), joint="curve")
    return im


def main():
    only = sys.argv[1:] or ["main", "chart", "board"]
    fn = dict(main=main_screen, chart=chart_screen, board=board_screen)
    for name in only:
        d = os.path.join(BUILD, "seq_" + name)
        os.makedirs(d, exist_ok=True)
        for f in range(1, NFRAMES + 1):
            t = (f - 1) / FPS
            fn[name](t).convert("RGB").save(os.path.join(d, f"f_{f:04d}.png"), compress_level=1)
        print(name, "ok")


if __name__ == "__main__":
    main()
