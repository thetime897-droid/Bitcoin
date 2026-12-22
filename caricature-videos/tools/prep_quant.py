#!/usr/bin/env python3
"""Quanten-Short (Gelenk-Panda in der Linien-Welt): Zeiten, Kameraplan, Mund, Untertitel, Ton → Remotion `QuantShort`.

    python3 tools/panda_puppet.py                                  (Panda-Einzelteile, einmalig)
    python3 tools/prep_quant.py examples/quanten.json              (schreibt auch <work>/plan.json für die Räume)
    python tools/blender/linerooms.py plan.json WORK --export      (bpy-venv) → world.npz
    python3 tools/linerender.py WORK/world.npz plan.json remotion/public/quant/bg
Dann in remotion/: npx remotion render src/puppet/index.tsx QuantShort …
Sound: Pop nur bei neuer Grafik, leiser Whoosh je Kameraflug, wenige UI-Akzente (CC0 / synthetisch), keine Musik.
"""
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools", ROOT / "tools/blender"):
    sys.path.insert(0, str(p))
import linecam as lc  # noqa: E402
from prep_fox import chunks, nkey, script_words  # noqa: E402
from toonfin import pandarig as rig  # noqa: E402
from toonfin.cine import SR, _load_ui, cine_whoosh, place  # noqa: E402

FPS = 30


def foley(kind):
    """Kleine, selbst synthetisierte Geräusche zu den Panda-Aktionen (kein fremdes Material)."""
    rng = np.random.default_rng(4)
    t = lambda d: np.arange(int(d * SR)) / SR
    if kind == "glocke":
        x = t(0.9); return sum(a * np.sin(2 * np.pi * 1480 * r * x) * np.exp(-x * k) for r, a, k in ((1, 1, 6), (2.01, 0.6, 9), (2.76, 0.45, 12), (4.1, 0.25, 18))) * np.minimum(1, x / 0.002) * 0.5
    if kind == "helm":
        x = t(0.16); return (np.sin(2 * np.pi * (260 * x + 900 * (1 - np.exp(-x * 60)) / 60)) * np.exp(-x * 34) + 0.35 * rng.normal(0, 1, len(x)) * np.exp(-x * 160)) * 0.8
    if kind == "platz":
        x = t(0.09); return (np.sin(2 * np.pi * (420 * x + 6500 * x * x)) * np.exp(-x * 45) + 0.5 * rng.normal(0, 1, len(x)) * np.exp(-x * 220)) * 0.8
    if kind == "kette":
        x = t(0.75); o = np.zeros(len(x))
        for q in np.arange(0, 0.7, 0.07): i = int(q * SR); m = min(1600, len(x) - i); y = np.arange(m) / SR; o[i:i + m] += np.sin(2 * np.pi * 1900 * y) * np.exp(-y * 190) * 0.6 + rng.normal(0, 0.25, m) * np.exp(-y * 300)
        return o
    if kind == "schiene":
        x = t(2.3); o = np.zeros(len(x)); q = 0.0
        while q < 2.2: i = int(q * SR); m = min(2600, len(x) - i); y = np.arange(m) / SR; o[i:i + m] += (np.sin(2 * np.pi * 210 * y) * 0.7 + rng.normal(0, 0.3, m)) * np.exp(-y * 90); q += 0.115
        return o
    x = t(0.3); return np.sin(2 * np.pi * (180 * x + 420 * x * x)) * np.exp(-x * 9) * np.minimum(1, x / 0.01) * 0.6      # hopp


