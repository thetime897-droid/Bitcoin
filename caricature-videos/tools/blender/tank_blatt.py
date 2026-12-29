"""Kalenderblatt „29“: Lage je Zeitpunkt nach dem Zugreifen (ohne bpy). Blender, Regie und Panda-Hand rechnen alle hiermit, deshalb klebt die Hand am Papier."""
import math

import numpy as np

B, H = 0.62, 0.78                       # Blattgröße in Metern
BILDER, FPS = 42, 30                    # Bildfolge ab dem Zugreifen
LOS = 0.27                              # Hand lässt los
# Zeit, Ecke unten links (x, y, z), Neigung (unten zum Betrachter), Rolle im Bild, Drehung um die Hochachse, Wölbung
_K = np.array([
    (0.00, .105, .455, 1.240, 3, 0, 0, .10),
    (0.05, .100, .425, 1.225, 9, -1, 2, .16),
    (0.11, .098, .360, 1.170, 19, -5, 6, .30),
    (0.19, .115, .290, 1.070, 27, -10, 10, .34),
    (0.27, .140, .235, .965, 30, -14, 12, .26),
    (0.45, .255, .110, .840, 12, -4, 4, -.10),            # losgelassen: segelt nach vorn an der Kamera vorbei (nicht in die Tonne dahinter)
    (0.70, .390, -.260, .660, -22, 14, -8, -.22),
    (0.95, .440, -.600, .340, 14, 6, 10, .20),
    (1.25, .420, -.860, -.100, 32, -12, 14, .22),
    (1.55, .460, -.960, -.620, 10, 4, 0, -.1)])
_T, _W = _K[:, 0], _K[:, 1:]; _M = np.gradient(_W, _T, axis=0)


def _p(t):
    i = min(max(int(np.searchsorted(_T, t, "right")) - 1, 0), len(_T) - 2); h = _T[i + 1] - _T[i]; u = (t - _T[i]) / h; a, b = u * u * (3 - 2 * u), u * (1 - u)
    return _W[i] * (1 - a) + _W[i + 1] * a + h * b * ((1 - u) * _M[i] - u * _M[i + 1])


def flaeche(t, nx=14, ny=26):
    """→ Punkte (ny+1, nx+1, 3): Zeile 0 = Unterkante, Spalte 0 = links"""
    x, y, z, nei, rol, hoch, k = _p(min(max(t, 0.0), _K[-1, 0])); u, v = np.meshgrid(np.linspace(0, B, nx + 1), np.linspace(0, H, ny + 1)); w = v / H
    # Wölbung um die Querachse und ein leichter Schwung zur freien Ecke
    d = k * (w ** 2) * H * .55 + k * .35 * (u / B) * (1 - w) * .25; P = np.stack([u, d * 0 - (0) + d, v * (1 - .12 * k * k)], -1)
    a, b, c = (math.radians(q) for q in (nei, rol, hoch)); Rx = np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    P = P @ (Rz @ Ry @ Rx).T + (x, y, z); s = np.clip((2.02 - P[..., 2]) / .78, 0, 1); q = np.clip((P[..., 0] - .105) / .62, 0, 1)                    # nie in den Block darunter (Blatt „30“, vorn leicht abstehend)
    P[..., 1] = np.minimum(P[..., 1], np.where((P[..., 2] > 1.2) & (P[..., 0] < .8), .515 - (.10 - .045 * q) * s ** 3 - .008, .57)); return P


def ecke(t): return _p(min(max(t, 0.0), _K[-1, 0]))[:3]
def griff(t):
    """Punkt etwas innerhalb der Ecke, an dem die Finger zupacken"""
    P = flaeche(t); return P[1, 0] * .55 + P[2, 1] * .45
