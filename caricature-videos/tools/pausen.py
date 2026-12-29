#!/usr/bin/env python3
"""Lange Pausen kürzen, ohne je ein Wort anzuschneiden: nur echte Stille fällt weg, der Klang bleibt unberührt.

    python3 tools/pausen.py EIN.wav AUS.wav [--max 120] [--ab 180] [--leise DB]
Regel (Nutzer, 29.12.2026: „Sätze am Ende nicht abgecuttet“): Leise Wortenden (-t, -st, -en, -cht) sind keine Pause. Als Stille gilt nur, was höchstens 6 dB über dem
Grundrauschen der Aufnahme liegt, auch in den Höhen (Zischlaute). Gekürzt werden nur Pausen ab AB ms, danach bleiben MAX ms stehen: 60 % nach dem Wort, 40 % vor dem nächsten.
Sind die Pausen schon kurz, bleibt die Aufnahme ungeschnitten. Jeder Schnitt wird mit seinem lautesten entfernten Moment gemeldet.
"""
import argparse

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt

ap = argparse.ArgumentParser(); ap.add_argument("ein"); ap.add_argument("aus"); ap.add_argument("--max", type=float, default=120); ap.add_argument("--ab", type=float, default=180); ap.add_argument("--leise", type=float, default=None, help="Stille-Grenze in dB, sonst Grundrauschen + 6"); a = ap.parse_args()
x, sr = sf.read(a.ein, always_2d=True); h = int(0.005 * sr); n = len(x) // h; M = lambda q: 20 * np.log10(q)
def pegel(y): return M(np.sqrt((y[:n * h].reshape(-1, h) ** 2).mean(1)) + 1e-9)
m = x.mean(1); p = pegel(m); z = pegel(sosfiltfilt(butter(4, 3000, "hp", fs=sr, output="sos"), m)); rede = np.percentile(p[p > -90], 75)
grund = lambda q: max(-95.0, float(np.percentile(q[q > -90], 3)) if (q > -90).any() else -95.0)          # digitale Stille zählt nicht mit
g, gz = (a.leise if a.leise is not None else min(grund(p) + 6, rede - 24)), min(grund(z) + 6, rede - 36); laut = np.flatnonzero((p >= g) | (z >= gz)); i0, i1 = laut[0], laut[-1]
s0, s1 = max(0, i0 * h - int(.004 * sr)), min(len(x), i1 * h + int(.06 * sr)); keep = int(a.max / 1000 * sr); f = int(.006 * sr); up = np.linspace(0, 1, f)[:, None]; schnitte = []
for u, v in zip(laut, laut[1:]):
    if (v - u - 1) * 5 >= a.ab: schnitte.append(((u + 1) * h + int(keep * .6), v * h - int(keep * .4)))
out, q = None, s0
for c0, c1 in [*schnitte, (s1, None)]:
    t = x[q:c0 if c1 is None else c0 + f].copy()
    if out is None: out = t
    else: out[-f:] = out[-f:] * (1 - up) + t[:f] * up; out = np.vstack([out, t[f:]])
    if c1 is not None: print(f"  Schnitt bei {c0 / sr:.2f} s: {1000 * (c1 - c0) / sr:.0f} ms weg, lautester Moment darin {p[c0 // h:c1 // h + 1].max():.0f} dB (Sprache {rede:.0f} dB)"); q = c1
e = int(.003 * sr); out[:e] *= np.linspace(0, 1, e)[:, None]; out[-e:] *= np.linspace(1, 0, e)[:, None]; sf.write(a.aus, out, sr, subtype="FLOAT")
print(f"{len(x) / sr:.2f} s → {len(out) / sr:.2f} s, {len(schnitte)} Pausen gekürzt, vorn {s0 / sr:.3f} s, hinten {(len(x) - s1) / sr:.2f} s entfernt, Stille-Grenze {g:.0f} dB")
