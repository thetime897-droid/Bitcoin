#!/usr/bin/env python3
"""Panda-Moderator hinter einem Börsenschreibtisch + TR-Retention-Karten dahinter, eigene Stimme, Mundbewegung.

    python3 tools/compose_tr_desk.py config.json out.mp4 [--stills 2.0,20.5]

Bildaufbau (1080×1920, weißer Hintergrund):
  oben     – TR-Karten aus tiktok-clips (--alpha), groß, automatisch eingepasst (`cards`)
  Mitte    – Panda sitzt hinter dem Tisch (nur sprechfähige Posen aus studio.TALK), Mund folgt der Stimme
             (toonfin.pandaface, 5 Öffnungen, auf 4 Frames gehalten), Blinzeln, Atmen, leichtes Nicken beim Sprechen
  unten    – Börsenschreibtisch: zwei Monitore mit animierten Charts, Tastatur, Tasse, Frontpanel mit Laufband,
             Untertiteln (Versalien, aktives Wort gelb) und „Keine Anlageberatung“
Zooms: `card` = Punch-in auf einen Kartenpunkt, `frame` = sanfter Kamera-Zoom auf den Panda. Ton: Stimme + leise
Clip-SFX + sehr leise Whooshs (nur bei Kamera-Zooms), −14 LUFS.
"""
import argparse, json, math, os, subprocess, sys, tempfile, wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
from compose_tr import card_bbox, chunks  # noqa: E402
from compose_tr_panda import word_time, ease, zoom_amount, clip_reader  # noqa: E402
from toonfin import pandaface  # noqa: E402
from toonfin.cine import cine_whoosh, SR  # noqa: E402

W, H, FPS = 1080, 1920, 30
TALK = {"mikrofon", "zeigen", "selbstbewusst", "cool", "kaffee", "entspannt", "zeigestock"}
BLINK = {"mikrofon", "selbstbewusst", "kaffee", "zeigestock"}
FONT = str(ROOT / "toonfin" / "fonts" / "InterDisplay-ExtraBold.otf")
FONT_B = str(ROOT / "toonfin" / "fonts" / "InterDisplay-Bold.otf")
INK = (14, 16, 20)
GREEN = (22, 199, 132)

# Tisch-Geometrie
TOP_BACK, TOP_FRONT, PANEL_BOT = 1398, 1436, 1728
DX0, DX1 = 28, W - 28


@lru_cache(maxsize=None)
def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def rr(d, box, r, **kw):
    d.rounded_rectangle(box, r, **kw)


def desk_base(mug=True):
    """Statischer Tisch (2× gezeichnet, dann verkleinert): Schatten, Platte, Frontpanel, Tastatur, Tasse."""
    S = 2
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    sh = Image.new("L", (W * S, H * S), 0)
    ImageDraw.Draw(sh).ellipse((60 * S, (PANEL_BOT - 10) * S, (W - 60) * S, (PANEL_BOT + 40) * S), fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(22 * S))
    shadow = Image.new("RGBA", sh.size, (20, 24, 32, 0)); shadow.putalpha(sh)
    im.alpha_composite(shadow)
    d = ImageDraw.Draw(im)
    s = lambda v: v * S
    # Platte (leichte Perspektive)
    d.polygon([(s(DX0 + 34), s(TOP_BACK)), (s(DX1 - 34), s(TOP_BACK)), (s(DX1), s(TOP_FRONT)), (s(DX0), s(TOP_FRONT))],
              fill=(54, 59, 70), outline=INK, width=s(4))
    d.line([(s(DX0 + 40), s(TOP_BACK + 5)), (s(DX1 - 40), s(TOP_BACK + 5))], fill=(92, 99, 113), width=s(3))
    # Frontpanel
    rr(d, (s(DX0), s(TOP_FRONT), s(DX1), s(PANEL_BOT)), s(26), fill=(24, 27, 33), outline=INK, width=s(4))
    d.rectangle((s(DX0 + 3), s(TOP_FRONT + 2), s(DX1 - 3), s(TOP_FRONT + 8)), fill=GREEN)
    rr(d, (s(DX0 + 22), s(TOP_FRONT + 20), s(DX1 - 22), s(TOP_FRONT + 56)), s(10), fill=(10, 12, 16))
    rr(d, (s(DX0 + 22), s(TOP_FRONT + 68), s(DX1 - 22), s(PANEL_BOT - 46)), s(18), fill=(17, 20, 25))
    # Tastatur + Maus + Tasse auf der Platte
    d.polygon([(s(398), s(TOP_BACK + 12)), (s(682), s(TOP_BACK + 12)), (s(692), s(TOP_FRONT - 6)), (s(388), s(TOP_FRONT - 6))],
              fill=(30, 33, 40), outline=INK, width=s(3))
    for r in range(3):
        y = TOP_BACK + 17 + r * 6.5
        d.line([(s(404 + r * 2), s(y)), (s(676 - r * 2), s(y))], fill=(78, 84, 96), width=s(2))
    d.ellipse((s(716), s(TOP_BACK + 14), s(746), s(TOP_FRONT - 8)), fill=(30, 33, 40), outline=INK, width=s(3))
    if not mug:
        return im.resize((W, H), Image.LANCZOS)
    rr(d, (s(296), s(TOP_BACK - 34), s(340), s(TOP_FRONT - 10)), s(8), fill=(250, 250, 250), outline=INK, width=s(4))
    d.arc((s(330), s(TOP_BACK - 24), s(356), s(TOP_BACK + 2)), -90, 90, fill=INK, width=s(4))
    d.rectangle((s(300), s(TOP_BACK - 18), s(336), s(TOP_BACK - 12)), fill=GREEN)
    return im.resize((W, H), Image.LANCZOS)


