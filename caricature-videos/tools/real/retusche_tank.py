"""Fremde Aufschrift am Feuerlöscher-Sockel übermalen (Modell stammt aus Korea): python3 tools/real/retusche_tank.py PLATTE.png x0 y0 x1 y1"""
import sys
import cv2
import numpy as np
p, (x0, y0, x1, y1) = sys.argv[1], map(int, sys.argv[2:6]); i = cv2.imread(p, -1); a = i[y0:y1, x0:x1]; f = a.astype("f4"); rot = (f[..., 2] > 2.6 * f[..., 1]).astype("u1"); c = np.ones((int(sys.argv[6]) if len(sys.argv) > 6 else 13,) * 2, "u1"); voll = cv2.erode(cv2.morphologyEx(cv2.copyMakeBorder(rot, 20, 20, 20, 20, cv2.BORDER_CONSTANT), cv2.MORPH_CLOSE, c)[20:-20, 20:-20], np.ones((3, 3), "u1")); m = cv2.dilate(voll & (1 - rot), np.ones((3, 3), "u1")) & voll      # Helles innerhalb der roten Fläche
g = cv2.inpaint((a / 257).astype("u1"), m, 5, cv2.INPAINT_TELEA).astype("f4") * 257; w = cv2.GaussianBlur(m.astype("f4"), (0, 0), 1)[..., None].clip(0, 1); w = np.maximum(w, m[..., None]); i[y0:y1, x0:x1] = (f * (1 - w) + g * w).astype("u2"); cv2.imwrite(p, i); print(int(m.sum()), "Punkte")
