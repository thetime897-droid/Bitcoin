#!/usr/bin/env python3
"""Rig v2 „Panda-Schauspieler“: Kopf in bewegliche Schichten zerlegt (Original-Bild tipp_geben, siehe panda_puppet.py).

    python3 tools/panda_actor.py        → assets/actor/*.webp + rig.json

- base_<drehung>_<neigung>  Kopf OHNE Ohren, Brauen, Iris und Mund (Drehung −5…5 in halben Schritten, Neigung −2…2)
- ear_L/R, brow_L/R         eigene Ebenen (Ohren wippen nach, Brauen spielen Gefühle)
- mouth_*                   original gezeichnete Münder (zu, klein, mittel, gross, oh + skeptisch/traurig/wuetend)
- shoe_L/R                  Schuhe; die Hosenbeine zeichnet PandaActor.tsx mit echtem Knie
Iris/Pupille zeichnet PandaActor.tsx (gleiche Form und Farbe wie im Original), damit der Blick wandern kann.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
import panda_puppet as pu  # noqa: E402
from panda_puppet import pp, poly, defringe, scale  # noqa: E402

OUT = pu.ROOT / "assets/actor"
pu.OUT = OUT
TURN = [t / 2 for t in range(-10, 11)]
PITCH = [-2, -1, 0, 1, 2]
PH = (292.5, 289.0)
EYES = [dict(x=196.5, y=247, rx=40, ry=44.5, a=-6), dict(x=345.5, y=219, rx=33, ry=41, a=-10)]
SHAPE = (460, 560)


def save(a, name, bb=None):
    r = pu.save(a, name, bb); r["src"] = f"actor/{name}.webp"; return r


def ell(e, g=0.0):
    m = np.zeros((SHAPE[0] * 4, SHAPE[1] * 4), np.uint8)
    cv2.ellipse(m, (int(e["x"] * 4), int(e["y"] * 4)), (int((e["rx"] + g) * 4), int((e["ry"] + g) * 4)), e["a"], 0, 360, 255, -1, cv2.LINE_AA)
    return cv2.resize(m, SHAPE[::-1], interpolation=cv2.INTER_AREA).astype(float) / 255


def fur(c, hole, blur=5):
    rgb = np.clip(c[..., :3], 0, 255).astype(np.uint8)
    f = cv2.inpaint(rgb, hole.astype(np.uint8), 5, cv2.INPAINT_TELEA).astype(float)
    f = np.where(hole[..., None], ndimage.gaussian_filter(f, (blur, blur, 0)), f)
    m = ndimage.gaussian_filter(hole.astype(float), 1.2)[..., None]
    c = c.copy(); c[..., :3] = c[..., :3] * (1 - m) + f * m
    return c


def smooth_edge(a, sm, d0=1.6, d1=4.0, cut=0.6):
    return defringe(a, d0, d1, cut, sm)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rig = {}
    src = pp._src("tipp_geben").astype(float)
    h = src.copy(); h[..., 3] *= pp._soft(pp.masks("tipp_geben")[0], 1.0); h[386:, 236:310, 3] = 0
    cv = np.zeros((*SHAPE, 4)); cv[:, :556] = h[:460]
    yy, xx = np.mgrid[0:SHAPE[0], 0:SHAPE[1]].astype(np.float32)

    # ---- Ohren: Polygon hinter dem Fell; unter dem Kopf verlängert
    P = dict(L=[(-5, 40), (140, 40), (141, 74), (139, 100), (118, 126), (104, 140), (88, 176), (82, 206), (64, 222), (-5, 214)],
             R=[(300, 34), (330, 0), (435, 0), (435, 172), (404, 160), (386, 128), (360, 100), (336, 78), (306, 44)])
    ears = {k: poly(SHAPE, v, 0) for k, v in P.items()}
    for k in "LR":
        dark = cv[..., :3].mean(2) < 118
        lab, n = ndimage.label(dark & (ears[k] > 0.5) & (cv[..., 3] > 60))
        big = lab == 1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))))
        big = ndimage.binary_closing(np.pad(big, 12), iterations=8)[12:-12, 12:-12]
        big = ndimage.binary_fill_holes(big)
        e = cv.copy(); e[..., 3] = np.where(big, 255, 0)
        # helle Reste im Ohr abdunkeln, Kontur glätten
        lt = e[..., :3].mean(2) > 120
        e[lt, :3] = 40
        e = smooth_edge(e, 4.2, 3.0, 6.5, 1.2)
        # Fläche unter dem Fell verlängern, damit beim Wippen keine Lücke entsteht
        ex = np.zeros((SHAPE[0] * 2, SHAPE[1] * 2), np.uint8)
        c0, ax = ((112, 128), (46, 60)) if k == "L" else ((362, 92), (44, 50))
        cv2.ellipse(ex, (c0[0] * 2, c0[1] * 2), (ax[0] * 2, ax[1] * 2), 0, 0, 360, 255, -1, cv2.LINE_AA)
        ex = cv2.resize(ex, SHAPE[::-1], interpolation=cv2.INTER_AREA).astype(float)
        add = np.clip(ex - e[..., 3], 0, 255)[..., None] / 255
        e[..., :3] = e[..., :3] * (1 - add) + 14 * add; e[..., 3] = np.maximum(e[..., 3], ex)
        s = save(e, f"ear_{k}"); piv = (118, 150) if k == "L" else (362, 104)
        s["px"], s["py"] = piv
        rig[f"ear_{k}"] = s
        ears[k] = ndimage.binary_dilation(big, iterations=1)

    # ---- Kopf ohne Ohren: Fellumriss mit neuer, gleichmäßiger Kontur dort, wo das Ohr saß
    b = cv.copy()
    gone = ears["L"] | ears["R"]
    rim = ndimage.distance_transform_edt(np.pad(cv[..., 3] > 60, 4))[4:-4, 4:-4] < 6.5        # heller Freistell-Saum zählt nicht als Fell
    lt = (b[..., :3].mean(2) > 120) & (b[..., 3] > 60) & ~gone & ~rim
    b[rim & (b[..., :3].mean(2) > 60), :3] = 9
    lab, n = ndimage.label(lt); z = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
    lt = np.isin(lab, [i + 1 for i, v in enumerate(z) if v > 250])
    # Innenfläche (Fell + Brille/Augen) → außen überall eine gleichmäßige, glatte Kontur (keine Treppen vom Freistellen)
    core = ndimage.binary_fill_holes(ndimage.binary_closing(np.pad(lt, 24), iterations=11)[24:-24, 24:-24])
    big4 = cv2.resize(core.astype(np.uint8) * 255, None, fx=4, fy=4, interpolation=cv2.INTER_CUBIC).astype(float)
    dist = ndimage.distance_transform_edt(ndimage.gaussian_filter(big4, 5) < 128) / 4
    out4 = np.clip(8.2 - dist, 0, 1)
    al = cv2.resize(ndimage.gaussian_filter(out4, 4), SHAPE[::-1], interpolation=cv2.INTER_AREA)
    inn = ndimage.gaussian_filter(core.astype(float), 0.9)[..., None]
    miss = core & (gone | (b[..., 3] < 60))                      # vom Ohr verdecktes Fell
    b[miss, :3] = [253, 240, 224]
    b[..., :3] = b[..., :3] * inn + 9 * (1 - inn); b[..., 3] = np.clip(al * 1.6 - 0.3, 0, 1) * 255

    # ---- Brauen
    for k, box in dict(L=(142, 128, 222, 178), R=(296, 106, 366, 146)).items():
        x0, y0, x1, y1 = box
        sel = np.zeros(SHAPE, bool); sel[y0:y1, x0:x1] = True
        g = cv[..., :3].mean(2)
        lab, n = ndimage.label(sel & (g < 150)); z = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        core_b = lab == 1 + int(np.argmax(z))
        zone = ndimage.binary_dilation(core_b, iterations=5) & sel
        br = np.zeros((*SHAPE, 4)); br[..., :3] = 16
        br[..., 3] = np.where(zone, np.clip((214 - g) / 150, 0, 1) * 255, 0)
        s = save(br, f"brow_{k}"); cy, cx = ndimage.center_of_mass(core_b); s["px"], s["py"] = round(cx, 1), round(cy, 1)
        rig[f"brow_{k}"] = s
        b = fur(b, ndimage.binary_dilation(core_b, iterations=5), 6)

    # ---- Augen: Iris raus → reines Weiß, Rand bleibt original
    for e in EYES:
        w = ell(e, -0.5)[..., None]
        rg = (b[..., 0] - b[..., 2] > 40) & (ell(e, 6) > 0.3) & (w[..., 0] < 0.9)   # Rest der Iris am Rand
        b[ndimage.binary_dilation(rg, iterations=1), :3] = 14
        b[..., :3] = b[..., :3] * (1 - w) + 253 * w

    # ---- Mund raus (wie panda_puppet.heads)
    er = poly(SHAPE, [(222, 305), (234, 296), (251, 293), (288, 291), (298, 291), (322, 277), (344, 277), (342, 306), (320, 336), (290, 352), (260, 350), (230, 326)], 1.0)
    hole = ((er > 0.3) & (b[..., :3].min(2) < 200)) | (poly(SHAPE, [(240, 300), (330, 290), (318, 330), (290, 346), (262, 344), (240, 322)], 0) > 0.5)
    dk = ndimage.binary_dilation(b[..., :3].mean(2) < 90, iterations=2)
    hole = (ndimage.binary_dilation(hole, iterations=5) & (er > 0.01) & ~dk) | (ndimage.binary_dilation(hole, iterations=5) & (er > 0.6))
    f = cv2.inpaint(np.clip(b[..., :3], 0, 255).astype(np.uint8), hole.astype(np.uint8), 6, cv2.INPAINT_TELEA).astype(float)
    f = np.where(hole[..., None], ndimage.gaussian_filter(f, (5, 5, 0)), f)
    f = np.where(hole[..., None] & (f.min(2, keepdims=True) < 224), [254, 243, 228], f)
    b[..., :3] = b[..., :3] * (1 - er[..., None]) + f * er[..., None]

    # ---- Drehung/Neigung vorab rechnen
    face = np.exp(-(((xx - 262) / 150) ** 4 + ((yy - 235) / 135) ** 4))
    pm = b.copy(); pm[..., :3] *= pm[..., 3:] / 255
    bb = (0, 0, 480, 430); rig["base"] = {}
    for t in TURN:
        for p in PITCH:
            w = cv2.remap(pm.astype(np.float32), xx - (t * 4.6 * face).astype(np.float32), yy - (p * 3.4 * face).astype(np.float32), cv2.INTER_CUBIC)
            a = np.clip(w[..., 3:], 0, 255)
            w = np.concatenate([np.clip(w[..., :3] / np.maximum(a / 255, 1e-3), 0, 255), a], 2)
            rig["base"][f"{t:g}_{p}"] = save(w, f"base_{t:g}_{p}", bb)["src"]
    rig["bw"], rig["bh"] = 480, 430

    # ---- Münder als eigene Ebenen
    K_B, K_W, K_U = pu.K_B, pu.K_W, pu.K_U
    dk = cv[..., :3].mean(2) < 120
    lab, _ = ndimage.label(dk & (er < 0.02))
    keepg = {lab[y, x] for x, y in ((150, 262), (380, 232), (292, 265))} - {0}
    glas = ndimage.gaussian_filter(ndimage.binary_dilation(np.isin(lab, list(keepg)), iterations=2).astype(float), 0.8)
    specs = {
        "mittel": ("tipp_geben", 1.0, (292.5, 289), [(226, 298), (251, 293), (288, 291), (298, 291), (322, 278), (342, 278), (338, 306), (318, 336), (290, 350), (262, 348), (232, 324)], 1.0),
        "zu": ("entspannt", 1.0, (287.5, 286), [(218, 290), (250, 290), (278, 288), (297, 288), (312, 284), (330, 280), (334, 300), (316, 316), (280, 330), (240, 330), (220, 312)], 1.0),
        "klein": ("winken", K_W, (257, 278), [(198, 284), (250, 279), (264, 279), (290, 262), (312, 262), (312, 290), (288, 312), (258, 324), (228, 318), (200, 304)], 1.0),
        "gross": ("begeistert", K_B, (310.5, 264), [(247, 272), (300, 265), (320, 265), (346, 252), (374, 246), (368, 290), (346, 330), (306, 345), (270, 334), (249, 300)], 0.82),
        "oh": ("ueberrascht", K_U, (268.5, 298), [(259, 298), (278, 298), (282, 330), (278, 361), (236, 361), (220, 350), (224, 328), (244, 306)], 0.92),
    }
    specs["traurig"] = ("traurig", 1.14, (229.4, 296.6), [(186, 298), (222, 297), (237, 297), (264, 298), (264, 326), (186, 326)], 1.05)
    specs["ernst"] = ("wuetend", 1.12, (251.3, 291.6), [(198, 300), (245, 292), (258, 292), (296, 282), (296, 306), (260, 316), (228, 324), (198, 322)], 1.0)
    rig["mouths"] = {}
    for n, (img, k, p, box, ex) in specs.items():
        rgb, m = pu.mouth_patch(img, k, p, box, PH, ex)
        if n == "oh":
            pt = [(246, 338), (249, 349), (262, 356), (283, 356), (295, 350), (299, 338)]
            tg = poly(SHAPE, [(248, 344), (250, 349), (262, 355), (283, 355), (290, 351), (286, 344)], 0.8)[..., None]
            rgb = rgb * (1 - tg) + np.array([233, 86, 42.0]) * tg
            lay = np.zeros((460 * 4, 560 * 4), np.uint8)
            cv2.polylines(lay, [(np.array(pt, float) * 4).astype(np.int32)], False, 255, 18, cv2.LINE_AA)
            ln = cv2.resize(lay, (560, 460), interpolation=cv2.INTER_AREA)[..., None] / 255.0
            rgb = rgb * (1 - ln) + 12 * ln; m = np.maximum(m, np.maximum(ln, tg))
        m = m * (1 - glas[..., None])
        rig["mouths"][n] = save(np.concatenate([rgb, m * 255], 2), f"mouth_{n}")

    # ---- Rumpf, Hände, Schuhe
    pu.torso(rig); pu.hands(rig)
    for d in [rig["torso"], *rig["hands"].values()]:
        d["src"] = d["src"].replace("puppet/", "actor/")
    for n, pts, ank in (("shoe_L", [(60, 812), (120, 797), (170, 796), (236, 806), (240, 900), (60, 900)], (172, 812)), ("shoe_R", [(292, 800), (330, 792), (400, 790), (440, 800), (500, 820), (500, 900), (292, 900)], (366, 806))):
        a = src.copy(); a[..., 3] *= poly(a.shape, pts, 0.6)
        a[(a[..., 0] > 110) & (a[..., 0] - a[..., 2] > 20), :3] = 20
        a = defringe(a, 2.6, 5.0, 1.6, 2.4)
        s = save(a, n); s["ax"], s["ay"] = ank[0] - s["x"], ank[1] - s["y"]; s["foot"] = (884 if n == "shoe_L" else 878) - s["y"]
        rig[n] = s
    rig["neck"] = [252, 372]; rig["eyes"] = EYES
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1))
    print(len(rig["base"]), "Köpfe")


if __name__ == "__main__":
    main()