def monitor(t, x0, kind, seed):
    """Monitor auf dem Tisch mit animiertem Chart (generisch, ohne Zahlen)."""
    S = 2
    mw, mh = 228, 150
    y0 = TOP_BACK - 40 - mh - 70
    im = Image.new("RGBA", ((mw + 40) * S, (mh + 140) * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = lambda v: v * S
    ox, oy = 20, 10
    # Fuß + Hals
    d.rectangle((s(ox + mw / 2 - 9), s(oy + mh), s(ox + mw / 2 + 9), s(oy + mh + 62)), fill=(40, 44, 52), outline=INK, width=s(3))
    d.ellipse((s(ox + mw / 2 - 52), s(oy + mh + 54), s(ox + mw / 2 + 52), s(oy + mh + 72)), fill=(40, 44, 52), outline=INK, width=s(3))
    rr(d, (s(ox - 8), s(oy - 8), s(ox + mw + 8), s(oy + mh + 8)), s(14), fill=(18, 20, 24), outline=INK, width=s(4))
    rr(d, (s(ox), s(oy), s(ox + mw), s(oy + mh)), s(6), fill=(12, 18, 30))
    for g in range(1, 4):
        d.line([(s(ox + 6), s(oy + g * mh / 4)), (s(ox + mw - 6), s(oy + g * mh / 4))], fill=(28, 38, 56), width=s(1))
    rng = np.random.default_rng(seed)
    n = 26
    if kind == "line":
        base = np.cumsum(rng.normal(0.35, 1.0, n)); base = (base - base.min()) / (np.ptp(base) + 1e-6)
        prog = (t * 0.22) % 1.25
        k = int(min(n - 1, max(1, prog / 1.0 * (n - 1))))
        pts = [(s(ox + 10 + i * (mw - 20) / (n - 1)), s(oy + mh - 16 - base[i] * (mh - 40) + 3 * math.sin(t * 2 + i)))
               for i in range(k + 1)]
        if len(pts) > 1:
            fl = Image.new("RGBA", im.size, (0, 0, 0, 0))
            ImageDraw.Draw(fl).polygon(pts + [(pts[-1][0], s(oy + mh - 4)), (pts[0][0], s(oy + mh - 4))],
                                       fill=(22, 199, 132, 60))
            im.alpha_composite(fl)
            d.line(pts, fill=GREEN, width=s(4), joint="curve")
            r = 6 + 2 * math.sin(t * 6)
            d.ellipse((pts[-1][0] - s(r), pts[-1][1] - s(r), pts[-1][0] + s(r), pts[-1][1] + s(r)), fill=(120, 255, 200))
    else:
        price = 0.5
        for i in range(14):
            o = price; price = min(0.95, max(0.08, price + rng.normal(0.02, 0.09)))
            c = price + 0.015 * math.sin(t * 3 + i) if i == 13 else price
            hi, lo = max(o, c) + rng.uniform(0.02, 0.07), min(o, c) - rng.uniform(0.02, 0.07)
            x = ox + 14 + i * (mw - 28) / 13
            yy = lambda v: s(oy + mh - 12 - v * (mh - 30))
            col = GREEN if c >= o else (239, 68, 68)
            d.line([(s(x), yy(hi)), (s(x), yy(lo))], fill=col, width=s(2))
            d.rectangle((s(x - 4), yy(max(o, c)), s(x + 4), max(yy(min(o, c)), yy(max(o, c)) + s(2))), fill=col)
    # Glanz
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).polygon([(s(ox), s(oy)), (s(ox + mw * 0.45), s(oy)), (s(ox + mw * 0.2), s(oy + mh)), (s(ox), s(oy + mh))],
                               fill=(255, 255, 255, 16))
    im.alpha_composite(gl)
    im = im.resize((mw + 40, mh + 140), Image.LANCZOS)
    return im, (x0 - ox, y0 - oy)


def ticker_strip(text, t, w):
    f = font(24, True)
    unit = text + "   ●   "
    uw = int(f.getlength(unit))
    strip = Image.new("RGBA", (w, 36), (0, 0, 0, 0))
    d = ImageDraw.Draw(strip)
    off = -int((t * 70) % uw)
    x = off
    while x < w:
        d.text((x, 18), unit, font=f, fill=(196, 202, 214), anchor="lm")
        x += uw
    return strip


EMOJI = ROOT / "toonfin" / "emoji3d"


def load_audio(path, sr=SR):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(float)


def mouth_track_v2(v, words, nfr):
    """Lippen nach Silben: Öffnung = Lautheit × Vokal-Anteil (250–1100 Hz), zu in Wortpausen, kurze Schließer in
    Silbentälern, Wechsel auf 2 Frames (15 Hz) – lebendiger als reine Lautheit, ohne Flackern."""
    hop = SR / FPS
    n = 2048
    win = np.hanning(n)
    f = np.fft.rfftfreq(n, 1 / SR)
    vb, ab = (f >= 250) & (f < 1100), (f >= 150) & (f < 6000)
    db, vow = np.full(nfr, -90.0), np.zeros(nfr)
    for i in range(nfr):
        a = int(i * hop + hop / 2 - n / 2)
        seg = v[max(0, a):max(0, a) + n]
        if len(seg) < n:
            seg = np.pad(seg, (0, n - len(seg)))
        sp = np.abs(np.fft.rfft(seg * win)) ** 2
        tot = sp[ab].sum() + 1e-12
        db[i] = 10 * math.log10(tot / n + 1e-12)
        vow[i] = sp[vb].sum() / tot
    peak = np.percentile(db, 97)
    lev = np.clip((db - (peak - 28)) / 22, 0, 1)
    inword = np.zeros(nfr, bool)
    for w in words:
        inword[int(w["s"] * FPS):int(w["e"] * FPS) + 1] = True
    raw = lev * (0.45 + 0.75 * np.clip(vow, 0, 1))
    st = np.clip(np.round(raw * 4.4), 0, 4).astype(int)
    st[~inword & (lev < 0.35)] = 0
    sm = np.convolve(db, np.ones(3) / 3, mode="same")          # Silbentäler → kurz schließen
    for i in range(1, nfr - 1):
        if sm[i] < sm[i - 1] - 1.5 and sm[i] < sm[i + 1] - 1.5:
            st[i] = min(st[i], 1)
    out = st.copy()
    for i in range(0, nfr, 2):
        out[i:i + 2] = int(np.max(st[i:i + 2]))
    for i in range(2, nfr, 2):                                 # nie > 2 Stufen pro Wechsel (weicher Lippenlauf)
        if out[i] - out[i - 1] > 2:
            out[i:i + 2] = out[i - 1] + 2
    return out, lev


class Talker:
    def __init__(self, cfg, words, voice_wav, nfr):
        self.x, self.feet, self.h = cfg["panda"]["x"], cfg["panda"]["feet"], cfg["panda"]["h"]
        self.track = sorted((word_time(words, p), p["pose"]) for p in cfg["poses"])
        for _, p in self.track:
            if p not in TALK:
                raise SystemExit(f"Pose '{p}' kann nicht sprechen (nur {sorted(TALK)}).")
        v = load_audio(voice_wav)
        self.mouth, lev = mouth_track_v2(v, words, nfr)
        sm = np.convolve(lev, np.ones(3) / 3, mode="same")
        # betonte Silben (lokale Maxima mit Abstand) → kleines Kopfnicken
        self.accents = [i / FPS for i in range(2, nfr - 2)
                        if sm[i] > 0.72 and sm[i] == sm[i - 2:i + 3].max()]
        acc, last = [], -1
        for a in self.accents:
            if a - last > 0.32:
                acc.append(a); last = a
        self.accents = acc
        self.level = sm
        rng = np.random.default_rng(7)
        self.blinks, tb = [], 1.2
        while tb < nfr / FPS:
            self.blinks.append(tb); tb += rng.uniform(2.4, 4.2)

    @lru_cache(maxsize=128)
    def sprite(self, pose, state, blink):
        im = pandaface.talking(pose, int(state))
        if blink and pose in BLINK:
            im = pandaface.blink(im, pose, 1.0)
        im = im.crop(im.getbbox())
        s = self.h / im.height
        im = im.resize((round(im.width * s), self.h), Image.LANCZOS)
        a = np.asarray(im)[..., 3]
        xs = np.where(a[int(self.h * 0.9):].max(0) > 40)[0]
        return im, (xs[0] + xs[-1]) / 2

    LEAN = {"zeigestock": -2.2, "zeigen": -1.6, "cool": 1.2, "kaffee": 0.8, "entspannt": 1.0}

    def draw(self, canvas, fr):
        t = fr / FPS
        cur, prev, tc = self.track[0][1], self.track[0][1], -9.0
        for ts, p in self.track:
            if t >= ts:
                prev, cur, tc = cur, p, ts
        u = (t - tc) / 0.3
        pose = prev if u < 0.3 else cur
        blink = any(0 <= t - b < 0.1 for b in self.blinks)
        im, fx = self.sprite(pose, int(self.mouth[min(fr, len(self.mouth) - 1)]), blink)
        # Gestik: Atmen, Nicken auf betonte Silben, Neigung je Pose, sanftes Wiegen beim Sprechen
        lvl = float(self.level[min(fr, len(self.level) - 1)])
        nod = sum(math.exp(-((t - a - 0.06) / 0.075) ** 2) for a in self.accents if abs(t - a) < 0.4)
        dy = 7 * nod - 3 * lvl
        lean_to = self.LEAN.get(cur, 0.0)
        lean_from = self.LEAN.get(prev, 0.0)
        ang = lean_from + (lean_to - lean_from) * ease(u) + 0.9 * math.sin(t * 1.7) * (0.4 + lvl) - 1.2 * nod * 0
        sy = 1 + 0.006 * math.sin(2 * math.pi * t / 3.1) - 0.012 * nod
        if 0 <= u < 1:                                           # Posenwechsel: Squash + kleiner Sitz-Hüpfer
            sy *= 1 - 0.06 * math.sin(2 * math.pi * u) * (1 - u)
            dy -= 16 * math.sin(math.pi * max(0.0, (u - 0.3) / 0.7)) if u > 0.3 else 0
        if abs(sy - 1) > 1e-3:
            im = im.resize((im.width, max(1, round(im.height * sy))), Image.BICUBIC)
        if abs(ang) > 0.05:
            # Drehung um die Hüfte (Höhe des Tisches), damit der Oberkörper sich neigt
            pivot = (fx, im.height * 0.78)
            im = im.rotate(ang, resample=Image.BICUBIC, center=pivot, expand=False)
        canvas.alpha_composite(im, (round(self.x - fx), round(self.feet - im.height + dy)))


def caption_layer(cs, t):
    """Untertitel als eigene Ebene (nach der Kamera), dunkle Pille = Tisch-Panel-Farbe."""
    cur = None
    for c in cs:
        if c[0]["s"] - 0.05 <= t:
            cur = c
    if cur is None or t > cur[-1]["e"] + 1.2:
        return None
    act = max([i for i, w in enumerate(cur) if w["s"] <= t + 0.03] or [0])
    size = 58
    toks = [w["w"].upper() for w in cur]
    f = font(size); sp = f.getlength(" ")
    tw = sum(f.getlength(x) for x in toks) + sp * (len(toks) - 1)
    if tw > 900:
        size = int(size * 900 / tw); f = font(size); sp = f.getlength(" ")
        tw = sum(f.getlength(x) for x in toks) + sp * (len(toks) - 1)
    k = ease((t - cur[0]["s"]) / 0.12)
    lay = Image.new("RGBA", (W, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    rr(d, (DX0 + 22, 0, DX1 - 22, 150), 18, fill=(17, 20, 25, 255))            # = Innenfeld des Tisch-Panels
    x = W / 2 - tw / 2
    pop = 1 + 0.08 * (1 - ease((t - cur[act]["s"]) / 0.1))
    for i, tok in enumerate(toks):
        col = (255, 212, 0) if i == act else (255, 255, 255)
        if i == act and pop > 1.001:
            fb = font(int(size * pop))
            d.text((x + f.getlength(tok) / 2, 75 + 6 * (1 - k)), tok, font=fb, fill=col + (int(255 * k),), anchor="mm")
        else:
            d.text((x, 75 + 6 * (1 - k)), tok, font=f, fill=col + (int(255 * k),), anchor="lm")
        x += f.getlength(tok) + sp
    return lay


@lru_cache(maxsize=None)
def emoji(name, size):
    im = Image.open(EMOJI / f"{name}_3d.png").convert("RGBA")
    return im.resize((size, size), Image.LANCZOS)


def draw_sticker(canvas, st, t):
    """3D-Icon ploppt mit Drehung neben dem Panda-Kopf auf, schwebt, ploppt weg."""
    a, b = st["t"], st["t"] + st.get("dur", 1.7)
    if not (a <= t <= b + 0.2):
        return
    u_in = (t - a) / 0.28
    k = 1.0
    if u_in < 1:
        uu = min(1.0, max(0.0, u_in)) - 1
        k = 1 + 2.7 * uu ** 3 + 1.7 * uu ** 2                     # back-ease
    if t > b:
        k *= max(0.0, 1 - ease((t - b) / 0.2))
    if k <= 0.02:
        return
    size = st.get("size", 170)
    im = emoji(st["emoji"], size)
    s = max(1, round(size * k))
    im = im.resize((s, s), Image.BICUBIC)
    rot = (1 - min(1.0, max(0.0, u_in))) * (-35 if st.get("side", "r") == "r" else 35) + 6 * math.sin(t * 2.3)
    im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    cx = 215 if st.get("side", "r") == "l" else 865
    cy = 1050 + 10 * math.sin(t * 2.0 + cx)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh.putalpha(im.getchannel("A").point(lambda v: int(v * 0.18)).filter(ImageFilter.GaussianBlur(8)))
    canvas.alpha_composite(sh, (round(cx - im.width / 2 + 6), round(cy - im.height / 2 + 14)))
    canvas.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))


def draw_burst(canvas, bu, t):
    """Münzregen: Münzen springen aus dem Icon und fallen mit Drehung."""
    dt = t - bu["t"]
    if not (0 <= dt <= 1.3):
        return
    rng = np.random.default_rng(int(bu["t"] * 100))
    cx = 215 if bu.get("side", "r") == "l" else 865
    for i in range(bu.get("n", 11)):
        ang = rng.uniform(-2.6, -0.5)
        sp = rng.uniform(520, 900)
        vx, vy = math.cos(ang) * sp * (1 if rng.random() > 0.5 else -1), math.sin(ang) * sp
        x = cx + vx * dt; y = 1050 + vy * dt + 1500 * dt * dt
        sz = int(rng.uniform(48, 72))
        im = emoji(bu.get("emoji", "coin"), sz).rotate(dt * rng.uniform(-400, 400), resample=Image.BICUBIC, expand=True)
        fade = 1 - ease((dt - 0.9) / 0.4)
        if fade < 1:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * fade)))
        canvas.alpha_composite(im, (round(x - im.width / 2), round(y - im.height / 2)))


