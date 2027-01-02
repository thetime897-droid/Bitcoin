"""Mund folgt der echten Stimme: Laute aus dem Text werden per Viterbi auf die Aufnahme ausgerichtet (eigener kleiner Aligner, nur numpy), daraus Öffnung und Rundung je Bild.
    python3 tools/mundsync.py STIMME.wav WORTE.json [--fps 60]   → Prüfwerte"""
import json, re, subprocess, sys
import numpy as np
SR, HOP = 16000, 80                                                                     # 5 ms
# Laut: (Öffnung, Rundung, Mindestdauer in 5-ms-Schritten, erwartete Dauer)
L = {"a": (1, 0, 8, 17), "E": (.66, 0, 7, 14), "I": (.42, 0, 6, 13), "O": (.72, .85, 7, 15), "U": (.46, 1, 6, 14), "Ö": (.56, .85, 7, 14), "Ü": (.42, 1, 6, 13), "e": (.36, 0, 4, 9),
     "m": (0, 0, 7, 12), "b": (0, 0, 6, 11), "f": (.09, 0, 7, 14), "s": (.17, 0, 7, 15), "S": (.26, .7, 9, 18), "h": (.30, 0, 5, 11), "t": (.20, 0, 5, 11), "k": (.27, 0, 5, 11), "n": (.20, 0, 5, 10), "l": (.30, 0, 4, 9), "r": (.34, 0, 4, 9), "_": (0, 0, 1, 20)}
VOK = "aEIOUÖÜe"
REG = [("sch", "S"), ("chs", "ks"), ("ch", "h"), ("ck", "k"), ("qu", "kf"), ("ph", "f"), ("th", "t"), ("tz", "ts"), ("ng", "n"), ("pf", "bf"), ("ie", "I"), ("ei", "aI"), ("ai", "aI"), ("eu", "OI"), ("äu", "OI"), ("au", "aU"), ("ee", "E"), ("oo", "O"), ("aa", "a"), ("äh", "E"), ("ah", "a"), ("eh", "E"), ("ih", "I"), ("oh", "O"), ("uh", "U"), ("öh", "Ö"), ("üh", "Ü"),
       ("ß", "s"), ("z", "ts"), ("x", "ks"), ("v", "f"), ("w", "f"), ("j", "I"), ("y", "Ü"), ("ä", "E"), ("ö", "Ö"), ("ü", "Ü"), ("p", "b"), ("d", "t"), ("g", "k"), ("c", "k"), ("q", "k"), ("i", "I"), ("o", "O"), ("u", "U")]


def laute(w):
    w = re.sub(r"[^a-zäöüß ]", "", w.lower()); o = ""
    for w in w.split():
        i, p = 0, ""
        while i < len(w):
            if w[i:i + 2] in ("st", "sp") and i == 0: p += "S"; i += 1; continue
            if w[i] == "e" and w[i:i + 2] not in ("ei", "eu", "ee", "eh"): p += "e" if re.search(r"[aeiouäöüy]", w[:i]) and re.match(r"e(n|r|l|m|s|t|st|nd)?$", w[i:]) or (i == 1 and w[:2] in ("be", "ge") and len(w) > 4) else "E"; i += 1; continue
            for a, b in REG:
                if w.startswith(a, i): p += b; i += len(a); break
            else: p += w[i]; i += 1
        o += re.sub(r"(.)\1+", r"\1", p)
    return re.sub(r"([^aEIOUÖÜe])\1+", r"\1", o) or "e"


