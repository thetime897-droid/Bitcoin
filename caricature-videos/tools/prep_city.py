#!/usr/bin/env python3
"""3D-Stadt-News: bereitet die Remotion-Komposition `CityShort` vor.

    python3 tools/prep_city.py examples/city_tr_karte.json

- Blender-Frames (tools/blender/city.py, 60 % Auflösung) → hochskaliert (Lanczos + leichtes Schärfen) nach
  remotion/public/<name>/bg/ (inkrementell; fehlende Halte-Frames blendet Remotion aus den Nachbarn).
- Grafiken aus den Fox-Daten (`fox` = generated/<x>.json) werden den Billboards (Stationen) zugeordnet:
  eine Grafik erscheint frühestens, wenn die Kamera an ihrem Billboard ankommt.
- Ton: Stimme (reiner Gain auf voice_lufs + Spitzen-Limiter) + eigenes Sound-Design (alles synthetisch oder CC0):
  Drohnen-Whoosh je Flug (Doppler, Panorama in Flugrichtung), Sturzflug + Riser im Einstieg, Bildschirm-Einschalten
  (elektrisches Zirpen + Klick), Pop nur bei neuer Grafik, Akzente (Münzen, Haken, Warnung, Glocke), leise Stadt-Atmo.
"""
import json
import math
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from toonfin.cine import SR, cine_whoosh, _load_ui, place, _bp, _lp, _norm1  # noqa: E402
from toonfin import sfxsynth  # noqa: E402

CHAPTERS = [(0.0, "Die Karte"), (7.76, "Saveback"), (18.72, "Die Regel"), (26.3, "Wichtig")]


def rs(x, sr0):
    if sr0 == SR:
        return x
    return np.interp(np.arange(0, len(x), sr0 / SR), np.arange(len(x)), x)


