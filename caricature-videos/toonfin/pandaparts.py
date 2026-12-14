"""Zerlegt eine Panda-Pose in bewegliche Teile (Cut-out-Rig) für natürlichere Bewegung im Remotion-Short.

  body   Körper ohne Kopf (unter dem Kinn bleibt ein verdeckter "Hals"-Rest, damit beim Nicken nichts aufreißt)
  head   Kopf inkl. Ohren, Mund/Brauen/Lider aus pandarig – dreht um den Hals-Punkt (Nicken, Neigen, Schütteln)
  arm    optional: Unterarm/Arm mit Zeigestock bzw. Zeigefinger – dreht um Ellbogen/Schulter (Zeigen, Tippen)
  front  optional: Mikrofon-Hand – liegt über dem Kopf, bewegt sich leicht mit

Alle Koordinaten in Pixeln des Original-Posenbilds (`toonfin/panda/<pose>.png`).
"""
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent

# Kopf-Ellipse (cx, cy, rx, ry) inkl. Ohren und Hals-Drehpunkt (Kinnmitte)
HEAD = {
    "zeigestock": ((240, 200, 245, 205), (250, 392)),
    "zeigen": ((235, 196, 240, 200), (250, 382)),
    "mikrofon": ((295, 228, 300, 236), (330, 452)),
    "selbstbewusst": ((228, 198, 232, 200), (262, 388)),
    "cool": ((208, 176, 212, 180), (232, 342)),
    "kaffee": ((295, 228, 300, 236), (330, 452)),
    "entspannt": ((228, 198, 232, 200), (262, 386)),
}
# Arm-Teil: Polygon (Bildkoordinaten) + Drehpunkt
ARM = {
    "zeigestock": ([(545, 330), (560, 545), (640, 520), (788, 520), (788, 0), (600, 0)], (568, 505)),
    "zeigen": ([(445, 330), (450, 455), (712, 455), (712, 280), (520, 300)], (452, 395)),
}
# Teil vor dem Kopf (Mikrofon + Hand)
FRONT = {
    "mikrofon": ([(205, 405), (365, 405), (365, 560), (310, 600), (300, 740), (165, 740), (150, 600), (205, 560)],
                 (280, 650)),
}


def _fur(a):
    r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    return (r > 195) & (r - b > 14) & (a[..., 3] > 8)


def _src(pose):
    return np.asarray(Image.open(HERE / "panda" / f"{pose}.png").convert("RGBA"))


