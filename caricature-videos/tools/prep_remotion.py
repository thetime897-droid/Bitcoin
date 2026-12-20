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
from toonfin import pandaparts as pp  # noqa: E402
from toonfin.cine import SR  # noqa: E402

TALK = ["mikrofon", "zeigen", "selbstbewusst", "cool", "kaffee", "entspannt", "zeigestock",
        "finger", "daumen", "winken", "jubel", "nachdenklich", "arme_verschraenkt", "laptop", "zeigen_tablet",
        # Referenzbögen des Nutzers (toonfin/panda_ref/)
        "stopp", "haende_huefte", "laessig", "schockiert", "zeigen_hand", "skeptisch", "analyse"]          # Gesten-Posen: Körper mit Hand-Geste + sprechender Spender-Kopf
BLINK = {"mikrofon", "selbstbewusst", "kaffee", "zeigestock"}
BROWS = {"tipp_geben", "daumen", "nachdenklich", "laptop", "zeigen_tablet"}                       # eigene Köpfe der Gesten-Posen: Brauen ja, Blinzeln nicht
LEAN = {"zeigestock": -2.4, "zeigen": -1.8, "cool": 1.4, "kaffee": 0.9, "entspannt": 1.2, "mikrofon": 0.3}
# Wörter, bei denen der Panda skeptisch guckt (Brauen zusammen) bzw. staunt (Brauen hoch)
FROWN = {"aber", "kein", "keine", "keinen", "nicht", "nachteile", "nachteil", "haken", "achtung", "pausiert", "pausierst",
         "gebühr", "kaution", "pflicht", "nur", "probleme", "regel", "vorsicht"}
RAISE = {"zahlt", "geld", "zurück", "gratis", "automatisch", "kostenlos", "herzstück", "maximal", "jeden", "jeder",
         "vervielfacht", "mirror", "metallkarte", "spannend", "drei", "1", "15", "180", "50", "100"}
CAMS = {"wide": (1.0, None), "news": (1.10, "card")}   # Nutzer: nur noch ruhige Zooms auf die Clips, nie auf den Panda


# Posen je Stimmung (Abwechslung: reihum, nie zweimal dieselbe hintereinander; `_l` = andere Seite/Hand)
POSE_BY_MOOD = {
    "begeistert": ["daumen", "selbstbewusst", "daumen_l", "zeigen_tablet"],
    "positiv": ["daumen", "laptop", "entspannt", "daumen_l", "selbstbewusst"],
    "warnend": ["stopp", "finger", "schockiert", "arme_verschraenkt", "stopp_l", "finger_l"],
    "ernst": ["haende_huefte", "arme_verschraenkt", "skeptisch", "nachdenklich", "finger_l"],
    "frage": ["skeptisch", "nachdenklich", "analyse"],
    "ruhig": ["laessig", "entspannt", "laptop", "cool"],
    "neutral": ["zeigestock", "zeigen_hand", "zeigen_tablet", "analyse", "zeigen_l", "laptop", "zeigestock_l",
                "zeigen_hand_l", "zeigen", "zeigen_tablet_l", "selbstbewusst"],
}
POINTING = ["zeigestock", "zeigen_hand", "zeigen_tablet", "zeigen_l", "zeigestock_l", "zeigen_hand_l", "zeigen",
            "zeigen_tablet_l"]


