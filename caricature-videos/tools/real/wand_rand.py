"""Wandplatte seitlich verlängern: python3 tools/real/wand_rand.py PLATTENORDNER FREI RAND
Bei schnellen Schwenks spiegelt realcomp.py den Rand; ein Gegenstand in der Mitte erscheint dann doppelt. Hier wird nur der äußere Streifen (Anteil FREI der Breite, reine Wand)
hin und her gespiegelt und um RAND Punkte je Seite angesetzt. Nur für ebene Wände (Tiefe quer konstant)."""
import sys
from pathlib import Path

import cv2
import numpy as np

p, frei, n = Path(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3])


def breit(a):
    w = a.shape[1]; s = int(w * frei); i = np.arange(1, n + 1); k = np.abs((i + s) % (2 * s) - s); return np.concatenate([a[:, k[::-1]], a, a[:, w - 1 - k]], 1)


for f in sorted(p.glob("fest_*.png")): cv2.imwrite(str(f), breit(cv2.imread(str(f), cv2.IMREAD_UNCHANGED)))
for f in sorted(p.glob("fest_*_z.npy")): np.save(f, breit(np.load(f)))
