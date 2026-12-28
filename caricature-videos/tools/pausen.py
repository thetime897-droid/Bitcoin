#!/usr/bin/env python3
"""Aufnahme lückenlos machen, ohne den Klang anzufassen: Stille vorn/hinten weg, Atempausen auf höchstens MAX ms kürzen.

    python3 tools/pausen.py EIN.wav AUS.wav [--max 70] [--leise -34]
Geschnitten wird nur innerhalb leiser Stellen, mit 8 ms Übergang. Kein Pegel, kein Filter, kein Limiter.
"""
import argparse

import numpy as np
import soundfile as sf

ap = argparse.ArgumentParser(); ap.add_argument("ein"); ap.add_argument("aus"); ap.add_argument("--max", type=float, default=70); ap.add_argument("--leise", type=float, default=-34); ap.add_argument("--zisch", type=float, default=None, help="S/Sch/F schützen: Stelle gilt nur als leise, wenn auch über 3 kHz unter diesem Pegel (z. B. -52, bei lautem Grundrauschen)"); a = ap.parse_args()
x, sr = sf.read(a.ein, always_2d=True); h = int(0.005 * sr); m = x.mean(1); n = len(m) // h
leise = 20 * np.log10(np.sqrt((m[:n * h].reshape(-1, h) ** 2).mean(1)) + 1e-9) < a.leise
if a.zisch is not None:
    from scipy.signal import butter, sosfiltfilt
    y = sosfiltfilt(butter(4, 3000, "hp", fs=sr, output="sos"), m); q = 20 * np.log10(np.sqrt((y[:n * h].reshape(-1, h) ** 2).mean(1)) + 1e-9); leise &= np.convolve(q, np.ones(3) / 3, "same") < a.zisch
laut = np.flatnonzero(~leise)
s0, s1 = max(0, (laut[0] - 1) * h), min(len(x), (laut[-1] + 8) * h); keep = int(a.max / 1000 * sr); f = int(0.008 * sr); up = np.sqrt(np.linspace(0, 1, f))[:, None]
luecken, s = [], None
for i in range(laut[0], laut[-1] + 1):
    if leise[i] and s is None: s = i
    if not leise[i] and s is not None:
        if (i - s) * h > keep + 2 * f: luecken.append((s * h, i * h))
        s = None
out, p = None, s0
for g0, g1 in [*luecken, (s1, None)]:
    teil = x[p:s1 if g1 is None else g0 + keep // 2 + f].copy()
    if out is None: out = teil
    else: out[-f:] = out[-f:] * up[::-1] + teil[:f] * up; out = np.vstack([out, teil[f:]])
    if g1 is not None: p = g1 - keep // 2 - f
e = int(0.03 * sr); out[-e:] *= np.linspace(1, 0, e)[:, None]; sf.write(a.aus, out, sr, subtype="FLOAT")
print(f"{len(x) / sr:.2f} s → {len(out) / sr:.2f} s, {len(luecken)} Pausen gekürzt, vorn {s0 / sr:.3f} s, hinten {(len(x) - s1) / sr:.2f} s entfernt")
