#!/usr/bin/env python3
"""Zerlegt den Original-Panda (toonfin/panda/) in ein echtes Gelenk-Rig („Hampelmann“) für PandaPuppet.tsx.

    python3 tools/panda_puppet.py          → assets/puppet/*.webp + assets/puppet/rig.json

- Kopf        tipp_geben (Brille, Augen offen). Mund = 5 ORIGINAL gezeichnete Münder aus 5 Posen (kein erfundener Mund):
              zu (entspannt), klein (winken), mittel (tipp_geben), gross (begeistert), oh (ueberrascht).
              Für Kopfdrehungen je Mund 9 Stufen: Gesicht wandert weich nach links/rechts (Pseudo-3D).
- Rumpf       begeistert ohne Arme; Beine einzeln aus tipp_geben (für Schritte); Hände mit Manschette aus den Posen.
- Arme        werden in Remotion als Ärmel mit weichem Ellbogen gezeichnet (Schulter → Ellbogen → Handgelenk).
Einheit überall: Pixel des Bilds tipp_geben.
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from toonfin import pandaparts as pp  # noqa: E402

OUT = ROOT / "assets/puppet"
K_B, K_W, K_U = 1.155, 1.03, 1.13          # begeistert / winken / ueberrascht → Maßstab tipp_geben
TURNS = [-4, -3, -2, -1, 0, 1, 2, 3, 4]


def poly(shape, pts, soft=0.8):
    big = np.zeros((shape[0] * 4, shape[1] * 4), np.uint8)
    cv2.fillPoly(big, [(np.array(pts, float) * 4).astype(np.int32)], 255)
    m = cv2.resize(big, (shape[1], shape[0]), interpolation=cv2.INTER_AREA).astype(float) / 255
    return ndimage.gaussian_filter(m, soft) if soft else m


def scale(a, k):
    """RGBA skalieren mit vormultipliziertem Alpha (keine hellen Ränder)."""
    f = a.astype(np.float32); al = f[..., 3:] / 255
    f = np.concatenate([f[..., :3] * al, al], 2)
    f = cv2.resize(f, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA)
    al = np.clip(f[..., 3:], 0, 1)
    return np.concatenate([np.clip(f[..., :3] / np.maximum(al, 1e-3), 0, 255), al * 255], 2)


def defringe(a, d0=2.6, d1=5.0, cut=1.6, sm=2.4):
    """Heller Freistell-Saum an der Außenkante → weiche schwarze Kontur (Abstand zum Rand, kein Treppenmuster)."""
    a = a.astype(float)
    pad = np.pad(a[..., 3], 8)
    d = ndimage.distance_transform_edt(ndimage.gaussian_filter(pad, sm) > 110)[8:-8, 8:-8]
    d = ndimage.gaussian_filter(d, 0.8)
    a[..., :3] *= np.clip((d - d0) / (d1 - d0), 0, 1)[..., None] * 0.97 + 0.03
    a[..., 3] = np.clip((d - cut) / 1.2, 0, 1) * 255
    return a


def save(a, name, bb=None):
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
    bb = bb or im.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
    im = im.crop(bb)
    im.save(OUT / f"{name}.webp", quality=96, method=4, exact=True)
    return dict(src=f"puppet/{name}.webp", w=im.width, h=im.height, x=bb[0], y=bb[1])


def mouth_patch(img, k, philtrum, box, head_ph, extra=1.0):
    """Mund-Ausschnitt so skaliert/verschoben, dass der Punkt unter der Nase auf head_ph liegt → (rgb, maske)."""
    H, W = 460, 560
    src = pp._src(img).astype(np.float32)
    s = k * extra
    M = np.float32([[s, 0, head_ph[0] - philtrum[0] * s], [0, s, head_ph[1] - philtrum[1] * s]])
    rgb = cv2.warpAffine(src[..., :3], M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros(src.shape[:2], np.float32)
    cv2.fillPoly(m, [np.array(box, np.int32)], 1.0)
    m = cv2.warpAffine(m, M, (W, H))
    # Reste fremder Brille/Hand im Ausschnitt (dunkle Stücke ohne Verbindung zum Mund) → Fell
    ink = (rgb.mean(2) < 175) & (m > 0.02)
    lab, n = ndimage.label(ink)
    if n > 1:
        z = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        rest = ndimage.binary_dilation(ink & (lab != 1 + int(np.argmax(z))), iterations=6)
        rgb[rest & ~ndimage.binary_dilation(lab == 1 + int(np.argmax(z)), iterations=1)] = [255, 247, 236]
    # Übernommen wird nur die Mundzeichnung selbst + das weiße Maul darüber (kein sichtbarer Flicken im Fell)
    main = lab == 1 + int(np.argmax(z)) if n > 1 else ink
    w = ndimage.gaussian_filter(ndimage.binary_dilation(ndimage.binary_fill_holes(main), iterations=2).astype(float), 1.0)
    low = np.array([np.nonzero(c)[0].min() if c.any() else 0 for c in main.T])[None]
    white = ndimage.gaussian_filter(((np.mgrid[0:H, 0:W][0] < low + 2) & (m > 0.5)).astype(float), 2.0)
    return rgb, (np.clip(np.maximum(w, white), 0, 1) * (m > 0.02))[..., None]


def heads(rig):
    src = pp._src("tipp_geben").astype(float)
    hm = pp.masks("tipp_geben")[0]
    h = src.copy(); h[..., 3] *= pp._soft(hm, 1.0)
    h[386:, 236:310, 3] = 0                                                # Hals-Rest unter dem Kinn
    h = defringe(h, 1.2, 3.4, 0.9, 1.0)
    canvas = np.zeros((460, 560, 4)); canvas[:460, :556] = h[:460]
    ph = (292.5, 289.0)                                                    # Punkt unter der Nase
    # Fell ohne Mund: Maul-Bereich mit geglättetem Fell füllen
    er = poly(canvas.shape, [(226, 305), (236, 298), (251, 293), (288, 291), (298, 291), (322, 277), (340, 279), (336, 306), (318, 334), (290, 350), (262, 348), (234, 324)], 1.0)
    clean = canvas.copy()
    hole = ((er > 0.3) & (canvas[..., :3].min(2) < 200)) | (poly(canvas.shape, [(240, 300), (330, 290), (318, 330), (290, 346), (262, 344), (240, 322)], 0) > 0.5)
    hole = (ndimage.binary_dilation(hole, iterations=5) & (er > 0.01) & ~ndimage.binary_dilation(canvas[..., :3].mean(2) < 90, iterations=2) | (ndimage.binary_dilation(hole, iterations=5) & (er > 0.6))).astype(np.uint8)
    fill = cv2.inpaint(np.clip(canvas[..., :3], 0, 255).astype(np.uint8), hole, 6, cv2.INPAINT_TELEA).astype(float)
    fill = np.where(hole[..., None] > 0, ndimage.gaussian_filter(fill, (5, 5, 0)), fill)
    fill = np.where((hole[..., None] > 0) & (fill.min(2, keepdims=True) < 224), [254, 243, 228], fill)
    clean[..., :3] = canvas[..., :3] * (1 - er[..., None]) + fill * er[..., None]
    specs = {
        "zu": ("entspannt", 1.0, (287.5, 286), [(218, 290), (250, 290), (278, 288), (297, 288), (312, 284), (330, 280), (334, 300), (316, 316), (280, 330), (240, 330), (220, 312)], 1.0),
        "klein": ("winken", K_W, (257, 278), [(198, 284), (250, 279), (264, 279), (290, 262), (312, 262), (312, 290), (288, 312), (258, 324), (228, 318), (200, 304)], 1.0),
        "gross": ("begeistert", K_B, (310.5, 264), [(247, 272), (300, 265), (320, 265), (346, 252), (374, 246), (368, 290), (346, 330), (306, 345), (270, 334), (249, 300)], 0.82),
        "oh": ("ueberrascht", K_U, (268.5, 298), [(259, 298), (278, 298), (282, 330), (278, 361), (236, 361), (220, 350), (224, 328), (244, 306)], 0.92),
    }
    out = {"mittel": canvas}
    dk = canvas[..., :3].mean(2) < 120                                     # eigene Brille hat immer Vorrang
    lab, _ = ndimage.label(dk & (er < 0.02))
    keep = {lab[y, x] for x, y in ((150, 262), (380, 232), (292, 265))} - {0}
    glas = ndimage.gaussian_filter(ndimage.binary_dilation(np.isin(lab, list(keep)), iterations=2).astype(float), 0.8)
    for n, (img, k, p, box, ex) in specs.items():
        rgb, m = mouth_patch(img, k, p, box, ph, ex)
        if n == "oh":                                                      # Unterkante (war von der Hand verdeckt) schließen
            pt = [(246, 338), (249, 349), (262, 356), (283, 356), (295, 350), (299, 338)]
            tg = poly((460, 560), [(248, 344), (250, 349), (262, 355), (283, 355), (290, 351), (286, 344)], 0.8)[..., None]
            rgb = rgb * (1 - tg) + np.array([233, 86, 42.0]) * tg
            lay = np.zeros((460 * 4, 560 * 4), np.uint8)
            cv2.polylines(lay, [(np.array(pt, float) * 4).astype(np.int32)], False, 255, 18, cv2.LINE_AA)
            ln = cv2.resize(lay, (560, 460), interpolation=cv2.INTER_AREA)[..., None] / 255.0
            rgb = rgb * (1 - ln) + 12 * ln; m = np.maximum(m, np.maximum(ln, tg))
        m = m * (1 - glas[..., None])
        c = clean.copy(); c[..., :3] = c[..., :3] * (1 - m) + rgb * m
        out[n] = c
    bb = (0, 0, 480, 420)
    H, W = canvas.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # Drehung: Gesicht (Brille, Nase, Mund) verschiebt sich stärker als der Umriss, Ohren leicht entgegen
    face = np.exp(-(((xx - 262) / 150) ** 4 + ((yy - 235) / 135) ** 4))
    ears = np.clip((120 - yy) / 90, 0, 1)
    rig["heads"] = {}
    for n, c in out.items():
        pm = c.copy(); pm[..., :3] *= pm[..., 3:] / 255
        for t in TURNS:
            dx = t * (4.6 * face - 1.6 * ears)
            w = cv2.remap(pm.astype(np.float32), xx - dx.astype(np.float32), yy, cv2.INTER_CUBIC)
            a = np.clip(w[..., 3:], 0, 255)
            w = np.concatenate([np.clip(w[..., :3] / np.maximum(a / 255, 1e-3), 0, 255), a], 2)
            rig["heads"][f"{n}_{t}"] = save(w, f"head_{n}_{t}", bb)
    rig["neck"] = [252, 372]
    # Augen (Mitte, Halbachsen, Neigung) für die Lider
    rig["eyes"] = [dict(x=197, y=242, rx=43, ry=47, a=-8), dict(x=334, y=209, rx=37, ry=42, a=-8)]


def torso(rig):
    a = pp._src("begeistert").astype(float)
    m = poly(a.shape, [(214, 352), (300, 340), (392, 340), (404, 356), (408, 400), (410, 440), (416, 478), (416, 500), (421, 520), (431, 562),
                       (424, 572), (332, 585), (313, 578), (296, 578), (282, 594), (186, 578), (167, 566), (176, 540), (187, 512), (194, 494), (199, 440), (196, 400), (192, 372)], 0.6)
    a[..., 3] *= m
    # unter dem Kinn: Hemdkragen/Nacken – altes Kopfstück raus (liegt hinter dem Kopf)
    head = pp.masks("begeistert")[0]
    a[ndimage.binary_dilation(head, iterations=1), :3] = 24
    # Kontur an den Schnittkanten, wo vorher die Arme saßen
    lay = np.zeros((a.shape[0] * 4, a.shape[1] * 4), np.uint8)
    for pts in ([(196, 384), (200, 440), (195, 494), (187, 514)], [(406, 384), (409, 440), (415, 480), (415, 500)]):
        cv2.polylines(lay, [(np.array(pts, float) * 4).astype(np.int32)], False, 255, 26, cv2.LINE_AA)
    ln = cv2.resize(lay, (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA)[..., None] / 255.0
    a[..., :3] = a[..., :3] * (1 - ln) + 8 * ln
    a[..., 3] = np.maximum(a[..., 3], ln[..., 0] * 255)
    a = defringe(scale(a, K_B))
    t = save(a, "torso")
    rig["torso"] = t
    g = lambda x, y: [round(x * K_B - t["x"], 1), round(y * K_B - t["y"], 1)]
    rig["joints"] = dict(neck=g(306, 356), shL=g(196, 398), shR=g(405, 394), hip=g(300, 566), hipL=g(238, 556), hipR=g(362, 554))


def legs(rig):
    a = pp._src("tipp_geben").astype(float)
    H, W = a.shape[:2]
    for n, pts, x0, x1 in (("legL", [(150, 690), (282, 690), (283, 716), (268, 740), (228, 830), (224, 860), (200, 892), (80, 892), (80, 820), (118, 790)], 152, 278),
                           ("legR", [(284, 690), (404, 690), (412, 770), (424, 800), (480, 830), (480, 892), (300, 892), (296, 800)], 288, 402)):
        c = a.copy(); c[..., 3] *= poly(a.shape, pts, 0.6)
        c = defringe(c)
        # Rosa/helle Flecken am Hosenrand (Freisteller-Reste) entfernen
        bad = (c[..., 0] > 90) & (np.mgrid[0:H, 0:W][0] < 806)
        c[ndimage.binary_dilation(bad, iterations=2), :3] = 16
        # nach oben verlängern (verschwindet unter dem Sakko)
        ext = np.zeros((H, W, 4)); ext[620:712, x0:x1] = [27, 27, 29, 255]
        ext[620:712, x0:x0 + 7, :3] = 8; ext[620:712, x1 - 7:x1, :3] = 8
        al = c[..., 3:] / 255
        c = np.concatenate([c[..., :3] * al + ext[..., :3] * (1 - al), np.maximum(c[..., 3:], ext[..., 3:])], 2)
        # Innenkante nachziehen
        lay = np.zeros((H * 4, W * 4), np.uint8)
        ip = [(280, 700), (266, 740), (227, 830)] if n == "legL" else [(287, 700), (293, 745), (299, 800), (302, 836)]
        cv2.polylines(lay, [(np.array(ip, float) * 4).astype(np.int32)], False, 255, 26, cv2.LINE_AA)
        ln = cv2.resize(lay, (W, H), interpolation=cv2.INTER_AREA)[..., None] / 255.0 * (c[..., 3:] / 255)
        c[..., :3] = c[..., :3] * (1 - ln) + 8 * ln
        s = save(c, n)
        j = (222, 668) if n == "legL" else (346, 668)
        s["jx"], s["jy"] = j[0] - s["x"], j[1] - s["y"]
        s["foot"] = (884 if n == "legL" else 878) - s["y"]
        rig[n] = s


def hands(rig):
    """Hände inkl. weißer Manschette. Anker = Manschetten-Mitte, ang = Unterarm-Richtung im Bild (Grad, 0 = rechts, −90 = oben)."""
    specs = {
        # name: (bild, maßstab, polygon, anker, richtung)
        "finger": ("tipp_geben", 1.0, [(462, 286), (516, 286), (522, 350), (546, 390), (544, 430), (526, 455), (521, 470), (516, 482), (498, 486), (468, 480), (450, 458), (446, 440), (436, 418), (434, 376), (446, 358), (464, 356)], (486, 468), -84),
        "offen": ("winken", K_W * 1.12, [(423, 281), (446, 278), (456, 244), (478, 240), (516, 252), (534, 276), (536, 330), (508, 376), (486, 380), (484, 390), (464, 396), (438, 382), (421, 352), (424, 342), (417, 322), (412, 297)], (456, 375), -72),
        "faust": ("begeistert", K_B, [(462, 300), (510, 284), (556, 320), (556, 360), (536, 396), (524, 404), (508, 414), (480, 404), (462, 376), (456, 350)], (494, 396), -74),
        "zeig": ("zeigen", 1.0, [(552, 344), (572, 338), (586, 326), (650, 318), (712, 318), (712, 346), (684, 356), (682, 410), (664, 432), (600, 436), (586, 436), (570, 442), (556, 400)], (570, 392), -8),
    }
    rig["hands"] = {}
    for n, (img, k, pts, anc, ang) in specs.items():
        a = pp._src(img).astype(float)
        a[..., 3] *= poly(a.shape, pts, 0.5)
        hd = pp.masks(img)[0] if img != "zeigen" else np.zeros(a.shape[:2], bool)
        a[..., 3] *= ~hd
        lab, c = ndimage.label(a[..., 3] > 30)
        if c > 1:
            z = ndimage.sum(np.ones_like(lab), lab, range(1, c + 1))
            a[..., 3] *= ndimage.binary_dilation(lab == 1 + int(np.argmax(z)), iterations=2)
        # helle Flecken auf dem Handschuh (Hautreste) angleichen, Manschette bleibt
        r, b = a[..., 0], a[..., 2]
        skin = (r > 125) & (r - b > 28)
        a[ndimage.binary_dilation(skin, iterations=1), :3] = [62, 52, 48]
        g = a[..., :3].mean(2, keepdims=True)                 # Handschuhfarbe bei allen Händen gleich (dunkel, neutral)
        br = ((g[..., 0] < 130) & (r - b > 4))[..., None]
        a[..., :3] = np.where(br, (g * 0.72 + a[..., :3] * 0.12) , a[..., :3])
        a = defringe(scale(a, k))
        s = save(a, f"hand_{n}")
        s["ax"], s["ay"], s["ang"] = anc[0] * k - s["x"], anc[1] * k - s["y"], ang
        rig["hands"][n] = s


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rig = {}
    heads(rig); torso(rig); legs(rig); hands(rig)
    (OUT / "rig.json").write_text(json.dumps(rig, indent=1))
    print("Rig:", len(rig["heads"]), "Köpfe,", list(rig["hands"]))


if __name__ == "__main__":
    main()
