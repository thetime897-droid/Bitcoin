"""Eigene, synthetisierte Geräusche für Story-Shorts (Holz, Dominos, Stempel, Geldpresse, Ballon, Band zurück …) + Partitur des Kipp-Shorts."""
import numpy as np
from scipy.signal import butter, sosfilt

from toonfin.cine import SR


def _t(d): return np.arange(int(d * SR)) / SR
def _bp(x, lo, hi, o=2): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def _norm(x): return x / (np.abs(x).max() + 1e-9)


def wood(f=520, d=0.16, seed=0, dull=1.0):
    r = np.random.default_rng(seed); t = _t(d); x = sum(a * np.sin(2 * np.pi * f * q * t + p) * np.exp(-t * k * dull) for q, a, k, p in ((1, 1, 38, 0), (2.42, 0.55, 60, 1), (3.9, 0.3, 95, 2)))
    return _norm(x + 0.5 * _bp(r.normal(0, 1, len(t)), 700, 5200) * np.exp(-t * 170))


def make(kind, **a):
    r = np.random.default_rng(a.get("seed", 1))
    if kind == "holz": return wood(a.get("f", 520), a.get("d", 0.16), a.get("seed", 0), a.get("dull", 1.0))
    if kind == "blase":                                     # weicher, runder Pop für Zahlen
        t = _t(0.13); f = a.get("f", 430); return _norm(np.sin(2 * np.pi * (f * t + f * 1.9 * (t - 0.05 * (1 - np.exp(-t / 0.05))))) * np.exp(-t * 34) * np.minimum(1, t / 0.0025) + 0.18 * _bp(r.normal(0, 1, len(t)), 2500, 9000) * np.exp(-t * 260))
    if kind == "krume":                                     # Stein bröselt: helle, feine Körner, kein tiefer Anteil
        d = a.get("d", 0.5); x = np.zeros(int((d + 0.08) * SR)); n = a.get("n", 60)
        for i in range(n): m = int(r.uniform(0.006, 0.03) * SR); f = r.uniform(1100, 3800); w = _bp(r.normal(0, 1, m), f, f * 1.9) * np.exp(-np.arange(m) / m * 5); j = int(d * r.uniform(0, 1) ** 2.2 * SR); x[j:j + m] += w * r.uniform(0.25, 1) * (1 - 0.6 * j / (d * SR))
        return _norm(x)
    if kind == "glanz":                                     # feiner Schimmer nach einer großen Zahl
        t = _t(0.7); return _norm(sum(np.where(t > i * 0.045, np.sin(2 * np.pi * f * (t - i * 0.045)) * np.exp(-(t - i * 0.045) * 8), 0) for i, f in enumerate((1568, 1976, 2349, 3136))))
    if kind == "schub":                                     # Stein gleitet über Holz
        d = a.get("d", 0.6); t = _t(d); g = 0.6 + 0.4 * np.sin(2 * np.pi * 31 * t + 3 * np.sin(2 * np.pi * 3 * t)); return _norm(_bp(r.normal(0, 1, len(t)), 380, 1900) * g * np.sin(np.pi * np.minimum(1, t / d)) ** 0.6)
    if kind == "knarz":
        t = _t(0.7); ph = np.cumsum(60 + 50 * np.sin(np.pi * t / 0.7)) / SR; return _norm(_bp((np.mod(ph, 1) < 0.08).astype(float), 260, 1500) * np.sin(np.pi * t / 0.7))
    if kind == "krach":                                     # viele Hölzer, heller werdend, bricht bei „Halt“ ab
        d = a.get("d", 1.2); x = np.zeros(int((d + 0.05) * SR))
        for i in range(46):
            q = d * (i / 46) ** 0.62 + r.uniform(0, 0.02); w = wood(r.uniform(260, 900), 0.14, i, 0.9) * r.uniform(0.35, 1) * (0.35 + 0.65 * q / d); j = int(q * SR); m = min(len(w), len(x) - j); x[j:j + m] += w[:m] if m > 0 else 0
        n = _bp(r.normal(0, 1, len(x)), 120, 900) * np.linspace(0, 1, len(x)) ** 2 * 0.5; x = x / np.abs(x).max() + n; x[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR)); return _norm(x)
    if kind == "zurueck":                                   # Band spult zurück
        d = a.get("d", 1.0); t = _t(d); f = 500 + 1500 * np.sin(np.pi * t / d) ** 1.4; x = _bp(r.normal(0, 1, len(t)), 500, 5000) * (0.45 + 0.55 * np.sin(2 * np.pi * np.cumsum(16 + 26 * np.sin(np.pi * t / d)) / SR)) + 0.32 * np.sin(2 * np.pi * np.cumsum(f) / SR); return _norm(x * np.sin(np.pi * t / d) ** 0.7)
    if kind == "halt":
        t = _t(0.28); return _norm(np.sin(2 * np.pi * np.cumsum(620 * np.exp(-t * 9) + 60) / SR) * np.exp(-t * 11) + 0.25 * _bp(r.normal(0, 1, len(t)), 900, 4000) * np.exp(-t * 60))
    if kind == "stempel":
        t = _t(0.2); return _norm(np.sin(2 * np.pi * (150 * t + 700 * (1 - np.exp(-t * 70)) / 70)) * np.exp(-t * 26) + 0.55 * _bp(r.normal(0, 1, len(t)), 500, 3500) * np.exp(-t * 95))
    if kind == "knopf":
        t = _t(0.18); x = np.sin(2 * np.pi * 240 * t) * np.exp(-t * 45) + 0.6 * _bp(r.normal(0, 1, len(t)), 1500, 6000) * np.exp(-t * 200); k = int(0.075 * SR); x[k:] += 0.5 * np.sin(2 * np.pi * 390 * t[:-k]) * np.exp(-t[:-k] * 70); return _norm(x)
    if kind == "presse":                                    # Drucker-Rhythmus + Papier
        d = a.get("d", 1.8); t = _t(d); x = np.zeros(len(t))
        for i in range(int(d / 0.115)):
            j = int(i * 0.115 * SR); w = _bp(r.normal(0, 1, int(0.09 * SR)), 1400 if i % 2 else 700, 5200 if i % 2 else 2600) * np.hanning(int(0.09 * SR)); m = min(len(w), len(x) - j); x[j:j + m] += w[:m]
        return _norm(x * np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.5))
    if kind == "ballon":
        d = a.get("d", 0.75); t = _t(d); return _norm(_bp(r.normal(0, 1, len(t)), 900, 4200) * np.sin(np.pi * t / d) ** 0.8 + 0.4 * np.sin(2 * np.pi * np.cumsum(260 + 520 * (t / d) ** 1.5 + 18 * np.sin(2 * np.pi * 17 * t)) / SR) * np.sin(np.pi * t / d))
    if kind == "kugel":
        t = _t(0.45); return _norm(np.sin(2 * np.pi * (92 * t + 5 * (1 - np.exp(-t * 30)))) * np.exp(-t * 13) + 0.3 * sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 22) for f in (540, 811, 1290)))
    if kind == "muenze":
        t = _t(0.55); return _norm(sum(b * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, b, k in ((2093, 1, 9), (3136, 0.8, 12), (5274, 0.35, 20))) * np.minimum(1, t / 0.002))
    if kind == "schritt":
        t = _t(0.07); return _norm(np.sin(2 * np.pi * 130 * t) * np.exp(-t * 60) + 0.5 * _bp(r.normal(0, 1, len(t)), 500, 2600) * np.exp(-t * 110))
    if kind == "hopp":
        t = _t(0.26); return _norm(np.sin(2 * np.pi * (190 * t + 620 * t * t)) * np.exp(-t * 10) * np.minimum(1, t / 0.01))
    if kind == "plopp_auf":                                 # Aufbau: kurze Folge steigender, leiser Klötze
        n = a.get("n", 5); x = np.zeros(int((0.07 * n + 0.2) * SR))
        for i in range(n): w = wood(380 + 70 * i, 0.12, i + 3, 1.3); j = int(i * 0.07 * SR); x[j:j + len(w)] += w * (0.6 + 0.08 * i)
        return _norm(x)
    if kind == "tropfen":                                   # heller Wassertropfen: kurzer, hochlaufender Ton
        t = _t(0.16); f = a.get("f", 900); return _norm(np.sin(2 * np.pi * (f * t + f * 4.2 * t * t)) * np.exp(-t * 32) * np.minimum(1, t / 0.0015) + 0.10 * _bp(r.normal(0, 1, len(t)), 3000, 9000) * np.exp(-t * 240))
    if kind == "riss":                                      # Papier reißt: dichte helle Körner, am Ende kurzer Schnapp
        d = a.get("d", 0.3); t = _t(d + 0.12); k = np.repeat(r.random(int(len(t) / 60) + 1) ** 2.2, 60)[:len(t)]; h = np.where(t < d, np.minimum(1, t / 0.02) * (0.45 + 0.55 * t / d), np.exp(-(t - d) * 60)); return _norm(_bp(r.normal(0, 1, len(t)), 1300, 8500) * (0.25 + k) * h)
    if kind == "flattern":                                  # Blatt segelt weg: leises, langsamer werdendes Rascheln
        d = a.get("d", 1.1); t = _t(d); f = 11 - 5 * t / d; return _norm(_bp(r.normal(0, 1, len(t)), 1200, 6500) * (0.5 + 0.5 * np.sin(2 * np.pi * np.cumsum(f) / SR)) ** 2 * np.minimum(1, t / 0.05) * (1 - t / d) ** 1.4)
    if kind == "led":                                       # Anzeige springt um: trockener Klick mit kurzem hellem Ton
        t = _t(0.11); f = a.get("f", 1200); return _norm(0.8 * np.sin(2 * np.pi * f * t) * np.exp(-t * 48) * np.minimum(1, t / 0.001) + 0.30 * np.sin(2 * np.pi * f * 2.01 * t) * np.exp(-t * 75) + 0.5 * _bp(r.normal(0, 1, len(t)), 2200, 8000) * np.exp(-t * 330))
    if kind == "schneeplatsch":                             # lockerer Schnee klatscht auf: weich, hell, viele Körnchen, kein Rumms
        d = a.get("d", 0.42); t = _t(d); x = _bp(r.normal(0, 1, len(t)), 900, 5200) * np.minimum(1, t / 0.006) * np.exp(-t * 15) + 0.5 * _bp(r.normal(0, 1, len(t)), 2600, 9000) * r.random(len(t)) ** 6 * 6 * np.exp(-t * 8); return _norm(x)
    if kind == "knirsch":                                   # Schnee knirscht: kurze, dichte Körner
        d = a.get("d", 0.2); t = _t(d); k = np.repeat(r.random(int(len(t) / 90) + 1) ** 3, 90)[:len(t)]; return _norm(_bp(r.normal(0, 1, len(t)), 1500, 6500) * k * np.sin(np.pi * np.minimum(1, t / d)) ** 0.7)
    if kind == "wind":                                      # heller Wind mit Böen (nichts unter 500 Hz)
        d = a.get("d", 3.0); t = _t(d); b = 0.55 + 0.3 * np.sin(2 * np.pi * 0.7 * t + 1) + 0.15 * np.sin(2 * np.pi * 1.9 * t); x = _bp(r.normal(0, 1, len(t)), 520, 1500, 1) * (1 - 0.5 * b) + 0.8 * _bp(r.normal(0, 1, len(t)), 1300, 3400, 1) * b; h = a.get("blende", 0.4); return _norm(x * b) * np.minimum(1, np.minimum(t / h, (d - t) / h))
    if kind == "regen":                                     # heller Nieselregen mit einzelnen Tropfen (nichts unter 1,4 kHz)
        d = a.get("d", 4.0); t = _t(d); x = 0.5 * _bp(r.normal(0, 1, len(t)), 2200, 9500, 1) * (0.9 + 0.1 * np.sin(2 * np.pi * 0.4 * t)); n = int(d * a.get("dicht", 26)); w_ = _t(0.03)
        for _ in range(n): f = r.uniform(1800, 5200); j = int(r.uniform(0, d - 0.04) * SR); x[j:j + len(w_)] += np.sin(2 * np.pi * f * w_) * np.exp(-w_ * 220) * r.uniform(0.3, 1.5)
        b = a.get("blende", 0.3); return _norm(x) * np.minimum(1, np.minimum((t + a.get("sofort", 0)) / b, (d - t) / b))
    raise SystemExit(kind)


