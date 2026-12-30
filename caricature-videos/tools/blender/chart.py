"""Börsenchart in echt: glänzende grüne und rote Balken auf der weißen Bühne, dahinter feine Hilfslinien mit Werten (Nutzer, 30.12.2026: bei Geld, Aktien, Steuern).
Kurs in Euro → Höhe: z = z0 + wert * k. Nur geprüfte Werte zeigen; Dochte nur bei Beispielkursen (für echte Kurse sonst Hoch und Tief belegen)."""
import numpy as np
import real as r
GRUEN, ROT, BLAU, GRAU = "#0C9A55", "#D01C2C", "#1F5FD0", "#9AA3B0"


def ST(f): return r.stoff("chart" + f[1:], f, .24, relief=0, fleck=0, lack=.7)
def balken(x, z0, z1, b, farbe, y=0., tief=None, fase=.0022): t = (tief or b) / 2; z0, z1 = min(z0, z1), max(z0, z1); z1 = max(z1, z0 + .0022); return r.kasten(x - b / 2, x + b / 2, y - t, y + t, z0, z1, ST(farbe), min(fase, (z1 - z0) * .3))
def docht(x, z0, z1, farbe, y=0., d=.0013): return r.zyl(x, y, z0, z1, d, ST(farbe), n=16)


def kerzen(D, x0, dx, z0, k, b=.70, y=0., tief=None):
    """D: Liste (auf, zu) oder (auf, hoch, tief, zu)"""
    for i, d in enumerate(D):
        a, c = d[0], d[-1]; f = GRUEN if c >= a else ROT; balken(x0 + i * dx, z0 + a * k, z0 + c * k, b * dx, f, y, tief)
        if len(d) == 4: docht(x0 + i * dx, z0 + d[2] * k, z0 + d[1] * k, f, y, max(.0011, dx * .045))


def linien(werte, x0, x1, z0, k, y=.075, text=None, h=.0185):
    """Hilfslinien hinter den Balken, Werte rechts wie in der Börsen-App"""
    L, T = r.stoff("linie", "#B9C0CB", .5, relief=0, fleck=0), r.stoff("linientext", "#343B47", .6, relief=0, fleck=0)
    for w in werte:
        z = z0 + w * k; r.rohr([(x0, y, z), (x1, y, z)], .0009, L, 8, False)
        if text: r.schrift(text(w), x1 + .037, y, z, h, T, tief=.0004)


def beispielkurs(n, von, bis, saat=3, unruhe=.05):
    """erfundener Verlauf (immer als Beispielkurs beschriften)"""
    q = np.random.default_rng(saat); w = np.linspace(von, bis, n + 1); s = abs(von - bis); w[1:-1] += q.normal(0, unruhe * s, n - 1); return [(w[i], max(w[i], w[i + 1]) + abs(q.normal(0, .035 * s)), min(w[i], w[i + 1]) - abs(q.normal(0, .035 * s)), w[i + 1]) for i in range(n)]


def geist(x, z0, z1, b, farbe=ROT, y=0., tief=None):
    """durchsichtiger Balken mit Kanten: ist da, zählt aber nicht (oder ist schon verrechnet)"""
    import bpy
    n = "geist" + farbe[1:]
    if n not in r.M:
        m = bpy.data.materials.new(n); r.M[n] = m; k = r.K(m); k.b.inputs["Base Color"].default_value = (*r.rgb(farbe), 1); k.b.inputs["Alpha"].default_value = .13; k.b.inputs["Roughness"].default_value = .2
    t = (tief or b) / 2; z0, z1 = min(z0, z1), max(z0, z1); r.kasten(x - b / 2, x + b / 2, y - t, y + t, z0, z1, r.M[n], .0005); E = ST(farbe); X, Y = (x - b / 2, x + b / 2), (y - t, y + t)
    for u in X: [r.rohr([(u, v, z0), (u, v, z1)], .0011, E, 8, False) for v in Y]; [r.rohr([(u, Y[0], z), (u, Y[1], z)], .0011, E, 8, False) for z in (z0, z1)]
    for v in Y: [r.rohr([(X[0], v, z), (X[1], v, z)], .0011, E, 8, False) for z in (z0, z1)]


def nulllinie(z, x0=-.27, x1=.27, tief=.09): return r.kasten(x0, x1, -tief / 2, tief / 2, z - .003, z + .003, ST("#1E2430"), .0014)
