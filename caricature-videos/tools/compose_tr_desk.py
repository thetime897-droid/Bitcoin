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


def desk_base():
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


class Talker:
    def __init__(self, cfg, words, voice_wav, nfr):
        self.x, self.feet, self.h = cfg["panda"]["x"], cfg["panda"]["feet"], cfg["panda"]["h"]
        self.track = sorted((word_time(words, p), p["pose"]) for p in cfg["poses"])
        for _, p in self.track:
            if p not in TALK:
                raise SystemExit(f"Pose '{p}' kann nicht sprechen (nur {sorted(TALK)}).")
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", voice_wav, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                             capture_output=True, check=True).stdout
        v = np.frombuffer(raw, np.float32).astype(float)
        self.mouth = pandaface.mouth_track(v, SR, nfr, FPS)
        hop = SR / FPS
        lv = np.array([np.sqrt(np.mean(v[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-9) for i in range(nfr)])
        lv = np.clip((20 * np.log10(lv) + 42) / 30, 0, 1)
        self.level = np.convolve(lv, np.ones(5) / 5, mode="same")
        rng = np.random.default_rng(7)
        self.blinks, tb = [], 1.2
        while tb < nfr / FPS:
            self.blinks.append(tb); tb += rng.uniform(2.6, 4.4)

    @lru_cache(maxsize=96)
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

    def draw(self, canvas, fr):
        t = fr / FPS
        cur, prev, tc = self.track[0][1], self.track[0][1], -9.0
        for ts, p in self.track:
            if t >= ts:
                prev, cur, tc = cur, p, ts
        u = (t - tc) / 0.34
        pose = prev if u < 0.25 else cur
        blink = any(0 <= t - b < 0.11 for b in self.blinks)
        im, fx = self.sprite(pose, int(self.mouth[min(fr, len(self.mouth) - 1)]), blink)
        sy = 1 + 0.006 * math.sin(2 * math.pi * t / 3.1)
        dy = -5 * float(self.level[min(fr, len(self.level) - 1)])           # leichtes Nicken beim Sprechen
        if 0 <= u < 1:
            sy *= 1 - 0.05 * math.sin(2 * math.pi * u) * (1 - u)
            dy -= 12 * math.sin(math.pi * max(0.0, (u - 0.25) / 0.75)) if u > 0.25 else 0
        if abs(sy - 1) > 1e-3:
            im = im.resize((im.width, max(1, round(im.height * sy))), Image.BICUBIC)
        canvas.alpha_composite(im, (round(self.x - fx), round(self.feet - im.height + dy)))


def draw_caption(canvas, cs, t):
    cur = None
    for c in cs:
        if c[0]["s"] - 0.05 <= t:
            cur = c
    if cur is None or t > cur[-1]["e"] + 1.2:
        return
    act = max([i for i, w in enumerate(cur) if w["s"] <= t + 0.03] or [0])
    f = font(56)
    toks = [w["w"].upper() for w in cur]
    sp = f.getlength(" ")
    tw = sum(f.getlength(x) for x in toks) + sp * (len(toks) - 1)
    scale = min(1.0, (DX1 - DX0 - 90) / tw)
    if scale < 1:
        f = font(int(56 * scale)); sp = f.getlength(" ")
        tw = sum(f.getlength(x) for x in toks) + sp * (len(toks) - 1)
    d = ImageDraw.Draw(canvas)
    k = ease((t - cur[0]["s"]) / 0.12)
    x, y = W / 2 - tw / 2, (TOP_FRONT + 68 + PANEL_BOT - 46) / 2 + 8 * (1 - k)
    for i, tok in enumerate(toks):
        col = (255, 212, 0) if i == act else (255, 255, 255)
        d.text((x, y), tok, font=f, fill=col + (int(255 * k),), anchor="lm")
        x += f.getlength(tok) + sp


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
    cc = {"center": 520, "top": 120, "bottom": 905, "max_w": 900, **cfg.get("cards", {})}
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
    talker = Talker(cfg, words, rp(cfg["voice"]), nfr)
    desk = desk_base()
    cs = chunks(words, cfg.get("cap_words", 3), cfg.get("cap_chars", 22))
    tick = cfg.get("ticker", "PANDA_INVESTIERT")
    disc = Image.new("RGBA", (400, 30), (0, 0, 0, 0))
    ImageDraw.Draw(disc).text((400, 15), "KEINE ANLAGEBERATUNG", font=font(19, True), fill=(120, 128, 142), anchor="rm")

    def scene_at(t):
        for k, c in enumerate(clips):
            if c["start"] <= t < c["start"] + c["dur"] or k == len(clips) - 1:
                return k

    def compose(fr, card):
        t = fr / FPS
        c = clips[scene_at(t)]
        canvas = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        reg = card.crop((0, c["y0"], W, c["y1"] + 1))
        loc = (t - c["start"]) / c["dur"]
        bs = c["s"] * (1 + 0.02 * ease(loc))
        s, fx, fy = bs, 0.5, 0.5
        for z, k in zoom_amount([z for z in zooms if z.get("kind", "card") == "card"], t):
            s *= 1 + (z.get("scale", 1.08) - 1) * k
            fx += (z.get("focus", [0.5, 0.5])[0] - fx) * k
            fy += (z.get("focus", [0.5, 0.5])[1] - fy) * k
        s = min(s, 1040 / (CX1 - CX0))
        rw, rh = reg.size
        nw, nh = round(rw * s), round(rh * s)
        im = reg.resize((nw, nh), Image.BICUBIC)
        bx, by = W / 2 - rw * bs / 2, c["cy"] - rh * bs / 2
        ox, oy = bx + fx * rw * bs - fx * nw, by + fy * rh * bs - fy * nh
        l, r = ox + CX0 * s, ox + CX1 * s
        ox += max(0, 20 - l) - max(0, r - (W - 20))
        oy = min(max(oy, 40), cc["bottom"] + 20 - nh)
        canvas.alpha_composite(im, (round(ox), round(oy)))
        for x0, kind, seed in ((52, "line", 3), (W - 52 - 228, "candles", 11)):
            m, pos = monitor(t, x0, kind, seed)
            canvas.alpha_composite(m, pos)
        talker.draw(canvas, fr)
        canvas.alpha_composite(desk)
        st = ticker_strip(tick, t, DX1 - DX0 - 60)
        canvas.alpha_composite(st, (DX0 + 30, TOP_FRONT + 20))
        canvas.alpha_composite(disc, (DX1 - 30 - 400, PANEL_BOT - 40))
        draw_caption(canvas, cs, t)
        fs = 1.0
        for z, k in zoom_amount([z for z in zooms if z.get("kind") == "frame"], t):
            fs *= 1 + (z.get("scale", 1.08) - 1) * k
        fs *= 1 + 0.012 * math.sin(2 * math.pi * t / 11)                 # ruhige Kamera-Atmung
        if fs > 1.0005:
            px, py = cfg.get("frame_pivot", [W / 2, 1180])
            cw, ch = W / fs, H / fs
            x0 = min(max(0, px - px / fs), W - cw); y0 = min(max(0, py - py / fs), H - ch)
            canvas = canvas.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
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

    # Ton: Stimme + leise Clip-SFX + sehr leise Whooshs auf Kamera-Zooms
    fxt = np.zeros(int((total + 1) * SR))
    for k, z in enumerate(zooms):
        if z.get("kind") != "frame":
            continue
        wsh = cine_whoosh(0.6, seed=k) * cfg.get("whoosh_gain", 0.14)
        a0 = max(0, int((z["t"] - 0.3) * SR))
        fxt[a0:a0 + len(wsh)] += wsh[: len(fxt) - a0]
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
