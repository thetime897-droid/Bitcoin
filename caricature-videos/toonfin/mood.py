"""Stimmung pro Satzteil aus Text + Stimme → steuert Mimik, Posen und Moves des Panda.

Text: german-sentiment-bert (Oliver Guhr, MIT, ONNX von huggingface.co/oliverguhr/german-sentiment-bert)
       → positiv / negativ / neutral mit Wahrscheinlichkeit. Modell-Ordner per Umgebungsvariable GSENT_DIR
       (Standard /tmp/claude-0/models/gsent mit onnx/model.onnx + vocab.txt). Fehlt das Modell, nur Stichwörter.
Stimme: Lautheit (RMS) und Tonhöhe (Autokorrelation, 75–400 Hz) je Satzteil relativ zum Mittel des Sprechers
       → „energie“ (z-Wert), „hoch“ (Tonhöhe z-Wert). Laut + hoch = aufgeregt/begeistert, leise + tief = ruhig/ernst.

phrases(words, voice, sr) → [{s, e, text, sent, p, energy, pitch, mood}]
mood ∈ {"begeistert", "positiv", "ernst", "warnend", "frage", "ruhig", "neutral"}
"""
import os
import re
from pathlib import Path

import numpy as np

GSENT = Path(os.environ.get("GSENT_DIR", "/tmp/claude-0/models/gsent"))
WARN = {"aber", "achtung", "kein", "keine", "keinen", "nicht", "nichts", "nachteile", "probleme", "haken", "regel",
        "vorsicht", "kostet", "stoppt", "gestoppt", "schließen", "schließung", "droht", "gefahr", "sperre"}
HYPE = {"kostenlos", "gratis", "automatisch", "herzstück", "zurück", "180", "bis"}


def _sentiment(texts):
    try:
        import onnxruntime as ort
        from tokenizers import BertWordPieceTokenizer
    except ImportError:
        return None
    if not (GSENT / "onnx" / "model.onnx").exists():
        return None
    tok = BertWordPieceTokenizer(str(GSENT / "vocab.txt"), lowercase=False)
    sess = ort.InferenceSession(str(GSENT / "onnx" / "model.onnx"), providers=["CPUExecutionProvider"])
    names = [i.name for i in sess.get_inputs()]
    out = []
    for t in texts:
        # wie im Original-Paket: Zahlen/Sonderzeichen vereinfachen
        t = re.sub(r"[^\w\s,.!?äöüÄÖÜß€%-]", " ", t)
        enc = tok.encode(t)
        feed = {"input_ids": np.array([enc.ids], np.int64), "attention_mask": np.array([enc.attention_mask], np.int64),
                "token_type_ids": np.array([enc.type_ids], np.int64)}
        lo = sess.run(None, {k: v for k, v in feed.items() if k in names})[0][0]
        pr = np.exp(lo - lo.max()); pr /= pr.sum()
        lab = ["positiv", "negativ", "neutral"][int(pr.argmax())]
        out.append((lab, float(pr.max()), pr))
    return out


def _pitch(x, sr):
    """Grundfrequenz eines Abschnitts (Median über 40-ms-Fenster, nur stimmhafte)."""
    n = int(0.04 * sr); hop = n // 2
    f = []
    for i in range(0, len(x) - n, hop):
        w = x[i:i + n] * np.hanning(n)
        if np.sqrt((w ** 2).mean()) < 0.01:
            continue
        ac = np.correlate(w, w, "full")[n - 1:]
        lo, hi = int(sr / 400), int(sr / 75)
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] > 0.35 * ac[0]:
            f.append(sr / k)
    return float(np.median(f)) if f else np.nan


def phrases(words, voice, sr, tone=None):
    """tone="ernst": ernstes Thema → nie begeistert/positiv (keine Hüpfer, kein Daumen)."""
    voice = np.asarray(voice, dtype=np.float32)
    if voice.ndim > 1:
        voice = voice.mean(1)
    if sr > 16000:                                      # Tonhöhe reicht bei 16 kHz, spart Rechenzeit
        step = int(round(sr / 16000)); voice = voice[::step]; sr = sr / step
    # Satzteile an Satzzeichen oder Pausen > 0,35 s
    ph, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        gap = words[i + 1]["s"] - w["e"] if i + 1 < len(words) else 9
        ordinal = re.fullmatch(r"\d+\.", w["w"]) is not None      # „1. Januar“ ist kein Satzende
        if (re.search(r"[.,:;!?–]$", w["w"]) and not ordinal) or gap > 0.35:
            ph.append(cur); cur = []
    if cur:
        ph.append(cur)
    texts = [" ".join(w["w"] for w in p) for p in ph]
    sent = _sentiment(texts)
    rms, f0 = [], []
    for p in ph:
        a, b = int(p[0]["s"] * sr), int(p[-1]["e"] * sr)
        seg = voice[a:b] if b > a else voice[a:a + 1]
        rms.append(float(np.sqrt((seg ** 2).mean() + 1e-12)))
        f0.append(_pitch(seg, sr))
    rms, f0 = np.log(np.array(rms)), np.array(f0)
    ez = (rms - rms.mean()) / (rms.std() + 1e-6)
    ok = ~np.isnan(f0)
    pz = np.zeros_like(f0)
    pz[ok] = (f0[ok] - np.median(f0[ok])) / (f0[ok].std() + 1e-6)
    res = []
    for k, p in enumerate(ph):
        tx = texts[k]; low = {re.sub(r"[^\wäöüß0-9]", "", w["w"].lower()) for w in p}
        lab, conf = (sent[k][0], sent[k][1]) if sent else ("neutral", 0.0)
        if tx.rstrip().endswith("?"):
            mood = "frage"
        elif low & WARN or (lab == "negativ" and conf > 0.6):
            mood = "warnend" if ez[k] > -0.3 else "ernst"
        elif (lab == "positiv" and conf > 0.55) or low & HYPE:
            mood = "begeistert" if ez[k] + pz[k] > 0.6 else "positiv"
        elif ez[k] + pz[k] > 1.2:
            mood = "begeistert"
        elif ez[k] < -0.9:
            mood = "ruhig"
        else:
            mood = "neutral"
        if tone == "ernst" and mood in ("begeistert", "positiv"):
            mood = "neutral"
        res.append(dict(s=p[0]["s"], e=p[-1]["e"], text=tx, sent=lab, p=round(conf, 2),
                        energy=round(float(ez[k]), 2), pitch=round(float(pz[k]), 2), mood=mood))
    return res
