"""Zerlegt eine Panda-Pose in bewegliche Teile (Cut-out-Rig) für natürlichere Bewegung im Remotion-Short.

  body   Körper ohne Kopf; unter dem Kinn bleibt ein Fell-"Hals" (verdeckt), damit beim Nicken nichts aufreißt
  head   Kopf inkl. Ohren und aller Fellsträhnen (kein Ellipsen-Schnitt → keine Doppelkonturen), Mund/Brauen/Lider aus
         pandarig – dreht um den Hals-Punkt (Nicken, Neigen, Schütteln)
  arms   0–2 Arme/Hände (Zeigestock, Zeigefinger, Finger hoch, Winken, Fäuste, Daumen) – drehen um Ellbogen/Handgelenk
  front  optional: Mikrofon-Hand – liegt über dem Kopf, bewegt sich leicht mit

Gesten-Posen (`GESTURE`) = Bild-Pose mit Handgeste; seit v12 sprechen finger/daumen/winken mit dem EIGENEN Kopf (Kopf starr,
eine Figur). jubel/kaffee nutzen noch einen Spender-Kopf und werden nicht mehr verwendet.
`daumen` wird aus tipp_geben + der Daumen-Hand aus hoodie_daumen (umgefärbt zum Handschuh) erzeugt.

Alle Koordinaten in Pixeln des jeweiligen Körperbilds (`toonfin/panda/<bild>.png`).
"""
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).parent

# Kopf (cx, cy, rx, ry) grob + Hals-Drehpunkt (Kinnmitte) – je Körperbild
HEAD = {
    "zeigestock": ((240, 200, 245, 205), (250, 392)),
    "zeigen": ((235, 196, 240, 200), (250, 382)),
    "mikrofon": ((295, 228, 300, 236), (330, 452)),
    "selbstbewusst": ((228, 198, 232, 200), (262, 388)),
    "cool": ((208, 176, 212, 180), (232, 342)),
    "kaffee": ((295, 228, 300, 236), (330, 452)),
    "entspannt": ((228, 198, 232, 200), (262, 386)),
    "tipp_geben": ((225, 200, 232, 200), (250, 390)),
    "daumen": ((225, 200, 232, 200), (250, 390)),
    "winken": ((220, 185, 228, 186), (255, 360)),
    "begeistert": ((285, 190, 205, 186), (295, 360)),
    # v14: weitere Posen im Anzug (sprechen mit eigenem Kopf, ganze Figur)
    "nachdenklich": ((210, 185, 215, 180), (230, 350)),
    "arme_verschraenkt": ((295, 240, 300, 245), (345, 470)),
    "laptop": ((228, 200, 232, 200), (295, 395)),
    "zeigen_tablet": ((275, 235, 280, 240), (320, 470)),
    # Referenzbögen des Nutzers (toonfin/panda_ref/): stopp, haende_huefte, laessig, schockiert, zeigen_hand, skeptisch, analyse
    "stopp": ((313, 220, 245, 207), (308, 445)),
    "haende_huefte": ((315, 234, 245, 205), (336, 457)),
    "laessig": ((303, 247, 245, 201), (347, 466)),
    "schockiert": ((275, 222, 245, 204), (329, 452)),
    "zeigen_hand": ((271, 232, 245, 205), (309, 458)),
    "skeptisch": ((265, 216, 245, 211), (302, 437)),
    "analyse": ((254, 210, 245, 201), (303, 421)),
}
# Arme: Liste von (Polygon, Drehpunkt, Richtung) je Körperbild. Richtung: +1 = Winkel wie berechnet, −1 = gespiegelt
ARM = {
    "zeigestock": [([(545, 330), (560, 545), (640, 520), (788, 520), (788, 0), (600, 0)], (568, 505), 1)],
    "tipp_geben": [([(428, 278), (545, 278), (545, 478), (470, 492), (428, 470)], (488, 468), 1)],
    "daumen": [([(428, 278), (545, 278), (545, 478), (470, 492), (428, 470)], (488, 468), 1)],
    "winken": [([(400, 236), (536, 236), (536, 405), (448, 418), (400, 352)], (452, 400), 1)],
    "begeistert": [([(448, 276), (576, 276), (576, 418), (452, 418)], (492, 440), 1),
                   ([(22, 312), (140, 312), (140, 452), (22, 452)], (96, 460), -1)],
}
# Teil vor dem Kopf (Mikrofon + Hand)
FRONT = {
    "mikrofon": ([(205, 405), (365, 405), (365, 560), (310, 600), (300, 740), (165, 740), (150, 600), (205, 560)],
                 (280, 650)),
}
# Gesten-Pose → (Körperbild, Kopf-Spender)
# Nutzer: Augen immer offen → keinen Kopf mit zusammengekniffenen Augen (kaffee) verwenden
GESTURE = {"finger": ("tipp_geben", "tipp_geben"), "daumen": ("daumen", "daumen"),
           "winken": ("winken", "winken"), "jubel": ("begeistert", "selbstbewusst"),
           "kaffee": ("kaffee", "selbstbewusst")}