def score(plan, E, baked):
    """→ (Art, Zeit, Pegel, (Pan von, nach), Parameter)"""
    S = []; st = {s["room"]: s["t0"] for s in plan["stations"]}
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=170, hi=3600, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    last = [-9.0]
    def pop(t, big=False, f=430):
        if any(abs(t - b) < 0.2 for b in baked): return
        g = 0.115 if big else 0.085; a("blase", t, g if t - last[0] > 0.3 else g * 0.55, f=f); last[0] = t
        if big: a("glanz", t + 0.05, 0.022)
    # Übergänge: jeder klingt nach seiner Bewegung
    for i, s in enumerate(plan["stations"][1:], 1):
        t, e = s["t0"], s["enter"]
        if e == "hoch": wh(t - 0.62, 0.8, 0.10, (0, 0), 150, 2600, 0.72, i * 3); wh(t - 0.02, 0.8, 0.075, (0, 0), 120, 1800, 0.2, i * 3 + 1)
        elif e == "rein": wh(t - 0.55, 0.95, 0.12, (0, 0), 200, 4200, 0.6, i * 3)
        else: d = 1 if e[-1] == "+" else -1; wh(t - 0.42, 0.85, 0.12, (0.7 * d, -0.7 * d), 220, 4800, 0.5, i * 3)
    for r in ("buero", "domino", "halle", "paket", "markt"): a("plopp_auf", st[r] + 0.18, 0.030, n=6)
    # 1 Turm
    wh(0.0, 1.1, 0.10, (-0.3, 0.3), 160, 3000, 0.45, 40); pop(0.12)
    a("knarz", E["kippen"] - 0.35, 0.05); a("knarz", E["kippen"] + 0.9, 0.04, seed=3); pop(E["bank"] - 0.08); pop(E["ki"] - 0.08, True, 480); wh(E["turm"] - 0.45, 1.2, 0.09, (0, 0), 140, 2400, 0.45, 41)
    # 2 Büro
    pop(E["chef"] - 0.12); pop(E["haelfte"] - 0.06, True, 470)
    for i in range(6): a("blase", E["haelfte"] + 0.2 + 0.13 * i, 0.03, (0.5 - 0.2 * i, 0), f=520 + 40 * i)
    a("hopp", E["jobs"] - 0.05, 0.05); pop(E["vernichten"] - 0.25)
    # 3 Dominos: jeder Schlag ein Holz, die großen tiefer
    for i, k in enumerate(("job", "aktien", "erspart", "hypo")):
        a("holz", E[k] + 0.44, 0.10, (0, 0), f=300 - 20 * i, d=0.24, dull=0.7)
        if k != "hypo": [a("holz", E[k] + 0.44 + 0.115 * q, 0.045, (0.15 - 0.1 * q, 0), f=620 + 45 * q, seed=q) for q in range(1, 5)]
    a("holz", E["haus"] + 0.05, 0.12, f=190, d=0.35, dull=0.5); a("knarz", E["haus"] + 0.1, 0.05, seed=5)
    # 4 Halle
    for i in range(5): a("schritt", E["mensch"] - 0.62 + 0.21 * i, 0.03, (-0.5 + 0.12 * i, 0), seed=i)
    for i in range(4): a("blase", E["schuldner"] + 0.05 + 0.11 * i, 0.04, (-0.4 + 0.27 * i, 0), f=440 + 60 * i)
    pop(E["gut"] - 0.05); wh(E["aaa"] - 0.3, 0.6, 0.06, (0, 0), 200, 3000, 0.7, 42)
    for i in range(3): a("kugel", E["aaa"] + 0.27 + 0.17 * i, 0.085, (-0.35 + 0.35 * i, 0)); a("muenze", E["aaa"] + 0.28 + 0.17 * i, 0.022, (-0.35 + 0.35 * i, 0))
    # 5 Häuser prasseln leise, Zahlen ploppen
    for i in range(27): a("holz", E["berg"] + 0.26 + 0.075 * i, 0.022 + 0.0006 * i, (0.3 * (-1) ** i, 0), f=430 + (i * 53) % 300, seed=i, d=0.09)
    pop(E["bio"] - 0.08, True, 450); wh(E["mehr"] - 0.35, 1.2, 0.10, (0.3, -0.4), 150, 2600, 0.5, 43)
    for i in range(10): a("holz", E["mehr"] - 0.05 + 0.06 * i, 0.018, (-0.4, 0), f=380 + 40 * (i % 4), seed=i, d=0.09)
    pop(E["jahr08"] - 0.08, False, 400)
    # 6 Paket: Stempel auf Wort
    for k, g in (("gebuendelt", 0.085), ("sicher", 0.10)): a("stempel", E[k] + 0.02, g)
    a("hopp", st["paket"] + 0.36, 0.04); a("hopp", st["buero2"] + 0.44, 0.04)
    for i in range(3): a("schritt", st["kipp"] + 0.5 + 0.17 * i, 0.025, (-0.6 + 0.1 * i, 0), seed=i)
    a("hopp", E["angeblich"] - 0.05, 0.03); pop(E["fonds"] - 0.3)
    # 7 Stein ziehen
    for i in range(4): a("schritt", E["platzt"] + 0.12 + 0.19 * i, 0.022, (-0.6 + 0.1 * i, 0), seed=i)
    a("schub", E["stein"] - 0.12, 0.07, (0.2, -0.2), d=0.75); a("holz", E["stein"] + 0.68, 0.06, f=340); a("knarz", E["stein"] + 0.72, 0.045)
    # 8 Presse
    for i in range(6): a("schritt", E["drucken"] - 1.2 + 0.125 * i, 0.03, (-0.7 + 0.13 * i, 0), seed=i)
    a("knopf", E["drucken"], 0.12, (0.2, 0.2)); a("presse", E["drucken"] + 0.1, 0.05, (0, 0), d=1.75); pop(E["qe"] - 0.1)
    # 9 Bilanz: Geldstapel laufen hoch, Tonhöhe steigt mit
    for i in range(3): a("holz", E["einer"] - 0.23 + 0.09 * i, 0.045, (-0.3, 0), f=330 + 30 * i, seed=i)
    for i in range(15): a("holz", E["auf"] + 0.2 + 0.072 * i, 0.028, (0.25, 0), f=340 + 42 * i, seed=i, d=0.08)
    pop(E["einer"] - 0.05, False, 400); wh(E["auf"] - 0.15, 1.35, 0.10, (0, 0), 160, 4200, 0.75, 44); pop(E["neun"] + 0.05, True, 520)
    # 10 Markt: Ballon hebt ab, Kugel zieht runter, fünfte Münze weg
    a("ballon", E["inflation"] - 0.15, 0.06, d=0.8); a("kugel", E["schulden"] + 0.12, 0.10); a("hopp", E["inflation"] + 0.35, 0.03)
    [a("muenze", E["zinsen"] - 0.6 + 0.1 * i, 0.026, (-0.4 + 0.2 * i, 0)) for i in range(5)]; pop(E["zinsen"] - 0.95, True, 460); wh(E["fuenfte"] + 0.1, 0.8, 0.075, (0.3, 0.6), 300, 5000, 0.35, 45); pop(E["fuenfte"] - 0.1)
    # 11 Turm: schwerer, Zug, Krach, Halt, zurück
    a("kugel", E["schwerer"] - 0.95 + 0.27, 0.10); a("kugel", E["schwerer"] - 0.1 + 0.27, 0.115); a("knarz", E["fehlen"] - 0.05, 0.05); pop(E["fehlen"] - 0.05)
    a("schub", E["zug"] - 0.02, 0.07, (0, -0.3), d=0.34); a("krach", E["zug"] + 0.2, 0.13, (0, 0), d=E["stopp"] - E["zug"] - 0.2); a("halt", E["stopp"], 0.12); a("zurueck", E["zurueck"] - 0.02, 0.075, (0.3, -0.3), d=E["heil"] - E["zurueck"]); a("holz", E["heil"] - 0.02, 0.07, f=420)
    pop(E["szenario"] - 0.08); pop(E["prognose"] - 0.35)
    # 12 Büro
    pop(E["oekonomen"] - 0.1); pop(E["kaum"] - 0.05); a("ui:confirm", E["kaum"] + 0.75, 0.05)
    return S


