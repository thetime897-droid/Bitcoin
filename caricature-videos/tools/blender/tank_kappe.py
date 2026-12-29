"""Bewegung des Tankdeckels (Szene „deckel“), gemeinsam für Bild (regie_tank.py) und Pandahand (Anker): hängen, hochschwenken, zudrehen und zurück"""
import math

BILDER = 24
X, Z = .25, 1.12; Y = .5 + .16 * ((Z - 1.28) / .9) ** 2; HALT = (X + .02, Y + .05, Z - .06)
_s = lambda u, p, q: (lambda w: w * w * (3 - 2 * w))(min(1, max(0, (u - p) / (q - p))))


def ort(u):
    """Mitte des Deckels und Drehung (Umdrehungen) bei u = 0 (hängt) bis 1 (fest zu); dieselbe Formel wie in real_tankfilm.deckel"""
    h, e, k = _s(u, 0, .42), _s(u, .40, .80), _s(u, .36, 1); return (X - .035 * (1 - h), Y - .030 - .060 * math.sin(math.pi * min(1, u / .62)) * (1 - e) + .070 * e, Z - .150 * (1 - h)), k


def lauf(t, E):
    r = lambda a, b: min(1, max(0, (t - a) / (b - a))); return r(E["zuab"], E["zubis"]) - r(E["aufab"], E["aufbis"])


def pendel(t, E):
    """Grad: baumelt am Bändchen, solange niemand ihn hält"""
    a = 5.5 * math.sin(4.1 * t) * math.exp(-.30 * max(0, t - E["neue"])) + 1.2 * math.sin(2.3 * t); b = 9 * math.sin(6.2 * (t - E["aufbis"])) * math.exp(-1.7 * max(0, t - E["aufbis"])); return a * (1 - _s(t, E["zuab"] - .30, E["zuab"] - .06)) if t < E["zuab"] else b if t > E["aufbis"] else 0.0


def griff(t, E):
    (x, y, z), _ = ort(lauf(t, E)); a = math.radians(pendel(t, E)); dx, dz = x - HALT[0], z - HALT[2]; return HALT[0] + dx * math.cos(a) + dz * math.sin(a), y - .034, HALT[2] - dx * math.sin(a) + dz * math.cos(a)
