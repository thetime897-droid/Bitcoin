#!/usr/bin/env python3
"""Story-Short (Originalton + Orte aus blender/worlds2.py + Panda-Schauspieler): Zeiten, Kameraplan, Mund, Untertitel, Ton.

    python3 tools/prep_story.py examples/kipp.json [--ohne-ton]     → generated/<name>.json, public/<name>/audio.wav, public/<name>/plan.json
"""
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools", ROOT / "tools/blender"): sys.path.insert(0, str(p))
import storycam as sc  # noqa: E402
import storysfx  # noqa: E402
from prep_fox import chunks, nkey  # noqa: E402
from prep_quant import lufs  # noqa: E402
from toonfin import pandarig as rig  # noqa: E402
from toonfin.cine import SR, _load_ui, cine_whoosh, place  # noqa: E402

FPS = 30


def main():
    cfg = json.loads(Path(sys.argv[1]).read_text()); name = cfg["name"]; FPS = cfg.get("fps", 30); pub = ROOT / "remotion/public" / name; gen = ROOT / "remotion/src/generated"
    pub.mkdir(parents=True, exist_ok=True); gen.mkdir(parents=True, exist_ok=True)
    for a, b in (("fox", "fox"), ("actor", "actor"), ("quant", "quant")): shutil.copytree(ROOT / "assets" / a, ROOT / "remotion/public" / b, dirs_exist_ok=True)
    shutil.copy(ROOT / "toonfin/fonts/InterDisplay-ExtraBold.otf", ROOT / "remotion/public/fox/inter.otf"); shutil.copy(ROOT / "assets/puppet/rig.json", gen / "puppet.json"); shutil.copy(ROOT / "assets/actor/rig.json", gen / "actor.json")
    words = json.loads((ROOT / cfg["words"]).read_text()); n = 0
    for w in words:
        w["n"] = n; n += bool(re.search(r"[.!?]$", w["w"]))

    def at(ref):
        q, k = ref.split(":")
        for w in words:
            if w["n"] == int(q) and nkey(w["w"]).startswith(nkey(k)): return w["s"]
        raise SystemExit(f"Wort fehlt: {ref}")
    E = {**cfg.get("ereignisse", {}), **{k: round(at(r) + cfg.get("shift", {}).get(k, 0), 3) for k, r in cfg["events"].items()}}

    def T(x, t0=0.0):
        if not isinstance(x, str): return t0 + x
        m = re.fullmatch(r"([a-zA-Z_]\w*)([+-][\d.]+)?", x); return E[m[1]] + float(m[2] or 0)
    for k, r in cfg.get("derived", {}).items(): E[k] = round(T(r), 3)
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", cfg["voice"], "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    v2 = np.frombuffer(pcm, np.float32).reshape(-1, 2).astype(float); v = v2.mean(1); tail = cfg.get("tail", 0); nfr = int(math.ceil((len(v) / SR + tail) * FPS)) if tail else int(len(v) / SR * FPS); total = len(v) / SR + tail if tail else nfr / FPS        # ohne Nachlauf: Video endet mit dem Ton

    env = np.sqrt(np.convolve(v[:SR * 2] ** 2, np.ones(SR // 200) / (SR // 200), mode="same")); ein = int(np.argmax(env > env.max() * 0.03)) / SR
    print(f"Erstes Wort nach {ein * 1000:.0f} ms" + ("  ← ZU SPÄT: Stille vorn abschneiden (Regel: Ton startet sofort)" if ein > 0.03 else ""))
    st = []
    for s in cfg["stations"]:
        t0 = 0.0 if s["at"] is None else s["t0"] if "t0" in s else round(at(s["at"]) - s.get("lead", 0.1), 3)
        if st: st[-1]["t1"] = t0
        st.append({**s, "t0": t0, "cam": [[round(T(c[0], 0 if "t0" in s else t0), 3), *c[1:]] for c in s["cam"]], **({"fokus": [[round(T(c[0], t0), 3), *c[1:]] for c in s["fokus"]]} if "fokus" in s else {})})
    st[-1]["t1"] = round(total, 3); plan = dict(fps=FPS, frames=nfr, E=E, stations=st, weich=cfg.get("weich", False), versatz=cfg.get("versatz", 0), schatten=cfg.get("schatten"), licht=cfg.get("licht"), ruhig=cfg.get("ruhig", False), safe=cfg.get("safe"), bild_dauer=cfg.get("bild_dauer"), stoss=[[round(T(a), 3), b] for a, b in cfg.get("stoss", [])], schwung=cfg.get("schwung"), schlieren=cfg.get("schlieren"), staub=cfg.get("staub"), fahrt=[[round(T(a), 3), round(T(b), 3)] for a, b in cfg.get("fahrt", [])], klang=cfg.get("klang"), zoom=cfg.get("zoom") and [*cfg["zoom"][:2], [[round(T(a), 3), q, d] for a, q, d in cfg["zoom"][2]]]); sc.SAFE = cfg.get("safe") or sc.SAFE; sc.NAH = .03 if cfg.get("hell") else sc.NAH; (pub / "plan.json").write_text(json.dumps(plan))
    # Bild-Lage des Pandas (Fußpunkt, Maßstab, Tischkante) und der Zahlen-Anker je Bild
    ruhe = {**plan, "stations": [{**s, "enter": ""} for s in st]}
    def lage(c, s, t):
        x, y = s["panda"][:2]
        for a_, d_, x_, y_ in s.get("vor", []): u = sc.sm((t - T(a_)) / d_); x += (x_ - x) * u; y += (y_ - y) * u        # kommt nach vorn / geht zurück: echter Weg im Raum
        z = s["panda"][2] if len(s["panda"]) > 2 else 0; z += getattr(__import__(s["traegt"]["modul"]), s["traegt"]["weg"])(t, E) if s.get("traegt") else 0; a = sc.project(c, (x, y, z)); b = sc.project(c, (x, y, z + s.get("panda_m", sc.PANDA_M))); q = None
        if a and b: q = [round(a[0], 1), round(a[1], 1), round((a[1] - b[1]) / sc.UNITS, 4)]
        if q and s.get("vor"):                                                             # ganze Figur: Schuhe bleiben im Bild; ganz nah: Kinn bleibt über dem Untertitel
            g = 1850 + (1560 + 430 * q[2] - 1850) * sc.sm((q[2] - 0.88) / 0.25); h = -45 * math.log(math.exp(-(q[1] - g) / 45) + 1); u = sc.sm((s["t1"] - 0.1 - t) / 0.25) if s is not st[-1] and st[st.index(s) + 1]["enter"] in ("hoch", "tief") else 1
            q[1] = round(q[1] + (g + h - q[1]) * u, 1) if (q[1] - g) > -200 else q[1]
        if q and s.get("kante"): e = sc.project(c, (x, *s["kante"])); q.append(round(e[1], 1))
        return q
    def punkt(P, t):                                                                       # Anker: fester Punkt oder Griff eines Hebels {um, laenge, winkel, dreh: [[Grad, ab, Dauer]]}
        if not isinstance(P, dict): return P
        if "modul" in P: g = getattr(__import__(P["modul"]), P["weg"]); return g(t - T(P["ab"])) if "ab" in P else g(t, E)                                       # bewegter Gegenstand mit eigener Bahn (z. B. tank_blatt.griff)
        w = math.radians(P["winkel"] - sum(g * sc.sm((t - T(a)) / d) for g, a, d in P["dreh"])); x, y, z = P["um"]; return (x + P["laenge"] * math.sin(w), y, z + P["laenge"] * math.cos(w))
    FL = sorted([T(a), *r] for a, *r in cfg.get("fluss") or [])
    def fluss(t, s, q):
        """Panda bleibt durchgehend im Bild stehen, nur die Welt wechselt: fluss = [[ab, x, Oberkante Kopf, Größe, Dauer], …]; Stationen mit "tisch" nehmen ihren Platz im Raum (hinter dem Pult)"""
        P = np.array(FL[0][1:4], float)
        for a, x, k, g, d in FL[1:]: P += (np.array((x, k, g)) - P) * sc.sm((t - a) / d)
        F = np.array((P[0], P[1] + sc.UNITS * P[2], P[2])); i = st.index(s)
        for j in (i - 1, i, i + 1):                                                              # Tisch-Szene: weich hinein und heraus
            if 0 <= j < len(st) and st[j].get("tisch"):
                S = st[j]; e = (sc.sm((t - S["t0"] + .12) / .62) if j else 1) * (sc.sm((S["t1"] + .22 - t) / .52) if j < len(st) - 1 else 1)
                if e > 0: tt = min(max(t, S["t0"] + (.9 if j else 0)), S["t1"] - (.62 if j < len(st) - 1 else 0)); sc.SAFE = sc.view(plan, tt); L = lage(sc.camera(plan, tt, j), S, tt); sc.SAFE = sc.view(plan, t); F = F + (np.array(L[:3]) - F) * e
        return [round(float(F[0]), 1), round(float(F[1]), 1), round(float(F[2]), 4)]
    panda, anker = [], {k: [] for k in cfg.get("anker", {})}
    for f in range(nfr):
        t = f / FPS; sc.SAFE = sc.view(plan, t); c = sc.camera(plan, t); s = st[c[5]]; q = lage(c, s, t) if s["panda"] else None
        if cfg.get("fluss"): q = fluss(t, s, q)
        for i in range(1, len(st)):                                                             # "mit": Panda bleibt beim Ortswechsel vorn stehen, nur die Welt hinter ihm wechselt
            if st[i].get("mit") and st[i]["t0"] - 0.7 < t < st[i]["t0"] + 1.2:
                A, B = (lage(sc.camera(ruhe, t, k), st[k], t) for k in (i - 1, i)); u = sc.sm((t - st[i]["t0"] + 0.35) / 1.1); q = [round(a + (b - a) * u, 4) for a, b in zip(A, B)]
        panda.append(q)
        for k, P in cfg.get("anker", {}).items():
            if isinstance(P, dict) and "linie" in P:                                             # Punktfolge im Raum (z. B. Schneekante, hinter der der Panda steckt)
                if P["room"] == s["room"]: L = [sc.project(c, q) for q in json.loads((ROOT / P["linie"]).read_text())]; anker[k].append([[round(z, 1) for z in a] for a in L if a])
                else: anker[k].append(None)
                continue
            a = sc.project(c, punkt(P, f / FPS)); anker[k].append([round(z, 1) for z in a] if a else None)

    hop = SR / FPS; hw = max(hop, SR / 30); db = np.array([10 * math.log10(np.mean(v[int(i * hop):int(i * hop + hw)] ** 2) + 1e-12) if int((i + 1) * hop) < len(v) else -90 for i in range(nfr)])
    lev = np.convolve(np.clip((db - (np.percentile(db, 97) - 30)) / 24, 0, 1), np.ones(round(FPS / 10)) / round(FPS / 10), mode="same")
    say = lambda s: s.replace("13,4", "dreizehnkommavier").replace("2008", "zweitausendacht").replace("AAA", "Tripl Ä").replace("USA", "UESA").replace("US-", "UES").replace("KI", "Kai").replace("MSCI", "Emessi Ai") if s != "9" else "neun"
    vis, opn = rig.lipsync([dict(w=w.get("say") or say(w["w"]), s=w["s"], e=w["e"]) for w in words], lev, FPS); base = {"X": 0, "MBP": 0, "FV": 1, "A": 3, "E": 2, "I": 1, "O": 4, "U": 4}; mouth = []
    for a, o in zip(vis, opn):
        m = base.get(a, 1); m = 2 if m == 3 and o < 0.86 else m; mouth.append(1 if m in (2, 4) and o < 0.5 else m)
    for i in range(0, nfr - 1, 2):
        mouth[i + 1] = mouth[i]
        if i >= 2 and mouth[i - 1] == 0 and mouth[i] == 3: mouth[i] = mouth[i + 1] = 2
    sm = np.convolve(np.clip((lev - 0.45) / 0.55, 0, 1), np.hanning(round(.3 * FPS)) / np.hanning(round(.3 * FPS)).sum(), mode="same")
    mund = None
    if cfg.get("mund"): import mundsync; mund = [[round(float(a), 3), round(float(b), 3)] for a, b in mundsync.kurve(cfg["voice"], words, FPS, nfr)[0]]                      # Lippen folgen der echten Aufnahme, Laut für Laut
    caps = [dict(s=c[0]["s"], e=c[-1]["e"], w=" ".join(re.sub(r"[.,!?:;]+$", "", x["w"]) for x in c).upper()) for c in chunks(words, maxc=cfg.get("cap_zeichen", 20), maxn=cfg.get("cap_worte", 3))]
    for a, b in zip(caps, caps[1:] + [dict(s=1e9)]): a["x"] = round(min(b["s"] - 0.04, a["e"] + 0.45, (cfg.get("cap_bis") or {}).get(a["w"], 1e9)), 3); a["s"] = max(a["s"], (cfg.get("cap_ab") or {}).get(a["w"], 0))
    blinks, t = [], 1.7
    while t < total - 0.4: blinks.append(round(t, 2)); t += 2.3 + 1.5 * ((len(blinks) * 7919) % 10) / 10
    out = dict(fps=FPS, frames=nfr, date=cfg["date"], hinweis=cfg.get("hinweis"), safe=cfg.get("safe"), hell=cfg.get("hell"), licht=cfg.get("licht"), boden=cfg.get("boden"), fluss=[[round(a, 3), *r] for a, *r in FL] or None, kopf=cfg.get("kopf"), E=E, words=[[w["n"], w["w"], round(w["s"], 3), round(w["e"], 3)] for w in words], st=[dict(room=s["room"], t0=s["t0"], t1=s["t1"], enter=s["enter"], cap=s["cap"], capx=s.get("capx"), caps=[[round(T(q[0]), 3), 99 if q[1] == 99 else round(T(q[1]), 3), *q[2:]] for q in s.get("caps", [])], veil=s.get("veil", 1), vorn=bool(s.get("vorn")), tisch=bool(s.get("tisch")), panda=bool(s["panda"] or cfg.get("fluss"))) for s in st],
               panda=panda, anker=anker, mouth=mouth, mund=mund, lev=[round(float(x), 3) for x in sm], blinks=blinks, caps=caps)
    (gen / f"{name}.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(f"{total:.2f} s, {nfr} Bilder", [(s["room"], s["t0"]) for s in st])
    if "--ohne-ton" in sys.argv: return

    # Ton: Originalspur (nur Pegel) + eigene Effekte; Pops weichen den schon enthaltenen aus
    # "original": Stimme 1:1, kein Pegel, kein Limiter
    N = int(total * SR); mix = np.zeros((N, 2)); fx = np.zeros((N, 2)); orig = cfg.get("original"); stumm = cfg.get("stumm"); lv = -15 if stumm else lufs(cfg["voice"]); gv = 1.0 if orig else 10 ** ((cfg["voice_lufs"] - lv) / 20); mix[:len(v2)] += v2[:N] * (0 if stumm else gv)        # stumm: Aufnahme fehlt noch, nur Effekte

    def put(x, tt, g, p0=0.0, p1=None):
        s_ = place(x, p0, p1); i = int(max(0, tt) * SR); s_ = s_[:max(0, N - i)] * g; fx[i:i + len(s_)] += s_ * cfg.get("fx_gain", 2.0) * (10 ** ((lv + 15) / 20) if orig else 1)
    log = []
    for kind, tt, g, pan, x in getattr(storysfx, f"score_{cfg['score']}" if cfg.get("score") else "score")(plan, E, cfg.get("baked", [])):
        if kind == "whoosh": put(cine_whoosh(x["d"], seed=x["seed"], lo=x["lo"], hi=x["hi"], peak=x["peak"]), tt, g, *pan)
        elif kind.startswith("ui:"): put(_load_ui(kind[3:]), tt, g, *pan)
        else: put(storysfx.make(kind, **x), tt, g, *pan)
        log.append((round(tt, 2), kind))
    if cfg.get("ducken"):                                                                      # Effekte sind nur Begleitung: solange gesprochen wird, gehen sie weich zurück (die Stimme bleibt unberührt)
        h = SR // 100; e = np.sqrt(np.add.reduceat(np.r_[v, np.zeros(max(0, N - len(v)))][:N] ** 2, np.arange(0, N, h)) / h); e = np.clip(e / (np.percentile(e, 90) * .5 + 1e-9), 0, 1); d = [0.0]
        for q in e: d.append(d[-1] + (q - d[-1]) * (.45 if q > d[-1] else .07))
        fx *= (1 - cfg["ducken"] * np.interp(np.arange(N), np.arange(len(e)) * h, d[1:]))[:, None]
    if cfg.get("abstand"):                                                                     # feste Grenze: Effekte bleiben unter jedem Wort so viele dB leiser als die Stimme, leise Wortenden und kurze Pausen eingeschlossen
        h = SR // 100; I = np.arange(0, N, h); w = lambda q: np.sqrt(np.convolve(np.add.reduceat(q ** 2, I) / h, np.ones(9) / 9, "same")); ev = w(np.r_[v, np.zeros(max(0, N - len(v)))][:N]); ef = np.max([w(fx[:, k]) for k in (0, 1)], 0); mi = np.sqrt((ev[ev > ev.max() * .1] ** 2).mean()); zi = np.maximum(np.minimum(ev, mi) * 10 ** (-cfg["abstand"] / 20), mi * 10 ** (-(cfg["abstand"] + cfg.get("abstand_leise", 4)) / 20)); q = np.minimum(1, zi / (ef + 1e-9)); q = np.min([np.roll(q, k) for k in range(-4, 5)], 0); q = np.convolve(np.pad(q, 4, "edge"), np.ones(9) / 9, "valid"); fx *= np.interp(np.arange(N), I, q)[:, None]
    aus = fx if orig else mix; mix += 0 if orig else fx; aus[-int(0.3 * SR):] *= np.linspace(1, 0, int(0.3 * SR))[:, None]; mix += fx if orig else 0        # Originalstimme nie ausblenden, nur Effekte
    import soundfile as sf
    tmp = pub / "mix_raw.wav"; sf.write(tmp, mix, SR, subtype="FLOAT"); g = 0.0 if orig else cfg["mix_lufs"] - lufs(tmp); print(f"Spitze vor dem Schreiben {np.abs(mix).max():.3f}")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tmp), *([] if orig else ["-af", f"volume={g:.2f}dB,alimiter=limit=0.84:attack=1:release=40:level=disabled"]), "-c:a", "pcm_s16le", str(pub / "audio.wav")], check=True); tmp.unlink()
    sf.write(pub.parent / f"{name}_fx.wav", fx * 10 ** (g / 20), SR); r = lambda z: 20 * math.log10(np.sqrt((z ** 2).mean()) + 1e-9)
    print(f"Mix {lufs(pub / 'audio.wav'):.1f} LUFS, Effekte {r(fx) - r(mix):.1f} dB zur Mischung, {len(log)} Effekte")


if __name__ == "__main__":
    main()