def score_tuerkei(plan, E, baked):
    """Partitur „Türkei-Skandal“ (Pops weichen den schon in der Aufnahme enthaltenen aus).
    Nutzer: keine dumpfen Geräusche (kein Knarzen, Rumms, Poltern, Boing), am Anfang wenig Whoosh → alles hell, Aufschläge = weicher Pop."""
    S = []; st = {s["room"]: s["t0"] for s in plan["stations"]}; t1 = {s["room"]: s["t1"] for s in plan["stations"]}
    def a(k, t, g, p=(0, 0), **x):
        if k == "holz": x = {**x, "f": max(820, x["f"] * 2.1), "d": min(x.get("d", 0.1), 0.1), "dull": 1.8}
        S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=170, hi=3600, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=max(lo, 420), hi=hi, peak=peak, seed=seed)
    last = [-9.0]
    def pop(t, big=False, f=430):
        if any(abs(t - b) < 0.2 for b in baked): return
        g = 0.115 if big else 0.085; a("blase", t, g if t - last[0] > 0.3 else g * 0.55, f=f); last[0] = t
        if big: a("glanz", t + 0.05, 0.022)
    def stamp(t, g=0.10): a("blase", t + 0.03, g * 0.9, f=520)
    for i, s in enumerate(plan["stations"][1:], 1):
        t, e = s["t0"], s["enter"]
        if e == "hoch": wh(t - 0.62, 0.8, 0.10, (0, 0), 150, 2600, 0.72, i * 3); wh(t - 0.02, 0.8, 0.075, (0, 0), 120, 1800, 0.2, i * 3 + 1)
        elif e == "rein": wh(t - 0.55, 0.95, 0.12, (0, 0), 200, 4200, 0.6, i * 3)
        else: d = 1 if e[-1] == "+" else -1; wh(t - 0.42, 0.85, 0.12, (0.7 * d, -0.7 * d), 220, 4800, 0.5, i * 3)
    # 1 Schlagzeile schlägt ein, Flagge knattert, Überflug über den Panda, 20 Bündel krachen auf die Treppe, Tür springt auf
    wh(E["zwanzig"] - 0.26, 1.05, 0.15, (0, 0), 150, 4800, 0.42, 63)
    for i in range(20): a("holz", E["zwanzig"] + 0.03 + 0.05 * i, 0.030 + 0.0007 * i, (0.12 * (-1) ** i, 0), f=300 + 26 * i, seed=i, d=0.09)
    pop(E["zwanzig"] - 0.04, True, 450); stamp(E["skandal"] - 0.02, 0.12); stamp(E["politik"] - 0.42, 0.11)
    # 2 Saal
    pop(E["minist"] + 0.14); pop(E["chef"] + 0.14); wh(E["boerse"] - 0.3, 0.6, 0.05, (0.3, -0.3), 200, 3200, 0.5, 66); [a("holz", E["boerse"] + 0.2 + 0.1 * i, 0.05, (0, 0), f=560 - 70 * i, seed=i) for i in range(5)]; pop(E["blutet"] - 0.08, True, 380)
    # 3 Eis
    for i in range(26): a("holz", E["sept"] + 0.12 + 0.026 * i, 0.020, (0.2, 0), f=360 + 14 * i, seed=i, d=0.08)
    pop(E["fonds"] - 0.08); pop(E["zw2"] - 0.06, True, 460); [a("muenze", E["koll"] + 0.13 + 0.07 * i, 0.03, (0.3 - 0.2 * i, 0)) for i in range(4)]; stamp(E["koll"] + 0.24, 0.06)
    [a("blase", E["halbe"] - 0.05 + 0.07 * i, 0.02, (-0.5 + 0.09 * i, 0), f=430 + 30 * i) for i in range(10)]; pop(E["halbe"] - 0.06, True, 440); pop(E["nicht"] - 0.1)
    # 4 Hammer: trockener Holzschlag mit Wucht
    q = E["hammer"] + 0.14; wh(q - 0.3, 0.42, 0.06, (0.2, 0.2), 250, 4200, 0.8, 67); a("holz", q, 0.17, (0.1, 0.1), f=240, d=0.34, dull=0.5); a("holz", q + 0.16, 0.05, (0.1, 0.1), f=270)
    pop(E["fatma"] - 0.14); pop(E["erdo"] - 0.1)
    # 5 Crash
    [a("holz", E["aktien"] + 0.14 + 0.1 * i, 0.055, (-0.1, 0), f=380 + 60 * i, seed=i) for i in range(3)]; pop(E["tag"] - 0.1); [a("holz", E["crash"] + 0.06 + 0.06 * i, 0.05 - 0.003 * i, (0.2 + 0.03 * i, 0), f=760 - 38 * i, seed=i) for i in range(10)]; a("muenze", E["verkauft"] + 0.26, 0.05); a("muenze", E["verkauft"] + 0.34, 0.035)
    pop(E["bestr"] - 0.06); stamp(E["haus"] - 0.16, 0.07)
    # 6 Koffer
    pop(st["koffer"] + 0.36); pop(E["chef2"] - 0.1); pop(E["lira"] - 0.02, True, 470); pop(E["schmier"] - 0.08)
    # 7 Schranke
    wh(E["nichtaus"] - 0.2, 0.4, 0.05, (0.4, 0), 220, 3000, 0.7, 68); a("holz", E["nichtaus"] + 0.06, 0.09, (0.3, 0), f=300, d=0.24); stamp(E["nichtaus"] + 0.02, 0.10)
    # 8 Anklage: Stift kratzt, Figuren ploppen auf, Gitter fällt
    [wh(E["anklage"] + 0.02 + 0.2 * i, 0.19, 0.026, (-0.2, 0.2), 1800, 7000, 0.5, 70 + i % 3) for i in range(7)]
    [a("blase", E["verd"] - 0.1 + 0.05 * i, 0.022 + 0.0006 * i, (0.3 * (-1) ** i, 0), f=360 + 22 * i) for i in range(20)]; pop(E["verd"] - 0.08, True, 440); pop(E["u140"] - 0.06, False, 380); a("muenze", E["u140"] + 0.86, 0.03)
    # 9 Marina
    pop(E["p214"] + 0.24); pop(E["mrd38"] - 0.04, True, 480); [a("muenze", E["mrd38"] + 0.3 + 0.13 * i, 0.020, (0.15 + 0.05 * (-1) ** i, 0), seed=i) for i in range(13)]; pop(E["abk"] - 0.08); wh(E["jets"] - 0.35, 0.8, 0.10, (0.6, -0.6), 200, 4600, 0.5, 74); stamp(E["beschl"] - 0.36, 0.06); stamp(E["beschl"] - 0.24, 0.11)
    # 10 Rutsche
    pop(E["bist"] - 0.08); wh(E["p25"] - 0.14, 1.0, 0.12, (-0.5, 0.5), 300, 5200, 0.6, 75); pop(E["p25"] - 0.04, True, 400); pop(E["keine"] - 0.08)
    # 11 Barren
    [a("holz", st["tresor2"] + 0.3 + 0.035 * i, 0.026, (0, 0), f=300 + 28 * i, seed=i, d=0.08) for i in range(15)]; pop(E["mrd17"] - 0.06, True, 380); [a("muenze", E["mrd17"] - 0.2 + 0.055 * i, 0.017, (0.1 * (i % 5) - 0.2, 0)) for i in range(17)]; wh(E["mrd17"] - 0.25, 1.4, 0.07, (0, 0.4), 250, 4600, 0.5, 76)
    # 12 Hebel
    pop(E["zins"] - 0.03); pop(E["p36"] - 0.08, True, 430)
    # 13 Uhr: tickt leise bis zur Frist, keine Knarz-Geräusche
    [a("holz", st["uhr"] + 0.5 + 0.25 * i, 0.040, (0, 0), f=900 if i % 2 else 1150, d=0.05, dull=1.8, seed=i) for i in range(int((E["sonst"] - st["uhr"] - 0.5) / 0.25))]
    pop(E["juni"] - 0.04, True, 460); pop(E["msci"] - 0.08); stamp(E["droht"] - 0.04, 0.12)
    return S


