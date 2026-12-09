"""White news video without panda (retention clips + fixed news-category bar) from one config.

  python3 tools/news_white.py examples/nvidia_news_white.json out/nvidia_news_white.mp4

Config: sections[] {text, category: [label, colour, lucide-icon, sub-line], push, elements[]}. Element times:
``at_word`` / ``until_word`` (spoken word in this section) or ``at``/``until`` (seconds, section-local); any other
``<key>_word`` sets ``<key>`` on that word (for ``illus`` relative to the element's own start, as illus animate in
local time). Voice: ``voice`` (own recording) or the placeholder TTS. Writes <out>_work/plan.json, then renders."""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from toonfin.analysis import tts, transcribe, align  # noqa: E402


def _n(w):
    return re.sub(r"[^\wäöüß%]", "", w.lower())


def build(cfg, work):
    work.mkdir(parents=True, exist_ok=True)
    secs = cfg["sections"]
    text = " ".join(s["text"] for s in secs)
    voice = cfg.get("voice") or str(work / "voice.wav")
    if not Path(voice).exists():
        tts(text, voice, cfg.get("tts_length_scale", 0.85))
    wj = work / "words.json"
    if wj.exists() and json.loads(wj.read_text()).get("text") == text:
        words = json.loads(wj.read_text())["words"]
    else:
        words = align(text.split(), transcribe(voice, cfg.get("prompt", "")))
        wj.write_text(json.dumps({"text": text, "words": words}, ensure_ascii=False))
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice],
                               capture_output=True, text=True).stdout) + cfg.get("tail", 0.6)
    idx, bounds = 0, []
    for s in secs:
        k = len(s["text"].split())
        bounds.append((idx, idx + k))
        idx += k
    starts = [0.0] + [round(words[a]["s"] - 0.15, 3) for a, _ in bounds[1:]]
    panels, bar = [], []
    for k, (s, (a, b)) in enumerate(zip(secs, bounds)):
        st, en = starts[k], (dur if k == len(secs) - 1 else starts[k + 1])

        def rel(word):
            return next((w["s"] for w in words[a:b] if _n(w["w"]).startswith(_n(word))), words[a]["s"]) - st
        els = []
        for e in s.get("elements", []):
            e = dict(e)
            if "at_word" in e:
                e["at"] = round(max(0.05, rel(e.pop("at_word")) - 0.12), 3)
            if "until_word" in e:
                e["until"] = round(rel(e.pop("until_word")) - 0.3, 3)
            e.setdefault("at", 0)
            for key in [kk for kk in e if kk.endswith("_word")]:
                off = e["at"] if e["type"] == "illus" else 0.0
                ws_ = e.pop(key)
                vals = [round(max(0.0, rel(x) - off), 3) for x in (ws_ if isinstance(ws_, list) else [ws_])]
                e[key[:-5]] = vals if isinstance(ws_, list) else vals[0]
            els.append(e)
        panels.append(dict(start=round(st, 3), end=round(en, 3), push=s.get("push", "right" if k % 2 else "left"),
                           elements=els, sfx=s.get("sfx", [])))
        if s.get("category"):
            bar.append([round(st, 3)] + list(s["category"]))
    words_out = [dict(w=w["w"], s=w["s"], e=w.get("e", w["s"] + 0.3), tag="") for w in words]
    plan = dict(style="pandanews", width=1080, height=1920, fps=cfg.get("fps", 60), audio=voice,
                duration=round(dur, 3), words=words_out, panels=panels, no_panda=True,
                newsbar=dict(brand=cfg.get("brand", ""), y=cfg.get("bar_y", 178), items=bar),
                layout=cfg.get("layout", {}), cap_size=cfg.get("cap_size", 70), cap_y=cfg.get("cap_y", 1480),
                cap_words=cfg.get("cap_words", 3), cap_chars=cfg.get("cap_chars", 18),
                stage=cfg.get("stage", [70, 560, 1010, 1380]), zooms=cfg.get("zooms", []),
                master_lufs=cfg.get("master_lufs", -14.0), sfx_rel=cfg.get("sfx_rel", 0.665))
    return plan


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    out = Path(sys.argv[2])
    work = out.parent / (out.stem + "_work")
    plan = build(cfg, work)
    (work / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1))
    from toonfin import pandanews
    if "--stills" in sys.argv:
        r = pandanews.Renderer(plan, ss=1)
        for tt in sys.argv[sys.argv.index("--stills") + 1].split(","):
            r.frame(int(float(tt) * plan["fps"])).save(work / f"still_{tt}.png")
        return
    pandanews.render(plan, str(out))


if __name__ == "__main__":
    main()
