#!/usr/bin/env python3
"""TR-Retention-Clips + Panda (ganzer Körper, immer mit Beinen und Schuhen) + Zooms → fertiger Short.

    python3 tools/compose_tr_panda.py config.json out.mp4 [--stills 2.0,9.5]

Config (Beispiel `examples/nvidia_huang_tr_panda.json`):
  storyboard, clips, voice, words          – wie tools/compose_tr.py (Clips aus tiktok-clips, --alpha)
  panda: {x, feet, h}                      – Mitte x, Fußlinie y, Körperhöhe px (Panda steht immer ganz im Bild)
  poses: [{word|at, pose}]                 – Posenwechsel (Squash + kleiner Hüpfer); nur FULL_BODY-Posen erlaubt
  zooms: [{word|at, scale, hold, focus:[fx,fy], kind:"card"|"frame"}]
         card  = Punch-in auf die Karte (Fokuspunkt relativ zur Karte), Panda bleibt ruhig
         frame = Reaktions-Zoom aufs ganze Bild um die Füße des Pandas (Füße bleiben im Bild)
  cards: {center, top, bottom}             – Kartenbereich (Karten werden zentriert und notfalls verkleinert)
  captions: {x, y, size, n, max_chars}
"""
import argparse, json, math, os, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
from compose_tr import card_bbox, write_ass  # noqa: E402
from toonfin.cine import cine_whoosh, SR  # noqa: E402

W, H, FPS = 1080, 1920, 30
# Posen, bei denen Beine und Schuhe vollständig und sauber gezeichnet sind (Nutzerwunsch: immer mit Schuhen).
FULL_BODY = {"augenzwinkern", "begeistert", "cool", "entspannt", "hoodie_daumen", "laptop", "nachdenklich",
             "selbstbewusst", "tipp_geben", "traurig", "ueberrascht", "winken", "wuetend", "zeigen", "zeigestock"}


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def ease_out_back(u, k=1.6):
    u = min(1.0, max(0.0, u)) - 1
    return 1 + (k + 1) * u ** 3 + k * u ** 2


def word_time(words, spec):
    if "at" in spec:
        return float(spec["at"])
    key, n = spec["word"].lower(), spec.get("n", 1)
    for w in words:
        if w["w"].lower().strip(".,:!?'\"“„") .startswith(key):
            n -= 1
            if n == 0:
                return w["s"]
    raise SystemExit(f"Wort nicht gefunden: {spec['word']}")


