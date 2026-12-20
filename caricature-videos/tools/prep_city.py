#!/usr/bin/env python3
"""3D-Stadt-News: bereitet die Remotion-Komposition `CityShort` vor.

    python3 tools/prep_city.py examples/city_tr_karte.json

- Blender-Frames (tools/blender/city.py, 60 % Auflösung) → hochskaliert (Lanczos + leichtes Schärfen) nach
  remotion/public/<name>/bg/ (inkrementell; fehlende Halte-Frames blendet Remotion aus den Nachbarn).
- Grafiken aus den Fox-Daten (`fox` = generated/<x>.json) werden den Billboards (Stationen) zugeordnet:
  eine Grafik erscheint frühestens, wenn die Kamera an ihrem Billboard ankommt.
- Ton: Stimme (reiner Gain auf voice_lufs + Spitzen-Limiter) + eigenes Sound-Design (alles synthetisch oder CC0):
  Drohnen-Whoosh je Flug (Länge/Tonhöhe nach Flugart, Panorama in Flugrichtung), Sturzflug + Riser im Einstieg,
  Impact auf Kapitel-Stingern, UI-Klicks für Bauchbinde/Ticker, leiser Swish beim Karten-Einflug, Pop nur bei neuer
  Grafik, Belohnung bei Gewinn-Zahlen, fallender Ton bei Verlust, leise Stadt-Atmo, dezentes News-Musikbett mit
  Sidechain unter der Stimme; Gesamtmix per Gain auf `mix_lufs` (−14) + Spitzen-Limiter.
- Schreibt zusätzlich `<shotlist>` (Shots mit Kamera, Sound-Cues, Mimik/Geste je Satzteil) als Doku/Vorlage.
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
from toonfin.cine import SR, cine_whoosh, _load_ui, place, _bp, _lp, _norm1, score, cue_sound  # noqa: E402
from toonfin import sfxsynth  # noqa: E402

CHAPTERS = [(0.0, "Die Karte"), (7.76, "Saveback"), (18.72, "Die Regel"), (26.3, "Wichtig")]


def rs(x, sr0):
    if sr0 == SR:
        return x
    return np.interp(np.arange(0, len(x), sr0 / SR), np.arange(len(x)), x)


def down_tone():
    """Dumpfer, fallender Ton für Verluste/„gibt es nicht“: zwei Sinus-Stufen abwärts, weich."""
    n = int(0.55 * SR)
    t = np.arange(n) / SR
    f = np.where(t < 0.2, 392.0, 262.0)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.35 * np.sin(2 * np.pi * np.cumsum(f * 0.5) / SR)
    env = np.minimum(1, t / 0.01) * np.where(t < 0.2, 1.0, np.exp(-(t - 0.2) / 0.12))
    env[int(0.19 * SR):int(0.21 * SR)] *= 0.4
    return _norm1(_lp(x * env, 1800))


def write_shotlist(path, plan, cfg, fox, gfx, cues, total):
    """Shotliste (Shot, Start, Ende, Kamera, Sound-Cues, Mimik/Geste je Satzteil, Grafik) als Doku und Vorlage."""
    sts = plan["stations"]
    words = [w for c in fox["caps"] for w in [dict(s=c["s"], e=c["e"], w=" ".join(x["w"] for x in c["words"]))]]
    poses = cfg["poses"]
    shots = []
    for i, st in enumerate(sts):
        a = st["t0"] - st.get("fly", 0.0) if i else 0.0
        b = (sts[i + 1]["t0"] - sts[i + 1].get("fly", 0.0)) if i + 1 < len(sts) else total
        cam = ("Establishing-Drohnenflug → " if i == 0 else f"{st.get('flight', 'arc')}-Flug {st.get('fly', 0)} s → ") + st.get("move", "push")
        if st.get("dolly_zoom"):
            cam += f" + Dolly-Zoom {st['dolly_zoom'][0]}–{st['dolly_zoom'][1]} s (35→{st['dolly_zoom'][2]} mm)"
        if i == len(sts) - 1 and plan.get("outro"):
            cam += f" → Pull-back über die Skyline ab {plan['outro']} s"
        mim = []
        for j, e in enumerate(poses):
            e1 = poses[j + 1]["t"] if j + 1 < len(poses) else total
            if e1 > a and e["t"] < b:
                txt = " ".join(w["w"] for w in words if w["s"] < e1 and w["e"] > e["t"])
                mim.append(dict(t=e["t"], satz=txt, pose=e["pose"], mimik_geste=POSE_DESC.get(e["pose"], e["pose"])))
        shots.append(dict(shot=i + 1, start=round(a, 2), ende=round(b, 2), kamera=cam, linse_mm=35,
                          grafik=[g["type"] for g in gfx if a <= g["ts"] < b],
                          sound=[c for c in cues if a <= c["t"] < b], mimik=mim))
    doc = dict(_doc="Automatisch aus prep_city.py erzeugt (Kamera aus dem Plan, Posen aus dem Config, Sound-Cues aus dem Mix).",
               dauer=round(total, 2), shots=shots)
    path.write_text(json.dumps(doc, ensure_ascii=False, indent=1))
    print("→", path)


POSE_DESC = {
    "zeigen": "neutral-freundlich, zeigt auf die News", "begeistert": "begeistert, beide Fäuste hoch (gute Zahl)",
    "tipp_geben": "ernst, Zeigefinger hoch (Regel/Achtung)", "zeigestock": "erklärend, Zeigestock zur Karte",
    "daumen": "zufrieden, Daumen hoch", "zeigen_tablet": "sachlich, zeigt aufs Tablet (Fakten)",
    "laptop": "ruhig, am Laptop (Ablauf)", "selbstbewusst": "selbstbewusst, Hände in den Hüften",
    "arme_verschraenkt": "ernst/skeptisch, Arme verschränkt (Regel)", "ueberrascht": "überrascht/schockiert, Hand am Mund (0 €)",
    "nachdenklich": "nachdenklich, Hand am Kinn (Einschränkungen)", "winken": "freundlich, winkt (Outro/Folgen)",
}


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
    if cfg.get("outro"):                                         # Pflicht-Karte am Ende
        o = cfg["outro"]
        gfx.append(dict(type="outro", p=dict(title=o["title"], sub=o["sub"]), st=len(sts) - 1, ts=o["t"], t1=nfr / fps))

    # ---------------- Ton ------------------------------------------------------------------------------------------
    total = nfr / fps
    n = int((total + 0.5) * SR)
    mix = np.zeros((n, 2))
    fx = np.zeros((n, 2))

    cues = []

    def put(x, at, gain, pan0=0.0, pan1=None, name=None):
        if name:
            cues.append(dict(t=round(max(0, at), 2), sound=name, gain=gain))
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
    put(cine_whoosh(1.2, seed=11, lo=150, hi=3600, peak=0.6), 0.0, 0.30, -0.4, 0.3, name="Drohnenflug-Whoosh (lang, tief)")
    r = sfxsynth.metallic_riser(t_in + 0.1)
    put(rs(r, sfxsynth.SR), 0.0, 0.09, name="Metall-Riser")
    pr = rs(sfxsynth.punch_riser(0.5), sfxsynth.SR)
    put(pr, t_in - 0.5 + 0.02, 0.12, name="Punch-Riser (Ankunft)")
    # Flüge: Doppler-Whoosh, Höhepunkt in der Flugmitte, Panorama in Flugrichtung
    FLY_SND = {"arc": (170, 4200, 0.26, "Flug-Whoosh"), "crane": (110, 2600, 0.30, "Crane-Whoosh (tief, lang)"),
               "whip": (900, 7500, 0.24, "Whip-Swish (kurz, hell)"), "through": (140, 3400, 0.28, "Fly-through-Whoosh")}
    for k, s in enumerate(sts[1:], 1):
        fly = s["fly"]
        lo, hi, gn, nm = FLY_SND[s.get("flight", "arc")]
        d = fly + 0.55
        w = cine_whoosh(d, seed=k * 3, lo=lo, hi=hi, peak=0.55)
        start = s["t0"] - fly / 2 - 0.55 * d
        dirn = 1 if s["side"] > 0 else -1
        put(w, start, gn, -0.75 * dirn, 0.75 * dirn, name=nm)
    # News-Panel gleitet bei Ankunft herein: kurzer heller Luft-Swish in Bewegungsrichtung; Pop bei jeder neuen Grafik
    for k, s in enumerate(sts[1:], 1):
        dirn = 1 if s["side"] > 0 else -1
        put(cine_whoosh(0.45, seed=40 + k, lo=900, hi=7000, peak=0.35), s["t0"] - 0.08, 0.07, -0.6 * dirn, 0.2 * dirn, name="Karten-Swish")
    last = -9
    UI = {"number": ("reward", 0.10), "follow": ("notification", 0.11)}
    for g in gfx:
        put(_load_ui("card_pop"), g["ts"] + 0.1, 0.17 if g["ts"] - last > 0.3 else 0.08, name=f"Pop (neue Grafik: {g['type']})")
        last = g["ts"]
        if g["type"] in UI:
            nm, gn = UI[g["type"]]
            put(_load_ui(nm), g["ts"] + 0.35, gn, name=nm)
        if g["type"] == "rule" and not g["p"].get("fail"):
            put(_load_ui("success"), g["ts"] + 0.55, 0.10, name="success")
        if (g["type"] == "rule" and g["p"].get("fail")) or g["type"] == "no":
            put(down_tone(), g["ts"] + 0.5, 0.12, name="Down-Tone (Verlust)")
        if g["type"] == "outro":
            put(_load_ui("confirm"), g["ts"] + 0.45, 0.10, name="Like-Bestätigung")
    # Broadcast-Grafik: Bauchbinde, Ticker, Kapitel-Stinger (Impact)
    lt3 = cfg.get("lower_third")
    if lt3:
        put(_load_ui("card_swipe"), lt3["t0"], 0.09, -0.5, 0.0, name="Bauchbinde rein (UI)")
        put(_load_ui("click"), lt3["t0"] + 0.25, 0.07, name="Bauchbinde Klick")
        put(_load_ui("card_swipe"), lt3["t1"], 0.06, 0.0, -0.5, name="Bauchbinde raus")
    if cfg.get("ticker"):
        put(_load_ui("tick"), cfg.get("ticker_from", 1.2), 0.06, name="Ticker Blip")
    for i, (ct, lab) in enumerate(CHAPTERS):
        if i == 0:
            continue
        st = next((x for x in sts if abs(x["t0"] - ct) < 0.05), None)
        a = ct - (st.get("fly", 0.9) if st else 0.9) - 0.05
        dur = ct + 0.1 - a
        put(cine_whoosh(0.5, seed=90 + i, lo=600, hi=6000, peak=0.3), a, 0.10, 0.7, -0.4, name=f"Stinger-Swish ({lab})")
        put(_lp(cue_sound("impact_hit"), 2500), a + 0.3 * dur * 0.9, 0.13, name=f"Stinger-Impact ({lab})")
    if plan.get("outro"):
        put(cine_whoosh(2.0, seed=77, lo=140, hi=2600, peak=0.7, body=0.7), plan["outro"], 0.22, 0.2, -0.2)
    bed = city_bed(total + 0.5)[:n]
    fx[:len(bed)] += bed * cfg.get("bed_gain", 0.045)
    mus_cfg = cfg.get("music")
    if mus_cfg:                                                    # dezentes News-Musikbett, per Sidechain unter der Stimme
        mus = score(total + 0.5, [(0, "major"), (total - 2.4, "resolve")], bpm=mus_cfg.get("bpm", 112),
                    intensity=((0, 0.35), (8, 0.5), (total, 0.45)), seed=6)[:n]
        env = np.zeros(len(mus))
        vv = np.abs(v[:len(mus)]) if v.ndim == 1 else np.abs(v[:len(mus)]).mean(1)
        env[:len(vv)] = vv
        k = int(0.12 * SR)
        env = np.convolve(env, np.ones(k) / k, mode="same")
        env = np.clip(env / (np.percentile(env, 90) + 1e-9), 0, 1)
        duck = 1 - (1 - 10 ** (mus_cfg.get("duck_db", -7) / 20)) * env
        mus = mus * duck[:len(mus), None]
        fx[:len(mus)] += mus * mus_cfg.get("gain", 0.05)
        cues.append(dict(t=0.0, sound="Musikbett News-Loop (Sidechain unter Stimme)", gain=mus_cfg.get("gain", 0.05)))
    mix += fx
    mix[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))[:, None]
    raw = str(pub / "mix_raw.wav")
    import wave
    with wave.open(raw, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(mix, -1, 1) * 32767).astype("<i2").tobytes())
    gmix = cfg.get("mix_lufs", -14.0) - lufs(raw)               # Gesamtmix nur per Gain auf Ziel-Lautheit
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", raw, "-af",
                    f"volume={gmix:.2f}dB,alimiter=limit=0.84:attack=1:release=40:level=disabled",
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
                chapters=[dict(t=a, label=b) for a, b in CHAPTERS], intro=plan["intro"], disclaimer="Keine Anlageberatung",
                brand=cfg.get("brand"), lower_third=cfg.get("lower_third"), ticker=cfg.get("ticker"),
                ticker_from=cfg.get("ticker_from", 1.2), push=cfg.get("push", []))
    out = ROOT / "remotion/src/generated" / f"{name}.json"
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
    print("→", out)
    if cfg.get("shotlist"):
        write_shotlist(ROOT / cfg["shotlist"], plan, cfg, fox, gfx, cues, nfr / fps)


if __name__ == "__main__":
    main()