def swish(dur, up, seed):
    """Zoom-Sound wie in Referenz: kurzer, heller Luft-Swish (zoom rein: steigt an, zoom raus: fällt ab)."""
    if up:
        return cine_whoosh(dur, seed=seed, lo=700, hi=7500, peak=0.62, body=0.25)
    return cine_whoosh(dur, seed=seed + 50, lo=500, hi=5200, peak=0.22, body=0.35)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config"); ap.add_argument("out"); ap.add_argument("--stills")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    base = Path(a.config).parent
    rp = lambda p: p if os.path.isabs(p) else str((base / p).resolve())
    sb = json.load(open(rp(cfg["storyboard"])))
    words = json.load(open(rp(cfg["words"])))["words"]
    tmp = tempfile.mkdtemp(prefix="trd_")
    cc = {"center": 520, "top": 110, "bottom": 915, "max_w": 960, **cfg.get("cards", {})}
    CX0, CX1 = 37, 1057

    clips, t0 = [], 0.0
    for sc in sb["scenes"]:
        mov = sorted(Path(rp(cfg["clips"])).glob(f"{sc['id']}-*.mov"))[0]
        d = float(sc["duration"])
        y0, y1 = card_bbox(str(mov), d, tmp)
        s = min(cc["max_w"] / (CX1 - CX0), (cc["bottom"] - cc["top"]) / max(1, y1 - y0))
        cy = min(max(cc["center"], cc["top"] + (y1 - y0) * s / 2), cc["bottom"] - (y1 - y0) * s / 2)
        clips.append(dict(mov=str(mov), start=t0, dur=d, y0=y0, y1=y1, s=s, cy=cy))
        t0 += d
    total = t0
    nfr = int(round(total * FPS))
    zooms = [dict(z, t=word_time(words, z)) for z in cfg.get("zooms", [])]
    stickers = [dict(s_, t=word_time(words, s_)) for s_ in cfg.get("stickers", [])]
    bursts = [dict(b_, t=word_time(words, b_)) for b_ in cfg.get("bursts", [])]
    for side in ("l", "r"):                                       # Sticker einer Seite enden, wenn der nächste kommt
        ss = sorted([x for x in stickers if x.get("side", "r") == side], key=lambda x: x["t"])
        for x, y in zip(ss, ss[1:]):
            x["dur"] = min(x.get("dur", 1.7), y["t"] - x["t"] - 0.22)
    talker = Talker(cfg, words, rp(cfg["voice"]), nfr)
    desk = desk_base()
    cs = chunks(words, cfg.get("cap_words", 3), cfg.get("cap_chars", 22))
    tick = cfg.get("ticker", "PANDA_INVESTIERT")
    disc = Image.new("RGBA", (400, 30), (0, 0, 0, 0))
    ImageDraw.Draw(disc).text((400, 15), "KEINE ANLAGEBERATUNG", font=font(19, True), fill=(120, 128, 142), anchor="rm")

    # Kamera wie Referenz: weich rein (~0,45 s), schneller raus (~0,35 s)
    MODES = {"wide": (1.0, None), "news": (cfg.get("news_scale", 1.17), "card"),
             "panda": (cfg.get("panda_scale", 1.24), (W / 2, 1330))}
    shots = sorted((word_time(words, s_), s_["mode"]) for s_ in cfg.get("shots", []))
    if not shots or shots[0][0] > 0:
        shots.insert(0, (0.0, "wide"))

    def scene_at(t):
        for k, c in enumerate(clips):
            if c["start"] <= t < c["start"] + c["dur"] or k == len(clips) - 1:
                return k

    def cam_params(mode, t):
        sc_, pv = MODES[mode]
        if pv == "card":
            c = clips[scene_at(t)]
            top = c["cy"] - (c["y1"] - c["y0"]) * c["s"] / 2
            pv = (W / 2, min(c["cy"] + 40, (sc_ * top - 24) / (sc_ - 1)))
        return sc_, pv or (W / 2, H / 2)

    def camera(t):
        i = max(k for k, (ts, _) in enumerate(shots) if ts <= t + 1e-6)
        ts, mode = shots[i]
        prevm = shots[i - 1][1] if i > 0 else mode
        s1, p1 = cam_params(mode, t)
        s0, p0 = cam_params(prevm, t)
        zoom_in = s1 > s0
        dur = 0.45 if zoom_in else 0.35
        u = (t - ts) / dur
        if u >= 1 or i == 0:
            k = 1.0
        elif zoom_in:
            k = 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2     # ease-in-out (cubic)
        else:
            k = 1 - (1 - u) ** 3                                         # ease-out (schnell raus)
        s = s0 + (s1 - s0) * k
        px, py = p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k
        hold = max(0.0, t - ts - dur)
        s *= 1 + 0.008 * min(hold, 3.0)                                  # ruhiger Push im Halten
        return s, (px, py)

    def compose(fr, card):
        t = fr / FPS
        ci = scene_at(t)
        c = clips[ci]
        canvas = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        reg = card.crop((0, c["y0"], W, c["y1"] + 1))
        loc = t - c["start"]
        # Lichtwisch über die neue Karte
        if 0.35 <= loc <= 1.0:
            u = (loc - 0.35) / 0.65
            rw_, rh_ = reg.size
            xx = np.arange(rw_)[None, :] + np.arange(rh_)[:, None] * 0.5
            pos = -300 + (rw_ + rh_ * 0.5 + 600) * ease(u)
            band = np.clip(1 - np.abs(xx - pos) / 120, 0, 1) * 0.28
            al = np.asarray(reg.getchannel("A"), float) / 255
            sh = Image.new("RGBA", reg.size, (255, 255, 255, 0))
            sh.putalpha(Image.fromarray((band * al * 255).astype(np.uint8)))
            reg = reg.copy(); reg.alpha_composite(sh)
        bs = c["s"] * (1 + 0.02 * ease(loc / c["dur"]))
        s, fx, fy = bs, 0.5, 0.5
        fs, (px, py) = camera(t)
        damp = max(0.0, 1 - (fs - 1) / 0.08)            # Karten-Punch nur, wenn die Kamera nicht schon nah ist
        for z, k in zoom_amount([z for z in zooms if z.get("kind", "card") == "card"], t):
            k *= damp
            s *= 1 + (z.get("scale", 1.08) - 1) * k
            fx += (z.get("focus", [0.5, 0.5])[0] - fx) * k
            fy += (z.get("focus", [0.5, 0.5])[1] - fy) * k
        ex = c["start"] + c["dur"] - t                                   # Abgang: Karte schrumpft weg (wie Referenz)
        out_k = ease((0.2 - ex) / 0.2) if ex < 0.2 and ci < len(clips) - 1 else 0.0
        s = min(s, 1040 / (CX1 - CX0)) * (1 - 0.75 * out_k)
        rw, rh = reg.size
        nw, nh = max(1, round(rw * s)), max(1, round(rh * s))
        im = reg.resize((nw, nh), Image.BICUBIC)
        if out_k > 0:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * (1 - out_k))))
        bx, by = W / 2 - rw * bs / 2, c["cy"] - rh * bs / 2
        ox, oy = bx + fx * rw * bs - fx * nw, by + fy * rh * bs - fy * nh
        if out_k > 0:
            ox, oy = W / 2 - nw / 2, c["cy"] - nh / 2
        l, r = ox + CX0 * s, ox + CX1 * s
        ox += max(0, 20 - l) - max(0, r - (W - 20))
        oy = min(max(oy, 30), cc["bottom"] + 20 - nh)
        canvas.alpha_composite(im, (round(ox), round(oy)))
        for x0, kind, seed in ((52, "line", 3), (W - 52 - 228, "candles", 11)):
            m, pos = monitor(t, x0, kind, seed)
            canvas.alpha_composite(m, pos)
        talker.draw(canvas, fr)
        canvas.alpha_composite(desk)
        st = ticker_strip(tick, t, DX1 - DX0 - 60)
        canvas.alpha_composite(st, (DX0 + 30, TOP_FRONT + 20))
        canvas.alpha_composite(disc, (DX1 - 30 - 400, PANEL_BOT - 40))
        for st_ in stickers:
            draw_sticker(canvas, st_, t)
        for bu in bursts:
            draw_burst(canvas, bu, t)
        if fs > 1.0005:
            cw, ch = W / fs, H / fs
            x0 = min(max(0, px - px / fs), W - cw); y0 = min(max(0, py - py / fs), H - ch)
            canvas = canvas.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        cap = caption_layer(cs, t)
        if cap is not None:
            canvas.alpha_composite(cap, (0, round((TOP_FRONT + 68 + PANEL_BOT - 46) / 2 - 75)))
        elif fs > 1.0005:
            blank = Image.new("RGBA", (DX1 - DX0 - 44, 150), (0, 0, 0, 0))
            rr(ImageDraw.Draw(blank), (0, 0, blank.width - 1, 149), 18, fill=(17, 20, 25, 255))
            canvas.alpha_composite(blank, (DX0 + 22, round((TOP_FRONT + 68 + PANEL_BOT - 46) / 2 - 75)))
        return canvas.convert("RGB")

    if a.stills:
        for ts in [float(x) for x in a.stills.split(",")]:
            c = clips[scene_at(ts)]
            png = os.path.join(tmp, "st.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts - c['start']:.3f}", "-i", c["mov"],
                            "-frames:v", "1", "-pix_fmt", "rgba", png], check=True)
            out = Path(a.out).with_suffix("").as_posix() + f"_still_{ts:.1f}.png"
            compose(int(ts * FPS), Image.open(png).convert("RGBA")).save(out)
            print(out)
        return

    # Ton: Stimme + leise Clip-SFX + Zoom-Swishs (wie Referenz) + Pop für Icons + Münzen
    fxt = np.zeros(int((total + 1) * SR))

    def put(sig, at, gain):
        a0 = max(0, int(at * SR))
        seg = sig[: max(0, len(fxt) - a0)] * gain
        fxt[a0:a0 + len(seg)] += seg
    for k, (ts, mode) in enumerate(shots[1:], 1):
        zin = MODES[mode][0] > MODES[shots[k - 1][1]][0]
        sw = swish(0.42 if zin else 0.34, zin, k)
        put(sw, ts - (0.24 if zin else 0.06), cfg.get("swish_gain", 0.3))
    pop = load_audio(ROOT / "toonfin" / "sfx" / "uisfx" / "card_pop.ogg")
    for st_ in stickers:
        put(pop / (np.abs(pop).max() + 1e-9), st_["t"], cfg.get("pop_gain", 0.16))
    coin = load_audio(ROOT / "toonfin" / "sfx" / "uisfx" / "reward.ogg")
    for bu in bursts:
        put(coin / (np.abs(coin).max() + 1e-9), bu["t"] + 0.05, cfg.get("coin_gain", 0.14))
    fxw = os.path.join(tmp, "fx.wav")
    with wave.open(fxw, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(fxt, -1, 1) * 32767).astype("<i2").tobytes())
    ins, fc, mix = [], [], []
    sfx_db = cfg.get("sfx_db", -9)
    for k, c in enumerate(clips):
        ins += ["-i", c["mov"]]
        ms = int(c["start"] * 1000)
        fc.append(f"[{k}:a]aresample=48000,volume={sfx_db}dB,adelay={ms}|{ms}[s{k}]"); mix.append(f"[s{k}]")
    n = len(clips)
    ins += ["-i", rp(cfg["voice"]), "-i", fxw]
    fc.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo[vo]")
    fc.append(f"[{n + 1}:a]aresample=48000,aformat=channel_layouts=stereo[fx]")
    fc.append(f"[vo][fx]{''.join(mix)}amix=inputs={n + 2}:normalize=0:duration=first,apad,atrim=0:{total:.3f}[m]")
    mixw = os.path.join(tmp, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[m]", mixw], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", mixw, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", mixw, "-vf", "format=yuv420p",
                            "-af", f"{ln},aresample=48000", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
                            "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}", "-movflags", "+faststart", a.out],
                           stdin=subprocess.PIPE)
    fr = 0
    for c in clips:
        nloc = int(round((c["start"] + c["dur"]) * FPS)) - fr
        last = None
        rd = clip_reader(c["mov"])
        for _ in range(nloc):
            last = next(rd, last)
            enc.stdin.write(compose(fr, last).tobytes())
            fr += 1
            if fr % 300 == 0:
                print(f"  {fr}/{nfr}", flush=True)
        rd.close()
    enc.stdin.close(); enc.wait()
    print("→", a.out, f"({total:.2f}s, {fr} Frames)")


if __name__ == "__main__":
    main()