def score_kreislauf(plan, E, baked):
    """Partitur „KI-Geldkreislauf“: weiche Pops, Münzen, helle Klicks, wenige Whooshs (Sound-Regel in CLAUDE.md)"""
    S = []; st = {s["room"]: s["t0"] for s in plan["stations"]}
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    last = [-9.0]
    def pop(t, big=False, f=430):
        g = 0.115 if big else 0.085; a("blase", t, g if t - last[0] > 0.3 else g * 0.55, f=f); last[0] = t
        if big: a("glanz", t + 0.05, 0.022)
    def coins(t, n, dt, g=0.018, w=0.25): [a("muenze", t + dt * i, g, (w * (-1) ** i, 0), seed=i) for i in range(n)]
    def klick(t, n, dt, f0=880, df=18, g=0.024): [a("holz", t + dt * i, g, (0.12 * (-1) ** i, 0), f=f0 + df * i, d=0.07, dull=1.8, seed=i) for i in range(n)]
    for i, s in enumerate(plan["stations"][1:], 1):
        t, e = s["t0"], s["enter"]
        if e == "hoch": wh(t - 0.5, 0.95, 0.085, (0, 0), 420, 3000, 0.6, i * 3)
        elif e == "rein": wh(t - 0.5, 0.9, 0.095, (0, 0), 420, 4200, 0.6, i * 3)
        else: d = 1 if e[-1] == "+" else -1; wh(t - 0.4, 0.8, 0.095, (0.7 * d, -0.7 * d), 420, 4600, 0.5, i * 3)
    coins(0.05, 3, 0.09, 0.02); pop(E["milli"] - 0.06, True, 440); wh(E["etf"] - 0.7, 0.95, 0.10, (0, 0), 420, 4200, 0.45, 63); pop(E["etf"] + 0.05, True, 470)
    pop(st["limo"] + 0.34); pop(E["gebe"] - 0.12, False, 460); pop(E["dir"] - 0.15); pop(E["zwar"] + 0.05, False, 500); a("muenze", E["limo"] + 0.3, 0.03); pop(E["wow"] - 0.02, True, 470); coins(E["umsatz"] - 0.1, 4, 0.08, 0.03)
    pop(st["wurf"] + 0.36); pop(E["nvidia1"]); klick(E["dreissig"] + 0.08, 30, 0.045, 860, 12, 0.02); pop(E["dreissig"] - 0.06, True, 450)
    pop(st["server"] + 0.34); klick(E["rechen"] + 0.2, 15, 0.075, 840, 24, 0.026); pop(E["m300"] - 0.08, True, 420)
    pop(st["laden"] + 0.34); [a("blase", E["chips"] - 0.18 + 0.05 * i, 0.024, (0.2 * (-1) ** i, 0), f=420 + 26 * i) for i in range(12)]; pop(E["wem"] - 0.16, False, 380); pop(E["nvidia"] - 0.02, True, 500); coins(E["nvidia"] + 0.12, 5, 0.09, 0.024)
    pop(E["kreis"] - 0.06, True, 440); [pop(E["kreis"] + 0.12 + 0.14 * i, False, 440 + 40 * i) for i in range(3)]; coins(E["kreis"] + 0.5, 6, 0.14, 0.014)
    pop(st["automat"] + 0.34, False, 400); pop(E["amd"] - 0.03); a("muenze", E["cent"] - 0.14, 0.06); pop(E["cent"] + 0.02, True, 480); [a("blase", E["cent"] + 0.16 + 0.06 * i, 0.020, (0.3 * (-1) ** i, 0), f=460 + 18 * i) for i in range(12)]
    pop(st["tausch"] + 0.34); pop(E["chips2"] + 0.08, False, 470)
    pop(st["kurs"] + 0.28); wh(E["springt"] - 0.15, 0.7, 0.07, (0, 0), 500, 5200, 0.7, 75); pop(E["springt"] + 0.02, True, 480); coins(E["p20"], 6, 0.09, 0.022)
    pop(st["hamster"] + 0.3); [a("holz", st["hamster"] + 0.2 + 0.19 * i, 0.018, (0, 0), f=1000 if i % 2 else 1180, d=0.05, dull=1.8, seed=i) for i in range(int((st["steine"] - st["hamster"] - 0.4) / 0.19))]; pop(E["dasselbe"] - 0.08, True, 420); pop(E["ring"] - 0.28)
    pop(st["steine"] + 0.32); pop(E["einer"] - 0.06); klick(E["kann"] + 0.05, 1, 0.1, 900); klick(E["wackeln"] + 0.1, 3, 0.12, 860, -30, 0.04); pop(E["wackeln"], True, 380)
    pop(E["fair"], True, 480); pop(E["echt"] - 0.1); pop(E["verdient"] - 0.1); coins(E["verdient"] - 0.2, 12, 0.065, 0.022)
    pop(st["kasse"] + 0.34); [a("blase", E["kunden"] - 0.22 + 0.07 * i, 0.026, (0.3 * (-1) ** i, 0), f=420 + 30 * i) for i in range(6)]; klick(E["rechnung"] - 0.5, 9, 0.05, 1200, 0, 0.018); pop(E["rechnung"] - 0.1, True, 390)
    pop(st["welt"] + 0.34); pop(E["msci"] - 0.03); [a("blase", E["fuenf"] - 0.12 + 0.06 * i, 0.03, (0.1 * i - 0.2, 0), f=430 + 40 * i) for i in range(5)]; pop(E["fuenf"] - 0.05, True, 470); pop(E["fuenf"] + 0.38)
    pop(E["genial"] - 0.08, True, 500); pop(E["riesig"] - 0.1, True, 380); pop(E["schreib"] - 0.03, False, 460); [a("blase", E["komm"] - 0.3 + 0.11 * i, 0.034, (0.35 * (-1) ** i, 0), f=430 + 34 * i) for i in range(6)]
    return S


