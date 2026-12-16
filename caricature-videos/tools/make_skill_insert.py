#!/usr/bin/env python3
"""Einblendung aus einem Animations-Skill (graph / minimal-graphics) als Karten-Clip mit Alpha.

    python3 tools/make_skill_insert.py <skill-render.py> <spec.json> <clips_dir> <id-name> <dauer_s> <pop_quelle.webm>

Rendert die Skill-Animation (1080×1080), legt sie mit runden Ecken (r 44) auf eine transparente 1080×1920-Fläche
(x 40, y 460) und gibt den Einblend-Pop der Retention-Clips dazu (erste 0,8 s Ton einer vorhandenen Karte).
Ergebnis: <clips_dir>/<id-name>.mov (ProRes 4444) + .webm (VP9 mit Alpha) – so wie die TR-Karten, damit
prep_remotion.py sie wie jede andere Szene behandelt (Szene mit gleicher id im Storyboard eintragen).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def main():
    render, spec, clips, name, dur, pop_src = sys.argv[1:7]
    dur = float(dur)
    tmp = Path(tempfile.mkdtemp())
    sp = json.load(open(spec))
    sp["duration"] = dur
    sp.setdefault("size", "1080x1080")
    (tmp / "spec.json").write_text(json.dumps(sp, ensure_ascii=False))
    mp4 = tmp / "skill.mp4"
    subprocess.run([sys.executable, render, str(tmp / "spec.json"), "--out", str(mp4)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", pop_src, "-t", "0.8", "-vn", "-c:a", "pcm_s16le",
                    "-ar", "48000", "-ac", "2", str(tmp / "pop.wav")], check=True)
    r = 44
    alpha = (f"if(gt(pow(max(0,max({r}-X,X-(W-1-{r}))),2)+pow(max(0,max({r}-Y,Y-(H-1-{r}))),2),{r}*{r}),0,255)")
    fc = (f"[1:v]scale=1000:1000,format=rgba,geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='{alpha}'[g];"
          f"[0:v][g]overlay=40:460:shortest=0,trim=duration={dur}[v];[2:a]apad,atrim=duration={dur}[a]")
    mov = Path(clips) / f"{name}.mov"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                    f"color=c=black@0.0:s=1080x1920:r=30:d={dur},format=rgba", "-i", str(mp4), "-i",
                    str(tmp / "pop.wav"), "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "prores_ks",
                    "-profile:v", "4444", "-pix_fmt", "yuva444p10le", "-c:a", "pcm_s16le", str(mov)], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mov), "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p",
                    "-b:v", "6M", "-auto-alt-ref", "0", "-c:a", "libopus", "-b:a", "128k",
                    str(mov.with_suffix(".webm"))], check=True)
    print(mov, mov.with_suffix(".webm"))


if __name__ == "__main__":
    main()