def lufs(p):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text())
    name = cfg["name"]
    pub = ROOT / "remotion/public" / name
    gen = ROOT / "remotion/src/generated"
    (pub / "kryo").mkdir(parents=True, exist_ok=True); gen.mkdir(parents=True, exist_ok=True)
    shutil.copytree(ROOT / "assets/quant", pub, dirs_exist_ok=True)
    shutil.copytree(ROOT / "assets/puppet", ROOT / "remotion/public/puppet", dirs_exist_ok=True)
    shutil.copytree(ROOT / "assets/fox", ROOT / "remotion/public/fox", dirs_exist_ok=True)
    shutil.copytree(ROOT / "assets/fox3d", ROOT / "remotion/public/fox/3d", dirs_exist_ok=True)
    shutil.copy(ROOT / "toonfin/fonts/InterDisplay-ExtraBold.otf", ROOT / "remotion/public/fox/inter.otf")
    shutil.copy(ROOT / "toonfin/emoji3d/rocket_3d.png", pub / "rocket.png")
    shutil.copytree(ROOT / "assets/actor", ROOT / "remotion/public/actor", dirs_exist_ok=True)
    shutil.copy(ROOT / "assets/puppet/rig.json", gen / "puppet.json"); shutil.copy(ROOT / "assets/actor/rig.json", gen / "actor.json")

    raw = json.loads(Path(cfg["words"]).read_text())
    words = script_words((ROOT / cfg["script"]).read_text(encoding="utf-8"), raw["words"] if isinstance(raw, dict) else raw)
    sent, sents = 0, []
    for w in words:
        w["n"] = sent
        if re.search(r"[.!?]$", w["w"]):
            sent += 1

    def at(ref):
        n, k = ref.split(":")
        for w in words:
            if w["n"] == int(n) and nkey(w["w"]).startswith(nkey(k)):
                return w["s"]
        raise SystemExit(f"Wort fehlt: {ref}")

    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", cfg["voice"], "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(pcm, np.float32).astype(float)
    total = len(v) / SR + cfg.get("tail", 1.5)
    nfr = int(math.ceil(total * FPS))
    E = {k: round(at(r), 3) for k, r in cfg["events"].items()}

    # Kameraplan: Flug liegt in der Satzpause, Ankunft kurz nach dem ersten Wort
    st = [dict(room=r, t0=0.0 if w is None else round(at(w) - 0.12, 3)) for r, w in cfg["stations"]]
    for a, b in zip(st, st[1:]):
        a["t1"] = b["t0"]
    st[-1]["t1"] = round(total, 3)
    plan = dict(fps=FPS, frames=nfr, flight=cfg.get("flight", 0.9), stations=st)
    Path(cfg["voice"]).with_name("plan.json").write_text(json.dumps(plan, indent=1))
    panda = [[round(x, 1) for x in lc.panda(plan, f / FPS)] for f in range(nfr)]
    fly = [round(lc.camera(plan, f / FPS)[2], 3) for f in range(nfr)]

    # Mund: 5 original gezeichnete Formen
    hop = SR / FPS
    db = np.array([10 * math.log10(np.mean(v[int(i * hop):int((i + 1) * hop)] ** 2) + 1e-12) if int(i * hop) < len(v) else -90 for i in range(nfr)])
    lev = np.clip((db - (np.percentile(db, 97) - 30)) / 24, 0, 1)
    lev = np.convolve(lev, np.ones(3) / 3, mode="same")
    vis, opn = rig.lipsync([dict(w=w["w"].replace("%", "Prozent").replace("IonQ", "Aionkju").replace("KI", "Kai"), s=w["s"], e=w["e"]) for w in words], lev, FPS)
    base = {"X": 0, "MBP": 0, "FV": 1, "A": 3, "E": 2, "I": 1, "O": 4, "U": 4}
    mouth = []
    for a, o in zip(vis, opn):
        m = base.get(a, 1)
        if m == 3 and o < 0.86:
            m = 2
        if m in (2, 4) and o < 0.5:
            m = 1
        mouth.append(m)
    for i in range(0, nfr - 1, 2):                       # Haltedauer 2 Bilder, nie Flackern; von „zu“ nie direkt auf „groß“
        mouth[i + 1] = mouth[i]
        if i >= 2 and mouth[i - 1] == 0 and mouth[i] == 3:
            mouth[i] = mouth[i + 1] = 2
    sm = np.convolve(np.clip((lev - 0.45) / 0.55, 0, 1), np.hanning(9) / np.hanning(9).sum(), mode="same")

    caps = []
    for c in chunks(words, maxc=20, maxn=3):
        caps.append(dict(s=c[0]["s"], e=c[-1]["e"], w=" ".join(re.sub(r"[.,!?:;]+$", "", x["w"]) for x in c).upper()))
    for a, b in zip(caps, caps[1:] + [dict(s=1e9)]):
        a["x"] = round(min(b["s"] - 0.04, a["e"] + 0.45), 3)
    blinks, t = [], 1.7
    while t < total - 0.4:
        blinks.append(round(t, 2)); t += 2.3 + 1.5 * ((len(blinks) * 7919) % 10) / 10
    gest = [[max(0.0, round(at(r) - 0.16, 3)), g] for r, g in cfg["gestures"]]
    gest[0][0] = 0.0

    # Ton
    n = int(total * SR)
    mix = np.zeros((n, 2)); fx = np.zeros((n, 2))
    gv = 10 ** ((cfg["voice_lufs"] - lufs(cfg["voice"])) / 20)
    mix[:len(v)] += place(v * gv, 0)[:n]

    def put(x, tt, g, p0=0.0, p1=None):
        s_ = place(x, p0, p1); i = int(max(0, tt) * SR); s_ = s_[:max(0, n - i)] * g; fx[i:i + len(s_)] += s_
    put(cine_whoosh(1.5, seed=3, lo=160, hi=3200, peak=0.55), 0.0, 0.13, -0.2, 0.2)
    for i, s in enumerate(st[1:], 1):
        d = 1 if i % 2 else -1
        put(cine_whoosh(1.15, seed=i * 3, lo=170, hi=3800, peak=0.52), s["t0"] - 0.62, 0.13, 0.6 * d, -0.6 * d)
    st_t = {x["room"]: x["t0"] for x in st}
    pops = [0.1, E["titel"], E["titel"] + 0.42, E["markt"], E["proz"] - 0.1, E["sechs"] - 0.05, E["chip"] - 0.1, E["rechnung"] - 0.1, E["super"] - 0.28, E["super"] - 0.1, E["pichai"] - 0.1, E["quanten"] - 0.15, E["ki"] - 0.1,
            E["damals"], E["chatgpt"] - 0.45, E["zukunft"] + 0.25, E["drei"] - 0.1, E["ionq"] + 0.05, E["umsatz"], E["vier"] - 0.05, E["fabrik"] - 0.35, E["quantinuum"] + 0.05, E["juni"] - 0.25, E["wert"] - 0.1,
            E["honeywell"] - 0.8, E["dwave"] + 0.05, E["verkauf"] - 0.2, E["juelich"] - 0.6, E["staat"] - 0.1, E["mio"] - 0.45, E["dafuer"] - 0.1, E["aus"] - 0.55, E["runter"] - 0.15, E["boom"] - 0.12, E["blase"] - 0.1, E["folg"]]
    for nm, tt, g in (("hopp", E["titel"] - 0.02, 0.05), ("helm", at("12:Chipfabrik"), 0.11), ("glocke", E["juni"] + 0.02, 0.05), ("glocke", E["juni"] + 0.3, 0.05), ("glocke", E["juni"] + 0.58, 0.045), ("hopp", E["rekord"], 0.06), ("kette", E["haken"] - 0.72, 0.05),
                      ("hopp", E["haken"] - 0.05, 0.07), ("schiene", st_t["achterbahn"] + 0.35, 0.045), ("platz", E["blase"] + 0.26, 0.13), ("hopp", at("26:dann") + 0.03, 0.05)):
        put(foley(nm), tt, g)
    put(cine_whoosh(1.1, seed=21, lo=200, hi=3000, peak=0.4), E["runter"] - 0.15, 0.12, -0.3, 0.4)
    pop = _load_ui("card_pop"); last = -9
    for tt in sorted(pops):
        put(pop, tt + 0.03, 0.15 if tt - last > 0.45 else 0.07); last = tt
    for nm, tt, g in (("reward", E["rekord"], 0.09), ("notification", E["folg"] + 0.97, 0.10), ("tick", E["juelich"], 0.06), ("confirm", E["folg"] + 1.36, 0.08)):
        put(_load_ui(nm), tt, g)
    mix += fx
    mix[-int(0.35 * SR):] *= np.linspace(1, 0, int(0.35 * SR))[:, None]
    import soundfile as sf
    tmp = pub / "mix_raw.wav"; sf.write(tmp, mix, SR, subtype="FLOAT")
    g = cfg["mix_lufs"] - lufs(tmp)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), "-af", f"volume={g:.2f}dB,alimiter=limit=0.84:attack=1:release=40:level=disabled", "-c:a", "pcm_s16le", str(pub / "audio.wav")], check=True)
    tmp.unlink()
    out = dict(fps=FPS, frames=nfr, date=cfg["date"], E=E, words=[[w["n"], w["w"], round(w["s"], 3), round(w["e"], 3)] for w in words], rooms=[x["room"] for x in st], cuts=[s["t0"] for s in st[1:]], panda=panda, fly=fly, mouth=mouth, lev=[round(float(x), 3) for x in sm], blinks=blinks, gest=gest, caps=caps)
    (gen / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(f"{total:.1f} s, {nfr} Bilder, Mix {lufs(pub / 'audio.wav'):.1f} LUFS; Stationen", [(s["room"], s["t0"]) for s in st])


if __name__ == "__main__":
    main()
