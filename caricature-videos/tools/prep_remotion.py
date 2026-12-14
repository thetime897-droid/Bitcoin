#!/usr/bin/env python3
"""Bereitet ein Panda-am-Börsentisch-Short für Remotion vor (`remotion/`, Komposition `DeskShort`).

    python3 tools/prep_remotion.py examples/tr_karte_saveback_remotion.json
    cd remotion && npx remotion render src/index.ts DeskShort ../out/x.mp4 --props='{"name":"saveback"}' ...

Python liefert, was Pixel-genau aus den Posen kommen muss oder Ton ist; Remotion baut daraus das Video
(Karten-Animationen, Kamera, Panda-Bewegung, Tisch, Monitore, Laufband, Untertitel):

  public/<name>/cards/NN.webm   TR-Karten mit Alpha (aus tiktok-clips, --alpha)
  public/<name>/panda/*.png     Panda-Bilder je (Pose, Mundform, Öffnung, Brauen, Lid) – pandarig
  public/<name>/desk.png        Börsentisch (statisch), ticker.png = eine Laufband-Einheit
  public/<name>/audio.wav       Stimme + leise Clip-SFX + Zoom-Swishs, −14 LUFS
  src/generated/<name>.json     Zeitachse: Karten, Kamera pro Frame, Panda pro Frame, Untertitel
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile, wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
from compose_tr import card_bbox, chunks  # noqa: E402
from compose_tr_panda import word_time  # noqa: E402
from compose_tr_desk import desk_base, font, load_audio, swish, W, H, FPS, TOP_FRONT, PANEL_BOT, DX0, DX1  # noqa: E402
from toonfin import pandarig as rig  # noqa: E402
from toonfin.cine import SR  # noqa: E402

TALK = ["mikrofon", "zeigen", "selbstbewusst", "cool", "kaffee", "entspannt", "zeigestock"]
BLINK = {"mikrofon", "selbstbewusst", "kaffee", "zeigestock"}
LEAN = {"zeigestock": -2.4, "zeigen": -1.8, "cool": 1.4, "kaffee": 0.9, "entspannt": 1.2, "mikrofon": 0.3}
# Wörter, bei denen der Panda skeptisch guckt (Brauen zusammen) bzw. staunt (Brauen hoch)
FROWN = {"aber", "kein", "keine", "keinen", "nicht", "nachteile", "nachteil", "haken", "achtung", "pausiert", "pausierst",
         "gebühr", "kaution", "pflicht", "nur", "probleme", "regel", "vorsicht"}
RAISE = {"zahlt", "geld", "zurück", "gratis", "automatisch", "kostenlos", "herzstück", "maximal", "jeden", "jeder",
         "vervielfacht", "mirror", "metallkarte", "spannend", "drei", "1", "15", "180", "50", "100"}
CAMS = {"wide": (1.0, None), "news": (1.10, "card")}   # Nutzer: nur noch ruhige Zooms auf die Clips, nie auf den Panda


def norm(w):
    return w.lower().strip(".,:;!?\"'„“()").replace("€", "")


def level_track(v, nfr):
    hop = SR / FPS
    db = np.full(nfr, -90.0)
    for i in range(nfr):
        seg = v[int(i * hop):int((i + 1) * hop)]
        if len(seg):
            db[i] = 10 * math.log10(np.mean(seg ** 2) + 1e-12)
    peak = np.percentile(db, 97)
    lev = np.clip((db - (peak - 30)) / 24, 0, 1)
    return np.convolve(lev, np.ones(3) / 3, mode="same")


def btc_mug(x0=150, bottom=TOP_FRONT - 4, w=118, h=132):
    """Kaffeetasse mit Bitcoin-Logo auf dem Tisch (bleibt fest stehen)."""
    S = 3
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = lambda v: int(round(v * S))
    ink, top = (14, 16, 20), bottom - h
    # Schatten auf der Platte
    d.ellipse((s(x0 - 14), s(bottom - 10), s(x0 + w + 14), s(bottom + 6)), fill=(0, 0, 0, 90))
    # Henkel (außen = links)
    d.rounded_rectangle((s(x0 - 40), s(top + 26), s(x0 + 16), s(top + 98)), s(30), outline=ink, width=s(5))
    d.rounded_rectangle((s(x0 - 32), s(top + 34), s(x0 + 10), s(top + 90)), s(22), outline=(246, 246, 244), width=s(7))
    # Körper
    d.rounded_rectangle((s(x0), s(top), s(x0 + w), s(bottom)), s(16), fill=(250, 250, 248), outline=ink, width=s(5))
    d.rectangle((s(x0 + w - 22), s(top + 8), s(x0 + w - 8), s(bottom - 8)), fill=(232, 233, 236))   # Schattierung
    d.ellipse((s(x0 + 3), s(top - 9), s(x0 + w - 3), s(top + 11)), fill=(250, 250, 248), outline=ink, width=s(5))
    d.ellipse((s(x0 + 12), s(top - 4), s(x0 + w - 12), s(top + 7)), fill=(92, 58, 38))              # Kaffee
    # Bitcoin-Logo
    cx, cy, r = x0 + w / 2 - 4, top + h / 2 + 6, 34
    d.ellipse((s(cx - r), s(cy - r), s(cx + r), s(cy + r)), fill=(247, 147, 26))
    f = ImageFont.truetype(str(ROOT / "toonfin" / "fonts" / "InterDisplay-ExtraBold.otf"), s(52))
    d.text((s(cx + 1), s(cy + 1)), "B", font=f, fill="white", anchor="mm")
    for dx in (-7, 6):                                           # die zwei Striche oben/unten wie im ₿
        d.rectangle((s(cx + dx - 2.5), s(cy - 31), s(cx + dx + 2.5), s(cy - 22)), fill="white")
        d.rectangle((s(cx + dx - 2.5), s(cy + 22), s(cx + dx + 2.5), s(cy + 31)), fill="white")
    d.rounded_rectangle((s(x0 + 8), s(top + 10), s(x0 + 18), s(bottom - 16)), s(5), fill=(255, 255, 255))  # Glanz
    return im.resize((W, H), Image.LANCZOS)


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config")
    a = ap.parse_args()
    cfg = json.load(open(a.config))
    base = Path(a.config).parent
    rp = lambda p: p if os.path.isabs(p) else str((base / p).resolve())
    name = cfg["name"]
    pub = ROOT / "remotion" / "public" / name
    if pub.exists():
        shutil.rmtree(pub)
    (pub / "cards").mkdir(parents=True); (pub / "panda").mkdir()
    gen = ROOT / "remotion" / "src" / "generated"; gen.mkdir(exist_ok=True)
    tmp = tempfile.mkdtemp(prefix="prr_")
    sb = json.load(open(rp(cfg["storyboard"])))
    words = json.load(open(rp(cfg["words"])))["words"]

    # ---------------- Ton: Stimme ----------------------------------------------------------------------------
    voice = rp(cfg["voice"])
    # Nutzer: Stimme NICHT verändern → Originalspur 1:1 (kein EQ, keine Kompression, keine Lautheitsänderung)

    # ---------------- Karten ---------------------------------------------------------------------------------
    cc = {"center": 515, "top": 110, "bottom": 915, "max_w": 960, **cfg.get("cards", {})}
    CX0, CX1 = 37, 1057
    cards, t0 = [], 0.0
    for sc in sb["scenes"]:
        src = sorted(Path(rp(cfg["clips"])).glob(f"{sc['id']}-*.mov"))[0]
        d = float(sc["duration"])
        y0, y1 = card_bbox(str(src), d, tmp)
        s = min(cc["max_w"] / (CX1 - CX0), (cc["bottom"] - cc["top"]) / max(1, y1 - y0))
        cy = min(max(cc["center"], cc["top"] + (y1 - y0) * s / 2), cc["bottom"] - (y1 - y0) * s / 2)
        shutil.copy(src.with_suffix(".webm"), pub / "cards" / f"{sc['id']}.webm")
        p = sc.get("params", {})
        beats = sorted({float(it["at"]) for it in p.get("items", []) if "at" in it} |
                       ({float(p["pillsAt"])} if "pillsAt" in p else set()))
        cards.append(dict(src=f"{name}/cards/{sc['id']}.webm", start=t0, dur=d, y0=y0, y1=y1, s=s, cy=cy,
                          beats=beats, accent=p.get("accent", "#0d7d4d")))
        t0 += d
    total = t0
    nfr = int(round(total * FPS))
    zooms = [dict(t=word_time(words, z), scale=z.get("scale", 1.08), hold=z.get("hold", 1.0),
                  focus=z.get("focus", [0.5, 0.5])) for z in cfg.get("zooms", [])]

    def scene_at(t):
        for k, c in enumerate(cards):
            if c["start"] <= t < c["start"] + c["dur"]:
                return k
        return len(cards) - 1

    # ---------------- Stimme: Lautheit, Akzente --------------------------------------------------------------
    v = load_audio(voice)
    lev = level_track(v, nfr)
    acc, last = [], -1.0
    for i in range(2, nfr - 2):
        if lev[i] > 0.7 and lev[i] == lev[i - 2:i + 3].max() and i / FPS - last > 0.34:
            acc.append(i / FPS); last = i / FPS

    # ---------------- Kamera (wie Referenz: rein 0,45 s ease-in-out, raus 0,35 s ease-out) -----------------
    shots = sorted((word_time(words, s_), s_["mode"]) for s_ in cfg["shots"])
    if shots[0][0] > 0:
        shots.insert(0, (0.0, "wide"))

    def cam_params(mode, t):
        sc_, pv = CAMS[mode]
        if pv == "card":
            c = cards[scene_at(t)]
            top = c["cy"] - (c["y1"] - c["y0"]) * c["s"] / 2
            pv = (W / 2, min(c["cy"] + 40, (sc_ * top - 24) / (sc_ - 1)))
        return sc_, pv or (W / 2, H / 2)

    cam = []
    for fr in range(nfr):
        t = fr / FPS
        i = max(k for k, (ts, _) in enumerate(shots) if ts <= t + 1e-6)
        ts, mode = shots[i]
        s1, p1 = cam_params(mode, t)
        s0, p0 = cam_params(shots[i - 1][1] if i else mode, t)
        dur = 0.7 if s1 > s0 else 0.6                         # ruhig: weich rein und weich raus
        u = (t - ts) / dur
        k = 1.0 if (u >= 1 or i == 0) else (4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2)
        s = s0 + (s1 - s0) * k
        px, py = p0[0] + (p1[0] - p0[0]) * k, p0[1] + (p1[1] - p0[1]) * k
        s *= 1 + 0.004 * min(max(0.0, t - ts - dur), 3.0)
        cam.append([round(s, 4), round(px, 1), round(py, 1)])

    # ---------------- Panda: Posen, Gestik, Mimik --------------------------------------------------------------
    track = sorted((word_time(words, p), p["pose"]) for p in cfg["poses"])
    for _, p in track:
        if p not in TALK:
            raise SystemExit(f"Pose '{p}' kann nicht sprechen (nur {TALK}).")
    # lange Haltephasen automatisch aufbrechen (mehr Gestik): Wechsel auf ein Wort in der Mitte
    alt = {"zeigestock": "zeigen", "zeigen": "selbstbewusst", "mikrofon": "selbstbewusst", "selbstbewusst": "mikrofon",
           "entspannt": "mikrofon", "cool": "entspannt", "kaffee": "entspannt"}
    ext = list(track)
    for (ta, pa), (tb, _) in zip(track, track[1:] + [(total, None)]):
        if tb - ta > cfg.get("max_hold", 2.9):
            mid = [w["s"] for w in words if ta + 1.1 < w["s"] < tb - 1.1]
            if mid:
                tm = min(mid, key=lambda x: abs(x - (ta + tb) / 2))
                ext.append((tm, alt[pa]))
    track = sorted(ext)

    vis, opn = rig.lipsync(words, lev, FPS)
    vis, opn = vis[:nfr], opn[:nfr]
    brow = np.zeros(nfr)
    for w in words:
        n_ = norm(w["w"])
        f0, f1 = int(w["s"] * FPS), int(w["e"] * FPS)
        if n_ in FROWN:
            brow[max(0, f0 - 3):min(nfr, f1 + 12)] = -1
        elif n_ in RAISE or any(ch.isdigit() for ch in n_):
            brow[max(0, f0 - 2):min(nfr, f1 + 9)] = np.maximum(brow[max(0, f0 - 2):min(nfr, f1 + 9)], 1)
    for a_ in acc[::3]:                                          # gelegentlich Brauen auf Akzenten
        f0 = int(a_ * FPS)
        seg = brow[max(0, f0 - 2):f0 + 8]
        brow[max(0, f0 - 2):f0 + 8] = np.where(seg == 0, 0.5, seg)
    # weiche Übergänge, auf 0,5er-Schritte
    sm = np.convolve(brow, np.ones(5) / 5, mode="same")
    brow_q = np.round(sm * 2) / 2
    rng = np.random.default_rng(11)
    lid = np.zeros(nfr)
    tb_ = 1.0
    while tb_ < total:
        f0 = int(tb_ * FPS)
        for j, k in enumerate((0.55, 1.0, 1.0, 0.5)):
            if f0 + j < nfr:
                lid[f0 + j] = k
        tb_ += rng.uniform(2.2, 4.0)

    sprites, keys, per = {}, [], []
    PH = cfg["panda"]["h"]
    crop_box, fxs = {}, {}
    for p in TALK:
        im = Image.open(ROOT / "toonfin" / "panda" / f"{p}.png").convert("RGBA")
        bb = im.getbbox(); crop_box[p] = bb
        sc_ = PH / (bb[3] - bb[1])
        al = np.asarray(im.crop(bb))[..., 3]
        xs = np.where(al[int(al.shape[0] * 0.9):].max(0) > 40)[0]
        fxs[p] = (xs[0] + xs[-1]) / 2 * sc_

    def sprite(p, vi, ok, bq, lq):
        key = (p, vi, ok, bq, lq)
        if key not in sprites:
            im = rig.face(p, vi, (0, 0), bq, lq, ok).crop(crop_box[p])
            sc_ = PH / im.height
            im = im.resize((round(im.width * sc_), PH), Image.LANCZOS)
            fn = f"{len(sprites):04d}.png"
            im.save(pub / "panda" / fn, optimize=False, compress_level=3)
            sprites[key] = len(keys)
            keys.append(dict(src=f"{name}/panda/{fn}", w=im.width, h=im.height, fx=round(fxs[p], 1)))
        return sprites[key]

    nod_t = acc
    for fr in range(nfr):
        t = fr / FPS
        cur, prev, tc = track[0][1], track[0][1], -9.0
        for ts, p in track:
            if t >= ts:
                prev, cur, tc = cur, p, ts
        u = (t - tc) / 0.3
        pose = prev if u < 0.3 else cur
        vi = vis[fr]
        ok = 10 if vi in ("X", "MBP") else (5 if opn[fr] < 0.55 else 7 if opn[fr] < 0.8 else 10)
        bq = float(brow_q[fr]) if pose in BLINK else 0.0
        lq = float(lid[fr]) if pose in BLINK else 0.0
        si = sprite(pose, vi, ok, bq, lq)
        lv = float(lev[fr])
        nod = sum(math.exp(-((t - a_ - 0.06) / 0.075) ** 2) for a_ in nod_t if abs(t - a_) < 0.4)
        dy = 8 * nod - 3 * lv
        lt, lf = LEAN.get(cur, 0.0), LEAN.get(prev, 0.0)
        ang = lf + (lt - lf) * ease(u) + 0.9 * math.sin(t * 1.7) * (0.4 + lv)
        # Kopf-Neigung bei Skepsis/Staunen (Mimik + Gestik zusammen)
        ang += -1.4 * float(sm[fr]) if pose in BLINK else 0
        sy = 1 + 0.006 * math.sin(2 * math.pi * t / 3.1) - 0.012 * nod
        if 0 <= u < 1.6:                                         # Posenwechsel: Squash, Hüpfer, Nachfedern der Drehung
            sy *= 1 - 0.04 * math.sin(2 * math.pi * min(u, 1)) * (1 - min(u, 1))
            if 0.3 < u < 1:
                dy -= 9 * math.sin(math.pi * (u - 0.3) / 0.7)
            ang += 1.6 * math.sin(u * 7.5) * math.exp(-u * 3.2) * (1 if (int(tc * 10) % 2) else -1)
        per.append([si, round(dy, 1), round(ang, 2), round(sy, 4)])
    print(f"Panda-Bilder: {len(keys)}  Posenwechsel: {len(track)}  Akzente: {len(acc)}")

    # ---------------- Tisch + Laufband ----------------------------------------------------------------------
    desk = desk_base(mug=False)
    desk.alpha_composite(btc_mug(), (0, 0))
    d = ImageDraw.Draw(desk)
    d.text((DX1 - 30, PANEL_BOT - 25), "KEINE ANLAGEBERATUNG", font=font(19, True), fill=(120, 128, 142), anchor="rm")
    desk.save(pub / "desk.png")
    f = font(24, True)
    unit = cfg.get("ticker", "PANDA_INVESTIERT") + "   ●   "
    uw = int(f.getlength(unit))
    st = Image.new("RGBA", (uw, 36), (0, 0, 0, 0))
    ImageDraw.Draw(st).text((0, 18), unit, font=f, fill=(196, 202, 214), anchor="lm")
    st.save(pub / "ticker.png")
    shutil.copy(ROOT / "toonfin" / "fonts" / "InterDisplay-ExtraBold.otf", pub / "font.otf")

    # ---------------- Ton-Mix --------------------------------------------------------------------------------
    fxt = np.zeros(int((total + 1) * SR))

    def put(sig, at, gain):
        a0 = max(0, int(at * SR))
        seg = sig[: max(0, len(fxt) - a0)] * gain
        fxt[a0:a0 + len(seg)] += seg
    for k, (ts, mode) in enumerate(shots[1:], 1):
        zin = CAMS[mode][0] > CAMS[shots[k - 1][1]][0]
        if mode == shots[k - 1][1]:
            continue
        put(swish(0.6 if zin else 0.5, zin, k), ts - (0.3 if zin else 0.1), cfg.get("swish_gain", 0.14))
    # Akzent-Sounds (toonfin.sfxsynth): Riser enden AUF dem wichtigen Moment, Tippen für Zitate/Text
    from toonfin import sfxsynth
    gen_fx = {"riser": sfxsynth.metallic_riser, "punch_riser": sfxsynth.punch_riser, "typing": sfxsynth.typing}
    for e in cfg.get("fx", []):
        dur = e.get("dur", 1.4)
        sig = gen_fx[e["name"]](dur)
        sig = np.interp(np.arange(0, len(sig), sfxsynth.SR / SR), np.arange(len(sig)), sig) if sfxsynth.SR != SR else sig
        at = e["end"] - dur if "end" in e else (e["at"] if "at" in e else word_time(words, e))
        put(sig, at, e.get("gain", 0.15))
    fxw = os.path.join(tmp, "fx.wav")
    with wave.open(fxw, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(fxt, -1, 1) * 32767).astype("<i2").tobytes())
    ins, fc, mix = [], [], []
    for k, c in enumerate(cards):
        ins += ["-i", str(ROOT / "remotion" / "public" / c["src"])]
        ms = int(c["start"] * 1000)
        fc.append(f"[{k}:a]aresample=48000,volume={cfg.get('sfx_db', 0)}dB,adelay={ms}|{ms}[s{k}]"); mix.append(f"[s{k}]")
    n = len(cards)
    ins += ["-i", voice, "-i", fxw]
    # Stimme: nur lauter (reiner Gain auf `voice_lufs`), ein Limiter fängt die wenigen Spitzen ab – kein EQ, keine Kompression
    vchain = "aresample=48000"
    if cfg.get("voice_lufs"):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-i", voice, "-af", "ebur128", "-f", "null", "-"],
                           capture_output=True, text=True).stderr
        vi = float(r[r.rindex("I:"):].split()[1])
        g = cfg["voice_lufs"] - vi
        vchain += f",volume={g:.2f}dB,alimiter=limit=0.84:attack=1:release=60:level=disabled"
        print(f"Stimme: {vi:.1f} LUFS → +{g:.1f} dB")
    fc.append(f"[{n}:a]{vchain},aformat=channel_layouts=stereo[vo]")
    fc.append(f"[{n + 1}:a]aresample=48000,aformat=channel_layouts=stereo[fx]")
    fc.append(f"[vo][fx]{''.join(mix)}amix=inputs={n + 2}:normalize=0:duration=first,apad,atrim=0:{total:.3f}[m]")
    mixw = os.path.join(tmp, "mix.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(fc), "-map", "[m]", mixw], check=True)
    safety = ["-af", "alimiter=limit=0.84:attack=1:release=40:level=disabled"] if cfg.get("voice_lufs") else []
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mixw, *safety, "-c:a", "pcm_s16le", str(pub / "audio.wav")], check=True)

    caps = [[dict(w=w_["w"].upper(), s=round(w_["s"], 3), e=round(w_["e"], 3)) for w_ in c]
            for c in chunks(words, cfg.get("cap_words", 3), cfg.get("cap_chars", 22))]
    data = dict(name=name, fps=FPS, frames=nfr, total=total, w=W, h=H, cards=cards, zooms=zooms, cam=cam,
                panda=dict(x=cfg["panda"]["x"], feet=cfg["panda"]["feet"], sprites=keys, frames=per),
                caps=caps, ticker=dict(src=f"{name}/ticker.png", w=uw),
                desk=f"{name}/desk.png", audio=f"{name}/audio.wav", font=f"{name}/font.otf",
                geo=dict(top_front=TOP_FRONT, panel_bot=PANEL_BOT, dx0=DX0, dx1=DX1))
    (gen / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), default=lambda o: o.item()))
    print("→", gen / f"{name}.json", f"{total:.2f}s {nfr} Frames")


if __name__ == "__main__":
    main()