def merkmale(x):
    n = 400; x = np.pad(x, (n // 2, n)); F = np.lib.stride_tricks.sliding_window_view(x, n)[::HOP] * np.hanning(n); P = np.abs(np.fft.rfft(F, 512)) ** 2; f = np.fft.rfftfreq(512, 1 / SR)
    mel = lambda h: 2595 * np.log10(1 + h / 700); k = np.linspace(mel(90), mel(7600), 26); m = mel(f); B = np.stack([np.clip(np.minimum((m - a) / (b - a), (c - m) / (c - b)), 0, None) for a, b, c in zip(k, k[1:], k[2:])], 1)
    M = np.log(P @ B + 1e-7); D = np.cos(np.pi / 24 * (np.arange(24) + .5)[:, None] * np.arange(13)); C = M @ D; d = np.gradient(C, axis=0)[:, :5] * 2; X = np.concatenate([C, d], 1); X = (X - X.mean(0)) / (X.std(0) + 1e-6)
    vok = np.log(P[:, (f > 280) & (f < 3200)].sum(1) + 1e-7); hoch = np.log(P[:, f > 4200].sum(1) + 1e-7); return X, vok, hoch


def ausrichten(x, worte, runden=10):
    X, vok, hoch = merkmale(x); T = len(x) // HOP; X, vok, hoch = X[:T], vok[:T], hoch[:T]; S = []                                         # S: (Laut, Wortnummer, früh, spät)
    for j, w in enumerate(worte):
        a, b = w["s"] * 200, w["e"] * 200; p = laute(w.get("say") or w["w"]); n = len(p)
        for i, q in enumerate(p): S.append((q, j, a + (b - a) * i / n - 26 - 8 * min(i, n - i), a + (b - a) * (i + 1) / n + 26 + 8 * min(i, n - i)))
        if j + 1 < len(worte) and worte[j + 1]["s"] - w["e"] > .07: S.append(("_", j, b - 24, worte[j + 1]["s"] * 200 + 24))
    N = len(S); g = lambda q: (q - q.mean()) / q.std(); V, Z = g(vok), g(hoch - .6 * vok)
    prior = {q: (1.4 * V if q in VOK and q != "e" else .7 * V if q in "elrn" else 1.5 * Z + .2 * V if q in "sS" else .8 * Z if q in "ftk" else -1.3 * V if q == "b" else -.5 * V - .8 * Z if q == "m" else -2 * V if q == "_" else 0 * V) for q in L}
    dmax = {q: int(L[q][3] * 3.2) + 6 for q in L}; mo = None
    for r in range(runden):
        em = {q: prior[q] * (1. if mo is None else .45) + (0 if mo is None else -.5 * (((X - mo[q][0]) ** 2) / mo[q][1] + np.log(mo[q][1])).mean(1) * 3.2) for q in {s[0] for s in S}}
        B = np.full((N + 1, T + 1), -1e9); R = np.zeros((N + 1, T + 1), int); B[0, 0] = 0
        for k, (q, j, fr, sp) in enumerate(S):
            c = np.r_[0, np.cumsum(em[q])]; lo, hi = int(max(0, fr)), int(min(T, sp)); lo = 0 if k == 0 else lo
            if k == N - 1: hi = T
            d = np.arange(L[q][2], dmax[q] + (60 if q == "_" or k == N - 1 else 0)); kd = -1.1 * np.log(d / L[q][3]) ** 2
            for e in range(lo + L[q][2], hi + 1):
                s = e - d; o = s >= lo; 
                if not o.any(): continue
                v = B[k, s[o]] - c[s[o]] + kd[o]; i = int(np.argmax(v)); B[k + 1, e] = v[i] + c[e]; R[k + 1, e] = s[o][i]
        e = T if B[N, T] > -1e8 else int(np.argmax(B[N])); G = []
        for k in range(N, 0, -1): s = R[k, e]; G.append((S[k - 1][0], s / 200, e / 200, S[k - 1][1])); e = s
        G = G[::-1]; al = X.var(0) * .25; mo = {}
        for q in {s[0] for s in S}:
            I = np.concatenate([np.arange(int(a * 200), int(b * 200)) for p, a, b, _ in G if p == q] or [np.arange(3)]); nn = len(I); m0 = X[I].mean(0); mo[q] = (m0, (X[I].var(0) * nn + al * 40) / (nn + 40) + .05)
    return G, vok, hoch


def kurve(voice, worte, fps, n, vor=.012):
    """→ [[Öffnung, Rundung], …] je Bild, Laute; vor = der Mund ist dem Ton einen Hauch voraus (wie beim echten Sprechen)"""
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(voice), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").astype(float); G, vok, hoch = ausrichten(x, worte); T = len(vok)
    o, r, zu = np.zeros(T), np.zeros(T), np.zeros(T, bool); e = np.exp(vok / 2); e = np.convolve(e, np.hanning(9) / np.hanning(9).sum(), "same"); ref = np.convolve(np.pad(e, 100, "edge"), np.hanning(201) / np.hanning(201).sum(), "valid"); la = np.clip((e / (.35 * ref + .65 * np.percentile(e, 80) + 1e-9)), 0, 1.5)    # Lautheit, bezogen auf die Umgebung
    for k, (q, a, b, _) in enumerate(G):
        i, j = int(round(a * 200)), max(int(round(b * 200)), int(round(a * 200)) + 1); of, ru = L[q][:2]
        if q in "htknlr": nb = [L[G[z][0]][:2] for z in (k - 1, k + 1) if 0 <= z < len(G) and G[z][0] in VOK]; of = .55 * of + .45 * np.mean([z[0] for z in nb]) * .7 if nb else of; ru = .6 * np.mean([z[1] for z in nb]) if nb else 0     # Zunge arbeitet, Lippen bleiben beim Nachbarvokal
        o[i:j] = of * (np.clip(.52 + .62 * la[i:j], .5, 1.18) if q in VOK else 1); r[i:j] = ru
        if q in "mb": m = (i + j) // 2; h = max(5, min(8, (j - i) // 2 + 2)); zu[max(0, m - h):m + h] = True
    w = lambda s: (lambda z: z / z.sum())(np.exp(-.5 * (np.arange(-24, 25) / s) ** 2)); gl = lambda y, s: np.convolve(np.pad(y, 24, "edge"), w(s), "valid"); o, r = gl(o, 4.6), gl(r, 7)
    o *= 1 - np.clip(gl(zu.astype(float), 4.2) * 1.32, 0, 1); still = gl((la < .07).astype(float), 5); o *= 1 - still * .9; tt = (np.arange(n) / fps + vor) * 200; at = lambda y: np.interp(tt, np.arange(T) + .5, y)
    return np.stack([np.clip(at(o) * 1.06, 0, 1), np.clip(at(r), 0, 1)], 1), G, (vok, hoch, la)


if __name__ == "__main__":
    a = sys.argv; fps = int(a[a.index("--fps") + 1]) if "--fps" in a else 60; W = json.load(open(a[2])); n = int(W[-1]["e"] * fps); K, G, (vok, hoch, la) = kurve(a[1], W, fps, n); z = 1 / fps; lz = np.interp(np.arange(n) / fps * 200, np.arange(len(la)), la)
    c = [(round(np.corrcoef(K[max(0, -d):n - max(0, d), 0], lz[max(0, d):n - max(0, -d)])[0, 1], 3), round(d * z * 1000)) for d in range(-9, 10)]; print("Gleichlauf Mund/Vokallautstärke:", max(c), "| versetzt:", c[::3])
    mb = [(q, s, e) for q, s, e, _ in G if q in "mb"]; print("m/b/p:", len(mb), "davon Mund zu:", sum(K[int(s * fps):int(e * fps) + 2, 0].min() < .08 for _, s, e in mb)); ss = [(s, e) for q, s, e, _ in G if q in "sS"]; h = hoch - vok; print("Zischlaute:", len(ss), "über dem Mittel im Hochton:", sum(h[int(s * 200):int(e * 200)].mean() > h.mean() + .5 * h.std() for s, e in ss))
    vo = [(q, s, e) for q, s, e, _ in G if q in "aEOIUÖÜ"]; print("Vokale:", len(vo), "lauter als Mittel:", sum(vok[int(s * 200):int(e * 200)].mean() > np.median(vok) for _, s, e in vo)); o = K[:, 0]; print("Mundbewegungen (auf/zu) je Sekunde:", round(((o[1:-1] > o[:-2]) & (o[1:-1] >= o[2:]) & (o[1:-1] > .2)).sum() / (n / fps), 1)); 
    for j in range(0, 12): print(W[j]["w"], " ".join(f"{q}{s:.2f}" for q, s, e, k in G if k == j), end=" | ")