def _poly(shape, pts):
    m = np.zeros(shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m.astype(bool)


@lru_cache(maxsize=None)
def masks(pose):
    """(kopf, arm, front, hals_rest) als bool-Masken in Originalgröße."""
    a = _src(pose)
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    (cx, cy, rx, ry), (nx, ny) = HEAD[pose]
    ell = np.abs((xx - cx) / rx) ** 3 + np.abs((yy - cy) / ry) ** 3 <= 1.0     # etwas eckiger: Ohren passen rein
    alpha = a[..., 3] > 8
    fur = _fur(a)
    # Kinnlinie je Spalte: unterstes Fell in der Kopf-Ellipse + Kontur (Brille teilt das Fell → spaltenweise)
    fe = fur & ell
    chin = np.full(W, cy + 0.15 * ry)
    cols = np.where(fe.any(0))[0]
    for x in cols:
        chin[x] = max(chin[x], np.nonzero(fe[:, x])[0].max() + 9)
    chin = ndimage.maximum_filter1d(chin, 9)
    head = alpha & ell & (yy <= chin[None, :]) & (yy < ny + 14)
    head = ndimage.binary_opening(head, iterations=2)
    lab, n = ndimage.label(head)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        head = lab == (1 + int(np.argmax(sizes)))
    head = ndimage.binary_fill_holes(head)
    front = np.zeros_like(head)
    if pose in FRONT:
        front = _poly(a.shape, FRONT[pose][0]) & alpha & ~ndimage.binary_dilation(fur & head, iterations=2)
        front = ndimage.binary_opening(front, iterations=2)
        head &= ~front
    arm = np.zeros_like(head)
    if pose in ARM:
        arm = _poly(a.shape, ARM[pose][0]) & alpha & ~head
    # Hals-Rest: unterer Kopfteil, deutlich eingezogen → bleibt im Körper, ist unter dem Kopf versteckt
    neck = ndimage.binary_erosion(head, iterations=22) & (yy > ny - 0.55 * ry)
    return head, arm, front, neck


def _soft(m, r=2.0):
    return np.clip(ndimage.gaussian_filter(m.astype(float), r) * 1.6 - 0.3, 0, 1)


@lru_cache(maxsize=None)
def body(pose):
    """Körper ohne Kopf und ohne Arm-Kern (Rand bleibt → keine Naht)."""
    a = _src(pose).copy()
    head, arm, front, neck = masks(pose)
    out = a.astype(float)
    cut_head = ndimage.binary_dilation(head, iterations=3) & ~neck
    out[..., 3] *= 1 - _soft(cut_head, 1.2)
    # Hals-Rest einfarbig im Fellton (sonst blitzt beim Kopfheben der gezeichnete Mund durch)
    fur_col = np.median(a[_fur(a) & head][:, :3], axis=0)
    out[neck, :3] = fur_col
    if arm.any():                                  # Arm-Kern raus, Rand bleibt (Überlappung → keine Naht)
        px, py = ARM[pose][1]
        yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
        core = ndimage.binary_dilation(arm, iterations=3) & (np.hypot(xx - px, yy - py) > 34)
        out[..., 3] *= 1 - _soft(core, 1.5)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def yy_grid(a):
    return np.mgrid[0:a.shape[0], 0:a.shape[1]][0]


def part(img, m, soft=1.2):
    """Teil aus einem fertigen Posenbild (z. B. pandarig.face) ausschneiden → (Bild, bbox)."""
    a = np.asarray(img).astype(float).copy()
    a[..., 3] *= _soft(m, soft) if soft else m
    ys, xs = np.nonzero(m)
    bb = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(a.shape[1], xs.max() + 5), min(a.shape[0], ys.max() + 5))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").crop(bb), bb


def preview(pose, out):
    """Prüfbild: Teile eingefärbt + gedrehte Teile (Kopf −6°, Arm −12°)."""
    a = _src(pose)
    head, arm, front, neck = masks(pose)
    vis = a.copy()
    vis[head, 0] = 255
    vis[arm, 2] = 255
    vis[front, 1] = 255
    vis[neck, 1] = 160
    b = body(pose)
    st = Image.new("RGBA", b.size, "white")
    st.alpha_composite(b)
    src = Image.fromarray(a, "RGBA")
    if arm.any():
        im, bb = part(src, arm)
        px, py = ARM[pose][1]
        lay = Image.new("RGBA", b.size, (0, 0, 0, 0)); lay.alpha_composite(im, bb[:2])
        st.alpha_composite(lay.rotate(12, center=(px, py), resample=Image.BICUBIC))
    im, bb = part(src, head)
    nx, ny = HEAD[pose][1]
    lay = Image.new("RGBA", b.size, (0, 0, 0, 0)); lay.alpha_composite(im, bb[:2])
    st.alpha_composite(lay.rotate(6, center=(nx, ny), resample=Image.BICUBIC).transform(
        b.size, Image.AFFINE, (1, 0, 0, 0, 1, 6)))
    if front.any():
        im, bb = part(src, front)
        st.alpha_composite(im, (bb[0], bb[1] - 6))
    sheet = Image.new("RGBA", (b.width * 3, b.height), "white")
    sheet.paste(Image.fromarray(vis, "RGBA"), (0, 0))
    bw = Image.new("RGBA", b.size, (230, 236, 244, 255)); bw.alpha_composite(b)
    sheet.paste(bw, (b.width, 0))
    sheet.paste(st, (2 * b.width, 0))
    sheet.convert("RGB").save(out)
