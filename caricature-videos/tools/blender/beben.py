"""Börsenbeben, Einstieg: Panda steht auf dem Kurs-Balken, stürzt mit ihm ab und wird vom Ölfass hochgeschossen. Eine Bahn für Blender, Panda und Kamera (ohne bpy)."""
import math
HOCH, FASS, AB = .38, .22, .42                                                     # Balken zu Beginn, Höhe des Fasses (m)
kl = lambda u: min(1., max(0., u))
a3 = lambda u: 1 - (1 - kl(u)) ** 3
sm = lambda u: kl(u) ** 2 * (3 - 2 * kl(u))
def faellt(t, t0, d, prall=.10):
    """0 → 1: freier Fall bis t0 + d, dann ein kleiner Nachfederer"""
    u = (t - t0) / d
    if u <= 0: return 0.
    return u * u if u < 1 else 1 - prall * math.sin(math.pi * kl((u - 1) / .6)) * (1 if u < 1.6 else 0)
def balken(t, E): return max(.0, HOCH - .17 * faellt(t, .02, .22) - .10 * faellt(t, E["börsenbeben"] + .02, .22))
def t_oel(E): return E["öl"] - .05
def t_ab(E): return E["hoch"] - .26
def fass(t, E):
    """Oberkante des Fasses; am Ende setzt es den Panda weich auf dem Boden ab"""
    s = sinkt(t, E); return _hoch(min(t, t_ab(E)), E) * (1 - s) - .03 * s
def _hoch(t, E):
    o = t_oel(E); return (FASS + .02) * a3((t - o) / .24) + .36 * a3((t - E["schießt"] - .02) / .62) + .04 * sm((t - E["schießt"] - .5) / 1.0)
def sinkt(t, E): return sm((t - t_ab(E)) / AB)
def fuss(t, E): return max(0., balken(t, E) if t < t_oel(E) else max(balken(t_oel(E), E), fass(t, E)) if t < t_ab(E) else fass(t, E))
def kamera(E, abstand=.17, traege=.42, n=1 / 60):
    """Höhe der Kamera: läuft dem Sturz träge nach, steigt mit dem Schub sofort mit → [(t, z)]"""
    z = fuss(0, E) + abstand; L = []; t = 0.
    while t < t_ab(E) + AB + .02: q = fuss(t, E) + abstand; z += (q - z) * n / (traege if q < z and t < t_ab(E) else .05); z = max(z, q - .006) if t < t_ab(E) else q; L.append((round(t, 3), z)); t += n
    return L[::3]
def schild(t, E): return (0., -.09, fass(t, E) - FASS - .065)                   # Platz für „+10 %“ auf der Säule
