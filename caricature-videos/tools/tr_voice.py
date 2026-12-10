#!/usr/bin/env python3
"""Stimme für ein TR-Storyboard (tiktok-clips) erzeugen und Szenendauern daran anpassen.

    python3 tools/tr_voice.py storyboard.json work_dir [--scale 0.78] [--voice eigene.wav]

Liest `script` jeder Szene (Präfix „0:07 · “ wird entfernt), erzeugt die Platzhalter-Stimme (oder nimmt `--voice`),
richtet die Wörter aus und schreibt work_dir/voice.wav, words.json und storyboard.json mit `duration` = Länge des
gesprochenen Abschnitts. Danach: Clips mit `node render.cjs <storyboard> --alpha` rendern, dann tools/compose_tr.py."""
import argparse, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from toonfin.analysis import tts, transcribe, align  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("storyboard"); ap.add_argument("work")
ap.add_argument("--scale", type=float, default=0.78); ap.add_argument("--voice"); ap.add_argument("--tail", type=float, default=0.5)
a = ap.parse_args()
work = Path(a.work); work.mkdir(parents=True, exist_ok=True)
sb = json.load(open(a.storyboard))
texts = [re.sub(r"^\s*\d+:\d+\s*·\s*", "", s["script"]).strip() for s in sb["scenes"]]
text = " ".join(texts)
voice = a.voice or str(work / "voice.wav")
if not a.voice:
    tts(text, voice, a.scale)
words = align(text.split(), transcribe(voice, ""))
(work / "words.json").write_text(json.dumps({"text": text, "words": words}, ensure_ascii=False))
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice],
                           capture_output=True, text=True).stdout) + a.tail
idx, starts = 0, []
for t in texts:
    starts.append(0.0 if idx == 0 else round(words[idx]["s"] - 0.12, 2))
    idx += len(t.split())
starts.append(round(dur, 2))
for s, x, y in zip(sb["scenes"], starts, starts[1:]):
    s["duration"] = round(y - x, 2)
    print(f"{s['id']} {s['type']:<12} {s['duration']:5.2f}s")
json.dump(sb, open(work / "storyboard.json", "w"), ensure_ascii=False, indent=1)
print(f"Gesamt {dur:.2f}s → {work}")
