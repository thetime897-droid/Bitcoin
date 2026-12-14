#!/usr/bin/env python3
"""Skript → Sprachspur in der Stimme des Nutzers (Stimmklon, Chatterbox Multilingual, MIT, lokal auf CPU).

    /tmp/claude-0/vc/bin/python tools/voice_clone.py skript.txt out.wav --ref ref.wav [--seed 1] [--exag 0.5]

- `ref.wav`: 8–12 s saubere Aufnahme des Nutzers (keine Musik), z. B. aus einem seiner Videos geschnitten.
- Das Skript wird in Sätze geteilt, jeder Satz einzeln erzeugt (stabiler), mit kurzen Pausen zusammengesetzt.
- Zahlen/Zeichen werden vorher ausgeschrieben („1.500 €“ → „eintausendfünfhundert Euro“, „1 %“ → „ein Prozent“).
- Ausgabe 48 kHz mono, danach wie gewohnt Whisper-Wörter + Video-Pipeline.
Einrichtung (einmalig, braucht Zugriff auf huggingface.co): python3 -m venv /tmp/claude-0/vc &&
/tmp/claude-0/vc/bin/pip install chatterbox-tts
"""
import argparse, re, sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def num_de(n):
    ones = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf",
            "dreizehn", "vierzehn", "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn"]
    tens = ["", "", "zwanzig", "dreißig", "vierzig", "fünfzig", "sechzig", "siebzig", "achtzig", "neunzig"]
    if n < 20:
        return ones[n]
    if n < 100:
        t, o = divmod(n, 10)
        return (("ein" if o == 1 else ones[o]) + "und" if o else "") + tens[t]
    if n < 1000:
        h, r = divmod(n, 100)
        return ("ein" if h == 1 else ones[h]) + "hundert" + (num_de(r) if r else "")
    if n < 1_000_000:
        th, r = divmod(n, 1000)
        return ("ein" if th == 1 else num_de(th)) + "tausend" + (num_de(r) if r else "")
    m, r = divmod(n, 1_000_000)
    return ("eine Million" if m == 1 else num_de(m) + " Millionen") + (" " + num_de(r) if r else "")


def normalize(text):
    t = text.replace("€", " Euro").replace("%", " Prozent").replace("&", " und ")

    def dec(m):                                        # 3,40 → drei Komma vier null
        a, b = m.group(1), m.group(2)
        return num_de(int(a.replace(".", ""))) + " Komma " + " ".join(num_de(int(c)) for c in b)
    t = re.sub(r"(\d[\d.]*),(\d+)", dec, t)
    t = re.sub(r"\b(\d{1,3}(?:\.\d{3})+|\d+)\b", lambda m: num_de(int(m.group(1).replace(".", ""))), t)
    t = re.sub(r"\beins (Prozent|Euro|Monat|Jahr)", r"ein \1", t)
    return re.sub(r"\s+", " ", t).strip()


def sentences(text):
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    out = []
    for p in parts:                                    # sehr lange Sätze an Kommas teilen (Modell bleibt stabiler)
        while len(p) > 220 and "," in p[:220]:
            k = p[:220].rindex(",") + 1
            out.append(p[:k].strip()); p = p[k:].strip()
        if p:
            out.append(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("script"); ap.add_argument("out"); ap.add_argument("--ref", required=True)
    ap.add_argument("--seed", type=int, default=1); ap.add_argument("--exag", type=float, default=0.5)
    ap.add_argument("--cfg", type=float, default=0.5); ap.add_argument("--pause", type=float, default=0.22)
    a = ap.parse_args()
    import torch, torchaudio
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.manual_seed(a.seed)
    model = ChatterboxMultilingualTTS.from_pretrained(device="cpu")
    model.prepare_conditionals(a.ref, exaggeration=a.exag)
    text = Path(a.script).read_text(encoding="utf-8")
    chunks = []
    for i, s in enumerate(sentences(text)):
        s2 = normalize(s)
        print(f"[{i + 1}] {s2}", flush=True)
        wav = model.generate(s2, language_id="de", exaggeration=a.exag, cfg_weight=a.cfg)
        w = wav.squeeze(0).numpy()
        # Stille am Rand kürzen
        thr = 0.01 * np.abs(w).max()
        nz = np.where(np.abs(w) > thr)[0]
        if len(nz):
            w = w[max(0, nz[0] - 600):nz[-1] + 2400]
        chunks += [w, np.zeros(int(a.pause * model.sr))]
    y = np.concatenate(chunks[:-1])
    y = torch.from_numpy(y).unsqueeze(0)
    y = torchaudio.functional.resample(y, model.sr, 48000)
    torchaudio.save(a.out, y, 48000)
    print("→", a.out, f"{y.shape[1] / 48000:.1f}s")


if __name__ == "__main__":
    main()