def score_news2312(plan, E, baked):
    """Partitur „Tagesnews 23.12.“: leise und je Thema andere Farbe (Glöckchen, Klicks, Münzen); beim Krieg und beim Todesfall fast nichts."""
    S = []; st = {s["room"]: s["t0"] for s in plan["stations"]}
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    last = [-9.0, 0]
    def pop(t, big=False, f=430):                                                        # Tonhöhe wechselt leicht, damit sich nichts wiederholt
        last[1] += 1; g = 0.105 if big else 0.075; a("blase", t, g if t - last[0] > 0.3 else g * 0.55, (0.12 * (-1) ** last[1], 0), f=f + (last[1] * 37 % 5 - 2) * 14); last[0] = t
        if big: a("glanz", t + 0.05, 0.020)
    def coins(t, n, dt, g=0.018, w=0.25): [a("muenze", t + dt * i, g, (w * (-1) ** i, 0), seed=i) for i in range(n)]
    def klick(t, n, dt, f0=880, df=18, g=0.024, p=0.12): [a("holz", t + dt * i, g, (p * (-1) ** i, 0), f=f0 + df * i, d=0.07, dull=1.8, seed=i) for i in range(n)]
    for i, s in enumerate(plan["stations"][1:], 1):
        t, e = s["t0"], s["enter"]; q = 0.6 if s["room"] in ("kiew", "ruhe", "western") else 1.0
        if e in ("hoch", "tief"): wh(t - 0.45, 0.9, 0.075 * q, (-0.3, 0.3), 420, 3000, 0.55, i * 3)
        elif e == "rein": wh(t - 0.45, 0.85, 0.085 * q, (0, 0), 420, 4000, 0.6, i * 3)
        else: d = 1 if e[-1] == "+" else -1; wh(t - 0.38, 0.8, 0.085 * q, (0.7 * d, -0.7 * d), 420, 4400, 0.5, i * 3)
    pop(E["holly"] - 0.03, False, 420)                                                    # die ersten Worte gehören nur der Stimme; pop(E["ki"] - 0.05, True, 470); klick(E["wackelt"], 4, 0.09, 1100, -40, 0.022)
    pop(E["schwer"] - 0.05, False, 390); a("glanz", E["kiew2"] - 0.1, 0.010)
    pop(E["acht"] - 0.07, True, 450); klick(E["acht"], 8, 0.07, 1250, 0, 0.014); a("glanz", E["schweigen"] + 0.1, 0.016)
    pop(E["clint"] - 0.05, False, 400); pop(E["jahre"] - 0.05, False, 430)
    [a("glanz", E["vier"] - 0.04 + 0.13 * i, 0.016, (-0.45 + 0.3 * i, 0)) for i in range(4)]; pop(E["mehr"] - 0.01); pop(E["mehr"] + 0.31, False, 470); wh(E["aera"] - 0.05, 0.9, 0.05, (0, 0), 420, 2600, 0.5, 91); pop(E["aera"] - 0.03, False, 400)
    pop(st["robo"] + 0.32, False, 460); klick(E["ohne"], 2, 0.06, 1500, 300, 0.04); pop(E["keine"], True, 380); klick(E["keine"] + 0.12, 4, 0.1, 900, -60, 0.02)
    pop(E["us"]); pop(E["us"] + 0.41, False, 470); klick(st["kongress"] + 0.6, int((E["verbieten"] - st["kongress"] - 0.7) / 0.17), 0.17, 1050, 0, 0.012, 0.3); klick(E["verbieten"] + 0.02, 2, 0.08, 1300, -200, 0.045); pop(E["verbieten"] - 0.02, True, 400); pop(E["verbieten"] + 0.12)
    klick(st["unterschrift"] + 0.1, 7, 0.09, 1300, -70, 0.022); pop(st["unterschrift"] + 0.32, False, 380); pop(E["trump"] + 0.02); pop(E["unter"] - 0.04, True, 390); pop(E["mal"] - 0.06, False, 500)
    pop(E["berlin"]); wh(E["robotaxis"] - 0.3, 1.2, 0.045, (0.7, 0.15), 420, 2400, 0.45, 77); a("glanz", E["robotaxis"] + 0.95, 0.018, (0.2, 0)); pop(E["fruehjahr"] - 0.12, True, 470); pop(E["testfahrten"]); a("muenze", E["testfahrten"] + 0.1, 0.035); pop(E["ohne2"] - 0.02, False, 380)
    pop(E["bis"] - 0.04, True, 450); pop(E["ganz"] - 0.02, True, 480); [pop(E["uber"] - 0.28 + 0.12 * i, False, 430 + 40 * i) for i in range(3)]
    [a("blase", st["handy"] - 0.1 + 0.11 * i, 0.028, (0.35 * (-1) ** i, 0), f=520 + 40 * i) for i in range(5)]; pop(E["social"] - 0.04); pop(E["dreizehn"] + 0.1, True, 400)
    pop(st["umfrage"] + 0.32); klick(E["einund"] - 0.1, 27, 0.0255, 900, 22, 0.013, 0.35); pop(E["einund"] - 0.06, True, 480); pop(E["verbot"] - 0.28); a("glanz", E["darunter"] + 0.1, 0.018); pop(E["darunter"] + 0.5, True, 500)
    return S


def score_bargeld(plan, E, baked):
    """Partitur „Bargeld“ (ruhige Fassung): Whooshs bleiben, dazu nur ein weicher Ton je Hauptaussage – kein Klickern, keine Ketten."""
    S = []
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    def pop(t, g=0.075, f=430): a("blase", t, g, (0, 0), f=f)
    for i, s in enumerate(plan["stations"][1:], 1):                                       # länger als vorher, passend zur ruhigeren Kamera
        t, e = s["t0"], s["enter"]
        if e in ("hoch", "tief"): wh(t - 0.62, 1.3, 0.07, (-0.3, 0.3), 420, 3000, 0.5, i * 3)
        elif e == "rein": wh(t - 0.62, 1.25, 0.08, (0, 0), 420, 3800, 0.52, i * 3)
        else: d = 1 if e[-1] == "+" else -1; wh(t - 0.58, 1.2, 0.08, (0.7 * d, -0.7 * d), 420, 4000, 0.48, i * 3)
    pop(E["mio"] - 0.05, 0.08, 450); pop(E["ploetz"] + 0.32, 0.085, 385); a("holz", E["ploetz"] + 0.76, 0.05, (0, 0), f=1250, d=0.07, dull=1.6, seed=3)                # Schloss schnappt zu
    pop(E["angegr"] - 0.02, 0.08, 400); a("glanz", E["staat"] - 0.25, 0.018)
    pop(E["tot"] + 0.3, 0.08, 380); a("holz", E["tot"] + 0.80, 0.045, (0.1, 0), f=1250, d=0.07, dull=1.6, seed=3); wh(E["ueber"], 0.5, 0.03, (-0.2, 0.2), 1200, 5200, 0.4, 201); pop(E["keine"], 0.065, 400); pop(E["tagelang"] - 0.06, 0.06, 450)
    a("glanz", E["sicher"] - 0.1, 0.022); [a("blase", E["karten"] + 0.18 + 0.13 * i, 0.045, (0.3, 0), f=880 + 220 * i) for i in range(2)]; pop(E["jetzt"] - 0.1, 0.075, 490)
    pop(E["habt"] - 0.14, 0.08, 470); [a("muenze", E["bar2"] + 0.2 + 0.16 * i, 0.014, (0.3 * (-1) ** i, 0), seed=i) for i in range(2)]
    a("glanz", E["ezb"] - 0.1, 0.02); pop(E["doppelt"] + 0.02, 0.085, 470); pop(E["bar3"] - 0.08, 0.08, 500)
    pop(E["wieviel"] - 0.14, 0.07, 440); pop(E["siebzig"] - 0.04, 0.075, 460); pop(E["hundert"] - 0.04, 0.075, 510); pop(E["drei"] - 0.05, 0.065, 480)
    wh(E["abschaffen"] + 0.3, 1.1, 0.05, (0.2, 0.1), 600, 3600, 0.5, 91); a("glanz", E["abschaffen"] + 0.75, 0.02); pop(E["frage"] + 0.02, 0.085, 480); a("muenze", E["frage"] + 0.4, 0.014, (0, 0), seed=1)
    return S


def score_mwst(plan, E, baked):
    """Partitur „Mehrwertsteuer“: ruhig wie „Bargeld“ – Whoosh am Ortswechsel, ein weicher Ton je Hauptaussage."""
    S = []
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    def pop(t, g=0.075, f=430): a("blase", t, g, (0, 0), f=f)
    for i, s in enumerate(plan["stations"][1:], 1):
        t, e = s["t0"], s["enter"]
        if e in ("hoch", "tief"): wh(t - 0.62, 1.3, 0.07, (-0.3, 0.3), 420, 3000, 0.5, i * 3)
        elif e == "rein": wh(t - 0.62, 1.25, 0.08, (0, 0), 420, 3800, 0.52, i * 3)
        else: d = 1 if e[-1] == "+" else -1; wh(t - 0.58, 1.2, 0.08, (0.7 * d, -0.7 * d), 420, 4000, 0.48, i * 3)
    m, q = E["merz"] - 0.03, E["brechen"] - 0.12                       # kleine Zooms: je ein weicher Ton; Risse und Bruch bröseln hell
    pop(m, 0.07, 480); a("krume", m, 0.045, (0.1, 0.1), d=0.45, n=40, seed=4); pop(E["versp"] - 0.03, 0.07, 430); a("krume", q, 0.09, (-0.2, 0.2), d=1.0, n=130, seed=5); pop(q, 0.085, 390); wh(q + 0.05, 0.95, 0.06, (-0.3, 0.3), 600, 4200, 0.3, 41); pop(E["hoehere"] + 0.08, 0.085, 480)
    pop(E["nicht"] + 0.3, 0.08, 440); [pop(E["was"] + 0.5 + 0.26 * i, 0.05, 400 + 45 * i) for i in range(3)]
    pop(E["grosse"] - 0.1, 0.075, 400); wh(E["luecken"] + 0.05, 1.3, 0.05, (-0.4, 0.4), 500, 3400, 0.5, 51); pop(E["mittel"], 0.055, 440); pop(E["industrie"], 0.055, 490)
    for k in ("schraube", "drehen"): e = E[k] - (0.12 if k == "schraube" else 0.45); wh(e, 0.95, 0.04, (-0.2, 0.2), 900, 4600, 0.5, 61); [a("muenze", e + 0.42 + 0.18 * i, 0.014, (0.3 * (-1) ** i, 0), seed=i) for i in range(2)]
    pop(E["einund"] + 0.02, 0.085, 470); a("holz", E["einund"] - 0.02, 0.04, (0, 0), f=1250, d=0.07, dull=1.6, seed=3); pop(E["tausend"] + 0.03, 0.08, 500)
    pop(E["dreihundert"] + 0.02, 0.085, 480); a("glanz", E["rund"] - 0.05, 0.018); pop(E["haendler"] + 0.15, 0.06, 520)
    pop(E["nichts"] - 0.1, 0.075, 440); a("glanz", E["tuer"] + 0.1, 0.022); pop(E["mitmachen"] + 0.16, 0.08, 490); pop(E["frage"], 0.07, 520)
    return S


