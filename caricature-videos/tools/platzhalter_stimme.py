#!/usr/bin/env python3
"""Wortzeiten schätzen, solange die Aufnahme fehlt: Skript + Tempo (Zeichen je Sekunde aus der letzten Aufnahme) → examples/NAME_words.json + stumme Übungsspur.
    python3 tools/platzhalter_stimme.py skripte/X.md examples/NAME_words.json SPUR.wav --sek 25 [--tempo 21.07]
Die Spur ist nur Rauschen für Mundbewegung und Pegel und kommt nie ins Video ("stumm": true). Mit der echten Aufnahme werden die Wortzeiten einfach ersetzt."""
import json, re, sys
import numpy as np, soundfile as sf
a = sys.argv; opt = lambda n, d: float(a[a.index(n) + 1]) if n in a else d; sek, z = opt("--sek", 0), opt("--tempo", 21.07); SR = 48000
t = open(a[1], encoding="utf-8").read().split("\n\n", 1)[1].split("\n>")[0].replace("**", ""); t = re.sub(r"(\d\.) (Januar|Dezember)", r"\1§\2", " ".join(t.split())); W = []; c = 0.0
for w in t.split(" "):
    for k, q in enumerate(w.split("§")): W.append(dict(w=q.rstrip(".") if len(w.split("§")) > 1 and k == 0 else q, s=round(c, 3), e=round(c + len(q) / z, 3), **({"say": "."} if False else {}))); c += (len(q) + 1) / z
W = [w for w in W if not sek or w["s"] < sek - 0.35]; json.dump(W, open(a[2], "w"), ensure_ascii=False, indent=0)
N = int((sek or c) * SR); x = np.zeros(N); r = np.random.default_rng(1)
for w in W:
    i, j = int(w["s"] * SR), min(N, int(w["e"] * SR)); n = j - i; s = max(1, round(len(w["w"]) / 3)); u = np.arange(n) / n; x[i:j] = r.normal(0, .12, n) * (0.35 + 0.65 * np.abs(np.sin(np.pi * u * s))) * np.minimum(1, np.minimum(u, 1 - u) * 12 + .25)
sf.write(a[3], x, SR); print(len(W), "Wörter", W[-1])