REST_UP = {"kaffee": 0}                                 # Kopfrand-Reste bis so weit über dem Hals-Punkt zum Kopf
SPARKLES = {"tipp_geben", "begeistert", "daumen"}       # grüne Glanz-Striche entfernen


def base_pose(pose):
    """`<pose>_l` = gespiegelte Variante (andere Hand / andere Seite)."""
    return pose[:-2] if pose.endswith("_l") else pose


def body_image(pose):
    pose = base_pose(pose)
    return GESTURE[pose][0] if pose in GESTURE else pose


def head_donor(pose):
    pose = base_pose(pose)
    return GESTURE[pose][1] if pose in GESTURE else pose


def _fur(a):
    r, b = a[..., 0].astype(int), a[..., 2].astype(int)
    return (r > 195) & (r - b > 14) & (a[..., 3] > 8)


def _poly(shape, pts):
    m = np.zeros(shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 1)
    return m.astype(bool)


def synth_daumen():
    """Daumen hoch: tipp_geben ohne Zeigefinger-Hand + Daumen-Hand aus hoodie_daumen als dunkler Handschuh."""
    a = np.asarray(Image.open(HERE / "panda" / "tipp_geben.png").convert("RGBA")).copy()
    h = np.asarray(Image.open(HERE / "panda" / "hoodie_daumen.png").convert("RGBA"))
    hand = _poly(a.shape, [(426, 276), (545, 276), (545, 447), (436, 447)])
    a[hand, 3] = 0
    x0, y0, x1, y1 = 398, 352, 488, 494
    box = h[y0:y1, x0:x1].astype(float)
    r, b = box[..., 0], box[..., 2]
    skin = (r > 140) & (r - b > 22) & (box[..., 3] > 8)
    skin = ndimage.binary_fill_holes(ndimage.binary_closing(skin, iterations=3))
    lab, n = ndimage.label(skin)
    skin = lab == (1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)))))
    m = ndimage.binary_dilation(skin, iterations=7) & (box[..., 3] > 8)
    lum = box[..., :3].mean(2)
    glove = np.clip((lum - 150) * 0.62, 6, 120)
    out = box.copy()
    out[skin, 0] = glove[skin] * 1.18
    out[skin, 1] = glove[skin] * 1.0
    out[skin, 2] = glove[skin] * 0.94
    out[..., 3] *= m
    spr = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    k = 1.28
    spr = spr.resize((round(spr.width * k), round(spr.height * k)), Image.LANCZOS)
    im = Image.fromarray(a, "RGBA")
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    lay.alpha_composite(spr, (int(486 - spr.width / 2), int(456 - spr.height)))
    im = Image.alpha_composite(im, lay)
    im.save(HERE / "panda" / "daumen.png")
    return im


def _src(img):
    if img == "daumen" and not (HERE / "panda" / "daumen.png").exists():
        synth_daumen()
    a = np.asarray(Image.open(HERE / "panda" / f"{img}.png").convert("RGBA")).copy()
    if img in SPARKLES:
        g = a[..., 1].astype(int)
        sp = (g > a[..., 0].astype(int) + 40) & (g > a[..., 2].astype(int) + 30)
        lab, n = ndimage.label(ndimage.binary_dilation(sp, iterations=2))
        for i in range(1, n + 1):                      # nur freistehende Striche (nicht z. B. Grafiken auf Tassen)
            m = lab == i
            if sp[m].sum() > 40:
                a[ndimage.binary_dilation(m, iterations=3), 3] = 0
    return a