def score_super(plan, E, baked):
    """Partitur „Super-KI“: Whoosh am Ortswechsel, ein weicher Ton je Hauptaussage, helles Bremsen, Schachfigur aus Holz."""
    S = []
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    def pop(t, g=0.075, f=430): a("blase", t, g, (0, 0), f=f)
    for i, s in enumerate(plan["stations"][1:], 1):
        e = s["enter"]; d = {"+": 1, "-": -1}.get(e[-1], 0); wh(s["t0"] - 0.6, 1.25, 0.075, (0.7 * d, -0.7 * d), 420, 3800, 0.5, i * 3)
    a("glanz", 0.06, 0.03); pop(0.07, 0.07, 620); wh(0.42, 0.95, 0.075, (0, 0), 420, 4200, 0.45, 51); a("holz", E["super"] - 0.02, 0.045, (-0.35, -0.35), f=1300, d=0.07, dull=1.6, seed=21); a("holz", E["super"] + 0.32, 0.045, (0.35, 0.35), f=1420, d=0.07, dull=1.6, seed=22)      # Augen auf, Rückfahrt, Hände greifen
    [a("holz", E["zitat"] - 0.35 + 1.75 * (i + 0.9) / 5, 0.022 + 0.003 * i, (-0.25, -0.25), f=1150 + 60 * (i % 2), d=0.05, dull=1.5, seed=61 + i) for i in range(5)]; a("holz", E["deutlich"] + 0.1, 0.06, (-0.15, -0.15), f=1600, d=0.06, dull=1.3, seed=71)      # leise Schritte, Hebel rastet ein
    [a("holz", E["macht"] + 0.18 + 0.22 * i, 0.075, (0, 0), f=1750 - 90 * i, d=0.06, dull=1.3, seed=31 + i) for i in range(2)]; [a("glanz", E[k] + 0.12, 0.018) for k in ("wichtig", "komm")]      # klopft an die Scheibe, zwinkert
    pop(E["super"], 0.08, 460); a("glanz", E["super"] + 0.02, 0.02); a("holz", E["klueger"] + 0.05, 0.05, (0.1, 0.1), f=1250, d=0.07, dull=1.6, seed=3); pop(E["zumind"], 0.07, 480)
    pop(E["sam"], 0.05, 470); pop(E["wichtiges"] - 0.1, 0.055, 500); pop(E["geschr"] - 0.4, 0.07, 500); pop(E["dringend"], 0.085, 430); wh(E["modelle"], 1.4, 0.05, (0.3, 0), 1400, 5200, 0.35, 41); pop(E["gebremst"], 0.08, 420)
    pop(E["behoerde"], 0.075, 470); a("holz", E["grenzen"], 0.04, (0.1, 0.1), f=1400, d=0.07, dull=1.6, seed=5); pop(E["kontrolle"], 0.08, 500); [a("holz", E["jahr27"] + 0.12 + 0.2 * i, 0.03, (-0.2 + 0.13 * i, -0.2 + 0.13 * i), f=1300 + 90 * i, d=0.06, dull=1.6, seed=7 + i) for i in range(4)]; [pop(x + 0.24, 0.045, 420 + 25 * i) for i, x in enumerate([E["forscher"] + 0.55, E["wahrsch"] + 0.05] + [E["dann"] - 0.1 + 0.6 * i for i in range(3)])]; pop(E["uebertr"] + 0.1, 0.085, 560)
    pop(E["zweifeln"], 0.06, 460); pop(E["sorgen"], 0.08, 490); pop(E["frage"], 0.07, 520)
    return S


def score_taube(plan, E, baked):
    """Partitur „Tauben-Drohne“: Whoosh am Ortswechsel, ein weicher Ton je Hauptaussage, leises helles Flattern."""
    S = []
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    def pop(t, g=0.075, f=430): a("blase", t, g, (0, 0), f=f)
    def flatter(t, n, p=0.0, g=0.02, hz=5.0): [wh(t + i / hz, 0.16, g, (p, p), 900, 5200, 0.4, 80 + i) for i in range(n)]
    for i, s in enumerate(plan["stations"][1:], 1):
        e = s["enter"]; d = {"+": 1, "-": -1}.get(e[-1], 0); wh(s["t0"] - 0.6, 1.25, 0.075, (0.7 * d, -0.7 * d), 420, 3800, 0.5, i * 3)
    a("glanz", 0.06, 0.03); pop(0.07, 0.07, 620); wh(0.42, 0.95, 0.075, (0, 0), 420, 4200, 0.45, 51); pop(E["kamera"], 0.08, 460); flatter(E["fern"] - 0.2, 5, 0.2)
    pop(E["russ"], 0.055, 470); pop(E["elektroden"], 0.085, 500); a("glanz", E["elektroden"] + 0.02, 0.02); pop(E["gps"], 0.06, 480); [pop(E[k] - 0.05, 0.075, f) for k, f in (("links", 440), ("rechts", 520))]; flatter(E["links"], 5, 0.1)
    pop(E["bio"], 0.07, 460); [a("holz", E["schafft"] + 0.36 * i, 0.028, (0.2, 0.2), f=1300 + 90 * i, d=0.06, dull=1.6, seed=7 + i) for i in range(3)]; pop(E["vierh"], 0.09, 560); pop(E["akku"], 0.075, 400)
    pop(E["verboten"], 0.085, 420); pop(E["november"], 0.06, 470); [a("holz", E["luft"] + 0.3 + 0.24 * i, 0.04, (0.1 * i, 0.1 * i), f=1500 + 80 * i, d=0.05, dull=1.4, seed=21 + i) for i in range(3)]
    pop(E["kiF"], 0.08, 520); pop(E["gehirnR"], 0.055, 480); pop(E["kiR"], 0.07, 500); a("glanz", E["reiz"], 0.02); a("holz", E["jaR"], 0.06, (0.2, 0.2), f=1700, d=0.05, dull=1.3, seed=31); pop(E["jaR"] + 0.02, 0.07, 590); a("holz", E["neinR"], 0.06, (-0.2, -0.2), f=1500, d=0.05, dull=1.3, seed=32); pop(E["neinR"] + 0.02, 0.07, 400)
    pop(E["aber"], 0.08, 430); a("holz", E["nicht"], 0.06, (0.1, 0.1), f=1350, d=0.07, dull=1.6, seed=41); pop(E["nicht"], 0.085, 410); pop(E["zweifeln"], 0.06, 470); pop(E["tiers"], 0.055, 500)
    pop(E["weiter"], 0.06, 480); wh(E["menschen"] - 0.45, 0.6, 0.04, (0.1, 0.1), 700, 4200, 0.5, 61); a("holz", E["computern"] + 0.14, 0.06, (0.1, 0.1), f=1450, d=0.06, dull=1.4, seed=62); pop(E["computern"] + 0.16, 0.085, 540); a("glanz", E["computern"] + 0.2, 0.02)
    return S


