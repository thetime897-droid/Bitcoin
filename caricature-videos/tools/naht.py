#!/usr/bin/env python3
"""Sätze direkt aneinander setzen, ohne etwas wegzuschneiden: der nächste Satz rückt früher ins Ausklingen des letzten Wortes (beides wird überlagert).

    python3 tools/naht.py EIN.wav AUS.wav --naht 3.825:115,8.695:75 [--ende 34.47] [--worte EIN.json AUS.json]
Naht = Zeitpunkt zwischen den Sätzen (s) : so viele ms rückt alles danach nach vorn. Kein Pegel, kein Filter. Mit --worte wandern die Wortzeiten mit.
"""
import argparse
import json

import numpy as np
import soundfile as sf

ap = argparse.ArgumentParser(); ap.add_argument("ein"); ap.add_argument("aus"); ap.add_argument("--naht", required=True); ap.add_argument("--ende", type=float); ap.add_argument("--worte", nargs=2); a = ap.parse_args()
x, sr = sf.read(a.ein, always_2d=True); x = x[:int(a.ende * sr)] if a.ende else x; L = [(float(c), float(d) / 1000) for c, d in (q.split(":") for q in a.naht.split(","))]; f = int(.006 * sr); r = np.linspace(0, 1, f)[:, None]
out = np.zeros_like(x); s = 0.0; P = [0.0, *(c for c, _ in L), len(x) / sr]; D = [0.0, *(d for _, d in L)]
for i, d in enumerate(D):
    s += d; p, q = int(P[i] * sr), int(P[i + 1] * sr); t = x[p:q].copy(); t[-f:] *= r[::-1]
    if i: t[:f] *= r
    z = p - int(s * sr); out[z:z + len(t)] += t
out = out[:len(x) - int(s * sr)]; sf.write(a.aus, out, sr, subtype="FLOAT"); print(f"{len(x) / sr:.2f} s → {len(out) / sr:.2f} s, {len(L)} Nähte, Spitze {abs(out).max():.2f}")
if a.worte:
    v = lambda t: round(max(0.0, t - sum(d for c, d in L if t >= c - .02)), 3); W = json.load(open(a.worte[0])); O = [dict(w=w["w"], s=v(w["s"]), e=v(w["e"])) for w in W]
    for m, n in zip(O, O[1:]): m["e"] = round(max(m["s"] + .04, min(m["e"], n["s"])), 3)
    json.dump(O, open(a.worte[1], "w"), ensure_ascii=False)
