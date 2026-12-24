#!/usr/bin/env python3
"""Prüft die TikTok-Safezone: legt die Bedienfläche über Standbilder und baut einen Kontrollbogen.

    python3 tools/safezone.py AUS.png BILD BILD …       (rot = von TikTok verdeckt, grüner Rahmen = alles Wichtige gehört hier hinein)
Zone: TikTok-Vorlage für 1080×1920 (tools/vorlagen/tiktok-safezone.png, Paket vertical-safe-zones, MIT; dieselben Maße nennen mehrere Seiten,
die TikToks eigene Datei für In-Feed-Anzeigen ausgemessen haben): oben 240, unten 660, Seiten 120, ab y 840 rechts 300 frei.
"""
import sys

import cv2
import numpy as np

RAHMEN = np.array([(120, 240), (960, 240), (960, 840), (780, 840), (780, 1260), (120, 1260)])     # oben Reiter/Suche, rechts Knöpfe, unten Name, Text, Musik


def main():
    o = []
    for f in sys.argv[2:]:
        im = cv2.resize(cv2.imread(f), (1080, 1920), interpolation=cv2.INTER_AREA); m = np.ones((1920, 1080), "f4"); cv2.fillPoly(m, [RAHMEN], 0.0)
        im = (im * (1 - 0.3 * m[..., None]) + np.array([60, 60, 235], "f4") * 0.3 * m[..., None]).astype(np.uint8); cv2.polylines(im, [RAHMEN], True, (70, 170, 40), 5)
        for y in (940, 1124, 1296, 1474, 1636, 1823): cv2.circle(im, (983, y), 44, (255, 255, 255), 5)          # Profilbild, Herz, Kommentar, Merken, Teilen, Musik
        cv2.rectangle(im, (180, 6), (1020, 108), (255, 255, 255), 5); o.append(cv2.resize(im, (432, 768), interpolation=cv2.INTER_AREA))
    while len(o) % 6 and len(o) > 6: o.append(np.full_like(o[0], 255))
    n = min(6, len(o)); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(o[i:i + n]) for i in range(0, len(o), n)]))


if __name__ == "__main__":
    main()