def score_kubanews(plan, E, baked):
    """Partitur „Kuba-Angriff, reine News“: Whoosh am Ortswechsel, je Hauptaussage ein weicher Ton, helle Klicks. Kein Knall, nichts Dumpfes."""
    S = []
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    def pop(t, g=0.07, f=430): a("blase", t, g, (0, 0), f=f)
    def klick(t, g=0.04, f=1500, p=0.0, seed=7): a("holz", t, g, (p, p), f=f, d=0.05, dull=1.4, seed=seed)
    for i, s in enumerate(plan["stations"][1:], 1):
        e = s["enter"]; d = {"+": 1, "-": -1}.get(e[-1], 0); wh(s["t0"] - 0.6, 1.25, 0.07, (0.7 * d, -0.7 * d), 420, 3800, 0.5, i * 3)
    a("glanz", 0.05, 0.02); wh(0.4, 0.95, 0.075, (0.2, -0.2), 420, 4200, 0.45, 51); pop(E["angriff"], 0.08, 460); pop(E["jahr61"], 0.06, 520)
    pop(E["truth"], 0.055, 500); pop(E["praez"], 0.08, 460); klick(E["drohnen"], 0.045, 1500, 0.1, 11); klick(E["raketen"], 0.045, 1650, 0.2, 12)
    wh(E["getroffen0"] - 0.1, 1.2, 0.05, (0.7, -0.6), 600, 4200, 0.45, 21); pop(E["getroffen"], 0.08, 420); pop(E["adrohnen"], 0.06, 480); klick(E["unabh"] + 0.12, 0.055, 1300, 0.1, 13); klick(E["bestaetigt"] + 0.15, 0.045, 1450, 0.1, 14); pop(E["nicht"], 0.075, 410)
    [klick(E["florida"] + 0.1 + 0.155 * i, 0.022, 1500 + 40 * i, -0.4 + 0.08 * i, 30 + i) for i in range(10)]; pop(E["hundert"], 0.08, 540)
    [klick(E["blockade"] - 0.5 + 0.05 * i, 0.02, 1400 + 60 * i, 0.3, 45 + i) for i in range(7)]; pop(E["blockade"], 0.07, 440); wh(E["schiff"] - 0.5, 1.1, 0.045, (0.7, 0.1), 420, 3000, 0.5, 61); pop(E["schiff"] + 0.1, 0.07, 470); wh(E["jetzt"] - 0.1, 0.9, 0.05, (0.7, 0.0), 700, 4600, 0.45, 62); pop(E["angriff6"], 0.075, 510)
    klick(E["bruch"] + 0.05, 0.05, 1700, 0.1, 71); pop(E["bruch"] + 0.05, 0.06, 430); pop(E["kontert"], 0.065, 480); pop(E["tod"], 0.075, 420); pop(E["kreml"], 0.06, 470); [klick(E["scharf"] - 0.72 + 0.13 * i, 0.035, 1450 + 90 * i, 0.2, 81 + i) for i in range(3)]
    pop(E["droht"], 0.06, 440); wh(E["viel"] - 0.35, 1.0, 0.06, (0, 0), 500, 4200, 0.5, 91); pop(E["staerker"], 0.08, 500); wh(E["nicht3"] - 0.45, 0.9, 0.04, (0, 0), 700, 4600, 0.4, 92)
    pop(E["zwei"], 0.06, 480); pop(E["zurueck2"], 0.07, 420); pop(E["verhandelt"], 0.07, 540); pop(E["reden"], 0.055, 560); [klick(E[k_] - 0.1, 0.035, f, 0.2, 95 + i) for i, (k_, f) in enumerate((("es", 1400), ("was2", 1500), ("sogar", 1620)))]; pop(E["sogar"], 0.075, 540)
    return S


def score_kubareal(plan, E, baked):
    """wie kubanews, dazu zwei leise, helle Wellenzüge am Meer und kurzes Brösel-Rieseln beim Steinbruch (nichts unter 700 Hz)"""
    S = score_kubanews(plan, E, baked); m = next(s for s in plan["stations"] if s["room"] == "schiffe")
    for i, (t, d) in enumerate(((m["t0"] - 0.2, 2.6), (m["t0"] + 2.1, 3.0))): S.append(("whoosh", t, 0.022, (-0.4 + 0.8 * i, 0.4 - 0.8 * i), dict(d=d, lo=900, hi=5200, peak=0.55, seed=301 + i)))
    for i in range(9): S.append(("holz", E["bruch"] + 0.22 + 0.075 * i + 0.02 * (i % 3), 0.020 * (1 - i / 11), (0.15, 0.15), dict(f=2100 + 170 * (i * 5 % 7), d=0.03, dull=1.2, seed=320 + i)))
    return S


def score_tanken(plan, E, baked):
    """Partitur „Tanken, 3 Dinge“: Tropfen, Regen, Zählklicks, Papierriss, Preissprünge, die immer schneller kommen. Nichts Dumpfes, je Aussage ein weicher Ton."""
    import math; import tank_kappe as TK; from regie_tank import druck, grenze, liter, spruenge
    S = []; st = {s["room"]: s for s in plan["stations"]}
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    def pop(t, g=0.07, f=430): a("blase", t, g, (0, 0), f=f)
    # Ortswechsel
    for r_, p in (("anzeige", (-0.7, 0.7)), ("kalender", (0, 0)), ("tacho", (0.2, -0.2)), ("mast", (0, 0)), ("deckel", (0.1, -0.1)), ("tanklager", (0, 0)), ("autobahn", (0.7, -0.7)), ("bon", (0, 0))): wh(st[r_]["t0"] - 0.6, 1.25, 0.075, p, 420, 3800, 0.5, 3 + len(r_))
    # 1 Nacht: Tropfen löst sich, Kamera zieht zurück, Tropfen schlägt auf, Panda kommt
    a("glanz", 0.0, 0.028); a("tropfen", 0.15, 0.085, (0.25, 0.25), f=980); a("tropfen", 0.70, 0.095, (0.1, 0.1), f=720); a("tropfen", 0.80, 0.04, (0.2, 0.2), f=1250); wh(0.40, 1.05, 0.075, (0.15, -0.25), 420, 4200, 0.42, 51)
    a("regen", 0.0, 0.040, (-0.1, 0.1), d=st["nacht"]["t1"] + 0.2, seed=5, sofort=0.3); [a("holz", 1.10 + 0.155 * i, 0.034, (-0.6 + 0.09 * i,) * 2, f=1050 + 130 * (i % 2), d=0.05, dull=1.7, seed=60 + i) for i in range(6)]
    pop(1.44, 0.07, 480); pop(2.02, 0.06, 540); pop(E["donnerstag"], 0.055, 500); pop(E["spaet"], 0.085, 430)
    # 2 Anzeige: je Liter ein feiner Klick, am Ende rastet die Zahl ein
    t = st["anzeige"]["t0"]; alt = int(liter(t, E) / 2)
    while t < E["acht"]:
        n = int(liter(t, E) / 2)
        if n != alt: a("holz", t, 0.017 + 0.010 * n / 25, (0.1, 0.1), f=1500 + 22 * n, d=0.035, dull=1.7, seed=100 + n); alt = n
        t += 1 / 120
    pop(E["siebzehn"], 0.075, 470); pop(E["endet"], 0.08, 420); pop(E["litern"], 0.06, 520); a("muenze", E["acht"], 0.050); pop(E["acht"], 0.08, 540); a("regen", st["anzeige"]["t0"] - 0.1, 0.020, d=st["anzeige"]["t1"] - st["anzeige"]["t0"] + 0.2, seed=6, dicht=14)
    # 3 Kalender: Griff, Riss, Blatt segelt weg
    g = E["griffzeit"]; pop(E["raet"], 0.055, 500); a("hopp", g - 0.22, 0.028); a("riss", g + 0.03, 0.115, (0.15, 0.25), d=0.25, seed=9); a("flattern", g + 0.34, 0.050, (0.3, 0.6), d=1.0, seed=10); pop(E["mittwoch"], 0.085, 460)
    # 4 Cockpit: Nadel schwingt ein, Blick hoch zur Preistafel, Preis steigt
    q = st["tacho"]["t0"] + 0.30; [a("holz", q + d, 0.045 * k, (0, 0), f=f, d=0.045, dull=1.5, seed=120 + i) for i, (d, k, f) in enumerate(((0.05, 1, 1350), (0.62, 0.7, 1700), (1.22, 0.45, 1550)))]; pop(E["halb"], 0.07, 440); pop(E["keine"], 0.06, 480)
    a("regen", q - 0.3, 0.030, (-0.2, 0.2), d=st["tacho"]["t1"] - q + 0.4, seed=7, dicht=34); [wh(t_, 0.8, 0.026, (-0.8, 0.8), 700, 4200, 0.45, 80 + i) for i, t_ in enumerate((st["tacho"]["t0"] + 1.45, E["laut5"] + 1.45))]; wh(E["laut5"] - 0.15, 1.1, 0.045, (0, 0), 600, 4600, 0.45, 91)
    [a("led", E[k] + d, 0.050 + 0.008 * i, (0.15, 0.15), f=1050 + 110 * i, seed=130 + i) for i, (k, d) in enumerate((("preise5", -0.05), ("sogar", 0), ("silvester", -0.02), ("anziehen", 0)))]; pop(E["anziehen"], 0.07, 500)
    a("regen", st["kalender"]["t0"] - 0.1, 0.016, d=st["kalender"]["t1"] - st["kalender"]["t0"] + 0.2, seed=8, dicht=12); a("regen", st["mast"]["t0"] - 0.2, 0.030, (0.2, -0.2), d=st["mast"]["t1"] - st["mast"]["t0"] + 0.4, seed=11, dicht=22, blende=0.2)
    # 5 Preismast: ein Sprung, dann immer schneller und höher
    pop(E["zweitens"] + 0.1, 0.055, 520); pop(E["weg"], 0.08, 430)
    for i, (t, k) in enumerate(spruenge(E)): a("led", t, 0.066 + 0.004 * i, (0.25, 0.25), f=1000 * 2 ** (i / 12), seed=140 + i); a("holz", t, 0.022, (0.25, 0.25), f=2100, d=0.03, dull=1.6, seed=150 + i)
    pop(E["jederzeit"], 0.07, 470); wh(E["jederzeit"] - 0.1, 2.0, 0.040, (-0.3, 0.3), 600, 5000, 0.85, 95); pop(E["einmal"], 0.06, 440); pop(E["tag"], 0.075, 560); pop(E["drittens"], 0.07, 520); pop(E["viele"], 0.05, 460)
    # 6 Deckel: Hand greift zu, Gewinde klickt, zwei helle Rasten, dann alles zurück
    pop(E["kommt"], 0.065, 440); pop(E["sofort"], 0.06, 400); wh(E["zuab"] - 0.55, 0.7, 0.030, (0.6, 0.1), 700, 4200, 0.5, 201); wh(E["aufbis"] - 0.05, 0.6, 0.028, (0.1, 0.6), 700, 4200, 0.45, 202)
    a("holz", E["zuab"] - 0.04, 0.040, (0.1, 0.1), f=1250, d=0.05, dull=1.6, seed=203); t, alt = E["zuab"], 0
    while t < E["aufbis"]:
        n = int(TK.ort(TK.lauf(t, E))[1] * 13)
        if n != alt: a("holz", t, 0.020, (0.05, 0.05), f=1750 + 25 * n, d=0.03, dull=1.6, seed=210 + n); alt = n
        t += 1 / 120
    [a("holz", E["zubis"] - 0.10 + d, 0.062, (0, 0), f=f, d=0.05, dull=1.4, seed=230 + i) for i, (d, f) in enumerate(((0, 1900), (0.10, 2450)))]; a("glanz", E["zubis"] + 0.05, 0.030); pop(E["jan6"], 0.07, 480); a("holz", E["aufbis"] + 0.03, 0.034, (0, 0), f=1150, d=0.05, dull=1.6, seed=240); pop(E["weder"], 0.065, 430); pop(E["noch10"], 0.06, 390)
    # 7 Tanklager: je Werktag ein weicher Ton, so hoch wie die Grenze
    pop(E["kein"], 0.065, 460); pop(E["fester"], 0.055, 420); [pop(t, 0.075, 430 * 2 ** ((h - 5.35) * 0.55)) for t, h in grenze(E)]; pop(E["gross"], 0.055, 500)
    # 8 Autobahn: Autos rauschen hell vorbei, Preis springt
    [wh(st["autobahn"]["t0"] + x, 0.75, 0.034, p, 750, 4600, 0.5, 250 + i) for i, (x, p) in enumerate(((0.25, (-0.9, -0.1)), (0.95, (-0.2, -0.9)), (1.55, (-0.9, -0.1)), (2.15, (-0.2, -0.9))))]
    [a("led", E["hoeher"] - 0.06 + 0.075 * i, 0.050 + 0.005 * i, (0.2, 0.2), f=1000 * 2 ** (i / 9), seed=260 + i) for i in range(5)]; pop(E["hoeher"] + 0.34, 0.075, 540); pop(E["halten"], 0.055, 450)
    # 9 Bon: feiner Drucker, die Summe sitzt auf dem Wort, letzter Ton auf dem letzten Wort
    t, alt = st["bon"]["t0"], 0
    while t < E["euro14"] + 0.25:
        n = int(druck(t, E, st["bon"]) * 30)
        if n > alt: a("holz", t, 0.026, (0, 0), f=2300 + 90 * (n % 3), d=0.025, dull=1.8, seed=270 + n); alt = n
        t += 1 / 120
    pop(E["hundert"], 0.09, 430); a("led", E["hundert"] + 0.02, 0.040, (0, 0), f=1200, seed=290); pop(E["euro14"], 0.06, 480); a("glanz", E["bussgeld"], 0.026); return S


