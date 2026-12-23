#!/usr/bin/env python3
"""Mikrofonklang für Handy-Aufnahmen (Nutzerwunsch 23.12.2026: cleaner, deutlicher, bassiger, „mehr nach Mikrofonstimme“).

    python3 tools/voice_studio.py roh.wav voice.wav

Reine Signalkette, Zeiten bleiben gleich (Wortzeiten gelten weiter):
1. Hochpass 70 Hz, sanfte Rauschminderung (höchstens −14 dB, nur zwischen den Wörtern spürbar)
2. Höhen ergänzen, die die Handy-App abgeschnitten hat (ab ~5 kHz): Zischlaute = verschobenes Band 2,9–4,9 kHz, Vokale = eigene Obertöne
3. Equalizer: Bass/Nähe +, Kisten-/Dosenklang −, Verständlichkeit und Luft +
4. De-Esser → Kompressor (schnell) → Kompressor (sanft) → leichte Röhrensättigung → Limiter, Ziel −16 LUFS / −1,5 dBTP
"""
import subprocess, sys
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt, hilbert, stft, istft, resample_poly
SR = 48000
bp = lambda x, a, b, n=4: sosfiltfilt(butter(n, [a, b], "band", fs=SR, output="sos"), x)
lo = lambda x, a, n=6: sosfiltfilt(butter(n, a, "low", fs=SR, output="sos"), x)
hi = lambda x, a, n=4: sosfiltfilt(butter(n, a, "high", fs=SR, output="sos"), x)
def env(x, ms=6): return np.sqrt(np.maximum(sosfiltfilt(butter(1, 1000 / (2 * np.pi * ms), "low", fs=SR, output="sos"), x * x), 1e-14))
dB = lambda x: 20 * np.log10(x)

def denoise(x, floor=-14):
    f, t, Z = stft(x, SR, nperseg=2048, noverlap=1536); P = np.abs(Z) ** 2; e = P.sum(0); q = P[:, e < np.percentile(e, 8)].mean(1)[:, None] * 2.5
    G = np.maximum(1 - q / (P + 1e-20), 10 ** (floor / 10)) ** 0.5
    k = np.ones(5) / 5; G = np.apply_along_axis(lambda r: np.convolve(r, k, "same"), 1, G); G = np.apply_along_axis(lambda r: np.convolve(r, np.ones(3) / 3, "same"), 0, G)
    return istft(Z * G, SR, nperseg=2048, noverlap=1536)[1][:len(x)]

def highs(x, cut=5000):
    b = lo(x, cut, 8); w = cut - 2900; src = bp(b, 2850, cut - 80); s = env(src); low = env(bp(b, 150, 1200)); nf = np.percentile(s, 12); r = dB(s) - dB(low)
    sib = 1 / (1 + np.exp(-(r + 9.0) / 1.8)) * np.clip((dB(s) - dB(nf) - 6) / 8, 0, 1); sib = lo(sib, 45, 1).clip(0, 1)
    a = hilbert(src); n = np.arange(len(x)) / SR; out = b.copy()
    for i, g in enumerate((7, 6, 1, -7)): out += (a * np.exp(2j * np.pi * w * (i + 1) * n)).real * sib * 10 ** (g / 20)      # Zischlaute
    y = b / (env(b, 12) * 3 + 1e-6); h = np.tanh(2.2 * y) + 0.5 * np.abs(y); h = lo(hi(h, cut, 6), 11000, 2); h /= np.sqrt((h ** 2).mean())  # Obertöne
    print("Zischlaut-Anteil %.0f %% der Zeit" % (100 * (sib > 0.5).mean()))
    return out + h * s * (1 - sib) * 10 ** (1 / 20)

EQ = ("highpass=f=65,equalizer=f=110:t=o:w=1.2:g=6,lowshelf=f=170:g=1.5,equalizer=f=330:t=o:w=0.9:g=-2,equalizer=f=520:t=o:w=0.8:g=-2.5,"
      "equalizer=f=1250:t=o:w=0.8:g=-1,equalizer=f=2700:t=o:w=1.2:g=5.5,equalizer=f=4200:t=o:w=1.0:g=3.5,highshelf=f=8500:g=2")
DYN = ("deesser=i=0.35:m=0.45:f=0.55,acompressor=threshold=-20dB:ratio=3.5:attack=4:release=70:knee=6:makeup=2,acompressor=threshold=-26dB:ratio=1.8:attack=18:release=180:knee=8:makeup=1.6,"
       "asoftclip=type=tanh:threshold=0.95:output=1:param=1")

def ff(x, af):
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-", "-af", af, "-f", "f32le", "-"], input=x.astype("f4").tobytes(), capture_output=True, check=True)
    y = np.frombuffer(p.stdout, "f4").astype(float); return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]

def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ac", "1", "-ar", str(SR), "-i", "-", "-af", "ebur128=framelog=quiet", "-f", "null", "-"], input=x.astype("f4").tobytes(), capture_output=True)
    return float(p.stderr.decode().split("I:")[-1].split("LUFS")[0])

def main(a, b):
    x, sr = sf.read(a); x = x.mean(1) if x.ndim > 1 else x
    if sr != SR: x = resample_poly(x, SR, sr)
    x = highs(denoise(hi(x, 70)))
    y = ff(x, EQ); y *= 10 ** ((-18 - lufs(y)) / 20); y = ff(y, DYN); y *= 10 ** ((-16 - lufs(y)) / 20); y = ff(y, "alimiter=limit=0.82:attack=2:release=60:level=disabled")
    sf.write(b, y, SR); print("%.1f LUFS, Spitze %.1f dB" % (lufs(y), dB(np.abs(y).max())))

if __name__ == "__main__": main(*sys.argv[1:3])
