"""Eigene, synthetische Sounds nach Referenz (Nutzer-Video „Steal my favorite Sound Effects“, Dez. 2026).

Nicht kopiert, sondern nach der Analyse nachgebaut (frei nutzbar):
  metallic_riser  – metallische, leicht verstimmte Teiltöne um 2–3 kHz, steigen etwas an, ~28 dB Crescendo,
                    die Höhen öffnen sich zum Ende, harter Stopp. Für Hooks und wichtige Infos (endet AUF dem Moment).
  punch_riser     – kürzerer Riser mit „Punch-Stop“ (kurzer, tiefer Schlag am Ende).
  typing          – Laptop-Tastatur: kurze Klicks ~2 kHz, unregelmäßig alle 30–130 ms, leiser Loslass-Klick.
                    Für Zitate/Text, der sich aufbaut.

    python3 -m toonfin.sfxsynth   → schreibt Vorschau-WAVs nach toonfin/sfx/synth/
"""
import math
import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000


def _bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)


def _norm(x, peak=0.9):
    m = np.abs(x).max()
    return x * (peak / m) if m > 0 else x


def metallic_riser(dur=1.5, seed=3, base=2300.0):
    rng = np.random.default_rng(seed)
    n = int(dur * SR)
    t = np.arange(n) / SR
    u = t / dur
    out = np.zeros(n)
    # inharmonische Teiltöne (Glocke/Blech), leichte Verstimmung → Schwebungen, steigen um ~12 %
    ratios = [0.21, 0.42, 0.78, 1.0, 1.11, 1.24, 1.37, 1.62, 2.1, 3.3]
    for k, r in enumerate(ratios):
        f0 = base * r * (1 + rng.uniform(-0.006, 0.006))
        glide = 1 + 0.12 * u ** 1.6
        ph = 2 * np.pi * np.cumsum(f0 * glide) / SR + rng.uniform(0, 6.28)
        # Schimmer: Tremolo, das schneller wird
        trem = 0.75 + 0.25 * np.sin(2 * np.pi * np.cumsum(4 + 22 * u ** 2) / SR + k)
        amp = (1.0 if 0.7 < r < 1.7 else 0.45) * (1 + (r > 0.9) * 1.5 * u ** 2) * (1.6 if r < 0.3 else 1)
        out += amp * trem * np.sin(ph)
    # rauschiges „Blech“: Bandpass-Rauschen, das sich nach oben öffnet
    nz = rng.normal(0, 1, n)
    hi = _bp(nz, 4500, 11000) * (u ** 3) * 0.45
    mid = _bp(nz, 1800, 3600, 3) * 0.5
    out = out * 0.22 + mid * 0.6 + hi
    env = (0.035 + 0.965 * u ** 2.4)                       # ~28 dB Crescendo
    env *= np.clip((dur - t) / 0.012, 0, 1)                # harter Stopp (12 ms)
    env *= np.clip(t / 0.03, 0, 1)
    return _norm(out * env)


def punch_riser(dur=0.85, seed=5):
    r = metallic_riser(dur, seed=seed, base=2000.0) * 0.8
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t / 0.09)
    click = _bp(np.random.default_rng(seed).normal(0, 1, n), 1500, 6000) * np.exp(-t / 0.006) * 0.5
    out = np.concatenate([r, np.zeros(n)])
    out[len(r) - 60:len(r) - 60 + n] += thump * 0.9 + click
    return _norm(out)


def typing(dur=1.0, seed=7, rate=1.0):
    """Tastatur-Tippen; `rate` > 1 = schneller."""
    rng = np.random.default_rng(seed)
    n = int(dur * SR) + SR // 5
    out = np.zeros(n)
    t = 0.0
    while t < dur:
        i = int(t * SR)
        L = int(0.05 * SR)
        tt = np.arange(L) / SR
        f = rng.uniform(1500, 2600)
        nz = _bp(rng.normal(0, 1, L), f * 0.7, min(f * 2.2, 11000))
        knock = np.sin(2 * np.pi * rng.uniform(380, 900) * tt) * 0.35
        g = rng.uniform(0.55, 1.0)
        key = (nz * np.exp(-tt / 0.006) + knock * np.exp(-tt / 0.012)) * g
        out[i:i + L] += key[: max(0, min(L, n - i))]
        up = i + int(rng.uniform(0.045, 0.075) * SR)               # leiser Loslass-Klick
        if up + L < n:
            out[up:up + L] += _bp(rng.normal(0, 1, L), 2500, 7000) * np.exp(-tt / 0.003) * 0.25 * g
        gap = rng.choice([rng.uniform(0.03, 0.06), rng.uniform(0.07, 0.13)], p=[0.45, 0.55])
        t += gap / rate
    return _norm(out[: int((dur + 0.12) * SR)])


def write(path, x):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


if __name__ == "__main__":
    d = Path(__file__).parent / "sfx" / "synth"
    d.mkdir(parents=True, exist_ok=True)
    write(d / "metallic_riser.wav", metallic_riser())
    write(d / "punch_riser.wav", punch_riser())
    write(d / "typing.wav", typing(1.2))
    print("→", d)
