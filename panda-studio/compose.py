"""2D-Compositing über den 3D-Renders: Karten, Untertitel, Übergänge, Finish.

  python3 compose.py                 # alle Frames  build/frames -> build/final
  python3 compose.py --frames 10,99  # Test einzelner Frames
"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from common import *

W, H = CFG["render"]["width"], CFG["render"]["height"]
D = CFG["data"]
SRC = os.environ.get("SRC", os.path.join(BUILD, "frames"))
DST = os.environ.get("DST", os.path.join(BUILD, "final"))
INK = COL["ink"]; MUTED = COL["muted"]; GREEN = COL["positive"]; RED = COL["negative"]
GOLD = COL["highlight"]; BLUE = COL["info"]; WHITE = (255, 255, 255, 255)
KEYCOL = {"positive": (34, 197, 94, 255), "negative": (248, 82, 82, 255), "highlight": (251, 191, 36, 255),
          "info": (56, 189, 248, 255)}
_fc = {}


def font(p, s):
    k = (p, int(s))
    if k not in _fc:
        _fc[k] = ImageFont.truetype(p, max(6, int(s)))
    return _fc[k]


# ------------------------------------------------------------------ Karten
CARD_X, CARD_W = 54, 972


def card_canvas(h):
    return Image.new("RGBA", (CARD_W + 80, h + 80), (0, 0, 0, 0))


def finish_card(im, h, radius=26):
    """Schatten unter die Karte legen."""
    a = im.split()[3]
    sh = Image.new("RGBA", im.size, (15, 23, 42, 0))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((40, 52, 40 + CARD_W, 52 + h), radius, fill=70)
    mask = mask.filter(ImageFilter.GaussianBlur(16))
    sh.putalpha(mask)
    sh.alpha_composite(im)
    return sh


def base_card(h, reveal=1.0):
    im = card_canvas(h)
    d = ImageDraw.Draw(im)
    w = int(CARD_W * reveal)
    d.rounded_rectangle((40, 40, 40 + max(60, w), 40 + h), 26, fill=WHITE)
    return im, d


def tag_block(d, h, tag, sub, col, k):
    """Farbiger Block links (Eilmeldung / Aber / Folgen)."""
    bw = 270
    d.rounded_rectangle((40, 40, 40 + bw, 40 + h), 26, fill=col)
    d.rectangle((40 + bw - 30, 40, 40 + bw, 40 + h), fill=col)
    blink = 0.55 + 0.45 * math.sin(k * 10)
    d.ellipse((66, 40 + h // 2 - 30, 82, 40 + h // 2 - 14), fill=(255, 255, 255, int(255 * blink)))
    d.text((90, 40 + h // 2 - 22), tag, font=font(F_BLACK, 31), fill=WHITE, anchor="lm")
    d.text((66, 40 + h // 2 + 18), sub, font=font(F_SEMI, 24), fill=(255, 255, 255, 220), anchor="lm")
    return bw


def card_breaking(c, t):
    h = 140
    rv = ease_out(lin(t, c["t0"] + 0.05, c["t0"] + 0.45), 4)
    im, d = base_card(h, rv)
    tag_block(d, h, c["tag"], c["sub"], RED, t)
    if rv > 0.5:
        a = int(255 * lin(rv, 0.5, 1))
        d.text((340, 40 + 50), c["title"], font=font(F_XB, 38), fill=INK[:3] + (a,), anchor="lm")
        d.text((340, 40 + 96), c["text"], font=font(F_MED, 27), fill=MUTED[:3] + (a,), anchor="lm")
    return finish_card(im, h), h


def card_ticker(c, t):
    h = 200
    im, d = base_card(h)
    # Monogramm statt Logo (Fallback)
    d.rounded_rectangle((72, 72, 152, 152), 20, fill=GREEN)
    d.text((112, 112), "NV", font=font(F_BLACK, 34), fill=WHITE, anchor="mm")
    d.text((176, 92), CFG["meta"]["company"], font=font(F_XB, 40), fill=INK, anchor="lm")
    d.text((176, 134), f"{CFG['meta']['exchange']}: {CFG['meta']['ticker']}", font=font(F_SEMI, 26), fill=MUTED, anchor="lm")
    k = ease_out(lin(t, c["count_t0"], c["count_t1"]), 4)
    val = D["change_pct"] * k
    pop = 1 + 0.12 * math.exp(-14 * (t - c["count_t1"])) if t >= c["count_t1"] else 1
    s = "+" + de_num(val) + " %"
    f = font(F_BLACK, 62 * pop)
    d.text((72, 40 + h - 44), s, font=f, fill=GREEN, anchor="lm")
    tw = d.textlength(s, font=f)
    ax = 72 + tw + 20; ay = 40 + h - 44
    d.polygon([(ax, ay + 12), (ax + 26, ay + 12), (ax + 13, ay - 14)], fill=GREEN)
    d.text((40 + CARD_W - 30, 40 + h - 62), "vorbörslich", font=font(F_MED, 24), fill=MUTED, anchor="rm")
    d.text((40 + CARD_W - 30, 40 + h - 30), f"Schluss Fr.: {de_num(D['prev_close'])} $", font=font(F_BOLD, 26), fill=INK, anchor="rm")
    if t >= c["count_t1"]:  # grüner Rahmen-Puls beim Einrasten
        a = int(255 * math.exp(-4 * (t - c["count_t1"])))
        d.rounded_rectangle((40, 40, 40 + CARD_W, 40 + h), 26, outline=GREEN[:3] + (a,), width=5)
    return finish_card(im, h), h


def bar_row(d, y, label, val_s, frac, col, txtcol):
    d.text((72, y), label, font=font(F_SEMI, 28), fill=INK, anchor="lm")
    x0, x1 = 230, 760
    d.rounded_rectangle((x0, y - 13, x1, y + 13), 13, fill=(233, 237, 242, 255))
    if frac > 0.01:
        d.rounded_rectangle((x0, y - 13, x0 + (x1 - x0) * frac, y + 13), 13, fill=col)
    d.text((40 + CARD_W - 30, y), val_s, font=font(F_XB, 34), fill=txtcol, anchor="rm")


def card_mcap(c, t):
    h = 230
    im, d = base_card(h)
    d.text((72, 80), "BÖRSENWERT NVIDIA", font=font(F_BOLD, 24), fill=MUTED, anchor="lm")
    r = D["mcap_before"] / D["mcap_after"]
    f1 = ease_out(lin(t, c["t0"] + 0.15, c["t0"] + 0.6)) * r
    f2 = ease_out(lin(t, c["bar_t0"], c["bar_t1"]), 3)
    bar_row(d, 135, "Freitag", f"{de_num(D['mcap_before'])} Bio. $", f1, (148, 163, 184, 255), INK)
    cur = D["mcap_before"] + (D["mcap_after"] - D["mcap_before"]) * ease_out(lin(t, c["bar_t0"], c["bar_t1"]), 3)
    bar_row(d, 195, "Heute", f"{de_num(cur if t > c['bar_t0'] else D['mcap_after'])} Bio. $", f2, GREEN, GREEN)
    kd = ease_out_back(lin(t, c["delta_t"], c["delta_t"] + 0.35))
    if kd > 0:
        w = 210 * kd
        x1 = 40 + CARD_W - 30
        d.rounded_rectangle((x1 - w, 40 + h - 4, x1, 40 + h + 46), 25, fill=GREEN)
        if kd > 0.6:
            d.text((x1 - w / 2, 40 + h + 21), D["mcap_delta"], font=font(F_BLACK, 28), fill=WHITE, anchor="mm")
    return finish_card(im, h + 50), h + 50


def card_vote(c, t):
    h = 200
    im, d = base_card(h)
    d.text((72, 76), "VERWALTUNGSRAT · ABSTIMMUNG", font=font(F_BOLD, 24), fill=MUTED, anchor="lm")
    d.text((72, 128), c["title"], font=font(F_BLACK, 62), fill=GREEN, anchor="lm")
    p = ease_io(lin(t, c["bar_t0"], c["bar_t1"]))
    d.rounded_rectangle((72, 172, 40 + CARD_W - 32, 188), 8, fill=(233, 237, 242, 255))
    if p > 0.01:
        d.rounded_rectangle((72, 172, 72 + (CARD_W - 104) * p, 188), 8, fill=GREEN)
    d.text((72, 218), c["text"], font=font(F_SEMI, 25), fill=INK, anchor="lm")
    d.text((40 + CARD_W - 32, 218), f"{int(round(100 * p))} % dafür", font=font(F_XB, 26), fill=GREEN, anchor="rm")
    k = ease_out_back(lin(t, c["check_t"], c["check_t"] + 0.35))
    if k > 0:
        cx, cy, r = 40 + CARD_W - 70, 112, 34 * k
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=GREEN)
        if k > 0.5:
            d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)], fill=WHITE,
                   width=max(3, int(8 * k)), joint="curve")
    return finish_card(im, h + 20), h + 20


def card_alert(c, t):
    h = 140
    rv = ease_out(lin(t, c["t0"] + 0.05, c["t0"] + 0.45), 4)
    im, d = base_card(h, rv)
    tag_block(d, h, c["tag"], c["sub"], RED, t)
    if rv > 0.5:
        a = int(255 * lin(rv, 0.5, 1))
        d.text((340, 90), c["title"], font=font(F_XB, 38), fill=INK[:3] + (a,), anchor="lm")
        d.text((340, 136), c["text"], font=font(F_MED, 25), fill=MUTED[:3] + (a,), anchor="lm")
    return finish_card(im, h), h


def card_date(c, t):
    h = 140
    im, d = base_card(h)
    d.rounded_rectangle((70, 62, 170, 158), 16, fill=WHITE, outline=(226, 232, 240, 255), width=3)
    d.rounded_rectangle((70, 62, 170, 94), 16, fill=RED)
    d.rectangle((70, 80, 170, 94), fill=RED)
    d.text((120, 78), D["hearing_month"], font=font(F_BLACK, 22), fill=WHITE, anchor="mm")
    d.text((120, 127), D["hearing_day"], font=font(F_BLACK, 50), fill=INK, anchor="mm")
    d.text((200, 92), c["title"], font=font(F_XB, 38), fill=INK, anchor="lm")
    d.text((200, 136), c["text"], font=font(F_MED, 27), fill=MUTED, anchor="lm")
    # Säulen-Icon (Kongress)
    x = 40 + CARD_W - 120
    d.polygon([(x - 8, 92), (x + 42, 66), (x + 92, 92)], fill=(100, 116, 139, 255))
    for i in range(4):
        d.rectangle((x + i * 25, 98, x + i * 25 + 10, 142), fill=(100, 116, 139, 255))
    d.rectangle((x - 8, 144, x + 92, 152), fill=(100, 116, 139, 255))
    return finish_card(im, h), h


def card_follow(c, t):
    h = 140
    rv = ease_out(lin(t, c["t0"] + 0.05, c["t0"] + 0.45), 4)
    im, d = base_card(h, rv)
    tag_block(d, h, c["tag"], c["sub"], RED, t)
    if rv > 0.5:
        a = int(255 * lin(rv, 0.5, 1))
        d.text((340, 90), c["title"], font=font(F_XB, 38), fill=INK[:3] + (a,), anchor="lm")
        d.text((340, 136), c["text"], font=font(F_MED, 25), fill=MUTED[:3] + (a,), anchor="lm")
    return finish_card(im, h), h


CARD_FN = dict(breaking=card_breaking, ticker=card_ticker, mcap=card_mcap, vote=card_vote, alert=card_alert,
               date=card_date, follow=card_follow)
CARD_Y = dict(breaking=170, ticker=170, mcap=170, vote=170, alert=170, date=340, follow=170)


def draw_cards(frame, t):
    for c in CFG["cards"]:
        if not (c["t0"] <= t < c["t1"]):
            continue
        img, h = CARD_FN[c["type"]](c, t)
        kin = ease_out_back(lin(t, c["t0"], c["t0"] + 0.4), 1.4)
        kout = ease_in(lin(t, c["t1"] - 0.22, c["t1"]), 2)
        y = CARD_Y[c["type"]] - 40 - 60 * (1 - kin) - 80 * kout
        s = 0.92 + 0.08 * kin
        alpha = clamp(lin(t, c["t0"], c["t0"] + 0.18)) * (1 - kout)
        if s != 1:
            img = img.resize((int(img.width * s), int(img.height * s)), Image.LANCZOS)
        if alpha < 1:
            a = img.split()[3].point(lambda v: int(v * alpha))
            img.putalpha(a)
        x = CARD_X - 40 + int((CARD_W + 80) * (1 - s) / 2)
        frame.alpha_composite(img, (int(x), int(y)))


# ------------------------------------------------------------------ Untertitel
CAP_Y = 1420
CAP_SIZE = 84


def draw_captions(frame, t):
    caps = CFG["captions"]
    for i, c in enumerate(caps):
        t1 = c.get("t1", caps[i + 1]["t0"] if i + 1 < len(caps) else DUR)
        if not (c["t0"] <= t < t1):
            continue
        words = c["words"]
        f = font(F_BLACK, CAP_SIZE)
        tmp = ImageDraw.Draw(frame)
        sp = 34
        widths = [tmp.textlength(w.upper(), font=f) for w, _ in words]
        # Zeilen umbrechen (max 940 px)
        lines, cur, cw = [], [], 0
        for k, wd in enumerate(widths):
            if cur and cw + sp + wd > 940:
                lines.append(cur); cur, cw = [], 0
            cur.append(k); cw += (sp if cw else 0) + wd
        if cur:
            lines.append(cur)
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dl = ImageDraw.Draw(layer)
        fade_out = 1 - lin(t, t1 - 0.12, t1)
        for li, line in enumerate(lines):
            lw = sum(widths[k] for k in line) + sp * (len(line) - 1)
            x = (W - lw) / 2
            y = CAP_Y + li * (CAP_SIZE + 14) - (len(lines) - 1) * (CAP_SIZE + 14) / 2
            for k in line:
                w, wt = words[k]
                nxt = words[k + 1][1] if k + 1 < len(words) else t1
                if t < wt:
                    x += widths[k] + sp
                    continue
                pk = ease_out_back(lin(t, wt, wt + 0.16), 2.2)
                active = wt <= t < nxt
                col = KEYCOL.get(c["keys"].get(w, ""), WHITE)
                if not active and col == WHITE:
                    col = (255, 255, 255, 235)
                sc = (0.55 + 0.45 * pk) * (1.08 if active else 1.0)
                fs = font(F_BLACK, CAP_SIZE * sc)
                cx = x + widths[k] / 2
                yy = y + 18 * (1 - pk)
                a = int(255 * fade_out * clamp(pk * 1.5))
                # Kontur + weicher Schatten
                dl.text((cx, yy + 6), w.upper(), font=fs, fill=(0, 0, 0, int(a * 0.45)), anchor="mm")
                dl.text((cx, yy), w.upper(), font=fs, fill=col[:3] + (a,), anchor="mm", stroke_width=7,
                        stroke_fill=(15, 23, 42, a))
                x += widths[k] + sp
        sh = layer.filter(ImageFilter.GaussianBlur(1.2)) if False else layer
        frame.alpha_composite(sh)


# ------------------------------------------------------------------ Finish
VIG = None


def vignette():
    global VIG
    if VIG is None:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W * 0.75)) ** 2 + ((y - H / 2) / (H * 0.75)) ** 2)
        VIG = np.clip(1 - 0.22 * np.clip(r - 0.35, 0, 1) ** 1.6, 0.75, 1)[..., None]
    return VIG


def hblur(a, k):
    if k < 2:
        return a
    k = int(k)
    c = np.cumsum(np.pad(a, ((0, 0), (k, k), (0, 0)), mode="edge"), axis=1)
    return (c[:, 2 * k:] - c[:, :-2 * k])[:, :a.shape[1]] / (2 * k)


def post_3d(img, t):
    a = np.asarray(img).astype(np.float32)
    # Whip-Blur an Szenengrenzen
    bounds = [s["t0"] for s in CFG["scenes"][2:]] + [19.30]
    k = 0.0
    for b in bounds:
        dt = abs(t - b)
        if dt < 0.13:
            k = max(k, (1 - dt / 0.13) ** 1.5 * 70)
    if k > 1:
        a = hblur(a, k)
    # Flash GPU -> Studio (grüner Kern wird zu Weiß)
    fl = math.exp(-((t - 1.6) / 0.075) ** 2)
    if fl > 0.01:
        tint = np.array([235, 255, 240], np.float32)
        a = a * (1 - fl) + tint * fl
    a = a * vignette()
    # feines Filmkorn
    g = np.random.default_rng(int(t * 1000)).normal(0, 2.2, a.shape[:2])[..., None]
    a = np.clip(a + g, 0, 255)
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


def demo_label(frame):
    if not CFG["meta"].get("demo_label"):
        return
    d = ImageDraw.Draw(frame)
    d.text((W - 40, 1560), CFG["meta"]["demo_label_text"], font=font(F_SEMI, 24), fill=(100, 116, 139, 170), anchor="rm")


def compose(f):
    t = (f - 1) / FPS
    src = os.path.join(SRC, f"r_{f:04d}.png")
    img = Image.open(src).convert("RGB")
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.4, 55, 2))
    frame = post_3d(img, t)
    draw_cards(frame, t)
    draw_captions(frame, t)
    demo_label(frame)
    frame.convert("RGB").save(os.path.join(DST, f"c_{f:04d}.png"), compress_level=1)


def main():
    os.makedirs(DST, exist_ok=True)
    args = sys.argv[1:]
    if args and args[0] == "--frames":
        frames = [int(x) for x in args[1].split(",")]
    else:
        frames = range(1, NFRAMES + 1)
    for f in frames:
        compose(f)


if __name__ == "__main__":
    main()
