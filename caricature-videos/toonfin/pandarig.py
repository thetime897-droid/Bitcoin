"""Gesichts-Rig für die Panda-Posen: Mundformen je Laut (Viseme), Zähne, Blickrichtung, Augenbrauen, Lider.

Baut auf `pandaface` auf (gezeichneter Mund wird wegretuschiert, Augen automatisch erkannt) und erzeugt pro Frame
ein Gesicht aus wenigen Parametern:

    face(pose, viseme, look=(dx, dy), brow=b, lid=k)

viseme  – X (Ruhe, Lächeln), MBP (Lippen zu), FV (Oberzähne auf Unterlippe), A, E, I, O, U, C (Konsonant), WIDE (Freude)
look    – Pupillen-Verschiebung in Augen-Breiten (−0,25 … 0,25), z. B. nach rechts oben zur Karte
brow    – +1 = Brauen hoch (Staunen, Betonung), −1 = zusammengezogen (Skepsis, Warnung)
lid     – 0 offen … 1 zu (Blinzeln), 0,3 = leicht zugekniffen (Lächeln/skeptisch)
"""
import math
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

from . import pandaface as pf

HERE = Path(__file__).parent
INK = (26, 22, 26, 255)
LIP_IN = (98, 24, 34, 255)
TONGUE = (236, 102, 86, 255)
TEETH = (250, 248, 244, 255)

# Mundform: Breite (rel.), Tiefe (rel.), Rundung 0..1, Oberzähne 0..1, Unterzähne 0..1, Lächeln (Mundwinkel)
VIS = {
    "X":    (0.90, 0.00, 0.0, 0.0, 0.0, 1.00),
    "MBP":  (0.70, 0.00, 0.0, 0.0, 0.0, 0.15),
    "FV":   (0.78, 0.16, 0.1, 1.0, 0.0, 0.35),
    "C":    (0.80, 0.22, 0.1, 0.8, 0.5, 0.45),
    "E":    (0.92, 0.36, 0.0, 0.9, 0.4, 0.55),
    "I":    (0.98, 0.26, 0.0, 1.0, 0.7, 0.70),
    "A":    (0.84, 0.70, 0.15, 0.7, 0.0, 0.40),
    "O":    (0.56, 0.58, 0.85, 0.3, 0.0, 0.10),
    "U":    (0.44, 0.38, 1.00, 0.0, 0.0, 0.05),
    "WIDE": (1.02, 0.50, 0.0, 1.0, 0.5, 1.10),
}


