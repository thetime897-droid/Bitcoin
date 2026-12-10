#!/usr/bin/env python3
"""TR-Retention-Clips (tiktok-clips, --alpha) zu einem fertigen Short zusammensetzen.

    python3 tools/compose_tr.py storyboard.json clips_dir voice.wav words.json out.mp4
        [--bg ffffff] [--center 720] [--top 230] [--cap_y 1480]

- Clips (`<NN>-<type>.mov`, ProRes 4444 mit Alpha + Stereo-SFX) laufen nacheinander laut `duration`
  im Storyboard, jeder Clip wird automatisch vertikal zentriert (Mitte `--center`, Oberkante ≥ `--top`).
- Hintergrund einfarbig (Standard weiß), Untertitel (Versalien, aktives Wort gelb) per libass aus words.json
  ({"words":[{"w","s","e"}]}), Ton = Stimme + Clip-SFX, Master −14 LUFS / True Peak −1,5 dBTP, Stereo.
"""
import argparse, glob, json, os, subprocess, tempfile

import numpy as np
from PIL import Image


def run(cmd, **kw):
    return subprocess.run(cmd, check=True, capture_output=True, text=True, **kw)


def card_bbox(mov, dur, tmp):
    """Alpha-Bounding-Box (y0, y1) über einige Frames des Clips."""
    y0, y1 = 10 ** 9, -1
    for k, f in enumerate((0.5, 0.75, 0.98)):
        png = os.path.join(tmp, f"bb{k}.png")
        run(["ffmpeg", "-y", "-v", "error", "-ss", f"{dur * f:.3f}", "-i", mov, "-frames:v", "1",
             "-pix_fmt", "rgba", png])
        a = np.asarray(Image.open(png))[..., 3]
        ys = np.where(a.max(1) > 24)[0]
        if len(ys):
            y0, y1 = min(y0, ys[0]), max(y1, ys[-1])
    return (y0, y1) if y1 >= 0 else (0, 0)


def ass_time(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"


def chunks(words, n=3, max_chars=99):
    out, cur = [], []
    for w in words:
        if cur and len(" ".join(x["w"] for x in cur + [w])) > max_chars:
            out.append(cur)
            cur = []
        cur.append(w)
        if len(cur) >= n or w["w"][-1:] in ".:!?,":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def write_ass(words, path, cap_y, end, size=74, cap_x=540, n=3, max_chars=99):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Inter Display,{size},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,3,0,1,7,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    ev = []
    cs = chunks(words, n, max_chars)
    for ci, c in enumerate(cs):
        c_end = cs[ci + 1][0]["s"] if ci + 1 < len(cs) else end
        for wi, w in enumerate(c):
            s = w["s"]
            e = c[wi + 1]["s"] if wi + 1 < len(c) else c_end
            parts = []
            for j, x in enumerate(c):
                t = x["w"].upper()
                parts.append("{\\c&H00D7FF&}" + t + "{\\c&HFFFFFF&}" if j == wi else t)
            pop = "{\\fscx112\\fscy112\\t(0,90,\\fscx100\\fscy100)}" if wi == 0 else ""
            ev.append(f"Dialogue: 0,{ass_time(s)},{ass_time(e)},Cap,,0,0,0,,"
                      f"{{\\an5\\pos({cap_x},{cap_y})}}{pop}" + "\\h".join(parts))
    open(path, "w", encoding="utf-8").write(head + "\n".join(ev) + "\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("storyboard"); ap.add_argument("clips"); ap.add_argument("voice")
    ap.add_argument("words"); ap.add_argument("out")
    ap.add_argument("--bg", default="ffffff")
    ap.add_argument("--center", type=int, default=760)
    ap.add_argument("--top", type=int, default=230)
    ap.add_argument("--cap_y", type=int, default=1340)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--sfx_db", type=float, default=-3.0, help="Clip-SFX relativ (dB)")
    a = ap.parse_args()

    sb = json.load(open(a.storyboard))
    words = json.load(open(a.words))["words"]
    tmp = tempfile.mkdtemp(prefix="ctr_")

    clips, t = [], 0.0
    for i, sc in enumerate(sb["scenes"]):
        mov = sorted(glob.glob(os.path.join(a.clips, f"{sc['id']}-*.mov")) or
                     glob.glob(os.path.join(a.clips, f"{i + 1:02d}-*.mov")))[0]
        d = float(sc["duration"])
        y0, y1 = card_bbox(mov, d, tmp)
        dy = max(a.top - y0, int(a.center - (y0 + y1) / 2))
        clips.append((mov, t, d, dy))
        print(f"{os.path.basename(mov)}: start {t:.2f}s, Karte y {y0}-{y1} → +{dy}px")
        t += d
    total = t

    ass = os.path.join(tmp, "caps.ass")
    write_ass(words, ass, a.cap_y, total)

    inputs = ["-f", "lavfi", "-i", f"color=c=0x{a.bg}:s=1080x1920:r={a.fps}:d={total:.3f}"]
    for mov, *_ in clips:
        inputs += ["-i", mov]
    inputs += ["-i", a.voice]
    vi = len(clips) + 1

    fc, last = [], "0:v"
    for k, (mov, st, d, dy) in enumerate(clips, 1):
        fc.append(f"[{k}:v]fps={a.fps},format=yuva444p,setpts=PTS-STARTPTS+{st:.3f}/TB[c{k}]")
        nxt = f"v{k}"
        fc.append(f"[{last}][c{k}]overlay=x=0:y={dy}:eof_action=pass:"
                  f"enable='between(t,{st:.3f},{st + d - 0.001:.3f})'[{nxt}]")
        last = nxt
    fc.append(f"[{last}]subtitles='{ass}',format=yuv420p[vout]")

    amix = []
    for k, (mov, st, d, dy) in enumerate(clips, 1):
        ms = int(st * 1000)
        fc.append(f"[{k}:a]aresample=48000,volume={a.sfx_db}dB,adelay={ms}|{ms}[s{k}]")
        amix.append(f"[s{k}]")
    fc.append(f"[{vi}:a]aresample=48000,aformat=channel_layouts=stereo[vo]")
    fc.append(f"[vo]{''.join(amix)}amix=inputs={len(amix) + 1}:normalize=0:duration=first,"
              f"apad,atrim=0:{total:.3f}[amix]")

    # Lautheit messen (Pass 1), dann linear auf -14 LUFS / TP -1.5
    mix_wav = os.path.join(tmp, "mix.wav")
    run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc[-len(clips) - 2:]),
         "-map", "[amix]", mix_wav])
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", mix_wav, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    m = json.loads(r[r.rindex("{"):r.rindex("}") + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
          f"offset={m['target_offset']}:linear=true")

    vfc = [x for x in fc if not x.startswith(("[s", "[vo]")) and "aresample" not in x]
    cmd = ["ffmpeg", "-y", "-v", "error", *inputs[:-2], "-i", mix_wav,
           "-filter_complex", ";".join(vfc) + f";[{vi}:a]{ln},aresample=48000[aout]",
           "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "slow", "-crf", "17",
           "-r", str(a.fps), "-c:a", "aac", "-b:a", "256k", "-t", f"{total:.3f}",
           "-movflags", "+faststart", a.out]
    run(cmd)
    print("→", a.out, f"({total:.2f}s)")


if __name__ == "__main__":
    main()