def score_schnee(plan, E, baked):
    """Partitur „Schnee in NRW“: alles nur Begleitung (Wunsch 29.12.2026: Stimme ist das Hauptding). Schnee klatscht und knirscht hell, weicher Wind, je Aussage ein leiser Ton."""
    import schnee_wisch as SW; from regie_schnee import stand
    S = []; st = {s["room"]: s for s in plan["stations"]}
    def a(k, t, g, p=(0, 0), **x): S.append((k, t, g, p, x))
    def wh(t, d, g, p=(0, 0), lo=420, hi=3800, peak=0.5, seed=1): a("whoosh", t, g, p, d=d, lo=lo, hi=hi, peak=peak, seed=seed)
    def pop(t, g=0.06, f=430): a("blase", t, g, (0, 0), f=f)
    for r_, p in (("zeitung", (0, 0)), ("thermometer", (-0.6, 0.6)), ("berge", (0, 0)), ("tal", (0, 0)), ("windsack", (-0.7, 0.7)), ("rakete", (0.6, -0.6)), ("strasse", (0, 0)), ("schwanken", (-0.6, 0.6)), ("modelle", (0.6, -0.6))): wh(st[r_]["t0"] - 0.6, 1.25, 0.070, p, 420, 3600, 0.5, 3 + len(r_))
    # 1 Ladung auf den Kopf, schütteln, Hand, Sprung, Landung
    a("schneeplatsch", 0.11, 0.150, (0, 0), d=0.5, seed=2); [a("schneeplatsch", t, 0.050, (p, p), d=0.28, seed=5 + i) for i, (t, p) in enumerate(((0.66, -0.3), (0.80, 0.3), (0.96, -0.2)))]; wh(0.38, 0.95, 0.055, (0.1, -0.1), 420, 4000, 0.42, 51)
    a("knirsch", E["drei"] - 0.2, 0.060, (-0.2, -0.2), d=0.2, seed=8); pop(E["drei"], 0.055, 500); a("schneeplatsch", E["sprung"] + 0.02, 0.120, d=0.5, seed=9); a("knirsch", E["sprung"] + 0.62, 0.095, d=0.22, seed=10); pop(E["nrw"], 0.060, 470)
    # 2 Hand wischt, Stift kratzt
    Z = SW.zeiten(E); [a("knirsch", Z[i], 0.070, p, d=Z[i + 1] - Z[i], seed=20 + i) for i, p in ((0, (-0.3, 0.3)), (2, (0.3, -0.3)), (4, (-0.3, 0.3)))]; pop(E["bis30"], 0.055, 440); a("knirsch", E["kringel"], 0.035, d=0.6, seed=26); pop(E["dahinter"], 0.05, 520)
    # 3 Säule fällt: absteigende Tropfen
    [a("tropfen", E["silvester"] + i * (E["kaelter"] + 0.1 - E["silvester"]) / 5, 0.030, (0, 0), f=1250 - 110 * i) for i in range(6)]; a("glanz", E["kaelter"] + 0.05, 0.022); pop(E["kaelter"], 0.055, 400)
    # 4 Berge, 5 Regen
    pop(E["nacht"], 0.045, 480); pop(E["wetterdienst"], 0.045, 440); pop(E["m300"], 0.055, 470); pop(E["m400"], 0.055, 530); a("glanz", E["schnee4"], 0.022)
    q = st["tal"]; a("regen", q["t0"] - 0.25, 0.034, (-0.2, 0.2), d=q["t1"] - q["t0"] + 0.5, seed=6, dicht=34); pop(E["regen"], 0.050, 410)
    # 6 Sturm, 7 Rakete, 8 Glätte
    q = st["windsack"]; a("wind", q["t0"] - 0.4, 0.085, (-0.5, 0.5), d=st["rakete"]["t1"] - q["t0"] + 0.7, seed=12); a("flattern", q["t0"] + 0.1, 0.030, (0.2, 0.5), d=q["t1"] - q["t0"], seed=13); pop(E["stuermisch"], 0.050, 450)
    [a("holz", E["kipp"] + d, g, (0.3, 0.3), f=f, d=0.06, dull=1.6, seed=30 + i) for i, (d, g, f) in enumerate(((0.10, 0.045, 1500), (0.38, 0.026, 1750)))]; pop(E["auf"], 0.055, 420); pop(E["vorsichtig"], 0.045, 440); a("glanz", E["glaette"], 0.028); pop(E["glaette"], 0.055, 500)
    # 9 Schnee steigt und fällt, 10 Gläser füllen sich
    [a("knirsch", E[k] + d, g, d=0.36, seed=40 + i) for i, (k, d, g) in enumerate((("d30", -0.25, 0.050), ("zentimeter", 0.45, 0.040), ("sichere", -0.15, 0.040), ("vorhersage", -0.15, 0.035)))]; pop(E["zentimeter"], 0.05, 540); pop(E["keine"], 0.065, 400); pop(E["vorhersage"], 0.045, 430)
    a("regen", E["so"] - 0.05, 0.016, (-0.2, 0.1), d=E["wettermodelle"] + 0.6 - E["so"], seed=50, dicht=60); pop(E["einzelne"] + 0.3, 0.05, 540); pop(E["wettermodelle"] + 0.3, 0.05, 440); pop(E["sauer13"], 0.045, 480); pop(E["samstag"], 0.055, 430); return S


def score_film(plan, E, baked):
    """Partitur der weißen Bühne: Geräusche stehen in der Regie-Liste (klang = [[Zeit, Art, Pegel, links/rechts, {…}], …]), dazu ein weicher Whoosh je Szenenwechsel"""
    S = []; st = plan["stations"]
    for i, s in enumerate(st[1:], 1): p = {"schwenk+": (-.6, .6), "schwenk-": (.6, -.6)}.get(s["enter"], (0, 0)); S.append(("whoosh", s["t0"] - .55, .065, p, dict(d=1.2, lo=420, hi=3600, peak=.5, seed=3 + i)))
    for t, k, g, *r in plan.get("klang") or []: p = r[0] if r else 0; x = dict(r[1]) if len(r) > 1 else {}; S.append((k, t, g, (p, p) if not isinstance(p, list) else tuple(p), x))
    return S