class Panda:
    def __init__(self, cfg, poses, words):
        self.x, self.feet, self.h = cfg["x"], cfg["feet"], cfg["h"]
        self.img = {}
        for p in {p["pose"] for p in poses}:
            if p not in FULL_BODY:
                raise SystemExit(f"Pose '{p}' zeigt nicht den ganzen Körper mit Schuhen – nicht erlaubt.")
            im = Image.open(ROOT / "toonfin" / "panda" / f"{p}.png").convert("RGBA")
            im = im.crop(im.getbbox())
            s = self.h / im.height
            im = im.resize((round(im.width * s), self.h), Image.LANCZOS)
            a = np.asarray(im)[..., 3]
            xs = np.where(a[int(self.h * 0.9):].max(0) > 40)[0]          # Füße: unterste 10 %
            self.img[p] = (im, (xs[0] + xs[-1]) / 2 / im.width)
        self.track = sorted((word_time(words, p), p["pose"]) for p in poses)
        sh = Image.new("L", (420, 90), 0)
        from PIL import ImageDraw
        ImageDraw.Draw(sh).ellipse((40, 25, 380, 65), fill=255)
        self.shadow = sh.filter(ImageFilter.GaussianBlur(12))

    def draw(self, canvas, t):
        cur, tc = self.track[0][1], -9.0
        prev = cur
        for ts, p in self.track:
            if t >= ts:
                prev, cur, tc = cur, p, ts
        u = (t - tc) / 0.38
        pose = prev if u < 0.22 else cur
        sy, sx, dy = 1.0, 1.0, 0.0
        if 0 <= u < 1:                                   # Squash → Hüpfer → Landen
            sy = 1 - 0.075 * math.sin(2 * math.pi * u) * (1 - u)
            sx = 1 / math.sqrt(sy)
            dy = -24 * math.sin(math.pi * max(0, (u - 0.2) / 0.8)) if u > 0.2 else 0
        sy *= 1 + 0.007 * math.sin(2 * math.pi * t / 2.7)   # Atmen
        if t < 0.4:                                       # Auftritt
            k = ease_out_back(t / 0.4)
            sx *= max(0.05, k); sy *= max(0.05, k)
        im, fxr = self.img[pose]
        w, h = max(1, round(im.width * sx)), max(1, round(im.height * sy))
        if (w, h) != im.size:
            im = im.resize((w, h), Image.BICUBIC)
        lift = max(0.0, -dy) / 24
        sw = round(self.shadow.width * (1 - 0.25 * lift) * min(1, sx))
        sh = self.shadow.resize((max(1, sw), self.shadow.height))
        shade = Image.new("RGBA", sh.size, (20, 24, 32, 0)); shade.putalpha(sh.point(lambda v: int(v * 0.26)))
        canvas.alpha_composite(shade, (round(self.x - sw / 2), round(self.feet - 45)))
        canvas.alpha_composite(im, (max(8, round(self.x - w * fxr)), round(self.feet - h + dy)))


def zoom_amount(zs, t):
    """Summe aller Zoom-Anteile (0..1 je Zoom) zur Zeit t."""
    out = []
    for z in zs:
        a, hold = z["t"], z.get("hold", 0.9)
        if a - 0.02 <= t <= a + hold + 0.4:
            k = ease((t - a) / 0.22) if t < a + hold else 1 - ease((t - a - hold) / 0.4)
            out.append((z, k))
    return out


