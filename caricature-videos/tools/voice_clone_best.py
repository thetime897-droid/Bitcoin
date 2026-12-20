#!/usr/bin/env python3
"""Besserer Stimmklon: beste Referenz + mehrere Versuche je Satz, Auswahl nach Ähnlichkeit zur echten Stimme.

Schritt 1 (Chatterbox-Umgebung):
    /tmp/claude-0/vc/bin/python tools/voice_clone_best.py gen skript.txt work/ --voice echte_aufnahme.wav \
        --words echte_woerter.json [--n 4]
  - schneidet 4–5 Referenz-Fenster (≈10 s, an Wortgrenzen) aus der echten Aufnahme des Nutzers, erzeugt mit jedem
    zwei Testsätze und nimmt die Referenz, deren Klon der echten Stimme am ähnlichsten ist (Sprecher-Embedding).
  - Sprecher-Embedding für das Modell = Mittel über die GANZE echte Aufnahme (stabiler als 10 s).
  - je Satz n Kandidaten (verschiedene Seeds / Ausdrucksstärke), gespeichert als work/sNN_kK.wav + work/cands.json
    mit Ähnlichkeit zur echten Stimme.
Schritt 2 (System-Python mit faster-whisper):
    python3 tools/voice_clone_best.py pick skript.txt work/ out.wav [--pause 0.30]
  - Whisper prüft jeden Kandidaten (Wort-Trefferquote), Auswahl: korrekt ausgesprochen zuerst, dann am ähnlichsten.
"""
import argparse, json, re, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voice_clone import normalize, sentences  # noqa: E402

VARIANTS = [  # (seed, exaggeration, cfg_weight, temperature)
    (11, 0.50, 0.50, 0.80), (23, 0.50, 0.45, 0.75), (37, 0.60, 0.40, 0.80), (41, 0.45, 0.55, 0.70),
    (53, 0.55, 0.50, 0.85), (67, 0.50, 0.50, 0.70),
]


def trim(w, sr):
    thr = 0.012 * np.abs(w).max()
    nz = np.where(np.abs(w) > thr)[0]
    return w[max(0, nz[0] - int(0.012 * sr)):nz[-1] + int(0.05 * sr)] if len(nz) else w