def city_bed(dur, seed=3):
    """Leise Stadt-Atmo: tiefes Rauschen (Verkehr), Luft, gelegentlich vorbeifahrende Autos (gefiltert, Panorama)."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    low = _lp(np.cumsum(rng.normal(0, 1, n)) * 0.02 + rng.normal(0, 0.3, n), 380)
    air = _bp(rng.normal(0, 1, n), 1800, 6000) * 0.08
    mod = 0.8 + 0.2 * np.sin(2 * np.pi * t / 7.3) * np.sin(2 * np.pi * t / 3.1)
    st = place(_norm1(low) * mod * 0.6 + _norm1(air) * 0.25, 0)
    ts = 1.2
    while ts < dur - 2:
        d = rng.uniform(2.2, 3.2)
        car = cine_whoosh(d, seed=int(ts * 10), lo=120, hi=1100, peak=0.5, body=0.8)
        a = int(ts * SR)
        seg = place(car, rng.choice((-0.7, 0.7)), rng.uniform(-0.3, 0.3))[: n - a]
        st[a:a + len(seg)] += seg * 0.35
        ts += rng.uniform(2.8, 5.0)
    return st


def lufs(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(r[r.rindex("I:"):].split()[1])


def load_wav(path):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float)


def main():
    cfg = json.load(open(sys.argv[1]))
    name = cfg["name"]
    plan = json.load(open(ROOT / cfg["plan"]))
    fox = json.load(open(ROOT / "remotion/src/generated" / f"{cfg['fox']}.json"))
    frames_dir = Path(cfg["frames"])
    track = json.load(open(frames_dir / "track.json"))
    pub = ROOT / "remotion/public" / name
    (pub / "bg").mkdir(parents=True, exist_ok=True)
    fps, nfr = plan["fps"], plan["frames"]

    # ---------------- Hintergrund-Frames ----------------------------------------------------------------------
    have = []
    for f in range(1, nfr + 1):
        src = frames_dir / f"f_{f:04d}.jpg"
        dst = pub / "bg" / f"f_{f:04d}.jpg"
        if src.exists():
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                im = Image.open(src).convert("RGB").resize((1080, 1920), Image.LANCZOS)
                im = im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=2))
                im.save(dst, quality=90)
            have.append(f)
    print(f"Hintergrund: {len(have)}/{nfr} Frames")

    # ---------------- Grafiken → Billboards ----------------------------------------------------------------------
    sts = plan["stations"]
    gfx = []
    for g in fox["gfx"]:
        k = max([i for i, s in enumerate(sts) if s["t0"] - 0.35 <= g["t0"]] or [0])
        ts = max(g["t0"], sts[k]["t0"])
        gfx.append(dict(type=g["type"], p=g.get("p", {}), st=k, ts=round(ts, 3), t1=g["t1"]))

    # ---------------- Ton ------------------------------------------------------------------------------------------
    total = nfr / fps
    n = int((total + 0.5) * SR)
    mix = np.zeros((n, 2))
    fx = np.zeros((n, 2))

    def put(x, at, gain, pan0=0.0, pan1=None):
        st_ = place(x, pan0, pan1) if x.ndim == 1 else x
        a = int(max(0, at) * SR)
        seg = st_[: max(0, n - a)] * gain
        fx[a:a + len(seg)] += seg

    v = load_wav(cfg["voice"])
    vi = lufs(cfg["voice"])
    gv = 10 ** ((cfg.get("voice_lufs", -15) - vi) / 20)
    v = v * gv
    vs = place(v[:n], 0)
    mix[:len(vs)] += vs
    # Einstieg: Sturzflug-Whoosh + metallischer Riser bis zur Ankunft, Punch auf der Ankunft
    t_in = plan["intro"][1]
    put(cine_whoosh(1.2, seed=11, lo=150, hi=3600, peak=0.6), 0.0, 0.30, -0.4, 0.3)
    r = sfxsynth.metallic_riser(t_in + 0.1)
    put(rs(r, sfxsynth.SR), 0.0, 0.09)
    pr = rs(sfxsynth.punch_riser(0.5), sfxsynth.SR)
    put(pr, t_in - 0.5 + 0.02, 0.12)
    # Flüge: Doppler-Whoosh, Höhepunkt in der Flugmitte, Panorama in Flugrichtung
    for k, s in enumerate(sts[1:], 1):
        fly = s["fly"]
        d = fly + 0.55
        w = cine_whoosh(d, seed=k * 3, lo=170, hi=4200, peak=0.55)
        start = s["t0"] - fly / 2 - 0.55 * d
        dirn = 1 if s["side"] > 0 else -1
        put(w, start, 0.26, -0.75 * dirn, 0.75 * dirn)
    # News-Panel gleitet bei Ankunft herein: kurzer heller Luft-Swish in Bewegungsrichtung; Pop bei jeder neuen Grafik
    for k, s in enumerate(sts[1:], 1):
        dirn = 1 if s["side"] > 0 else -1
        put(cine_whoosh(0.45, seed=40 + k, lo=900, hi=7000, peak=0.35), s["t0"] - 0.08, 0.07, -0.6 * dirn, 0.2 * dirn)
    last = -9
    UI = {"number": ("reward", 0.10), "follow": ("notification", 0.11)}
    for g in gfx:
        put(_load_ui("card_pop"), g["ts"] + 0.1, 0.17 if g["ts"] - last > 0.3 else 0.08)
        last = g["ts"]
        if g["type"] in UI:
            nm, gn = UI[g["type"]]
            put(_load_ui(nm), g["ts"] + 0.35, gn)
        if g["type"] == "rule":
            put(_load_ui("warning" if g["p"].get("fail") else "success"), g["ts"] + 0.55, 0.10)
    if plan.get("outro"):
        put(cine_whoosh(2.0, seed=77, lo=140, hi=2600, peak=0.7, body=0.7), plan["outro"], 0.22, 0.2, -0.2)
    bed = city_bed(total + 0.5)[:n]
    fx[:len(bed)] += bed * cfg.get("bed_gain", 0.045)
    mix += fx
    mix[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))[:, None]
    raw = str(pub / "mix_raw.wav")
    import wave
    with wave.open(raw, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af", "alimiter=limit=0.84:attack=1:release=40:level=disabled",
                    "-c:a", "pcm_s16le", str(pub / "audio.wav")], check=True)
    os.remove(raw)
    print(f"Ton: Stimme {vi:.1f} → {cfg.get('voice_lufs', -15)} LUFS, Mix {lufs(str(pub / 'audio.wav')):.1f} LUFS")

    # ---------------- Panda: Original-Posen (eigener gezeichneter Mund, Originalfarben), keine Mund-Animation -------
    from toonfin import pandaparts as pp
    (pub / "pose").mkdir(exist_ok=True)
    R, NECK_Y = cfg.get("panda_head_r", 250.0), cfg.get("panda_neck_y", 1560.0)
    HEAD_FALLBACK = {"ueberrascht": ((212, 192, 214, 182), (228, 362))}
    poses = {}
    for e in cfg["poses"]:
        pn = e["pose"]
        if pn in poses:
            continue
        (cx, cy, rx, ry), (nx, ny) = pp.HEAD.get(pn) or HEAD_FALLBACK[pn]
        im = Image.open(ROOT / "toonfin/panda" / f"{pn}.png").convert("RGBA")
        sc = R / rx
        im = im.resize((round(im.width * sc), round(im.height * sc)), Image.LANCZOS)
        im.save(pub / "pose" / f"{pn}.png")
        poses[pn] = dict(src=f"{name}/pose/{pn}.png", w=im.width, h=im.height, nx=round(nx * sc, 1), ny=round(ny * sc, 1),
                         top=round((cy - ry) * sc, 1))
    # Sprech-Energie je Frame (für leichtes Wippen beim Sprechen)
    hop = int(SR / fps)
    lev = []
    for f in range(nfr):
        seg = v[f * hop:(f + 1) * hop]
        lev.append(float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0.0)
    lev = np.array(lev); lev = np.clip(lev / (np.percentile(lev, 95) + 1e-9), 0, 1)
    lev = np.convolve(lev, np.ones(5) / 5, mode="same")
    panda = dict(poses=poses, track=[[e["t"], e["pose"]] for e in cfg["poses"]], neck_y=NECK_Y,
                 lev=[round(float(x), 3) for x in lev])

    data = dict(name=name, panda=panda, fps=fps, frames=nfr, have=have, stations=[dict(t0=s["t0"], fly=s.get("fly", 0), side=s["side"]) for s in sts],
                gfx=gfx, caps=fox["caps"], audio=f"{name}/audio.wav",
                chapters=[dict(t=a, label=b) for a, b in CHAPTERS], intro=plan["intro"], disclaimer="Keine Anlageberatung")
    out = ROOT / "remotion/src/generated" / f"{name}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print("→", out)


if __name__ == "__main__":
    main()