def auto_poses(phr, card_in, total, cfg):
    """Pose je Satzteil aus der Stimmung; neuer Clip → Zeigegeste; lange Satzteile bekommen eine zweite Geste."""
    min_gap = cfg.get("min_pose_gap", 1.6)
    track = [(0.0, cfg.get("first_pose", "winken"))]
    used = {m: 0 for m in POSE_BY_MOOD}

    def pick(m, avoid):
        c = POSE_BY_MOOD.get(m, POSE_BY_MOOD["neutral"])
        for _ in range(len(c)):
            q = c[used.setdefault(m, 0) % len(c)]; used[m] += 1
            if pp.base_pose(q) not in avoid:
                return q
        # alles schon kürzlich benutzt: wenigstens nicht dieselbe Pose wie gerade eben
        last = pp.base_pose(track[-1][1])
        return next((q for q in c if pp.base_pose(q) != last), c[0])

    for p_ in phr:
        t0 = max(0.0, p_["s"] - 0.15)                       # Geste kommt kurz vor dem Wort
        if t0 - track[-1][0] < min_gap:
            continue
        m = p_["mood"]
        newcard = any(-0.4 < t0 - c < 1.2 for c in card_in)
        avoid = {pp.base_pose(track[-1][1])} | ({pp.base_pose(track[-2][1])} if len(track) > 1 else set())
        if newcard and m in ("neutral", "positiv"):
            q = POINTING[used.setdefault("_pt", 0) % len(POINTING)]; used["_pt"] += 1
            if pp.base_pose(q) in avoid:
                q = POINTING[used["_pt"] % len(POINTING)]; used["_pt"] += 1
        else:
            q = pick(m, avoid)
        track.append((t0, q))
        if p_["e"] - p_["s"] > 3.4:                         # langer Satzteil: zweite Geste in der Mitte
            tm = (p_["s"] + p_["e"]) / 2
            avoid = {pp.base_pose(q), pp.base_pose(track[-2][1])}
            track.append((tm, pick("neutral" if m in ("frage",) else m, avoid)))
    return sorted(track)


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
    sb = {} if cfg.get("no_cards") else json.load(open(rp(cfg["storyboard"])))
    words = json.load(open(rp(cfg["words"])))["words"]

    # ---------------- Ton: Stimme ----------------------------------------------------------------------------
    voice = rp(cfg["voice"])
    # Nutzer: Stimme NICHT verändern → Originalspur 1:1 (kein EQ, keine Kompression, keine Lautheitsänderung)

    # ---------------- Karten ---------------------------------------------------------------------------------
    cc = {"center": 515, "top": 110, "bottom": 915, "max_w": 960, **cfg.get("cards", {})}
    CX0, CX1 = 37, 1057
    cards, t0 = [], 0.0
    for sc in ([] if cfg.get("no_cards") else sb["scenes"]):   # no_cards: nur Panda-Rig (z. B. für FoxShort)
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
    total = cfg["total"] if cfg.get("no_cards") else t0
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

    # ---------------- Stimmung je Satzteil (Text-Sentiment + Lautheit/Tonhöhe der Stimme) ----------------------
    from toonfin import mood as moodmod
    phr = moodmod.phrases(words, v, SR, cfg.get("tone"))
    (pub / "mood.json").write_text(json.dumps(phr, ensure_ascii=False, indent=1))
    for p_ in phr:
        print(f"  {p_['s']:5.1f}s {p_['mood']:10s} {p_['text'][:60]}")

    # ---------------- Panda: Posen, Gestik, Mimik --------------------------------------------------------------
    if cfg.get("auto_poses"):
        track = auto_poses(phr, cfg.get("card_in") or [c["start"] for c in cards], total, cfg)
        (pub / "poses_auto.json").write_text(json.dumps([dict(at=round(a, 2), pose=b) for a, b in track], indent=1))
    else:
        track = sorted((word_time(words, p), p["pose"]) for p in cfg["poses"])
    for _, p in track:
        if pp.base_pose(p) not in TALK:
            raise SystemExit(f"Pose '{p}' kann nicht sprechen (nur {TALK}).")
    # lange Haltephasen automatisch aufbrechen (mehr Gestik): Wechsel auf ein Wort in der Mitte
    # Nutzer: kein Mikrofon mehr; Abwechslung über gespiegelte Gesten (`_l` = andere Hand / andere Seite)
    alt = {"zeigestock": "zeigen", "zeigen": "selbstbewusst", "selbstbewusst": "entspannt", "entspannt": "zeigen_l",
           "cool": "entspannt", "kaffee": "entspannt", "finger": "zeigen", "daumen": "selbstbewusst",
           "winken": "entspannt", "jubel": "selbstbewusst", "zeigestock_l": "zeigen_l", "zeigen_l": "selbstbewusst",
           "finger_l": "zeigen_l", "daumen_l": "entspannt"}
    ext = list(track)
    for (ta, pa), (tb, _) in ([] if cfg.get("auto_poses") else zip(track, track[1:] + [(total, None)])):
        if tb - ta > cfg.get("max_hold", 2.9) and pa in alt:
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
    # Stimmung → Gewichte je Frame (weich ein-/ausgeblendet) und Grund-Mimik
    MOODS = ("begeistert", "positiv", "warnend", "ernst", "frage", "ruhig")
    mw = {m: np.zeros(nfr) for m in MOODS}
    for k_, p_ in enumerate(phr):
        e_ = phr[k_ + 1]["s"] if k_ + 1 < len(phr) else total
        if p_["mood"] in mw:
            mw[p_["mood"]][int(max(0, p_["s"] - 0.2) * FPS):int(min(e_, p_["e"] + 0.5) * FPS)] = 1
    ker = np.hanning(15); ker /= ker.sum()
    for m in MOODS:
        mw[m] = np.convolve(mw[m], ker, mode="same")
    BROW_M = {"begeistert": 1.0, "positiv": 0.5, "warnend": -1.0, "ernst": -0.5, "frage": 1.0}
    base_b = sum(mw[m] * b for m, b in BROW_M.items())
    brow = np.where(brow != 0, brow, np.round(base_b * 2) / 2)
    # weiche Übergänge, auf 0,5er-Schritte
    sm = np.convolve(brow, np.ones(5) / 5, mode="same")
    brow_q = np.round(sm * 2) / 2
    rng = np.random.default_rng(11)
    lid = np.zeros(nfr)
    tb_ = 1.0
    while tb_ < total:
        f0 = int(tb_ * FPS)
        for j, k in enumerate((0.3, 0.55, 0.55, 0.25)):
            if f0 + j < nfr:
                lid[f0 + j] = k   # Nutzer: Augen immer sichtbar → nur halbes Lid
        tb_ += rng.uniform(2.2, 4.0)

    per = []
    # ---------------- Panda-Rig: Körper / Kopf / Arm getrennt (natürliche Bewegung, Reaktionen auf Inhalte) -------
    PH = cfg["panda"]["h"]
    poses_used = sorted({p for _, p in track})
    pinfo, pidx, pinfo_ref = [], {}, {}
    for p in poses_used:
        bi, dn = pp.body_image(p), pp.head_donor(p)
        src_a = pp._src(bi)
        src = Image.fromarray(src_a, "RGBA")
        sc_ = PH / src.height
        # v14: gleiche Kopfgröße und Halshöhe in allen Posen (Bilder sind unterschiedlich gerahmt)
        def _hw(img):
            hm = pp.masks(img)[0]; xs_ = np.nonzero(hm.any(0))[0]
            return xs_[-1] - xs_[0]
        if "_ref" not in pinfo_ref:
            rimg = cfg.get("ref_pose", "zeigestock"); rh = Image.open(pp.HERE / "panda" / f"{rimg}.png").height
            pinfo_ref["_ref"] = (_hw(rimg) * PH / rh, (rh - pp.HEAD[rimg][1][1]) * PH / rh)
        ref_w, ref_nb = pinfo_ref["_ref"]
        sc_ = float(np.clip(ref_w / _hw(bi), sc_ * 0.75, sc_ * 1.3))
        oy_ = (src.height - pp.HEAD[bi][1][1]) * sc_ - ref_nb
        rs = lambda im: im.resize((max(1, round(im.width * sc_)), max(1, round(im.height * sc_))), Image.LANCZOS)
        al = src_a[..., 3]
        xs = np.where(al[int(al.shape[0] * 0.9):].max(0) > 40)[0]
        whole = cfg.get("whole_figure", False) and bi == dn       # v13: ganze 2D-Figur, nichts ausgeschnitten
        b = rs(pp.body(bi, keep_head=(bi == dn), keep_arms=whole)); b.save(pub / "panda" / f"body_{p}.png")
        _, arm_ms, front_m, _ = pp.masks(bi)
        k, (dnx, dny), (tnx, tny) = pp.head_fit(p)
        _, hb = pp.part(Image.fromarray(pp._src(dn), "RGBA"), pp.masks(dn)[0])
        f_ = sc_ * k                                           # Spender-Kopf → Zielgröße
        info = dict(mirror=p.endswith("_l"), oy=round(oy_, 1),
                    body=dict(src=f"{name}/panda/body_{p}.png", w=b.width, h=b.height), fx=round((xs[0] + xs[-1]) / 2 * sc_, 1),
                    # Spender-Kopf etwas tiefer ansetzen → Kinn überlappt den Kragen, nie ein Spalt zum Körper
                    head=dict(x=round(tnx * sc_ - (dnx - hb[0]) * f_, 1),
                              y=round(tny * sc_ - (dny - hb[1]) * f_, 1),
                              px=round((dnx - hb[0]) * f_, 1), py=round((dny - hb[1]) * f_, 1), f=f_), arms=[], front=None)
        for j, (m, (_, (qx, qy), sg)) in enumerate([] if whole else zip(arm_ms, pp.ARM.get(bi, []))):
            im, bb = pp.part(src, m)
            im = rs(im); im.save(pub / "panda" / f"arm{j}_{p}.png")
            info["arms"].append(dict(src=f"{name}/panda/arm{j}_{p}.png", w=im.width, h=im.height, x=round(bb[0] * sc_, 1),
                                     y=round(bb[1] * sc_, 1), px=round((qx - bb[0]) * sc_, 1),
                                     py=round((qy - bb[1]) * sc_, 1), sg=sg))
        if front_m.any() and not whole:
            im, bb = pp.part(src, front_m)
            im = rs(im); im.save(pub / "panda" / f"front_{p}.png")
            qx, qy = pp.FRONT[bi][1]
            info["front"] = dict(src=f"{name}/panda/front_{p}.png", w=im.width, h=im.height, x=round(bb[0] * sc_, 1),
                                 y=round(bb[1] * sc_, 1), px=round((qx - bb[0]) * sc_, 1), py=round((qy - bb[1]) * sc_, 1))
        pidx[p] = len(pinfo); pinfo.append(info)
    heads, hkeys = {}, []

    def head_sprite(p, vi, ok, bq, lq):
        dn = pp.head_donor(p)
        f_ = pinfo[pidx[p]]["head"]["f"]
        key = (dn, round(f_, 4), vi, ok, bq, lq)
        if key not in heads:
            src_face = rig.face(dn, vi, (0, 0), bq, lq, ok)
            im, _ = pp.part(src_face, pp.masks(dn)[0])
            im = im.resize((round(im.width * f_), round(im.height * f_)), Image.LANCZOS)
            fn = f"h{len(heads):04d}.png"
            im.save(pub / "panda" / fn, optimize=False, compress_level=3)
            heads[key] = len(hkeys)
            hkeys.append(dict(src=f"{name}/panda/{fn}", w=im.width, h=im.height))
        return heads[key]

    # --- Ereignisse aus Inhalt + Stimme (Gesten führen das Wort leicht an: Stroke ~0,1 s vor dem Wort) ---
    rng2 = np.random.default_rng(7)
    ph = rng2.uniform(0, 2 * np.pi, 24)

    def noise(t, k, f):                                         # weiches, nicht periodisches Rauschen (−1..1)
        return (math.sin(t * f * 1.0 + ph[k]) * 0.55 + math.sin(t * f * 1.73 + ph[k + 1]) * 0.3
                + math.sin(t * f * 2.91 + ph[k + 2]) * 0.15)

    def spring(u, w=14.0, z=4.5):                               # 0→1 mit Überschwingen (u in s)
        if u <= 0:
            return 0.0
        return 1 - math.exp(-z * u) * math.cos(w * u)

    def bump(u, d):                                             # 0→1→0 über d Sekunden (weich)
        return math.sin(math.pi * u / d) ** 2 if 0 <= u <= d else 0.0

    NEG = {"kein", "keine", "keinen", "nicht", "nicht.", "nachteile", "probleme"}
    POS = {"kostenlos", "gratis", "automatisch", "zurück", "investiert", "summiert"}
    shakes, nods2, surpr, last = [], [], [], {"s": -9, "n": -9, "u": -9}
    for w in words:
        n_ = norm(w["w"])
        if n_ in NEG and w["s"] - last["s"] > 2.5:
            shakes.append(w["s"] - 0.08); last["s"] = w["s"]
        elif n_ in POS and w["s"] - last["n"] > 2.0:
            nods2.append(w["s"] - 0.1); last["n"] = w["s"]
        elif any(ch.isdigit() for ch in n_) and w["s"] - last["u"] > 2.0:
            surpr.append(w["s"] - 0.12); last["u"] = w["s"]
    card_in = cfg.get("card_in") or [c["start"] for c in cards]
    beats = sorted(c["start"] + b - 0.1 for c in cards for b in c["beats"])
    pauses = [(a["e"], b["s"]) for a, b in zip(words, words[1:]) if b["s"] - a["e"] > 0.35]
    shifts, ts_ = [], 2.5                                       # Gewichtsverlagerung alle 4–7 s
    while ts_ < total:
        shifts.append((ts_, rng2.uniform(-1, 1))); ts_ += rng2.uniform(4, 7)
    nods = [a_ for k, a_ in enumerate(acc)]
    lev_s = np.convolve(lev, np.ones(7) / 7, mode="same")       # Sprech-Energie (geglättet)

    def pose_at(t):
        cur, prev, tc = track[0][1], track[0][1], -9.0
        for ts, p in track:
            if t >= ts:
                prev, cur, tc = cur, p, ts
        return cur, prev, tc

    for fr in range(nfr):
        t = fr / FPS
        cur, prev, tc = pose_at(t)
        u = t - tc                                              # Sekunden seit Posenwechsel
        pose = prev if u < 0.09 else cur                        # Antizipation: erst ducken, dann wechseln
        vi = vis[fr]
        ok = 10 if vi in ("X", "MBP") else (5 if opn[fr] < 0.55 else 7 if opn[fr] < 0.8 else 10)
        if vi not in ("X", "MBP"):                               # begeistert: Mund weiter auf, ernst/ruhig: etwas kleiner
            if mw["begeistert"][fr] > 0.5 and ok < 10:
                ok = 7 if ok == 5 else 10
            elif (mw["ernst"][fr] > 0.5 or mw["ruhig"][fr] > 0.5) and ok == 10 and opn[fr] < 0.9:
                ok = 7
        hd_ = pp.head_donor(pose)
        bq = float(brow_q[fr]) if hd_ in BLINK | BROWS else 0.0
        lq = float(lid[fr]) if hd_ in BLINK and hd_ != "kaffee" else 0.0   # kaffee: Augen schon lachend zu
        hi = head_sprite(pose, vi, ok, bq, lq)
        lv = float(lev_s[fr])
        bp_ = pp.base_pose(pose)
        # Körper: Atmen, langsames Wiegen, Gewichtsverlagerung (Ziel weich angesteuert)
        wt = 0.0
        for ts, v_ in shifts:
            if t >= ts:
                wt = wt + (v_ - wt) * ease((t - ts) / 0.9)
        bdx = 5 * wt + 2.5 * noise(t, 0, 0.35)
        mo = lambda q: 55.0 if q.endswith("_l") else 0.0         # gespiegelte Geste: Platz zur Tasse lassen
        bdx += mo(prev) + (mo(cur) - mo(prev)) * ease((u - 0.02) / 0.3)
        bang = 0.9 * wt + 0.6 * noise(t, 3, 0.42) + LEAN.get(bp_, 0) * 0.5
        breath = math.sin(2 * math.pi * t / (3.6 if lv < 0.2 else 2.8))
        bsy = 1 + 0.006 * breath
        bdy = -1.5 * breath
        # Kopf: führt, Körper folgt (Überlappung); Mikro-Bewegung beim Sprechen
        hang = 1.1 * noise(t, 6, 0.8) * (0.4 + lv) - 0.5 * (0.9 * wt)
        hdx, hdy = 1.5 * noise(t, 9, 0.6), 2.2 * lv
        for a_ in nods:                                         # Nicken auf betonte Silben (Kopf), Körper 70 ms später
            if -0.1 < t - a_ < 0.45:
                hdy += 4 * bump(t - a_ + 0.06, 0.32); hang += 1.2 * bump(t - a_ + 0.06, 0.32)
                bdy += 3.5 * bump(t - a_ - 0.01, 0.34)
        for s_ in shakes:                                       # Kopfschütteln bei Verneinung
            if 0 <= t - s_ < 0.7:
                k = (t - s_) / 0.7
                o = math.sin(k * 2 * math.pi * 2.5) * (1 - k) ** 1.2
                hang += 4.2 * o; hdx += 7 * o
        for s_ in nods2:                                        # Doppel-Nicken bei Positivem
            if 0 <= t - s_ < 0.7:
                hdy += 8 * (bump(t - s_, 0.32) + 0.7 * bump(t - s_ - 0.3, 0.34))
        for s_ in surpr:                                        # Staunen bei Zahlen: Kopf zurück, Körper aufrichten
            if -0.05 < t - s_ < 0.9:
                k = bump(t - s_ + 0.05, 0.9)
                hdy -= 7 * k; bsy += 0.012 * k; bang -= 0.8 * k
        for c_ in card_in:                                      # neuer Clip: Blick/Kopf nach oben zum Clip
            if -0.15 < t - c_ < 1.0:
                k = bump(t - c_ + 0.15, 1.15)
                hdy -= 6 * k; hang -= 1.5 * k
        hang += -1.6 * float(sm[fr]) if hd_ in BLINK else 0      # Skepsis: Kopf schief (mit Brauen)
        # Moves nach Stimmung (ganze Figur, nichts wird abgetrennt)
        wb, wp, ww, we, wq, wr = (float(mw[m][fr]) for m in MOODS)
        calm = 1 - 0.55 * max(we, wr)                            # ernst/ruhig: weniger Gewackel
        bdx *= calm; bang = bang * calm + 0.8 * we - 0.6 * ww    # ernst: leicht zurück, warnend: nach vorn
        bdy += 4.0 * ww; bsy += 0.008 * ww                       # warnend: reinlehnen
        bang += 2.6 * wq * math.sin(min(1.0, wq) * math.pi / 2)   # Frage: Kopf/Körper schief
        for a_ in acc:
            if wb > 0.3 and -0.05 < t - a_ < 0.4:                # begeistert: kleine Hüpfer auf betonte Silben
                bdy -= 9 * wb * bump(t - a_ + 0.05, 0.36); bsy += 0.015 * wb * bump(t - a_ + 0.05, 0.36)
            if wp > 0.3 and -0.05 < t - a_ < 0.4:                # positiv: federndes Nicken
                hdy += 3 * wp * bump(t - a_ + 0.05, 0.3)
        bdx += 3.5 * wb * noise(t, 15, 1.3)                       # begeistert: mehr Wiegen
        # Posenwechsel: ducken → wechseln → Überschwingen, Kopf hängt nach
        if -0.1 < u < 0.09:
            d = bump(u + 0.1, 0.19)
            bsy -= 0.03 * d; bdy += 6 * d
        if 0.09 <= u < 1.2:
            v = u - 0.09
            sgn = 1 if (int(tc * 10) % 2) else -1
            bang += 2.2 * sgn * math.exp(-5 * v) * math.cos(11 * v) * (1 - min(1, v))
            hang -= 2.8 * sgn * math.exp(-4 * v) * math.sin(10 * v)
            bdy -= 7 * math.sin(math.pi * min(v, 0.25) / 0.25) if v < 0.25 else 0
        # Arme/Hände: jede Geste mit eigener Bewegung; Einschwingen von unten beim Posenwechsel
        aang = 0.0
        # Nutzer: Körper muss immer zusammenbleiben → kleine Winkel an Ellbogen/Handgelenk, Zeige-Arm fest
        AMP = {"zeigestock": 0.75, "finger": 0.4, "daumen": 0.35, "winken": 0.8, "jubel": 0.45}
        if bp_ in AMP:
            amp = AMP[bp_]
            aang = 2.0 * noise(t, 12, 0.9) * amp - 2.5 * lv * amp
            if 0.09 <= u < 0.7:
                aang += (1 - spring(u - 0.09, 13, 5.5)) * 14 * amp    # Arm schwingt hoch (Antizipation → Überschwingen)
            if bp_ in ("zeigestock", "finger"):
                for b_ in beats + card_in:                            # Tipp zum Clip / Listenpunkt, kurz vor dem Wort
                    if -0.12 < t - b_ < 0.6:
                        aang -= 11 * amp * (bump(t - b_ + 0.12, 0.3) - 0.25 * bump(t - b_ - 0.18, 0.3))
            if bp_ == "finger":                                      # erhobener Zeigefinger: Betonung, bei „nicht“ wackeln
                for s_ in shakes:
                    if 0 <= t - s_ < 0.8:
                        kk = (t - s_) / 0.8
                        aang += 9 * math.sin(kk * 2 * math.pi * 3) * (1 - kk)
            if bp_ == "daumen" and 0.35 < u < 1.0:                   # Daumen hoch: kurzer Nachdruck
                aang -= 9 * bump(u - 0.35, 0.4)
            if bp_ == "winken":                                      # Winken: erst kräftig, dann ruhig
                aang += math.sin(2 * math.pi * 2.3 * u) * (9 if u < 1.6 else 3.5)
            if bp_ == "jubel" and u > 0.3:                           # Fäuste pumpen
                aang -= 10 * abs(math.sin(math.pi * 2.6 * (u - 0.3))) * math.exp(-max(0, u - 1.4) * 1.5)
        fdy = -3.0 * lv if bp_ in pp.FRONT else 0.0
        WHOLE = cfg.get("whole_figure", False)
        if WHOLE and bp_ == "winken" and u < 2.0:                 # ganze Figur: Winken = leichtes Wiegen
            bang += 1.1 * math.sin(2 * math.pi * 1.6 * u) * math.exp(-0.8 * u)
        if bp_ in ("zeigen",) or WHOLE:                          # Betonung über den ganzen Körper (nichts ausgeschnitten)
            for b_ in beats + card_in:
                if -0.12 < t - b_ < 0.5:
                    bdx += 5 * bump(t - b_ + 0.12, 0.35); bang -= 1.2 * bump(t - b_ + 0.12, 0.35)
        # Nutzer: Kopf und Körper sind immer EINE Figur → Kopfbewegung geht komplett auf den ganzen Körper,
        # der Kopf liegt immer deckungsgleich auf seinem eigenen Hals (kein Versatz, keine eigene Drehung).
        bdx += 0.6 * hdx; bdy += 0.6 * hdy; bang += 0.35 * hang
        hdx = hdy = hang = 0.0
        per.append([pidx[pose], hi, round(bdx, 1), round(bdy, 1), round(bang, 2), round(bsy, 4),
                    round(hang, 2), round(hdx, 1), round(hdy, 1), round(aang, 2), round(fdy, 1)])
    print(f"Kopf-Bilder: {len(hkeys)}  Posenwechsel: {len(track)}  Akzente: {len(acc)}")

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
                panda=dict(x=cfg["panda"]["x"], feet=cfg["panda"]["feet"], poses=pinfo, heads=hkeys, frames=per),
                caps=caps, ticker=dict(src=f"{name}/ticker.png", w=uw),
                desk=f"{name}/desk.png", audio=f"{name}/audio.wav", font=f"{name}/font.otf",
                geo=dict(top_front=TOP_FRONT, panel_bot=PANEL_BOT, dx0=DX0, dx1=DX1))
    if cfg.get("style") == "clean":                       # Referenz-Stil: nur Figur, harte Schnitte Totale/Nah je Satzteil
        cl = cfg.get("clean", {})
        close = cl.get("close", 1.22)
        cuts = [[round(max(0.0, p_["s"] - 0.04), 3), 1.0 if i % 2 == 0 else close] for i, p_ in enumerate(phr)]
        data["clean"] = dict(cuts=cuts, origin=cl.get("origin", [540, 1250]), cap_y=cl.get("cap_y", 1010),
                             pills=cl.get("pills", []), disclaimer=cl.get("disclaimer", "Keine Anlageberatung"))
    (gen / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), default=lambda o: o.item()))
    print("→", gen / f"{name}.json", f"{total:.2f}s {nfr} Frames")


if __name__ == "__main__":
    main()