def ref_windows(voice, sr, words, k=5, target=10.0):
    """Fenster ≈ target s, Start nach einer Pause, Ende an einem Wortende vor einer Pause."""
    starts = [i for i, w in enumerate(words) if i == 0 or w["s"] - words[i - 1]["e"] > 0.12]
    cands = []
    for i in starts:
        t0 = words[i]["s"]
        best = None
        for j in range(i, len(words)):
            if words[j]["e"] - t0 > target + 1.5:
                break
            gap = (words[j + 1]["s"] - words[j]["e"]) if j + 1 < len(words) else 1
            if words[j]["e"] - t0 >= target - 1.5 and gap > 0.1:
                best = j
        if best is not None:
            cands.append((t0, words[best]["e"]))
    cands = [c for c in cands if c[0] > 0.3]           # nicht direkt am Anfang (Hook schneller/lauter)
    step = max(1, len(cands) // k)
    picked, last = [], -99
    for c in cands[::step]:
        if c[0] >= last:
            picked.append(c); last = c[1]
    return picked[:k]


def gen(a):
    import librosa, soundfile as sf, torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS, T3Cond
    work = Path(a.work); work.mkdir(parents=True, exist_ok=True)
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    voice, sr = librosa.load(a.voice, sr=24000)
    words = json.load(open(a.words)); words = words["words"] if isinstance(words, dict) else words
    v16 = librosa.resample(voice, orig_sr=24000, target_sr=16000)
    # Sprecher-Embedding der echten Stimme: Mittel über alle Sätze der Aufnahme
    segs = [v16[int(s * 16000):int(e * 16000)] for s, e in ref_windows(voice, sr, words, k=12, target=5.0)] or [v16]
    utt = model.ve.embeds_from_wavs(segs, sample_rate=16000)
    spk = model.ve.utt_to_spk_embed(utt)

    def sim(w):
        e = model.ve.embeds_from_wavs([librosa.resample(w, orig_sr=model.sr, target_sr=16000)], sample_rate=16000)
        return float(model.ve.utt_to_spk_embed(e) @ spk)

    def set_spk(exag):
        c = model.conds.t3
        model.conds.t3 = T3Cond(speaker_emb=torch.from_numpy(spk[None]).float(),
                                cond_prompt_speech_tokens=c.cond_prompt_speech_tokens,
                                emotion_adv=exag * torch.ones(1, 1, 1))

    def make(text, v):
        seed, exag, cfg, temp = v
        torch.manual_seed(seed); np.random.seed(seed)
        set_spk(exag)
        w = model.generate(text, language_id="de", exaggeration=exag, cfg_weight=cfg, temperature=temp)
        return trim(w.squeeze(0).numpy(), model.sr)

    # 1) Referenz wählen
    sents = [normalize(s) for s in sentences(Path(a.script).read_text(encoding="utf-8"))]
    tests = sorted(sents, key=len)[len(sents) // 2:len(sents) // 2 + 2]
    refs = []
    for k, (s, e) in enumerate(ref_windows(voice, sr, words, k=a.refs)):
        p = work / f"ref{k}.wav"; sf.write(p, voice[int(s * sr):int(e * sr)], sr)
        refs.append(p)
    if a.extra_ref:
        refs.append(Path(a.extra_ref))
    scores = []
    for p in refs:
        model.prepare_conditionals(str(p), exaggeration=0.5)
        sc = np.mean([sim(make(t, VARIANTS[0])) for t in tests])
        scores.append(sc); print(f"Referenz {p.name}: Ähnlichkeit {sc:.4f}", flush=True)
    best = refs[int(np.argmax(scores))]
    print("→ beste Referenz", best, flush=True)
    model.prepare_conditionals(str(best), exaggeration=0.5)
    # 2) Kandidaten je Satz
    out = dict(ref=str(best), ref_scores={str(p): s for p, s in zip(refs, scores)}, sr=model.sr, sents=[])
    for i, s in enumerate(sents):
        cs = []
        for k, v in enumerate(VARIANTS[:a.n]):
            w = make(s, v)
            f = work / f"s{i:02d}_k{k}.wav"; sf.write(f, w, model.sr)
            cs.append(dict(f=str(f), sim=sim(w), dur=len(w) / model.sr, v=v))
            print(f"[{i + 1}/{len(sents)}] k{k} sim {cs[-1]['sim']:.4f} {cs[-1]['dur']:.2f}s  {s}", flush=True)
        out["sents"].append(dict(text=s, cands=cs))
        (work / "cands.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))


def resample(x, a, b):
    from scipy.signal import resample_poly
    from math import gcd
    g = gcd(int(a), int(b))
    return resample_poly(x, int(b) // g, int(a) // g).astype(np.float32)


def norm_words(t):
    t = t.lower().replace("ß", "ss")
    return re.findall(r"[a-zäöü]+", t)


def squeeze(w, sr, words, max_gap=0.22, lead=0.04, tail=0.14):
    """Pausen zwischen Wörtern (Whisper-Zeiten) auf max_gap kürzen, Rand knapp schneiden."""
    if not words:
        return w
    keep = [(max(0, int((words[0].start - lead) * sr)), None)]
    out = []
    pos = keep[0][0]
    for x, y in zip(words, words[1:]):
        gap = y.start - x.end
        if gap > max_gap:
            # Stille-Mitte herausschneiden
            c0 = int((x.end + max_gap / 2) * sr); c1 = int((y.start - max_gap / 2) * sr)
            out.append(w[pos:c0]); pos = c1
    out.append(w[pos:min(len(w), int((words[-1].end + tail) * sr))])
    y = np.concatenate(out)
    fade = int(0.006 * sr)                       # weiche Schnitte gegen Klicks
    return y if len(y) < 2 * fade else y


def pick(a):
    import soundfile as sf, difflib
    from faster_whisper import WhisperModel
    work = Path(a.work)
    meta = json.load(open(work / "cands.json"))
    wm = WhisperModel(a.whisper, device="cpu", compute_type="int8")
    parts, report = [], []
    for i, S in enumerate(meta["sents"]):
        ref = norm_words(S["text"])
        scored = []
        for c in S["cands"]:
            w, sr = sf.read(c["f"])
            w = w.astype(np.float32)
            w16 = resample(w, sr, 16000)
            segs, _ = wm.transcribe(w16, language="de", beam_size=5, word_timestamps=True,
                                    initial_prompt="Trade Republic, Saveback, PayPal")
            segs = list(segs)
            ws = [x for sg in segs for x in (sg.words or [])]
            hyp = norm_words(normalize(" ".join(sg.text for sg in segs)))
            hit = sum(1 for r in ref if any(difflib.SequenceMatcher(None, r, h).ratio() > 0.75 for h in hyp))
            acc = hit / max(1, len(ref))
            extra = max(0, len(hyp) - len(ref))
            ws_sr = [type("W", (), dict(start=x.start, end=x.end)) for x in ws]
            sq = squeeze(w, sr, ws_sr)
            c.update(acc=acc, hyp=" ".join(hyp), extra=extra, dur2=len(sq) / sr)
            scored.append((c, sq))
        dmin = min(c["dur2"] for c, _ in scored)
        best = max(scored, key=lambda cs: (round(cs[0]["acc"] - 0.05 * cs[0]["extra"], 1),
                                           cs[0]["sim"] - 0.10 * (cs[0]["dur2"] / dmin - 1)))
        c, sq = best
        report.append(dict(i=i, text=S["text"], pick=c["f"], acc=c["acc"], sim=c["sim"], dur=c["dur2"], hyp=c["hyp"]))
        print(f"[{i + 1}] acc {c['acc']:.2f} sim {c['sim']:.4f} {c['dur2']:.2f}s  {c['hyp']}", flush=True)
        parts += [sq, np.zeros(int(a.pause * sr), np.float32)]
    y = resample(np.concatenate(parts[:-1]).astype(np.float32), sr, 48000)
    sf.write(a.out, y, 48000)
    (work / "picked.json").write_text(json.dumps(report, ensure_ascii=False, indent=1))
    print("→", a.out, f"{len(y) / 48000:.1f}s  mittlere Ähnlichkeit {np.mean([r['sim'] for r in report]):.4f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["gen", "pick"]); ap.add_argument("script"); ap.add_argument("work")
    ap.add_argument("out", nargs="?"); ap.add_argument("--voice"); ap.add_argument("--words")
    ap.add_argument("--n", type=int, default=4); ap.add_argument("--refs", type=int, default=4)
    ap.add_argument("--extra-ref"); ap.add_argument("--pause", type=float, default=0.30)
    ap.add_argument("--whisper", default="/tmp/claude-0/wm/model")
    a = ap.parse_args()
    gen(a) if a.mode == "gen" else pick(a)
