"""Setzt die gerechneten Film-Bilder (tools/blender/film.py) zum lückenlosen Hintergrund zusammen: Zwischenbilder aus der Tiefe, weiche Mischung am Szenenwechsel, kleine Zooms, dazu die Ebene vor dem Panda.
    python3 tools/film_komp.py NAME [--quelle ORDNER] [--ziel ORDNER] [--at sek,sek] [--teil k/n]     → f_0000.jpg … und v_0000.png (nur wo etwas vor dem Panda steht)"""
import json, sys
from pathlib import Path
import cv2
import numpy as np
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "tools/blender"))
import storycam as sc  # noqa: E402
cv2.setNumThreads(1); W, H, FPS = 1080, 1920, 30


DIS = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)


def main():
    global FPS; a = sys.argv; opt = lambda n, d: a[a.index(n) + 1] if n in a else d; name = a[1]; pub = ROOT / f"remotion/public/{name}"; plan = json.loads((pub / "plan.json").read_text()); FPS = plan["fps"]; G = json.loads((ROOT / f"remotion/src/generated/{name}.json").read_text()); Q = Path(opt("--quelle", f"/tmp/claude-0/film/{name}")); Z = Path(opt("--ziel", str(pub / "bg"))); Z.mkdir(parents=True, exist_ok=True); st = plan["stations"]; bw = plan.get("mischung", .16); cache = {}
    da = {s["room"]: sorted(int(p.stem[2:]) for p in (Q / s["room"]).glob("f_*.jpg")) for s in st}; meta = {s["room"]: json.loads((Q / s["room"] / "meta.json").read_text()) for s in st if (Q / s["room"] / "meta.json").exists()}
    def lade(n, f):
        k = (n, f)
        if k not in cache:
            if len(cache) > 6: cache.pop(next(iter(cache)))
            cache[k] = cv2.imread(str(Q / n / f"f_{f:04d}.jpg")), np.load(Q / n / f"f_{f:04d}.npy").astype("f4")
        return cache[k]
    def versatz(d, ca, cb):
        """wohin wandert jeder Bildpunkt von Kamera a zu Kamera b (in Pixeln des kleinen Bildes)"""
        h, w = d.shape; F = sc.F * h / H; y, x = np.mgrid[0:h, 0:w].astype("f4"); vx, vy = (x + .5 - w / 2) / F, -(y + .5 - h / 2) / F; Ra, Rb = sc.basis(*ca[3:5]), sc.basis(*cb[3:5]); M = Rb.T @ Ra; o = Rb.T @ (np.array(ca[:3]) - np.array(cb[:3])); P = [M[i, 0] * vx * d + M[i, 1] * vy * d - M[i, 2] * d + o[i] for i in range(3)]; z = np.maximum(-P[2], 1e-3); return (F * P[0] / z + w / 2 - .5 - x).astype("f4"), (-F * P[1] / z + h / 2 - .5 - y).astype("f4")
    def szene(i, f):
        """Bild und Tiefe der Szene i zum Bild f; nebel = (Anfang, Ende): in der Ferne verschwindet alles im Weiß"""
        b, d = szene_(i, f); q = st[i].get("nebel")
        if q: k = np.clip((d - q[0]) / (q[1] - q[0]), 0, 1); k = cv2.GaussianBlur((k * k * (3 - 2 * k)).astype("f4"), (0, 0), .8)[..., None]; b = np.clip(b * (1 - k) + np.array((253, 252, 251), "f4") * k, 0, 255).astype("u1")
        return b, d
    def szene_(i, f):
        n = st[i]["room"]; L = da[n]; f = min(max(f, L[0]), L[-1])
        if f in L: return lade(n, f)
        v = max(q for q in L if q < f); z = min(q for q in L if q > f); c = sc.camera(plan, f / FPS, i)[:5]; R = []
        for g in (v, z):
            b, d = lade(n, g); dx, dy = versatz(d, sc.camera(plan, g / FPS, i)[:5], c); h, w = d.shape; y, x = np.mgrid[0:h, 0:w].astype("f4"); u, q = x - dx, y - dy
            for _ in range(3): u, q = x - cv2.remap(dx, u, q, 1, borderMode=1), y - cv2.remap(dy, u, q, 1, borderMode=1)
            R.append((cv2.remap(b, u, q, cv2.INTER_CUBIC, borderMode=1), cv2.remap(d, u, q, 0, borderMode=1)))
        k = (f - v) / (z - v); A, B_ = R[0][0], R[1][0]
        if cv2.blur(cv2.absdiff(A, B_).max(2), (5, 5)).max() > 9:                       # bewegte Teile: Bildfluss zwischen beiden Nachbarn, damit nichts doppelt steht
            ga, gb = (cv2.cvtColor(q, cv2.COLOR_BGR2GRAY) for q in (A, B_)); h, w = ga.shape; y, x = np.mgrid[0:h, 0:w].astype("f4"); vor, rueck = DIS.calc(ga, gb, None), DIS.calc(gb, ga, None); u = -k * (1 - k) * vor + k * k * rueck; q = -((1 - k) * k) * rueck + (1 - k) ** 2 * vor; A = cv2.remap(A, x + u[..., 0], y + u[..., 1], cv2.INTER_CUBIC, borderMode=1); B_ = cv2.remap(B_, x + q[..., 0], y + q[..., 1], cv2.INTER_CUBIC, borderMode=1); d0 = cv2.remap(R[0][1], x + u[..., 0], y + u[..., 1], 0, borderMode=1); d1 = cv2.remap(R[1][1], x + q[..., 0], y + q[..., 1], 0, borderMode=1); return cv2.addWeighted(A, 1 - k, B_, k, 0), d0 if k < .5 else d1
        return cv2.addWeighted(R[0][0], 1 - k, R[1][0], k, 0), R[0][1] if k < .5 else R[1][1]
    def ganz(b): b = cv2.resize(b, (W, H), interpolation=cv2.INTER_CUBIC); return np.clip(b.astype("f4") * 1.45 - cv2.GaussianBlur(b, (0, 0), 1.5).astype("f4") * .45, 0, 255)
    if "--liste" in a: (Z / "vorn.json").write_text(json.dumps(sorted(int(p.stem[2:]) for p in Z.glob("v_*.png")))); return
    F = range(plan["frames"]) if "--at" not in a else [int(float(x) * FPS) for x in opt("--at", "").split(",")]
    if "--teil" in a: k, n = map(int, opt("--teil", "").split("/")); m = -(-len(F) // n); F = F[k * m:(k + 1) * m]
    for f in F:
        t = f / FPS; i = sc.index(plan, t); b, d = szene(i, f); im = ganz(b); s = st[i]
        for j, u in ((i - 1, .5 + (t - s["t0"]) / (2 * bw)), (i + 1, .5 + (s["t1"] - t) / (2 * bw))):
            if 0 <= j < len(st) and u < 1 and da[st[j]["room"]]: im = im * sc.sm(u) + ganz(szene(j, f)[0]) * (1 - sc.sm(u))
        k, cx, cy = sc.view(plan, t); M = np.float32([[k, 0, cx - k * W / 2], [0, k, cy - k * H / 2]]); zoom = abs(k - 1) > 1e-4 or abs(cx - W / 2) > .1 or abs(cy - H / 2) > .1
        if zoom:
            y1 = int(np.ceil(k * H + M[1, 2])) - 2; u_ = max(0, int(-M[1, 2] / k)); im = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT if (s.get("rand") and t >= s["rand"]) else cv2.BORDER_REPLICATE)
            if k < .8: im = np.clip(im * 1.25 - cv2.GaussianBlur(im, (0, 0), 1.2) * .25, 0, 255)
            x0, x1, y0 = M[0, 2], M[0, 2] + k * W, M[1, 2]; X, Y_ = np.arange(W, dtype="f4"), np.arange(H, dtype="f4")    # außerhalb des gerechneten Bildes: leere Bühne (Farbe je Zeile aus den hellen Bildteilen), nie gezogene Streifen
            a0, a1, b0, b1 = int(max(0, x0 + 4)), int(min(W, x1 - 4)), int(max(0, y0 + 4)), int(min(H, y1 - 2)); pr = cv2.dilate(np.percentile(im[b0:b1, a0:a1:6], 94, axis=1).astype("f4"), np.ones((241, 1), "u1")); pr = np.concatenate([np.repeat(pr[:1], b0, 0), pr, np.repeat(pr[-30:].max(0, keepdims=True), H - b1, 0)])[:, None]; pr = cv2.GaussianBlur(pr, (1, 401), 90, borderType=cv2.BORDER_REPLICATE).reshape(H, 1, 3); pr = np.maximum(pr, pr.max(2, keepdims=True) - 5)                    # leere Bühne bleibt weiß, auch wenn vorn etwas Buntes leuchtet
            aus = np.maximum((np.maximum(x0 + 18 - X, X - x1 + 18)[None] if k < 1 and not (s.get("rand") and t >= s["rand"]) else np.full((1, W), -1e3)) / 18, np.maximum((y0 + 18 - Y_) / 18 if y0 > 0 else -1., (Y_ - y1 + 170) / 170 if y1 < H else -1.)[:, None] if y0 > 0 or y1 < H else np.full((H, 1), -1.)); g = sc.sm_(np.clip(aus, 0, 1))[..., None].astype("f4"); r_ = im - pr; w_ = np.exp(-(np.abs(r_).max(2, keepdims=True) / 11) ** 2)              # leerer Boden geht breit in die Bühne über, Gegenstände bleiben bis kurz vor den Rand stehen
            if k < 1 and not (s.get("rand") and t >= s["rand"]): br = sc.sm_(np.clip(np.maximum(x0 + 230 - X, X - x1 + 230) / 230, 0, 1))[None, :, None]; g = np.maximum(g, br * w_).astype("f4")
            im = im * (1 - g) + pr * g
        cv2.imwrite(str(Z / f"f_{f:04d}.jpg"), np.clip(im, 0, 255).astype("u1"), [cv2.IMWRITE_JPEG_QUALITY, 93]); p = G["panda"][f]; v = Z / f"v_{f:04d}.png"; v.unlink(missing_ok=True)
        if s.get("vorn") and p:
            h, w = d.shape; c = sc.camera(plan, t, i)[:5]; R = sc.basis(*c[3:5]); y, x = np.mgrid[0:h, 0:w].astype("f4"); FF = sc.F * h / H; vx, vy = (x + .5 - w / 2) / FF, -(y + .5 - h / 2) / FF; Y = c[1] + d * (R[1, 0] * vx + R[1, 1] * vy - R[1, 2]); Zz = c[2] + d * (R[2, 0] * vx + R[2, 1] * vy - R[2, 2]); g = s["panda"][1] - .012 * s.get("mass", .1) / .1; m = (Y < g) & (d < 50)
            if meta[s["room"]].get("pult") is None:                                    # Boden zählt nie als „davor“; bei schneller Kamera ist die Tiefe über die Belichtung gemittelt, also mehr Spielraum
                ZZ = [(lambda q, S: q[2] + d * (S[2, 0] * vx + S[2, 1] * vy - S[2, 2]))(q, sc.basis(*q[3:5])) for q in (sc.camera(plan, t + e_, i)[:5] for e_ in (-.5 / 30, .5 / 30))]; m &= Zz > .0025 + .6 * np.abs(ZZ[1] - ZZ[0])
            elif t < s["t0"] + s.get("vorn_ab", 0): ky = sc.project(c, (0, meta[s["room"]]["pult"], 0)); m &= (y + .5) * H / h > (ky[1] - 4 if ky else 0)          # solange noch etwas auf den Tisch fällt, bleibt der Panda davor zu sehen
            if meta[s["room"]].get("pult") is not None and sc.speed(plan, t) > 5:       # schnelle Kamera: Tiefe an der Tischkante ist verwischt → Kante als gerade Linie nehmen, sonst franst der Panda dort aus
                K = [sc.project(c, (u, meta[s["room"]]["pult"], 0)) for u in (-.25, .25)]
                if all(K): li = (K[0][1] + (K[1][1] - K[0][1]) * ((x + .5) * W / w - K[0][0]) / (K[1][0] - K[0][0])) * h / H; un = y + .5 - li; m = np.where(np.abs(un) < 11, un > -1, m)
            if s.get("hubtisch"):                                                         # Tisch, der aus dem Boden hochfährt: [Wort, Versatz, Dauer, Weg, y, z, x links] → Hinterkante als gerade Linie, der Panda verschwindet sauber dahinter
                w_0, v0, d0, weg, ky, kz, kx = s["hubtisch"]; hz = lambda q: kz - weg * (1 - sc.sm((q - plan["E"][w_0] - v0) / d0)); K = [sc.project(c, (u, ky, hz(t))) for u in (kx, kx + .5)]; ta = next(q / 240 for q in range(int((plan["E"][w_0] + v0) * 240), 10 ** 6) if hz(q / 240) > .002)
                if t >= ta and all(K):
                    px, py = (x + .5) * W / w, (y + .5) * H / h; kt = K[0][1] + (K[1][1] - K[0][1]) * (px - K[0][0]) / (K[1][0] - K[0][0]); auf = 1 - sc.sm((t - ta + 1 / FPS) / .13)          # Füße zuerst: die Kante wandert in acht Bildern von den Schuhen zur Tischkante
                    kt = kt + np.maximum(0, (p[1] - (M[1, 2] if zoom else 0)) / (k if zoom else 1) + 24 - kt) * auf; m = (px > K[0][0]) & ((m & (py < kt - 16) & (t > ta + .1)) | (py > kt))
                else: m = np.zeros_like(m)                                              # vorher steht der Panda vor allem
            m = cv2.GaussianBlur(cv2.medianBlur(m.astype("u1") * 255, 7).astype("f4") / 255, (0, 0), 1.0 + min(1.6, sc.speed(plan, t) / 25 if s.get("hubtisch") else 0)); al = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR); al = np.clip((al - .22) / .6, 0, 1)
            if zoom: al = cv2.warpAffine(al, M, (W, H))
            r = p[2]; x0, x1, y0, y1 = (int(np.clip(q, 0, g_)) for q, g_ in ((p[0] - 520 * r, W), (p[0] + 520 * r, W), (p[1] - 1000 * r, H), (p[1] + 90 * r, H))); e = np.zeros_like(al); e[y0:y1, x0:x1] = al[y0:y1, x0:x1]
            if e.max() > .05: cv2.imwrite(str(v), np.dstack([np.where(e[..., None] > 0, np.clip(im, 0, 255), 0), e * 255]).astype("u1"), [cv2.IMWRITE_PNG_COMPRESSION, 2])
    if "--teil" not in a: (Z / "vorn.json").write_text(json.dumps(sorted(int(p.stem[2:]) for p in Z.glob("v_*.png"))))


if __name__ == "__main__": main()
