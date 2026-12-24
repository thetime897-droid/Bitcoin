#!/usr/bin/env python3
"""Prüft die TikTok-Safezone: legt die Bedienfläche über Standbilder und baut einen Kontrollbogen.

    python3 tools/safezone.py AUS.png BILD.jpeg BILD.jpeg …       (rot = von TikTok verdeckt, grün = alles Wichtige gehört hier hinein)
Bereich bei 1080×1920: x 60–920, y 240–1440 (oben Reiter, rechts Knöpfe, unten Name, Text, Musik).
"""
import sys

import cv2
import numpy as np

B = (60, 240, 920, 1440)
o = []
for f in sys.argv[2:]:
    im = cv2.resize(cv2.imread(f), (1080, 1920), interpolation=cv2.INTER_AREA); m = np.ones((1920, 1080, 1), "f4"); m[B[1]:B[3], B[0]:B[2]] = 0
    im = (im * (1 - 0.3 * m) + np.array([60, 60, 235], "f4") * 0.3 * m).astype(np.uint8); cv2.rectangle(im, B[:2], B[2:], (70, 170, 40), 5); o.append(cv2.resize(im, (432, 768), interpolation=cv2.INTER_AREA))
while len(o) % 6 and len(o) > 6: o.append(np.full_like(o[0], 255))
n = min(6, len(o)); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[i:i + n]) for i in range(0, len(o), n)]))