def clip_reader(mov):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", mov, "-f", "rawvideo", "-pix_fmt", "rgba", "-r", str(FPS), "-"],
                         stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W * H * 4)
        if len(b) < W * H * 4:
            break
        yield Image.frombuffer("RGBA", (W, H), b, "raw", "RGBA", 0, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config"); ap.add_argument("out"); ap.add_argument("--stills")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    base = Path(a.config).parent
    rp = lambda p: str((base / p).resolve()) if not os.path.isabs(p) else p
    sb = json.load(open(rp(cfg["storyboard"])))
    words = json.load(open(rp(cfg["words"])))["words"]
    tmp = tempfile.mkdtemp(prefix="trp_")
    cc = {"center": 590, "top": 190, "bottom": 1000, "max_w": 880, **cfg.get("cards", {})}
    CX0, CX1 = 37, 1057                       # Kartenränder im TR-Clip (x)

    clips, t0 = [], 0.0
    for i, sc in enumerate(sb["scenes"]):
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
    panda = Panda(cfg["panda"], cfg["poses"], words)

    def scene_at(t):
        for k, c in enumerate(clips):
            if c["start"] <= t < c["start"] + c["dur"] or k == len(clips) - 1:
                return k

    def compose(t, card):
        c = clips[scene_at(t)]
        canvas = Image.new("RGBA", (W, H), (255, 255, 255, 255))
        # Karte: Einpassen + langsamer Push pro Szene + Punch-ins
        reg = card.crop((0, c["y0"], W, c["y1"] + 1))
        loc = (t - c["start"]) / c["dur"]
        s = c["s"] * (1 + 0.025 * ease(loc))
        fx, fy = 0.5, 0.5
        for z, k in zoom_amount([z for z in zooms if z.get("kind", "card") == "card"], t):
            s *= 1 + (z.get("scale", 1.1) - 1) * k
            fx = fx + (z.get("focus", [0.5, 0.5])[0] - fx) * k
            fy = fy + (z.get("focus", [0.5, 0.5])[1] - fy) * k
        s = min(s, 1040 / (CX1 - CX0))
        rw, rh = reg.size
        nw, nh = round(rw * s), round(rh * s)
        im = reg.resize((nw, nh), Image.BICUBIC)
        # Fokuspunkt der Karte bleibt beim Zoomen an seiner Stelle
        base_s = c["s"] * (1 + 0.025 * ease(loc))
        bx, by = W / 2 - rw * base_s / 2, c["cy"] - rh * base_s / 2
        px, py = bx + fx * rw * base_s, by + fy * rh * base_s
        ox, oy = px - fx * nw, py - fy * nh
        l, r = ox + CX0 * s, ox + CX1 * s                # Karte bleibt ganz im Bild
        ox += max(0, 20 - l) - max(0, r - (W - 20))
        oy = min(max(oy, 60), cc["bottom"] + 25 - (c["y1"] - c["y0"]) * s)   # nie in den Panda-Bereich
        canvas.alpha_composite(im, (round(ox), round(oy)))
        panda.draw(canvas, t)
        # Reaktions-Zoom aufs ganze Bild um die Füße des Pandas
        fs = 1.0
        for z, k in zoom_amount([z for z in zooms if z.get("kind") == "frame"], t):
            fs *= 1 + (z.get("scale", 1.12) - 1) * k
        if fs > 1.001:
            pxv, pyv = panda.x + 145, panda.feet + 30
            cw, ch = W / fs, H / fs
            x0 = min(max(0, pxv - pxv / fs), W - cw); y0 = min(max(0, pyv - pyv / fs), H - ch)
            canvas = canvas.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + cw, y0 + ch))
        return canvas.convert("RGB")

    if a.stills:
        for ts in [float(x) for x in a.stills.split(",")]:
            c = clips[scene_at(ts)]
            png = os.path.join(tmp, "st.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ts - c['start']:.3f}", "-i", c["mov"],
                            "-frames:v", "1", "-pix_fmt", "rgba", png], check=True)
            out = Path(a.out).with_suffix("").as_posix() + f"_still_{ts:.1f}.png"
            compose(ts, Image.open(png).convert("RGBA")).save(out)
            print(out)
        return

    # Ton: Stimme + Clip-SFX + Whooshs auf Zooms
    fx_track = np.zeros(int((total + 1) * SR))
    for k, z in enumerate(zooms):
        wsh = cine_whoosh(0.55 if z.get("kind") != "frame" else 0.7, seed=k) * (0.32 if z.get("kind") != "frame" else 0.4)
        a0 = max(0, int((z["t"] - 0.32) * SR))
        fx_track[a0:a0 + len(wsh)] += wsh[: len(fx_track) - a0]
    import wave
    fxw = os.path.join(tmp, "fx.wav")
    with wave.open(fxw, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(fx_track, -1, 1) * 32767).astype("<i2").tobytes())
    ins, fc, mix = [], [], []
    for k, c in enumerate(clips):
        ins += ["-i", c["mov"]]
        ms = int(c["start"] * 1000)
        fc.append(f"[{k}:a]aresample=48000,volume=-3dB,adelay={ms}|{ms}[s{k}]"); mix.append(f"[s{k}]")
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

    cap = {"x": 540, "y": 1050, "size": 64, "n": 3, "max_chars": 20, **cfg.get("captions", {})}
    ass = os.path.join(tmp, "caps.ass")
    write_ass(words, ass, cap["y"], total, cap["size"], cap["x"], cap["n"], cap["max_chars"])
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", mixw, "-vf", f"subtitles='{ass}',format=yuv420p",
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
            enc.stdin.write(compose(fr / FPS, last).tobytes())
            fr += 1
        rd.close()
    enc.stdin.close(); enc.wait()
    print("→", a.out, f"({total:.2f}s, {fr} Frames)")


if __name__ == "__main__":
    main()