def _mouth(size, x, y, w, nose, v, open_k=1.0, S=4):
    wid, dep, rnd, tt, bt, smile = VIS[v]
    dep *= open_k
    lay = Image.new("RGBA", (size[0] * S, size[1] * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    lw = max(3.0, w / 13)
    ow = w * wid
    sag = w * 0.15 * smile
    top_rise = w * 0.10 * rnd                   # runde Münder: Oberlippe wölbt sich nach oben

    def top(u):
        return y - sag + sag * (1 - (2 * u - 1) ** 2) - top_rise * math.sin(math.pi * u)

    P = [((x - ow / 2 + ow * i / 20) * S, top(i / 20) * S) for i in range(21)]
    if dep > 0.02:
        depth = w * (0.10 + 0.70 * dep)
        B = []
        for i in range(1, 30):
            ang = math.pi * i / 30
            # rund: fast Ellipse; breit: flacher Boden
            sx = math.cos(ang)
            sy = math.sin(ang) ** (0.9 if rnd > 0.5 else 0.7)
            B.append(((x + ow / 2 * sx) * S, (y - sag * 0.25 + depth * sy) * S))
        poly = P + B
        mask = Image.new("L", lay.size, 0)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        d.polygon(poly, fill=LIP_IN)
        inner = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        di = ImageDraw.Draw(inner)
        if dep > 0.25:                          # Zunge
            di.ellipse([(x - ow * 0.30) * S, (y + depth * 0.55) * S, (x + ow * 0.30) * S, (y + depth * 1.35) * S],
                       fill=TONGUE)
        if tt > 0:                              # Oberzähne
            th = w * 0.085 * (0.6 + 0.4 * tt)
            di.rounded_rectangle([(x - ow * 0.36) * S, (top(0.5) - th) * S, (x + ow * 0.36) * S, (top(0.5) + th) * S],
                                 radius=int(th * S * 0.5), fill=TEETH)
        if bt > 0 and dep > 0.18:               # Unterzähne
            th = w * 0.06 * bt
            yb = y - sag * 0.25 + depth * 0.98
            di.rounded_rectangle([(x - ow * 0.26) * S, (yb - th * 1.6) * S, (x + ow * 0.26) * S, (yb + th * 0.4) * S],
                                 radius=int(th * S * 0.6), fill=TEETH)
        inner.putalpha(Image.fromarray(np.minimum(np.asarray(inner.getchannel("A")), np.asarray(mask))))
        lay.alpha_composite(inner)
        d = ImageDraw.Draw(lay)
        d.line(poly + [poly[0]], fill=INK, width=int(lw * S), joint="curve")
    else:
        if v == "MBP":                          # Lippen gepresst: gerade, etwas dicker
            d.line(P, fill=INK, width=int(lw * 1.25 * S), joint="curve")
        else:
            d.line(P, fill=INK, width=int(lw * S), joint="curve")
        r = lw * S / 2
        for qx, qy in (P[0], P[-1]):
            d.ellipse([qx - r, qy - r, qx + r, qy + r], fill=INK)
    if v == "FV":                               # Oberzähne auf der Unterlippe sichtbar
        th = w * 0.07
        d.rounded_rectangle([(x - ow * 0.26) * S, (top(0.5) - th * 0.2) * S, (x + ow * 0.26) * S, (top(0.5) + th * 1.3) * S],
                            radius=int(th * S * 0.5), fill=TEETH, outline=INK, width=int(lw * 0.5 * S))
    px, ny = nose
    if top(0.5) - ny > lw:
        d.line([(px * S, (ny - 1) * S), (px * S, top(0.5) * S)], fill=INK, width=int(lw * S))
    return lay.resize(size, Image.LANCZOS)


@lru_cache(maxsize=None)
def eyes(pose):
    """Pro Auge: (Augen-Ellipse, Iris-Maske, Augenweiß-Farbe, bbox). Augapfel = Ellipse um das erkannte Weiß."""
    im = np.asarray(Image.open(HERE / "panda" / f"{pose}.png").convert("RGBA"))
    out = []
    H, W = im.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    for wm in pf.eye_regions(pose):
        ys, xs = np.nonzero(wm)
        y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
        cy, cx, ry, rx = (y0 + y1) / 2, (x0 + x1) / 2, (y1 - y0) / 2, (x1 - x0) / 2
        area = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 0.97
        iris = area & ~ndimage.binary_dilation(wm, iterations=1)
        white = np.median(im[wm][:, :3], axis=0)
        out.append((area, iris, white, (y0, y1, x0, x1)))
    return out


@lru_cache(maxsize=None)
def brows(pose):
    """Augenbrauen = dunkle, eigenständige Bögen über den Augen (nicht der Brillenrahmen)."""
    im = np.asarray(Image.open(HERE / "panda" / f"{pose}.png").convert("RGBA"))
    ink = (im[..., :3].max(2) < 70) & (im[..., 3] > 200)
    ev = eyes(pose)
    if not ev:
        return []
    lab, _ = ndimage.label(ink)
    res = []
    for area, _, _, (y0, y1, x0, x1) in ev:
        eh, ew = y1 - y0, x1 - x0
        cand = {}
        ys0, ys1 = int(y0 - 2.6 * eh), int(y0 - 0.35 * eh)
        xs0, xs1 = int(x0 - 0.5 * ew), int(x1 + 0.5 * ew)
        for i in np.unique(lab[max(0, ys0):ys1, max(0, xs0):xs1]):
            if i == 0:
                continue
            m = lab == i
            yy, xx = np.nonzero(m)
            hh, ww = yy.max() - yy.min(), xx.max() - xx.min()
            if yy.max() > y0 - 0.2 * eh or ww > 2.2 * ew or hh > 1.2 * eh or m.sum() < 0.08 * eh * ew:
                continue                          # Brillenrahmen/Ohren/Haare raus
            cand[i] = m.sum()
        if cand:
            i = max(cand, key=cand.get)
            res.append(lab == i)
    return res if len(res) == 2 else []


@lru_cache(maxsize=None)
def base(pose):
    """Pose ohne Mund und ohne Augenbrauen (Brauen werden pro Frame neu gesetzt)."""
    im, nose = pf.clean_face(pose)
    a = np.asarray(im).copy()
    bm = brows(pose)
    if bm:
        m = ndimage.binary_dilation(bm[0] | bm[1], iterations=3)
        a[..., :3] = cv2.inpaint(np.ascontiguousarray(a[..., :3][..., ::-1]), m.astype(np.uint8) * 255, 6,
                                 cv2.INPAINT_TELEA)[..., ::-1]
    return Image.fromarray(a, "RGBA"), nose


@lru_cache(maxsize=4096)
def face(pose, viseme="X", look=(0, 0), brow=0, lid=0.0, open_k=10):
    """Fertiges Posen-Bild (native Größe). Alle Parameter quantisiert, damit der Cache greift."""
    im, nose = base(pose)
    a = np.asarray(im).copy()
    src = np.asarray(Image.open(HERE / "panda" / f"{pose}.png").convert("RGBA"))
    # Augenbrauen: weiches Sprite (Alpha aus der Helligkeit) verschoben und leicht gedreht
    out = Image.fromarray(a, "RGBA")
    ev = eyes(pose)
    mid = np.mean([(e[3][2] + e[3][3]) / 2 for e in ev]) if ev else 0
    for bm in brows(pose):
        ys, xs = np.nonzero(bm)
        eh = ev[0][3][1] - ev[0][3][0]
        pad = 6
        bx0, by0, bx1, by1 = xs.min() - pad, ys.min() - pad, xs.max() + pad, ys.max() + pad
        reg = src[by0:by1, bx0:bx1].astype(float)
        m = ndimage.binary_dilation(bm, iterations=3)[by0:by1, bx0:bx1]
        lum = reg[..., :3].mean(2)
        alpha = np.clip((225 - lum) / 150, 0, 1) * m * (reg[..., 3] / 255)
        spr = np.dstack([reg[..., :3], alpha * 255]).astype(np.uint8)
        sp = Image.fromarray(spr, "RGBA")
        inward = 1 if xs.mean() < mid else -1
        ang = (-brow * 9 * inward) if brow < 0 else (brow * 3 * inward)
        lift = brow * 0.17 * eh if brow > 0 else brow * 0.06 * eh
        sp = sp.rotate(ang, resample=Image.BICUBIC, expand=True)
        cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2 - lift
        out.alpha_composite(sp, (int(round(cx - sp.width / 2)), int(round(cy - sp.height / 2))))
    a = np.asarray(out).copy()
    # Blick: Iris innerhalb der Augenfläche verschieben
    for area, iris, white, (y0, y1, x0, x1) in eyes(pose):
        if look == (0, 0):
            continue
        dx, dy = int(round(look[0] * (x1 - x0))), int(round(look[1] * (y1 - y0)))
        a[ndimage.binary_erosion(area, iterations=1), :3] = white
        ys, xs = np.nonzero(iris)
        ny, nx = ys + dy, xs + dx
        ok = (ny >= 0) & (ny < a.shape[0]) & (nx >= 0) & (nx < a.shape[1])
        tgt = np.zeros_like(iris); tgt[ny[ok], nx[ok]] = True
        keep = tgt & ndimage.binary_erosion(area, iterations=1)
        vals = np.zeros_like(a); vals[ny[ok], nx[ok]] = src[ys[ok], xs[ok]]
        a[keep] = vals[keep]
    out = Image.fromarray(a, "RGBA")
    if lid > 0.02:
        out = pf.blink(out, pose, lid)
    x, y, w = pf.MOUTH[pose]
    w = w * 1.12                                   # etwas größer als die gezeichneten Münder → besser lesbar
    bx0, by0 = int(x - 1.3 * w), int(y - 0.7 * w)
    bw, bh = int(2.6 * w), int(2.0 * w)
    lay = _mouth(( bw, bh), x - bx0, y - by0, w, (nose[0] - bx0, nose[1] - by0), viseme, open_k / 10)
    out.alpha_composite(lay, (bx0, by0))
    return out


# ---------------------------------------------------------------- Lippensync aus Text + Ton ---------------
_ONES = ["null", "eins", "zwei", "drei", "vier", "fünf", "sechs", "sieben", "acht", "neun", "zehn", "elf", "zwölf",
         "dreizehn", "vierzehn", "fünfzehn", "sechzehn", "siebzehn", "achtzehn", "neunzehn"]
_TENS = ["", "", "zwanzig", "dreißig", "vierzig", "fünfzig", "sechzig", "siebzig", "achtzig", "neunzig"]


def num_de(n):
    if n < 20:
        return _ONES[n]
    if n < 100:
        t, o = divmod(n, 10)
        return (("ein" if o == 1 else _ONES[o]) + "und" if o else "") + _TENS[t]
    if n < 1000:
        h, r = divmod(n, 100)
        return ("ein" if h == 1 else _ONES[h]) + "hundert" + (num_de(r) if r else "")
    th, r = divmod(n, 1000)
    return ("ein" if th == 1 else num_de(th)) + "tausend" + (num_de(r) if r else "")


def spoken(word):
    w = word.lower().strip(".,:;!?\"'„“()")
    digits = w.replace(".", "")
    if digits.isdigit():
        return num_de(int(digits))
    return w


_DI = [("sch", "C"), ("ch", "C"), ("ei", "A"), ("ai", "A"), ("au", "A"), ("eu", "O"), ("äu", "O"), ("ie", "I"),
       ("ee", "E"), ("oo", "O"), ("aa", "A"), ("ph", "FV"), ("qu", "C"), ("ck", "C"), ("ng", "C"), ("th", "C")]
_SINGLE = {"a": "A", "ä": "E", "e": "E", "i": "I", "y": "I", "o": "O", "ö": "O", "u": "U", "ü": "U",
           "m": "MBP", "b": "MBP", "p": "MBP", "f": "FV", "v": "FV", "w": "FV"}


def word_visemes(word):
    """Grobe deutsche Graphem→Visem-Folge mit Gewichten (Vokale länger als Konsonanten)."""
    s = spoken(word)
    out, i = [], 0
    while i < len(s):
        for dg, v in _DI:
            if s.startswith(dg, i):
                out.append((v, 1.0 if v in "AEIOU" else 0.6)); i += len(dg)
                break
        else:
            ch = s[i]
            if ch.isalpha():
                v = _SINGLE.get(ch, "C")
                out.append((v, 1.0 if v in ("A", "E", "I", "O", "U") else 0.55))
            i += 1
    merged = []                                    # gleiche Folge-Viseme zusammenfassen
    for v, wgt in out:
        if merged and merged[-1][0] == v:
            merged[-1] = (v, merged[-1][1] + wgt * 0.6)
        else:
            merged.append((v, wgt))
    return merged or [("C", 1.0)]


def lipsync(words, level, fps):
    """Visem + Öffnung pro Frame. Text gibt die Mundform, die Stimm-Lautheit die Öffnung; Pausen = X;
    vor einem Wort nach einer Pause kurz MBP/X → kein Flattern."""
    n = len(level)
    vis = ["X"] * n
    opn = np.zeros(n)
    for w in words:
        seq = word_visemes(w["w"])
        tot = sum(x[1] for x in seq)
        t, dur = w["s"], max(0.08, w["e"] - w["s"])
        for v, wt in seq:
            a, b = int(round(t * fps)), int(round((t + dur * wt / tot) * fps))
            for f in range(max(0, a), min(n, max(b, a + 1))):
                vis[f] = v
            t += dur * wt / tot
    for f in range(n):
        if vis[f] in ("X", "MBP"):
            continue
        opn[f] = np.clip(0.35 + 0.9 * level[f], 0.35, 1.0)
        if level[f] < 0.08:
            vis[f] = "X"
    # Mindesthaltedauer 2 Frames gegen Flackern
    for f in range(1, n - 1):
        if vis[f] != vis[f - 1] and vis[f] != vis[f + 1] and vis[f - 1] == vis[f + 1]:
            vis[f] = vis[f - 1]
    return vis, opn
