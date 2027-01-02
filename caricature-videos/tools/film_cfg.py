"""Baut examples/NAME.json für Filme auf der weißen Bühne aus einer kurzen Regie-Liste (tools/regie_film_NAME.py) und den Wortzeiten.
Jedes Wort wird ein Ereignis: „kracht“ → E["kracht"], zweites Vorkommen E["kracht2"], Zahlen mit n davor (n2008).
Panda-Platz: brett = (x, y Füße, Größe) wie im Storyboard, gültig für die Kamera zur Zeit „ref“; auf = Boden (Standard) oder y-Ebene hinter dem Pult."""
import json, math, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/blender")]
import numpy as np  # noqa: E402
import storycam as sc  # noqa: E402
sc.NAH = .03


def worte(roh, ersatz=None, sagen=None):
    """Mitschrift säubern: getrennte Zahlen verbinden, Schreibweisen richtigstellen, Zahlen für die Mundbewegung ausschreiben"""
    L = []
    for w in roh:
        t = w["w"].strip()
        if L and re.match(r"^[.,]\d", t): L[-1]["w"] += t; L[-1]["e"] = w["e"]; continue
        if L and t in ("%", "%.", "%,"): L[-1]["w"] += " " + t; L[-1]["e"] = w["e"]; continue
        L.append(dict(w=t, s=round(w["s"], 3), e=round(w["e"], 3)))
    for w in L:
        w["w"] = (ersatz or {}).get(w["w"], w["w"]); k = re.sub(r"[.,!?:]+$", "", w["w"])
        if (sagen or {}).get(k): w["say"] = sagen[k]
    return L


def baue(name, titel, W, stationen, **k):
    nk = lambda s: re.sub(r"[^a-zäöüß0-9]", "", s.lower()); E, n, z = {}, 0, {}
    for w in W:
        q = nk(w["w"]) or "zeichen"; q = ("n" + q) if q[0].isdigit() else q; z[q] = z.get(q, 0) + 1; w["n"] = n; E[q + (str(z[q]) if z[q] > 1 else "")] = w["s"]; n += bool(re.search(r"[.!?]$", w["w"]))
    for a, b in k.pop("extra", {}).items(): E[a] = b(E) if callable(b) else b
    if "--zeiten" in sys.argv: print(" ".join(f"{a}@{b:.2f}" for a, b in sorted(E.items(), key=lambda q: q[1])))
    T = lambda x: x if not isinstance(x, str) else E[re.match(r"[^\W\d]\w*", x)[0]] + float(re.search(r"[+-][\d.]+$", x)[0] if re.search(r"[+-][\d.]+$", x) else 0); st = []
    for s in stationen:
        t0 = 0. if not st else round(T(s["ab"]), 3); q = {a: b for a, b in s.items() if a not in ("ab", "brett", "ref", "auf")}; q["cam"] = [[round(t0 + c[0] if not isinstance(c[0], str) else T(c[0]), 3), *c[1:]] for c in s["cam"]]; q["t0"] = t0; q["at"] = None if not st else 1; q.setdefault("enter", ""); q.setdefault("cap", [476, 1640, 800]); q["veil"] = 0; q["panda"] = s.get("panda")
        if s.get("brett"):
            px, py, gr = s["brett"]; c = sc.camera(dict(stations=[{**q, "enter": "", "t1": 1e9}], versatz=-1e3 * math.pi * 20), T(s["ref"]) if "ref" in s else q["cam"][-1][0]) if False else None
            tr = T(s["ref"]) if "ref" in s else q["cam"][-1][0]; a = np.array(q["cam"], float); c = [float(np.interp(tr, a[:, 0], a[:, j])) for j in range(1, 6)]; v = sc.basis(c[3], c[4]) @ np.array([(px - 540) / sc.F, -(py - 960) / sc.F, -1.0]); d = -c[2] / v[2] if s.get("auf") is None else (s["auf"] - c[1]) / v[1]; assert d > 0, s["room"]; P = np.array(c[:3]) + v * d; pm = gr * sc.UNITS * d / sc.F
            for _ in range(8): o, u = (sc.project(c, (P[0], P[1], P[2] + h)) for h in (pm, 0)); pm *= gr * sc.UNITS / (u[1] - o[1])                # schräger Blick: Größe im Bild stimmt genau
            q["panda"] = [round(float(x), 4) for x in P]; q["panda_m"] = round(float(pm), 4)
        st.append(q)
    for a, b in zip(st, st[1:]): a["t1"] = b["t0"]
    Z = lambda L: [[round(T(a), 3), *r] for a, *r in L]; cfg = dict(_doc=titel, name=name, words=f"examples/{name}_words.json", original=True, tail=0, score="film", fx_gain=1.9, ducken=.62, abstand=27, abstand_leise=10, weich=True, ruhig=True, licht="echt", hell=True, kopf=False, hinweis="Nachgestellte Animation", baked=[], safe=[1.0, 540, 960], events={}, ereignisse={a: round(b, 3) for a, b in E.items()}, stations=st, **{a: (Z(b) if a in ("stoss", "staub", "klang") and b else [b[0], b[1], Z(b[2])] if a == "zoom" else b) for a, b in k.items()})
    (ROOT / f"examples/{name}_words.json").write_text(json.dumps([{a: b for a, b in w.items() if a != "n"} for w in W], ensure_ascii=False)); (ROOT / f"examples/{name}.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1)); print(name, len(st), "Stationen", [(s["room"], s["t0"]) for s in st]); return E
