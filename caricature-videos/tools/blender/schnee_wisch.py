"""Hand wischt den Schnee von der Zeitung (Szene „zeitung“): eine Bahn für Bild (regie_schnee.py) und Pandahand (Anker)."""
import math

TISCH = .788
WEG = [(-.30, .10), (.27, .085), (.20, -.04), (-.25, -.055), (-.17, -.18), (.30, -.21)]             # drei Züge über die Zeitung (x, y)
RING = (.014, .021, .180, .047)                                                                      # Kringel um „30 Zentimeter“: Mitte und Halbachsen
_s = lambda u: (lambda w: w * w * (3 - 2 * w))(min(1, max(0, u)))


def zeiten(E): a = E["wischt"]; return [a, a + .42, a + .56, a + .98, a + 1.12, a + 1.58]


def wisch(t, E):
    Z = zeiten(E)
    if t <= Z[0]: return (*WEG[0], TISCH)
    for (a, b), (p, q) in zip(zip(Z, Z[1:]), zip(WEG, WEG[1:])):
        if t < b: u = _s((t - a) / (b - a)); return p[0] + (q[0] - p[0]) * u, p[1] + (q[1] - p[1]) * u, TISCH + .010 * math.sin(math.pi * u)
    return (*WEG[-1], TISCH)


def ring(t, E):
    """Stiftspitze malt einen Kringel"""
    u = _s((t - E["kringel"]) / .62); w = -2.3 - u * 6.75; g = 1 + .06 * u; return RING[0] + RING[2] * g * math.cos(w), RING[1] + RING[3] * g * math.sin(w) + .03 * RING[2] * math.cos(w), TISCH - .006


def hand(t, E): return wisch(t, E) if t < E["kringel"] - .55 else ring(t, E)
