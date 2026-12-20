#!/usr/bin/env python3
"""Fuchs-Referenzstil mit Vektor-Panda: Config → remotion/public/<name>/ + remotion/src/generated/<name>.json.

    python3 tools/prep_fox.py examples/fox_tr_karte.json

- Wörter: Whisper-Zeiten der Stimme, Text aus dem Skript (Zahlen/Zeichen wie geschrieben, „180 €“, „1 %“).
- Mund: Viseme aus dem Text + Öffnung aus der Lautheit (toonfin/pandarig.lipsync), pro Frame.
- Beats/Grafiken per Wort (`word`, optional `nth`), Blinzeln (halb), Blick zur neuen Grafik.
- Ton: Stimme reiner Gain auf `voice_lufs` + Spitzen-Limiter; Pop (CC0) nur wenn eine neue Grafik erscheint,
  leiser Whoosh beim Wechsel aus der Stadt-Kulisse, kleine UI-Akzente (Haken, ✕, Folgen).
"""
import json, math, os, re, shutil, subprocess, sys, tempfile
from difflib import SequenceMatcher
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from toonfin import pandarig as rig          # noqa: E402
from voice_clone import normalize           # noqa: E402

FPS, SR = 30, 48000
POP = "/tmp/claude-0/tt/tiktok-clips/sfx/lib/crafter-elements/pop.mp3"
WHOOSH = "/tmp/claude-0/tt/tiktok-clips/sfx/lib/crafter-elements/whoosh.mp3"
UI = ROOT / "toonfin" / "sfx" / "uisfx"


def nkey(s):
    return re.sub(r"[^a-zäöüß0-9]", "", s.lower())


def script_words(script, wwords):
    """Skript-Token bekommen Whisper-Zeiten (Abgleich über die ausgeschriebene Form)."""
    toks = []
    for t in script.split():
        if t in ("€", "%") and toks:
            toks[-1] += " " + t
        else:
            toks.append(t)
    flat, owner = [], []
    for i, t in enumerate(toks):
        for x in normalize(t).split():
            flat.append(nkey(x)); owner.append(i)
    wk = [nkey(w["w"]) for w in wwords]
    sm = SequenceMatcher(None, flat, wk, autojunk=False)
    tm = [None] * len(flat)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            tm[a + k] = (wwords[b + k]["s"], wwords[b + k]["e"])
    # Lücken: ersetzte Blöcke proportional füllen
    for tag, a0, a1, b0, b1 in sm.get_opcodes():
        if tag in ("replace", "delete") and a1 > a0:
            s = wwords[b0]["s"] if b0 < len(wwords) and b1 > b0 else (tm[a0 - 1][1] if a0 and tm[a0 - 1] else 0)
            e = wwords[b1 - 1]["e"] if b1 > b0 else s + 0.25 * (a1 - a0)
            for k in range(a0, a1):
                u0, u1 = (k - a0) / (a1 - a0), (k - a0 + 1) / (a1 - a0)
                tm[k] = (s + (e - s) * u0, s + (e - s) * u1)
    out = []
    for i, t in enumerate(toks):
        ks = [tm[k] for k in range(len(flat)) if owner[k] == i and tm[k]]
        if ks:
            out.append(dict(w=t, s=round(ks[0][0], 3), e=round(ks[-1][1], 3)))
    return out


def find(words, word, nth=1):
    k = 0
    for w in words:
        a, b = nkey(w["w"]), nkey(word)
        if a == b or (not b.isdigit() and a.startswith(b)):
            k += 1
            if k == nth:
                return w["s"]
    raise SystemExit(f"Wort nicht gefunden: {word} #{nth}")