@lru_cache(maxsize=None)
def masks(img):
    """(kopf, [arme], front, hals) als bool-Masken in Größe des Körperbilds."""
    a = _src(img)
    H, W = a.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    (cx, cy, rx, ry), (nx, ny) = HEAD[img]
    alpha = a[..., 3] > 8
    arms = []
    for poly, _, _ in ARM.get(img, []):                  # nur das zusammenhängende Arm-/Handstück (keine Wangen-Reste)
        m = _poly(a.shape, poly) & alpha
        lab, n = ndimage.label(m)
        if n > 1:
            m = lab == (1 + int(np.argmax(ndimage.sum(np.ones_like(lab), lab, range(1, n + 1)))))
        arms.append(m)
    excl = np.zeros_like(alpha)
    for m in arms:
        excl |= ndimage.binary_dilation(m, iterations=2)
    front = np.zeros_like(alpha)
    fur = _fur(a)
    if img in FRONT:
        front = _poly(a.shape, FRONT[img][0]) & alpha & ~ndimage.binary_dilation(fur & (yy < ny), iterations=2)
        front = ndimage.binary_opening(front, iterations=2)
        excl |= front
    # Kinnlinie je Spalte: unterstes Fell + Kontur (spaltenweise, weil die Brille das Fell teilt)
    fe = fur & (yy < ny + 14) & (np.abs(xx - cx) <= rx * 1.05) & ~excl
    chin = np.full(W, cy + 0.15 * ry)
    for x in np.where(fe.any(0))[0]:
        chin[x] = max(chin[x], np.nonzero(fe[:, x])[0].max() + 9)
    chin = ndimage.maximum_filter1d(chin, 9)
    cand = alpha & (yy <= chin[None, :]) & (yy < ny + 14) & ~excl
    lab, n = ndimage.label(cand)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        main = lab == (1 + int(np.argmax(sizes)))
        near = ndimage.binary_dilation(main, iterations=14)
        keep = [i for i in range(1, n + 1) if (near & (lab == i)).any()]
        head = np.isin(lab, keep)                     # lose Fellspitzen/Konturreste direkt am Kopf gehören dazu
    else:
        head = cand
    head = ndimage.binary_fill_holes(head)
    # Reste am Kopfrand (Wangen-Kontur unterhalb der Kinnlinie, lose Strähnen) → zum Kopf, solange klar über den Schultern
    for _ in range(3):
        add = alpha & ~head & ~excl & ndimage.binary_dilation(head, iterations=10) & (yy < ny - REST_UP.get(img, 25))
        if not add.any():
            break
        head |= add
    head = ndimage.binary_fill_holes(head)
    lab, n = ndimage.label(head)                         # winzige lose Krümel nicht mitbewegen (werden gelöscht)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        head = np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z >= 250])
    # Hals: Band unter dem Kinn (nicht nach unten erodiert → kein Spalt beim Kopfheben), seitlich schmaler
    hw = 0.5 * rx
    neck = head & (yy > ny - 0.55 * ry) & (np.abs(xx - nx) < hw)
    neck = ndimage.binary_erosion(neck, iterations=4, border_value=0) | (neck & (yy > ny - 40))
    neck &= ndimage.binary_erosion(head, iterations=3)
    return head, arms, front, neck


def _soft(m, r=2.0):
    return np.clip(ndimage.gaussian_filter(m.astype(float), r) * 1.6 - 0.3, 0, 1)


