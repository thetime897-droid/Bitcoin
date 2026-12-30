# tonpruef.py NAME VIDEO: Stimme und Mischung getrennt mitschreiben und vergleichen, erstes Wort, Lücken, Ende
import sys, subprocess, numpy as np, re, difflib
from faster_whisper import WhisperModel
N, V = sys.argv[1:3]
rd = lambda p: np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","1","-ar","16000","-"],capture_output=True).stdout,"f4")
a, b = rd(f"/tmp/claude-0/story/{N}/stimme.wav"), rd(V)
n = min(len(a), len(b)); c = np.fft.irfft(np.fft.rfft(b[:n]) * np.conj(np.fft.rfft(a[:n]))); k = int(np.argmax(c)); k = k - n if k > n // 2 else k
g = np.dot(a[:n], np.roll(b[:n], -k)) / np.dot(a[:n], a[:n]); print(f"Versatz {k/16:.1f} ms, Stimme im Mix x{g:.3f}, Rest {20*np.log10(np.std(np.roll(b[:n],-k)-g*a[:n])/np.std(a[:n])):.1f} dB, Dauer Stimme {len(a)/16000:.2f} Mix {len(b)/16000:.2f}")
f = np.abs(b); print("erster Ton nach ms:", int(np.argmax(f > .02) / 16))
e = np.sqrt(np.convolve(a*a, np.ones(320)/320, "same")); st = e < .006; L = []; s = None
for i in range(0, len(st), 80):
    if st[i] and s is None: s = i
    if not st[i] and s is not None: L.append(((i-s)/16000, s/16000)); s = None
print("längste Pausen in der Stimme:", [(round(x,2), round(y,1)) for x, y in sorted(L)[-4:]])
m = WhisperModel("/tmp/claude-0/neu/m", compute_type="int8", cpu_threads=3)
w = lambda x: re.sub(r"[^\w% ]", "", " ".join(s.text for s in m.transcribe(x, language="de", beam_size=2)[0]).lower()).split()
A, B = w(a), w(b); print(len(A), len(B), "Wörter, gleich:", round(difflib.SequenceMatcher(None, A, B).ratio(), 3))
for t, i, j, u, v in difflib.SequenceMatcher(None, A, B).get_opcodes():
    if t != "equal": print("Stimme:", " ".join(A[i:j]), "| Mix:", " ".join(B[u:v]))
print("Ende:", " ".join(B[-12:]))