def chunks(words, maxc=16, maxn=3):
    out, cur = [], []
    for w in words:
        txt = " ".join(x["w"] for x in cur + [w])
        if cur and (len(txt) > maxc or len(cur) >= maxn):
            out.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.!?,:]$", w["w"]):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def main():
    cfg = json.load(open(sys.argv[1]))
    name = cfg["name"]
    pub = ROOT / "remotion" / "public" / name
    gen = ROOT / "remotion" / "src" / "generated"
    pub.mkdir(parents=True, exist_ok=True); gen.mkdir(parents=True, exist_ok=True)
    shared = ROOT / "remotion" / "public" / "fox"
    shutil.copytree(ROOT / "assets" / "fox", shared, dirs_exist_ok=True)
    if (ROOT / "assets" / "fox3d").exists():   # Blender-Renders (tools/blender/*.py → pack.py)
        shutil.copytree(ROOT / "assets" / "fox3d", shared / "3d", dirs_exist_ok=True)
    shutil.copy(ROOT / "toonfin" / "fonts" / "InterDisplay-ExtraBold.otf", shared / "inter.otf")
    wj = json.load(open(cfg["words"]))
    words = wj["words"] if isinstance(wj, dict) else wj
    if cfg.get("script"):
        words = script_words((ROOT / cfg["script"]).read_text(encoding="utf-8"), words)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", cfg["voice"]],
                       capture_output=True, text=True)
    total = float(r.stdout) + cfg.get("tail", 0.9)
    nfr = int(math.ceil(total * FPS))

    # Mund
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", cfg["voice"], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    v = np.frombuffer(raw, np.float32)
    hop = SR / FPS
    db = np.array([10 * math.log10(np.mean(v[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) if int(i * hop) < len(v) else -90
                   for i in range(nfr)])
    lev = np.clip((db - (np.percentile(db, 97) - 30)) / 24, 0, 1)
    lev = np.convolve(lev, np.ones(3) / 3, mode="same")
    vis, opn = rig.lipsync([dict(w=w["w"].replace("€", "Euro").replace("%", "Prozent"), s=w["s"], e=w["e"]) for w in words], lev, FPS)
    names = list(rig.VIS.keys())
    mouth = [[names.index(a), int(round(100 * b))] for a, b in zip(vis, opn)]

    # Beats + Grafiken
    beats = []
    for b in cfg["beats"]:
        t = max(0.0, find(words, b["word"], b.get("nth", 1)) - 0.1) if beats else 0.0
        beats.append(dict(t=round(t, 3), face=b.get("face", {}), g=b.get("g", "none"), x=b.get("x", 540), s=b.get("s", 1.0),
                          glow=b.get("glow"), city=b.get("city", False), sweat=b.get("sweat", 0), marks=b.get("marks", 0),
                          question=b.get("question", 0), room=b.get("room")))
    gfx = []
    for g in cfg["gfx"]:
        t0 = max(0.0, find(words, g["word"], g.get("nth", 1)) - 0.12) if gfx else 0.05
        p = dict(g.get("p", {}))
        if g["type"] == "no":
            p["at"] = [round(max(0, find(words, w) - 0.12 - t0), 3) for w in p.pop("words")]
        gfx.append(dict(t0=round(t0, 3), type=g["type"], y=g.get("y", 520), p=p))
    for i, g in enumerate(gfx):
        g["t1"] = round(gfx[i + 1]["t0"] if i + 1 < len(gfx) else total + 1, 3)
    looks = [dict(t=g["t0"] + 0.05, d=0.75, gaze=[0, -0.85]) for g in gfx[1:]]
    blinks, t = [], 2.3
    while t < total - 0.5:
        if all(abs(t - b["t"]) > 0.35 for b in beats):
            blinks.append(round(t, 2))
        t += 3.1 + 1.3 * ((len(blinks) * 7919) % 10) / 10

    # Untertitel (1–3 Wörter, Versalien, Signalwörter farbig)
    hl = {k.upper(): c for k, c in cfg.get("hl", {}).items()}
    caps = []
    for c in chunks(words):
        ws = []
        for w in c:
            up = re.sub(r"[.,!?:;]+$", "", w["w"]).upper()
            ws.append(dict(w=up, c=hl.get(up.split()[0]) if hl.get(up.split()[0]) else None))
        caps.append(dict(s=c[0]["s"], e=c[-1]["e"], words=ws))

    # Ton
    tmp = tempfile.mkdtemp()
    fx = []
    for i, g in enumerate(gfx):
        fx.append((POP, g["t0"] + 0.04, -7))
    for i, b in enumerate(beats[1:], 1):
        if beats[i - 1]["city"] and not b["city"]:
            fx.append((WHOOSH, b["t"] - 0.18, -20))
        elif b.get("room") and beats[i - 1].get("room") and b["room"] != beats[i - 1]["room"]:
            fx.append((WHOOSH, b["t"] - 0.16, -21))   # Schwenk in den nächsten Raum (leise)
    for g in gfx:
        if g["type"] == "rule":
            fx.append((str(UI / ("warning.ogg" if g["p"].get("fail") else "confirm.ogg")), g["t0"] + 0.78, -16))
        if g["type"] == "no":
            for a in g["p"]["at"]:
                fx.append((str(UI / "click.ogg"), g["t0"] + a + 0.36, -14))
        if g["type"] == "follow":
            fx.append((str(UI / "success.ogg"), g["t0"] + 1.0, -14))
        if g["type"] == "number":
            fx.append((str(UI / "reward.ogg"), g["t0"] + 0.9, -18))
    ins, fc, mix = [], [], []
    for k, (f, at, gdb) in enumerate(fx):
        ins += ["-i", f]
        ms = int(max(0, at) * 1000)
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={gdb}dB,adelay={ms}|{ms}[s{k}]"); mix.append(f"[s{k}]")
    n = len(fx)
    ins += ["-i", cfg["voice"]]
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", cfg["voice"], "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    vi = float(r[r.rindex("I:"):].split()[1])
    gain = cfg.get("voice_lufs", -15) - vi
    fc.append(f"[{n}:a]aresample=48000,volume={gain:.2f}dB,alimiter=limit=0.84:attack=1:release=60:level=disabled,aformat=channel_layouts=stereo[vo]")
    fc.append(f"[vo]{''.join(mix)}amix=inputs={n + 1}:normalize=0:duration=first,apad,atrim=0:{total:.3f},alimiter=limit=0.84:attack=1:release=40:level=disabled[m]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[m]", "-c:a", "pcm_s16le",
                    str(pub / "audio.wav")], check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"Stimme {vi:.1f} LUFS → {gain:+.1f} dB, {len(fx)} Effekte")

    data = dict(name=name, fps=FPS, frames=nfr, w=1080, h=1920, audio=f"{name}/audio.wav", vis=names, mouth=mouth,
                beats=beats, gfx=gfx, caps=caps, blinks=blinks, looks=looks, disclaimer=cfg.get("disclaimer"),
                style=cfg.get("style", {}))
    (gen / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    (pub / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1))
    for b in beats:
        print(f"  {b['t']:6.2f}s  {b['g']:8s} {json.dumps(b['face'])[:70]}")
    print("→", gen / f"{name}.json", f"{total:.2f}s {nfr} Frames")


if __name__ == "__main__":
    main()