@lru_cache(maxsize=None)
def body(img, keep_head=False, keep_arms=False):
    """Körper ohne Arm-Kerne (Rand am Drehpunkt bleibt → keine Naht). keep_head: Kopf bleibt im Körperbild
    (der sprechende Kopf liegt deckungsgleich darüber → Kopf und Hals sind immer eins)."""
    a = _src(img)
    head, arms, front, neck = masks(img)
    out = a.astype(float)
    if not keep_head:
        cut = ndimage.binary_dilation(head, iterations=2) & ~neck
        out[..., 3] *= 1 - _soft(cut, 1.0)
        fur_col = np.median(a[_fur(a) & head][:, :3], axis=0)
        out[neck, :3] = fur_col                     # Hals einfarbig im Fellton (kein alter Mund sichtbar)
        out[neck, 3] = 255
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    for m, (_, (px, py), _) in ([] if keep_arms else zip(arms, ARM.get(img, []))):
        core = ndimage.binary_dilation(m, iterations=3) & (np.hypot(xx - px, yy - py) > 34)
        out[..., 3] *= 1 - _soft(core, 1.5)
    lab, n = ndimage.label(out[..., 3] > 20)               # Krümel (Glanzstrich-Reste) entfernen
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        small = np.isin(lab, [i + 1 for i, z in enumerate(sizes) if z < 700])
        out[ndimage.binary_dilation(small, iterations=2), 3] = 0
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def part(img, m, soft=1.0):
    """Teil aus einem fertigen Bild (Körperbild oder pandarig.face) ausschneiden → (Bild, bbox)."""
    a = np.asarray(img).astype(float).copy()
    a[..., 3] *= _soft(m, soft) if soft else m
    ys, xs = np.nonzero(m)
    bb = (max(0, xs.min() - 4), max(0, ys.min() - 4), min(a.shape[1], xs.max() + 5), min(a.shape[0], ys.max() + 5))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").crop(bb), bb


def head_fit(pose):
    """Kopf-Spender → Zielkörper: Skalierung k (Kopfbreite) und Hals-Punkte (Spender, Ziel)."""
    bi, dn = body_image(pose), head_donor(pose)
    hb, hd = masks(bi)[0], masks(dn)[0]
    wb = np.nonzero(hb.any(0))[0]; wd = np.nonzero(hd.any(0))[0]
    k = 1.0 if bi == dn else (wb[-1] - wb[0]) / (wd[-1] - wd[0])
    return k, HEAD[dn][1], HEAD[bi][1]


def compose(pose, head_img=None, head_rot=0.0, head_dy=0, arm_rot=0.0):
    """Ganzes Bild aus Teilen (für Prüfbilder): Kopf um den Hals gedreht/verschoben, Arme gedreht."""
    bi, dn = body_image(pose), head_donor(pose)
    b = body(bi)
    st = Image.new("RGBA", b.size, (0, 0, 0, 0))
    st.alpha_composite(b)
    src = Image.fromarray(_src(bi), "RGBA")
    _, arms, front, _ = masks(bi)
    for m, (_, (px, py), sg) in zip(arms, ARM.get(bi, [])):
        im, bb = part(src, m)
        lay = Image.new("RGBA", b.size, (0, 0, 0, 0)); lay.alpha_composite(im, bb[:2])
        st.alpha_composite(lay.rotate(arm_rot * sg, center=(px, py), resample=Image.BICUBIC))
    hsrc = head_img or Image.fromarray(_src(dn), "RGBA")
    him, hbb = part(hsrc, masks(dn)[0])
    k, (dx, dy), (tx, ty) = head_fit(pose)
    him = him.resize((round(him.width * k), round(him.height * k)), Image.LANCZOS)
    ox, oy = tx - (dx - hbb[0]) * k, ty - (dy - hbb[1]) * k + head_dy
    lay = Image.new("RGBA", b.size, (0, 0, 0, 0)); lay.alpha_composite(him, (int(round(ox)), int(round(oy))))
    st.alpha_composite(lay.rotate(head_rot, center=(tx, ty + head_dy), resample=Image.BICUBIC))
    if front.any():
        im, bb = part(src, front)
        st.alpha_composite(im, bb[:2])
    return st


def preview(pose, out):
    """Prüfbild: Masken | Körper allein | ruhig | Kopf ±6°/gehoben, Arm gedreht."""
    bi = body_image(pose)
    a = _src(bi)
    head, arms, front, neck = masks(bi)
    vis = a.copy()
    vis[head, 0] = 255
    for m in arms:
        vis[m, 2] = 255
    vis[front, 1] = 255
    vis[neck, 1] = 160
    b = body(bi)
    tiles = [Image.fromarray(vis, "RGBA"), b, compose(pose), compose(pose, head_rot=6, head_dy=-7, arm_rot=-10),
             compose(pose, head_rot=-6, head_dy=6, arm_rot=8)]
    sheet = Image.new("RGBA", (b.width * len(tiles), b.height), "white")
    for i, t in enumerate(tiles):
        bg = Image.new("RGBA", b.size, (232, 238, 246, 255) if i == 1 else (255, 255, 255, 255))
        bg.alpha_composite(t)
        sheet.paste(bg, (i * b.width, 0))
    sheet.convert("RGB").save(out)
