# Erzeugt einen einfachen News-Beat mit Whoosh bei jedem Szenenwechsel -> music.wav
import json, wave, numpy as np
sr = 44100
d = json.load(open("scenes.json")); total = d["total"]; starts = d["starts"]
n = int(sr * total); t = np.arange(n) / sr; out = np.zeros(n)
bpm = 112; beat = 60 / bpm
rng = np.random.default_rng(1)
def add(sig, at, gain=1.0):
    i = int(at * sr); j = min(n, i + len(sig))
    if i < n: out[i:j] += gain * sig[: j - i]
# Kick
kt = np.arange(int(sr * .35)) / sr
kick = np.sin(2*np.pi*(45 + 90*np.exp(-kt*25))*kt) * np.exp(-kt*9)
# Hi-Hat
ht = np.arange(int(sr * .05)) / sr
hat = rng.standard_normal(len(ht)) * np.exp(-ht*90); hat = np.diff(hat, prepend=0)
b = 0
while b * beat < total:
    add(kick, b*beat, 0.9)
    add(hat, b*beat + beat/2, 0.25)
    b += 1
# Pad (Akkordfolge, 2 Takte je Akkord)
chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [196, 246.9, 293.7], [164.8, 207.7, 246.9]]
bar = beat * 4
for idx in range(int(total / (bar*2)) + 1):
    ch = chords[idx % 4]; s0 = idx * bar * 2; L = int(bar*2*sr)
    pt = np.arange(L) / sr
    env = np.minimum(1, pt / .4) * np.minimum(1, (bar*2 - pt) / .4)
    sig = sum(np.sin(2*np.pi*f*pt) + .3*np.sin(2*np.pi*f*2.003*pt) for f in ch) * env
    add(sig, s0, 0.06)
# Whoosh vor jedem Szenenwechsel
wl = int(sr * .45); wt = np.arange(wl) / sr
noise = rng.standard_normal(wl)
spec = np.fft.rfft(noise); freqs = np.fft.rfftfreq(wl, 1/sr)
spec *= np.exp(-freqs / 4000); noise = np.fft.irfft(spec, wl)
whoosh = noise / np.abs(noise).max() * np.sin(np.pi * wt / wt[-1]) ** 2
for s in starts[1:]:
    add(whoosh, s - .3, 0.35)
add(kick, 0, 0.6)
# Ausblenden, normalisieren
fade = np.minimum(1, (total - t) / 1.5); out *= fade
out = out / np.abs(out).max() * 0.85
w = wave.open("music.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
