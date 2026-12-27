"""Story-Orte „Panda investiert Talks: Tauben-Drohne“ (8 Stationen, Kino-Licht) + Bausteine: haut (weicher Körper), drohne, ratte, bueste. Taube: vogel.py

    /tmp/claude-0/bpyenv/bin/python tools/blender/worlds9.py OUTDIR [--only a,b]
Roter Faden: dieselbe Taube. Technik wird sachlich gezeigt (kein Blut, keine Verletzung), kein Firmenlogo, kein Porträt.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import worlds8 as w8  # noqa: E402
from vogel import kabel, taube  # noqa: E402

w, w2, w5, w6, w7 = w8.w, w8.w2, w8.w5, w8.w6, w8.w7
w.R.clear()
room, INK, TAU, skyline, rd, fassade = w.room, w.INK, w.TAU, w2.skyline, w8.rd, w5.fassade
WHITE, GOLD, RED, GREEN, BLUE, PASTELL = w6.WHITE, w6.GOLD, w6.RED, w6.GREEN, w6.BLUE, w6.PASTELL
mensch, rrect, blatt, loft, glatt, platte, schild, sup, blase = w6.mensch, w6.rrect, w6.blatt, w6.loft, w6.glatt, w7.platte, w7.schild, w8.sup, w7.blase
SCHALE, GRAU, DUNKEL, LICHT = w8.SCHALE, w8.GRAU, w8.DUNKEL, w8.LICHT


def kurve(u, A):
    """Weiche Kurve durch alle Punkte ohne Überschwingen (monotone Hermite-Kurve) → f(t)"""
    A = np.asarray(A, float); h = np.diff(u)[:, None]; d = np.diff(A, axis=0) / h; m = np.zeros_like(A); a, b = d[:-1], d[1:]; g = a * b > 0; m[1:-1][g] = (2 * a * b / np.where(g, a + b, 1))[g]; m[0], m[-1] = d[0], d[-1]
    def f(t):
        t = np.asarray(t, float); i = np.clip(np.searchsorted(u, t, "right") - 1, 0, len(u) - 2); H = h[i]; q = ((t - u[i])[:, None]) / H
        return (1 + 2 * q) * (1 - q) ** 2 * A[i] + q * (1 - q) ** 2 * H * m[i] + q * q * (3 - 2 * q) * A[i + 1] + q * q * (q - 1) * H * m[i + 1]
    return f


def haut(r, x, y, z, k, S, m=9, n=30):
    """Weicher Körper: S = [(y, z, Breite, Dicke, Farbe)] entlang der Mittellinie; Farbe gilt bis zum nächsten Punkt"""
    A = np.array([q[:4] for q in S], float); u = np.r_[0, np.cumsum(np.hypot(np.diff(A[:, 0]), np.diff(A[:, 1])))]; f = kurve(u, A); t = np.unique(np.concatenate([np.linspace(a, b, m) for a, b in zip(u, u[1:])]))
    P = f(t); D = np.gradient(P, t, axis=0); L = np.hypot(D[:, 0], D[:, 1]) + 1e-9; ny, nz = -D[:, 1] / L, D[:, 0] / L; a = np.arange(n) * TAU / n
    V = np.stack([x + k * P[:, 2:3] * np.cos(a), y + k * (P[:, 0:1] + ny[:, None] * P[:, 3:4] * np.sin(a)), z + k * (P[:, 1:2] + nz[:, None] * P[:, 3:4] * np.sin(a))], -1)
    N = np.cross(np.roll(V, -1, 1) - np.roll(V, 1, 1), np.gradient(V, axis=0)); N /= np.linalg.norm(N, axis=-1, keepdims=True) + 1e-9; C = V.mean(1, keepdims=True); N *= np.sign((N * (V - C)).sum(-1).mean())
    for i in range(len(S) - 1):
        J = np.flatnonzero((t >= u[i] - 1e-9) & (t <= u[i + 1] + 1e-9)); v, g = V[J].reshape(-1, 3), N[J].reshape(-1, 3)
        glatt(r, [tuple(q) for q in v], [tuple(q) for q in g], [q for j in range(len(J) - 1) for e in range(n) for q in ((j * n + e, j * n + (e + 1) % n, (j + 1) * n + (e + 1) % n), (j * n + e, (j + 1) * n + (e + 1) % n, (j + 1) * n + e))], S[i][4])


def drohne(r, x, y, z, k=1.0, akku=None, c="#EEF2FA"):
    """Quadrokopter von vorn, Breite rund 2,6 k; akku = Ereignis, zu dem die Anzeige leer wird"""
    sup(r, x, y, z, 0.42 * k, 0.55 * k, 0.20 * k, c, 0.5, 0.5, 40); r.sph(x, y - 0.50 * k, z - 0.16 * k, 0.13 * k, DUNKEL, n=22); r.disc(x, y - 0.64 * k, z - 0.16 * k, 0.06 * k, "#3E7BE8", n=22, edge=0)
    for s in (-1, 1):
        for q in (-1, 1):
            X, Yy = x + s * 0.95 * k, y + q * 0.75 * k; r.pipe([(x + s * 0.3 * k, y + q * 0.25 * k, z + 0.04 * k), (X, Yy, z + 0.14 * k)], 0.06 * k, GRAU, n=12); r.cyl(X, Yy, z + 0.02 * k, z + 0.27 * k, 0.09 * k, DUNKEL, n=18, edge=0)
            with r.part(("spin", "z", (X, Yy, z), 1100 * s * q, 40 * s)): sup(r, X, Yy, z + 0.30 * k, 0.52 * k, 0.05 * k, 0.014 * k, "#5A6786", 1, 1, 22)
        r.pipe([(x + s * 0.26 * k, y, z - 0.12 * k), (x + s * 0.36 * k, y, z - 0.46 * k)], 0.03 * k, GRAU, n=8); r.pipe([(x + s * 0.36 * k, y - 0.4 * k, z - 0.46 * k), (x + s * 0.36 * k, y + 0.4 * k, z - 0.46 * k)], 0.03 * k, GRAU, n=8)
    if akku:
        b, f = z + 0.95 * k, y - 0.12 * k; sup(r, x, y, b, 0.58 * k, 0.10 * k, 0.29 * k, DUNKEL, 0.2, 0.3, 30); r.box(x + 0.58 * k, x + 0.66 * k, y - 0.06 * k, y + 0.06 * k, b - 0.1 * k, b + 0.1 * k, DUNKEL, 0); blatt(r, f, rrect(x, b, 1.02 * k, 0.44 * k, 0.05 * k), WHITE)
        for i in range(4):
            with r.part(("an", -9.0, f"{akku}{-0.30 * i:+.2f}")): blatt(r, f - 0.01, rrect(x + (-0.37 + 0.247 * i) * k, b, 0.20 * k, 0.33 * k, 0.03 * k), [RED, GOLD, GREEN, GREEN][i])
        with r.part(("an", akku), ("blink", (x, y, b), 2.2, 0)): blatt(r, f - 0.012, rrect(x - 0.40 * k, b, 0.09 * k, 0.33 * k, 0.03 * k), RED)


def ratte(r, x, y, z, k=1.0):
    """Laborratte, schaut nach −y, sitzt; Höhe rund 1,5 k"""
    F, H = "#C9CDD6", "#F2B7B4"; Y, Z = (lambda v: y + v * k), (lambda v: z + v * k); kabel(r, [(x + 0.1 * k, Y(0.55), Z(0.15)), (x + 0.6 * k, Y(0.75), Z(0.08)), (x + 1.05 * k, Y(0.45), Z(0.10)), (x + 1.35 * k, Y(0.05), Z(0.22))], 0.045 * k, H)
    haut(r, x, y, z, k, [(0.62, 0.30, 0.10, 0.10, F), (0.42, 0.40, 0.40, 0.36, F), (0.08, 0.52, 0.46, 0.44, F), (-0.22, 0.82, 0.34, 0.33, F), (-0.32, 1.02, 0.28, 0.27, F), (-0.34, 1.10, 0.15, 0.15, F)]); sup(r, x, Y(-0.30), Z(0.52), 0.27 * k, 0.20 * k, 0.34 * k, "#EEF0F4", 1, 1, 30)
    haut(r, x, y, z, k, [(0.02, 1.20, 0.03, 0.03, F), (-0.08, 1.20, 0.22, 0.22, F), (-0.32, 1.17, 0.30, 0.28, F), (-0.62, 1.07, 0.17, 0.16, F), (-0.84, 1.00, 0.07, 0.07, F), (-0.89, 0.995, 0.02, 0.02, F)]); r.sph(x, Y(-0.88), Z(1.01), 0.055 * k, "#EE8E94", n=18)
    for s in (-1, 1):
        r.cyl(x + s * 0.27 * k, Z(1.45), Y(-0.20), Y(-0.15), 0.19 * k, F, axis="y", n=30, edge=0); r.disc(x + s * 0.27 * k, Y(-0.205), Z(1.45), 0.135 * k, H, n=28, edge=0); r.sph(x + s * 0.155 * k, Y(-0.565), Z(1.20), 0.055 * k, "#15161C", n=20); r.sph(x + s * 0.155 * k - 0.015 * k, Y(-0.615), Z(1.22), 0.015 * k, WHITE, n=10)
        [r.ln((x + s * 0.07 * k, Y(-0.80), Z(0.98)), (x + s * 0.42 * k, Y(-0.76), Z(0.92 + 0.07 * q)), 1.1, "#8A8F9C") for q in range(3)]; r.sph(x + s * 0.23 * k, Y(-0.42), Z(0.07), 0.09 * k, H, sy=1.7, sz=0.7, n=16)
        with r.part(("hinher", (0, 0, -0.26 * k), "jaR-0.04" if s > 0 else "neinR-0.04", 0.12, "jaR+0.2" if s > 0 else "neinR+0.2", 0.2)): r.pipe([(x + s * 0.29 * k, Y(-0.26), Z(0.72)), (x + s * 0.55 * k, Y(-0.62), Z(0.60))], 0.065 * k, F, n=14); r.sph(x + s * 0.57 * k, Y(-0.66), Z(0.59), 0.08 * k, H, n=16)
    r.cyl(x, Y(-0.16), Z(1.42), Z(1.50), 0.12 * k, DUNKEL, n=28, edge=0); r.sph(x, Y(-0.16), Z(1.53), 0.04 * k, LICHT, n=14)


def etikett(r, x, y, z, t, b, s, c, ziel, ev):
    """Beschriftung mit Linie zum Bauteil"""
    with r.part(("auf", (x, y, z), ev, "s")): sup(r, x, y + 0.08, z, b / 2, 0.08, 0.40, c, 0.15, 0.3, 30); r.text(t, x, y - 0.02, z, s, WHITE, 0.01, edge=0)
    with r.part(("an", ev)): r.pipe([(x, y + 0.1, z - 0.4 if ziel[2] < z else z + 0.4), ziel], 0.03, c, n=8); r.sph(*ziel, 0.08, c, n=14)


def busch(r, x, y, z, k, c="#4FAE7B", n=14):
    """Buschwerk für den unscharfen Vordergrund"""
    for i in range(n): a = i * 2.4; q = math.sqrt((i + 0.5) / n); r.sph(x + 1.05 * k * q * math.cos(a), y + 0.4 * k * math.sin(a), z + k * (0.35 + 0.75 * (1 - q)), k * (0.42 - 0.12 * q), [c, "#62BF8B", "#3F9A6C"][i % 3], n=18)


def stadt(r, t=42): skyline(r, t, PASTELL, [9, 13, 8, 12, 11, 9, 13, 10, 12, 8, 13, 10], -25, 4.3, grow=False); r.cloud(-10, t + 6, 27, 2.2, 0.7, 1); r.cloud(11, t + 8, 24, 2.3, 0.7, 2)


# ------------------------------------------------------------------------------------------------ 1 Einstieg: Taubenauge öffnet sich, Rückfahrt, sie ist riesig und trägt Technik
@room("start", top="#78C6F2", bot="#FFF1E2", gnd="#E9EDF6", tile=2.2, line="#D3DAE8", boden=0.14, strahl=0.8)
def e1(r):
    k, x, y = 5.5, 1.2, 13.5; H = (x, y - 0.46 * k, 2.05 * k)
    with r.part(("bob", (0, 0, 0.05), 0.5, 0), ("dreh", "z", (x, y, 0), -34, 0.45, 0.8)): taube(r, x, y, 0, k, zu=0.03, ruck=9, kopf=(("dreh", "y", H, 15, "kamera-0.05", 0.12), ("dreh", "z", H, 42, "tauben-0.05", 0.12), ("dreh", "y", H, -15, "tauben-0.05", 0.12), ("dreh", "z", H, -66, "drohnen-0.1", 0.14)))
    for i, (a, b, h, q) in enumerate(((-4.6, 16, 7.2, 1.25), (6.0, 18, 8.8, 1.2), (-7.2, 21, 10.5, 1.15))):      # Schwarm startet bei „fernsteuern“
        with r.part(("weg", (0, 0, 6.5), -9.0, 0.01), ("weg", (0, -2.0, -6.5), f"fern{-0.35 + 0.12 * i:+.2f}", 0.7), ("bob", (0.12, 0, 0.18), 0.6, i), ("tilt", "x", (a, b, h), 38)): taube(r, a, b, h - 1.2 * q, q, flug=True, hz=2.6 + 0.3 * i, ph=i)
    for x0, x1, fl, c, d, l in ((-10.4, -6.6, 5, "#FBE3B8", "#C9663F", "#3F8CF0"), (-6.4, -3.0, 4, "#F5C6BC", "#8C5A4A", "#35B98A"), (4.9, 8.0, 4, "#CFE3F7", "#6B7DA3", "#E2574C"), (8.2, 12, 5, "#DDEBC9", "#7C9A62", "#F2B632")): fassade(r, x0, x1, 21, 0, fl, 3, c, d=2.6, dach=d, laden=l)
    for i, (a, b) in enumerate(((-2.4, 9.6), (3.4, 9.0), (4.3, 10.4), (-3.4, 10.8))): mensch(r, a, b, 0, i + 1, 1.15, 180 if i % 2 else 150, handy=False)
    for s in (-1, 1): r.tree(s * 6.2, 15.5, 3.4, "#5CC08A", s)
    busch(r, 2.35, -3.2, 0, 0.62); stadt(r)


# ------------------------------------------------------------------------------------------------ 2 Labor: Etiketten zeigen, was an der Taube hängt
@room("labor", top="#D7E8F8", bot="#FFFFFF", gnd="#E8EDF5", tile=1.8, line="#D3DBE8", dunst=0, boden=0.45, strahl=0.35)
def e2(r):
    rd(r, -26, 26, 14.4, 0, 26, "#F1F5FB", 0); r.box(-26, 26, 14.2, 14.4, 0, 0.35, "#C9D4E6", 0); [r.ln((q, 14.3, 0.35), (q, 14.3, 26), 0.8, "#D9E2EF") for q in range(-12, 13, 4)]
    x, y, k, q = 1.35, 6.4, 2.25, 1.0; r.cyl(x, y + 0.2, 0, q - 0.2, 0.45, GRAU, n=30, edge=0); r.cyl(x, y + 0.2, 0, 0.16, 1.4, "#C3CCDC", n=40, edge=0); r.cyl(x, y + 0.2, q - 0.2, q, 2.35, WHITE, n=60, edge=0); r.cyl(x, y + 0.2, q - 0.25, q - 0.19, 2.38, BLUE, n=60, edge=0); H = (x, y - 0.46 * k, q + 2.05 * k)
    with r.part(("dreh", "z", (x, y, 0), -52, "firma-0.5", 2.9), ("tilt", "z", (x, y, 0), 66)): taube(r, x, y, q, k, kopf=(("dreh", "y", H, 14, "firma", 0.12), ("dreh", "y", H, -20, "setzt", 0.12), ("dreh", "y", H, 8, "elektroden+0.3", 0.12)))
    etikett(r, 1.9, 5.0, 7.9, "ELEKTRODEN", 3.3, 0.50, RED, (x + 0.12, y - 1.05, q + 2.42 * k), "elektroden-0.08")
    r.box(-4.6, -0.7, 13.8, 14.1, 5.4, 8.6, "#2B3550", 0.6); blatt(r, 13.75, rrect(-2.65, 7.0, 3.6, 2.9, 0.15), "#EAF4FF"); r.text("NEIRY", -2.65, 13.7, 7.7, 0.95, INK, 0.02, edge=0); r.text("Moskau", -2.65, 13.7, 6.75, 0.55, "#6B7288", 0.02, edge=0)
    with r.part(("bob", (0, 0, 0.02), 0.6, 0)): [r.box(-3.9 + 0.75 * i, -3.45 + 0.75 * i, 13.68, 13.72, 6.02, 6.12 + 0.1 * (i * 7 % 3), LICHT, 0) for i in range(4)]
    for i, c in enumerate(("#FFFFFF", "#3459BE", "#DA3A45")): r.box(-4.1, -1.2, 13.9, 14.0, 10.2 - 0.6 * i, 10.8 - 0.6 * i, c, 0.3)
    old = w6.JACKE[:]; w6.JACKE[:] = ["#FDFEFF"] * 8; mensch(r, 4.55, 8.2, 0, 2, 2.0, -28, handy=False, schal=False); mensch(r, -1.35, 10.2, 0, 1, 1.9, 22, handy=False, schal=False); w6.JACKE[:] = old
    for a in (-6.2, 6.9): r.box(a - 1.2, a + 1.2, 12.6, 13.8, 0, 2.6, "#DCE5F2"); [r.cyl(a - 0.7 + 0.7 * i, 13.0, 2.6, 3.4 + 0.2 * i, 0.2, [LICHT, GREEN, GOLD][i], n=20, edge=0) for i in range(3)]


# ------------------------------------------------------------------------------------------------ 3 Steuern: wir fliegen hinter der Taube her, sie kippt nach links und rechts
@room("steuer", top="#6FC0F0", bot="#FFF8EE", gnd="#CFE8C2", tile=0, line="#BBDDAA", dunst=0.10, boden=0, strahl=0.9)
def e3(r):
    x, y, z, k = 1.0, 6.2, 5.0, 1.75; M = (x, y, z + 1.3 * k)
    with r.part(("weg", (-0.75, 0, 0), "links-0.12", 0.35), ("weg", (1.35, 0, 0), "rechts-0.12", 0.4), ("weg", (-0.6, 0, 0), "rechts+0.45", 0.5), ("bob", (0, 0, 0.14), 0.7, 0)):
        with r.part(("dreh", "y", M, -24, "links-0.14", 0.22), ("dreh", "y", M, 48, "rechts-0.14", 0.28), ("dreh", "y", M, -24, "rechts+0.45", 0.4), ("tilt", "x", M, 30)):
            with r.part(("tilt", "z", (x, y, 0), 180)): taube(r, x, y, z, k, flug=True, hz=1.7, amp=26, fw=-22, ruck=8)
            with r.part(("pulse", (x, y - 0.42 * k, z + 1.655 * k), 0.04, 1.2, 0)): r.text("GPS", x, y - 0.505 * k, z + 1.655 * k, 0.17 * k, WHITE, 0.01, edge=0)
    for s, t in ((-1, "links"), (1, "rechts")):
        X, Z = x + s * 2.75, 8.35
        with r.part(("auf", (X, 6, Z), f"{t}-0.10", "s")): platte(r, [(X + s * a, Z + b) for a, b in ((-0.75, -0.26), (0.05, -0.26), (0.05, -0.68), (0.95, 0), (0.05, 0.68), (0.05, 0.26), (-0.75, 0.26))], 6.0, 6.2, BLUE if s < 0 else "#F08A3C")
    for i in range(3):
        with r.part(("strom", (x - 0.2 + 0.2 * i, y - 0.55 * k, z + 1.9 * k), (0, 0, 1.3), 0, 0.7, i / 3, "reize-0.1", "lenken+0.3")): r.torus(x * 0, 0, 0, 0.13, 0.03, LICHT, n=20, m=8)
    r.poly([(-2.2, -9, 0.02), (0.8, -9, 0.02), (4.4, 30, 0.02), (3.4, 30, 0.02)], "#A9D8F5", 0)
    for i in range(9): a, b = [(-6.8, 13), (6.4, 12), (-5.2, 19), (8.2, 19), (-9, 25), (0.4, 24), (11, 27), (-2.6, 30), (7, 31)][i]; r.tree(a, b, 2.6 + 0.3 * (i % 3), ["#5CC08A", "#4DB884"][i % 2], i)
    for i, (a, b) in enumerate(((-4.6, 24), (4.9, 23), (-7.6, 30))): fassade(r, a - 1.3, a + 1.3, b, 0, 2, 2, ["#FBE3B8", "#F5C6BC", "#CFE3F7"][i], d=2, dach=["#C9663F", "#8C5A4A", "#6B7DA3"][i], laden=None)
    stadt(r, 52)


# ------------------------------------------------------------------------------------------------ 4 Strecke: Taube und Drohne fliegen um die Wette, bei „Akkuwechsel“ sinkt die Drohne
@room("strecke", top="#74C3F1", bot="#FFF6EA", gnd="#D6EBC8", tile=0, line="#C2DFB2", dunst=0.10, boden=0, strahl=0.8)
def e4(r):
    x, y, z, k = 1.25, 6.6, 5.2, 1.6
    with r.part(("weg", (0, -0.7, 0.35), "vierh-0.2", 0.6), ("bob", (0.10, 0, 0.16), 0.65, 0)):
        with r.part(("tilt", "z", (x, y, 0), 52), ("tilt", "x", (x, y, z + 1.2 * k), 36)): taube(r, x, y, z, k, flug=True, hz=2.0, amp=34, ruck=8)
    a, b, h = 2.4, 9.4, 3.3
    with r.part(("weg", (0, 0, -2.45), "akku+0.02", 0.7), ("dreh", "y", (a, b, h), -14, "akku", 0.3), ("dreh", "y", (a, b, h), 14, "akku+0.55", 0.2), ("bob", (0.05, 0, 0.09), 0.9, 1)): drohne(r, a, b, h, 1.35, akku="akku-0.05")
    for i in range(6):                                                                    # Büsche ziehen nah vorbei
        with r.part(("loop", (-26, 0, 0), 4.6, i / 6)): busch(r, 13.0, 3.4 + 0.5 * (i % 2), 0, 0.42 + 0.1 * (i % 3), n=9)
    r.poly([(-14, 7.2, 0.02), (14, 7.2, 0.02), (14, 10.8, 0.02), (-14, 10.8, 0.02)], "#C9CFDA", 0)
    for i in range(8):
        with r.part(("loop", (-24, 0, 0), 4.2, i / 8)): r.box(11.2, 12.6, 8.9, 9.1, 0.02, 0.05, WHITE, 0)
    for i in range(9):                                                                    # Landschaft zieht vorbei
        with r.part(("loop", (-34, 0, 0), 9.0, i / 9)):
            if i % 3 == 1: fassade(r, 16.0, 19.0, 16 + i % 2, 0, 2 + i % 2, 2, PASTELL[i % len(PASTELL)], d=2.2, dach="#C9663F", laden=None)
            else: r.tree(17.5, 14 + 2.2 * (i % 3), 3.6 + 0.4 * (i % 2), ["#5CC08A", "#4DB884"][i % 2], i)
    for i, t in enumerate(("100", "200", "300", "400")):                                  # Kilometersteine ziehen vorbei, 400 bleibt stehen
        with r.part(("weg", (-26.0 if i < 3 else -5.2, 0, 0), f"schafft{0.0 + 0.36 * i:+.2f}", 1.5 if i < 3 else 0.9)): schild(r, 9.4 if i < 3 else 10.0, 11.6, 2.1, 2.7, 1.35, t + " km", 0.74, WHITE if i < 3 else GOLD, INK, 0)
    stadt(r, 46)


# ------------------------------------------------------------------------------------------------ 5 Verbot: Drohne muss stoppen, Taube fliegt drüber; Kalender und Luftbilder
@room("verbot", top="#83C8F2", bot="#FFF7EE", gnd="#E3E9F2", tile=2.0, line="#D0D8E6", dunst=0.10, boden=0.16, strahl=0.7)
def e5(r):
    for i in range(14): a = -9.1 + 1.4 * i; r.box(a - 0.07, a + 0.07, 9.9, 10.05, 0, 2.7, "#7E8AA6", 0.4)
    [r.box(-9.2, 9.4, 9.86, 9.94, h, h + 0.12, "#7E8AA6", 0.3) for h in (0.7, 2.2)]
    sx, sy, sz = 1.6, 9.4, 5.0; r.pipe([(sx, sy + 0.15, 0), (sx, sy + 0.15, sz)], 0.1, "#6B7288")
    with r.part(("auf", (sx, sy, sz), "verboten-0.55", "s"), ("ab", (sx, sy, sz), "november-0.35")):
        r.cyl(sx, sz, sy, sy + 0.12, 1.75, RED, axis="y", n=60, edge=0); r.disc(sx, sy - 0.02, sz, 1.42, WHITE, n=60, edge=0); f = sy - 0.05; blatt(r, f, rrect(sx, sz, 0.62, 0.32, 0.1), INK); [r.ln((sx, f - 0.01, sz), (sx + s * 0.72, f - 0.01, sz + 0.30), 4, INK) for s in (-1, 1)]; [blatt(r, f - 0.01, rrect(sx + s * 0.72, sz + 0.36, 0.60, 0.09, 0.04), INK) for s in (-1, 1)]
        platte(r, [(sx + a * 0.707 - b * 0.707, sz - a * 0.707 - b * 0.707) for a, b in ((-1.2, -0.13), (1.2, -0.13), (1.2, 0.13), (-1.2, 0.13))], sy - 0.12, sy - 0.08, RED, 0)
    with r.part(("weg", (-0.4, 2.6, 0), "drohnenV-0.7", 0.6), ("weg", (1.2, -3.2, -0.3), "verboten-0.1", 0.6), ("ab", (4.0, 5.6, 2.4), "november-0.35"), ("bob", (0, 0, 0.08), 0.9, 0)): drohne(r, 3.2, 6.2, 2.7, 1.15)
    with r.part(("weg", (-6.0, 11.0, 6.2), "dort-0.2", 2.0), ("weg", (6.0, 3.0, 2.2), "november-0.5", 2.6), ("bob", (0, 0, 0.15), 0.7, 0)):
        with r.part(("tilt", "z", (4.4, 4.4, 0), 160), ("tilt", "x", (4.4, 4.4, 4.5), -28)): taube(r, 4.4, 4.4, 3.0, 1.35, flug=True, hz=2.2, fw=-20, ruck=8)
    cx, cy, cz = 1.6, 8.6, 5.5                                                            # Kalender November
    with r.part(("auf", (cx, cy, cz + 1), "november-0.15", "s"), ("weg", (-3.3, 0.4, 0.9), "luft-0.35", 0.5)):
        sup(r, cx, cy + 0.12, cz + 0.35, 1.75, 0.12, 1.45, WHITE, 0.12, 0.3, 40); r.box(cx - 1.75, cx + 1.75, cy - 0.05, cy + 0.26, cz + 1.0, cz + 1.85, RED, 0.6); r.text("NOVEMBER", cx, cy - 0.08, cz + 1.42, 0.56, WHITE, 0.02, edge=0); r.text("2026", cx, cy - 0.03, cz + 0.05, 1.05, INK, 0.02, edge=0)
    for i, (a, h, g) in enumerate(((0.55, 4.7, -7), (2.45, 5.9, 5), (3.1, 3.35, -4))):   # Luftbilder: Fluss, Felder, Häuser von oben
        yy = 7.6 - 0.3 * i
        with r.part(("auf", (a, yy, h), f"luft{-0.10 + 0.24 * i:+.2f}", "f", 0.4, 7), ("tilt", "y", (a, yy, h), g)):
            blatt(r, yy, rrect(a, h, 2.5, 2.1, 0.08), WHITE, 1); q = lambda u, v: (a - 1.1 + 2.2 * u, h - 0.9 + 1.8 * v); F = lambda P, c, d=0.01: blatt(r, yy - d, [q(*p) for p in P], c); F([(0, 0), (1, 0), (1, 1), (0, 1)], ["#9CCB86", "#CFE3F7", "#E9D8A8"][i])
            if i == 0: F([(0.1, 0), (0.35, 0), (0.55, 0.45), (0.85, 1), (0.62, 1), (0.35, 0.5)], "#5BB4EC", 0.02); [F([(0.65 + 0.12 * j, 0.15), (0.73 + 0.12 * j, 0.15), (0.73 + 0.12 * j, 0.35), (0.65 + 0.12 * j, 0.35)], "#C9663F", 0.02) for j in range(3)]
            elif i == 1: [F([(0.05 + 0.32 * c, 0.06 + 0.5 * d), (0.32 + 0.32 * c, 0.06 + 0.5 * d), (0.32 + 0.32 * c, 0.46 + 0.5 * d), (0.05 + 0.32 * c, 0.46 + 0.5 * d)], ["#F2B632", "#7CBF6B", "#C9986A", "#5CC08A", "#E8CB6A", "#8BC97A"][c + 3 * d], 0.02) for c in range(3) for d in range(2)]
            else: F([(0, 0.42), (1, 0.42), (1, 0.58), (0, 0.58)], "#AEB8CB", 0.02); [F([(0.08 + 0.24 * c, b), (0.24 + 0.24 * c, b), (0.24 + 0.24 * c, b + 0.24), (0.08 + 0.24 * c, b + 0.24)], [RED, BLUE, "#8C5A4A", "#F08A3C"][(c + e) % 4], 0.02) for c in range(4) for e, b in enumerate((0.10, 0.68))]
    busch(r, 2.35, -3.4, 0, 0.6); w5.kirche(r, -4.4, 24, 0, 1.15); w5.kirche(r, 6.0, 26, 0, 1.0); [r.tree(s * (8.0 + i), 15 + 3 * i, 3.8, "#4DB884", i) for s in (-1, 1) for i in range(2)]; stadt(r, 46)


# ------------------------------------------------------------------------------------------------ 6 Ratte: die KI schickt Reize, die Ratte drückt Ja oder Nein
@room("ratte", top="#DCD9F6", bot="#FFFFFF", gnd="#ECEAF6", tile=1.8, line="#DAD6EC", dunst=0, boden=0.5, strahl=0.35)
def e6(r):
    rd(r, -26, 26, 15.4, 0, 26, "#F3F1FC", 0); r.box(-26, 26, 15.2, 15.4, 0, 0.35, "#CFCAE8", 0)
    x, y, T = 1.55, 6.4, 2.35; r.box(x - 3.0, x + 3.0, y - 1.8, y + 1.7, T - 0.28, T, WHITE); r.box(x - 3.0, x + 3.0, y - 1.82, y - 1.78, T - 0.28, T - 0.16, "#7C6FE0", 0); [r.box(x + a - 0.13, x + a + 0.13, y + b - 0.13, y + b + 0.13, 0, T - 0.28, GRAU) for a in (-2.7, 2.7) for b in (-1.5, 1.4)]
    with r.part(("auf", (x, y, T), "gehirnR-0.75", "z"), ("bob", (0, 0, 0.02), 1.1, 0)): ratte(r, x, y + 0.35, T, 1.55)
    for s, t, c, ev in ((1, "JA", GREEN, "jaR"), (-1, "NEIN", RED, "neinR")):
        X, Yy = x + s * 1.65, y - 0.72
        with r.part(("auf", (X, Yy, T), f"kiR{0.0 + 0.12 * (s < 0):+.2f}", "s")):
            r.cyl(X, Yy, T, T + 0.22, 0.82, DUNKEL, n=44, edge=0)
            with r.part(("hinher", (0, 0, -0.17), f"{ev}-0.02", 0.1, f"{ev}+0.2", 0.2)): loft(r, [(T + 0.22, 0.66, 0.66, X, Yy), (T + 0.42, 0.66, 0.66, X, Yy), (T + 0.54, 0.54, 0.54, X, Yy), (T + 0.58, 0.01, 0.01, X, Yy)], c, 40)
            schild(r, X + s * 0.75, Yy + 1.2, T + 1.3, 1.75, 0.85, t, 0.64, c, WHITE, T)
            for i in range(4):                                                            # Strahlen beim Drücken
                a = math.radians(48 + 28 * i)
                with r.part(("an", f"{ev}+0.02", f"{ev}+0.42")): r.pipe([(X + 0.95 * math.cos(a), Yy, T + 0.3 + 0.95 * math.sin(a)), (X + 1.3 * math.cos(a), Yy, T + 0.3 + 1.3 * math.sin(a))], 0.05, c, n=8)
    kx, ky, kz = x, 11.0, 7.75                                                            # KI: Roboterkopf vom letzten Video als Wiedererkennung
    with r.part(("auf", (kx, ky, kz), "kiF-0.10", "s"), ("bob", (0, 0, 0.10), 0.6, 0)): w8.kopf(r, kx, ky, kz, 2.7, (0, -0.06), None, "eng"); schild(r, kx, ky - 1.6, kz - 2.25, 1.5, 0.75, "KI", 0.62, "#7C6FE0", WHITE)
    with r.part(("an", "kiR+0.05")): kabel(r, [(kx, ky - 1.2, kz - 1.9), (kx + 1.1, 9.4, 6.4), (kx + 0.5, 7.6, 5.7), (x, y + 0.10, T + 1.53 * 1.55)], 0.05, "#7C6FE0", 20)
    for i in range(4):
        with r.part(("strom", (kx + 0.75, 9.2, 6.45), (-0.75, -2.7, -1.70), 0.08, 0.45, i / 4, "reiz-0.25", "neinR+0.1")): r.sph(0, 0, 0, 0.14, LICHT, n=16)
    for a in (-5.6, 6.6): r.box(a - 1.3, a + 1.3, 13.4, 14.8, 0, 5.4, "#E3DFF5"); [r.box(a - 1.1, a + 1.1, 13.3, 13.42, 0.5 + 1.2 * i, 1.4 + 1.2 * i, "#2B3550", 0.4) for i in range(4)]; [r.sph(a - 0.8 + 0.4 * j, 13.25, 0.95 + 1.2 * i, 0.08, [GREEN, LICHT, GOLD][(i + j) % 3], n=10) for i in range(4) for j in range(4)]


# ------------------------------------------------------------------------------------------------ 7 Zweifel: leerer Prüfbericht, Forscher mit Fragezeichen, Tierschutz-Schilder
@room("zweifel", top="#86C5F0", bot="#FFF8F0", gnd="#EEF1F7", tile=2.0, line="#DBE1EC", dunst=0.08, boden=0.14, strahl=0.6)
def e7(r):
    x, y, z, b, h = 1.75, 8.2, 1.4, 4.4, 5.7; sup(r, x, y + 0.18, z + h / 2, b / 2 + 0.18, 0.15, h / 2 + 0.2, "#A8703F", 0.12, 0.3, 44); blatt(r, y, rrect(x, z + h / 2, b, h, 0.12), WHITE, 1); [r.pipe([(x + s * 1.6, y + 0.6, 0), (x + s * 1.2, y + 0.4, z + 0.4)], 0.12, "#8C5A34") for s in (-1, 1)]
    sup(r, x, y - 0.05, z + h + 0.1, 0.8, 0.16, 0.26, GRAU, 0.3, 0.3, 30); r.text("UNABHÄNGIG", x, y - 0.03, z + h - 0.85, 0.52, INK, 0.01, edge=0); r.text("GEPRÜFT?", x, y - 0.03, z + h - 1.5, 0.70, INK, 0.01, edge=0)
    for i in range(3): Q = z + 2.95 - 0.95 * i; r.box(x - 1.75, x - 1.25, y - 0.05, y - 0.01, Q - 0.25, Q + 0.25, "#E6EBF4", 0.8); rd(r, x - 0.95, x + 1.75, y - 0.03, Q - 0.08, Q + 0.08, "#D3D9E6", 0)
    with r.part(("auf", (x, y - 0.3, z + 1.9), "nicht-0.12", "s"), ("tilt", "y", (x, y, z + 1.9), -9)): platte(r, [(x + a, z + 1.9 + c) for a, c in rrect(0, 0, 4.0, 1.25, 0.16)], y - 0.34, y - 0.22, RED, 0); platte(r, [(x + a, z + 1.9 + c) for a, c in rrect(0, 0, 3.75, 1.0, 0.1)], y - 0.36, y - 0.34, WHITE, 0); r.text("NEIN", x, y - 0.38, z + 1.9, 0.92, RED, 0.01, edge=0)
    H = (x + 1.0, y - 0.35, z + h + 0.3 + 1.95)
    with r.part(("tilt", "z", (x + 1.0, y + 0.1, 0), -52)): taube(r, x + 1.0, y + 0.1, z + h + 0.3, 1.0, kopf=(("dreh", "y", H, 18, "vorsicht", 0.12), ("dreh", "y", H, -30, "nicht", 0.12), ("dreh", "y", H, 22, "zweifeln", 0.12)))
    old = w6.JACKE[:]; w6.JACKE[:] = ["#FDFEFF"] * 8
    for i, (a, c) in enumerate(((-3.35, 9.0), (-1.55, 9.8))): mensch(r, a, c, 0, i + 2, 2.7, 14, handy=False, schal=False); blase(r, a, c, 5.6 + 0.9 * i, 1.35, "?", "#6B7288", f"zweifeln{-0.15 + 0.16 * i:+.2f}")
    w6.JACKE[:] = old
    with r.part(("weg", (5.5, 0, 0), -9.0, 0.01), ("weg", (-4.4, 0, 0), "tiers-0.5", 0.55)):
        mensch(r, 3.7, 5.6, 0, 5, 1.6, -14, handy=False); schild(r, 3.25, 5.0, 3.2, 2.35, 1.05, "TIERSCHUTZ", 0.37, GREEN, WHITE, 1.2)
        mensch(r, 4.7, 7.0, 0, 4, 1.6, -18, handy=False)
    fassade(r, -9.5, -4.6, 19, 0, 4, 3, "#F5C6BC", d=3, dach="#8C5A4A", laden="#35B98A"); fassade(r, 5.0, 9.8, 19, 0, 4, 3, "#CFE3F7", d=3, dach="#6B7DA3", laden="#E2574C"); [r.tree(q, 14.5, 3.8, "#5CC08A", q) for q in (-5.6, 7.0)]; stadt(r)


# ------------------------------------------------------------------------------------------------ 8 Kopf: Schaufensterfigur, das Schädeldach hebt sich, ein Computer senkt sich hinein
def bueste(r, x, y, z, k):
    C = "#EDF1F8"; Y, Z = (lambda v: y + v * k), (lambda v: z + v * k)
    loft(r, [(Z(0), 1.02 * k, 0.46 * k, x, y), (Z(0.25), 1.00 * k, 0.46 * k, x, y), (Z(0.48), 0.72 * k, 0.38 * k, x, y), (Z(0.62), 0.34 * k, 0.29 * k, x, y), (Z(1.0), 0.27 * k, 0.27 * k, x, y), (Z(1.12), 0.30 * k, 0.33 * k, x, Y(-0.06))], C, 48)
    R = [(1.02, .10, .12), (1.06, .30, .36), (1.18, .43, .47), (1.42, .52, .55), (1.70, .57, .59), (1.98, .58, .61)]; loft(r, [(Z(a), b * k, c * k, x, Y(-0.08)) for a, b, c in R], C, 56); r.cyl(x, Y(-0.08), Z(1.975), Z(1.985), 0.56 * k, DUNKEL, n=56, edge=0)
    for s in (-1, 1): sup(r, x + s * 0.59 * k, Y(-0.02), Z(1.55), 0.07 * k, 0.12 * k, 0.19 * k, C, 0.9, 0.9, 24); r.path([(x + s * (0.24 + 0.11 * q) * k, Y(-0.665 + 0.045 * q * q + 0.02 * q), Z(1.62 - 0.045 * (1 - q * q))) for q in (-1, -0.5, 0, 0.5, 1)], 3.4, "#6B7894"); r.path([(x + s * (0.24 + 0.13 * q) * k, Y(-0.675 + 0.05 * q * q + 0.02 * q), Z(1.80 + 0.03 * (1 - q * q))) for q in (-1, 0, 1)], 2.6, "#A9B4C9")
    sup(r, x, Y(-0.70), Z(1.47), 0.07 * k, 0.10 * k, 0.15 * k, C, 1, 1, 24); r.path([(x + 0.15 * q * k, Y(-0.612 + 0.03 * q * q), Z(1.235 + 0.025 * q * q)) for q in (-1, -0.5, 0, 0.5, 1)], 3.2, "#C58A8E")
    with r.part(("weg", (0, 0.1 * k, 0.85 * k), "menschen-0.45", 0.55), ("dreh", "x", (x, Y(0.5), Z(2.0)), -16, "menschen-0.45", 0.55)): loft(r, [(Z(1.985), .58 * k, .61 * k, x, Y(-0.08)), (Z(2.16), .53 * k, .57 * k, x, Y(-0.08)), (Z(2.31), .41 * k, .45 * k, x, Y(-0.08)), (Z(2.40), .24 * k, .27 * k, x, Y(-0.08)), (Z(2.43), .01 * k, .01 * k, x, Y(-0.08))], C, 56)


@room("kopf", top="#8FB4F2", bot="#FFF6F0", gnd="#EDF0FA", tile=2.0, line="#DADFF0", dunst=0.0, boden=0.45, strahl=0.6)
def e8(r):
    x, y, k = 1.3, 7.4, 2.75; r.cyl(x, y, 0, 0.5, 3.1, WHITE, n=64, edge=0); r.cyl(x, y, 0.5, 0.58, 2.95, "#7C6FE0", n=64, edge=0); bueste(r, x, y, 0.6, k)
    cz = 0.6 + 2.03 * k
    with r.part(("an", "menschen+0.05"), ("weg", (-1.2, -4.2, 0.8), -9.0, 0.01), ("weg", (1.2, 4.2, -0.8), "computern-0.35", 0.55), ("pulse", (x, y - 0.4, cz), 0.03, 1.5, 0)):
        sup(r, x, y - 0.35, cz, 0.92, 0.92, 0.17, DUNKEL, 0.2, 0.25, 40); sup(r, x, y - 0.35, cz + 0.17, 0.55, 0.55, 0.08, LICHT, 0.3, 0.3, 30); [r.box(x + (-0.72 + 0.29 * i) - 0.05, x + (-0.72 + 0.29 * i) + 0.05, y - 1.42, y + 0.72, cz - 0.05, cz + 0.02, GOLD, 0) for i in range(6)]; blatt(r, y - 1.29, rrect(x, cz, 1.5, 0.24, 0.05), "#3E7BE8")
    for i in range(10):                                                                   # Leuchten steigt auf, sobald der Computer sitzt
        a = TAU * i / 10
        with r.part(("strom", (x + 1.0 * math.cos(a), y - 0.3 + 1.0 * math.sin(a), cz + 0.2), (0.7 * math.cos(a), 0, 1.7), 0, 0.8, i * 0.37 % 1, "computern+0.1", "ende")): r.sph(0, 0, 0, 0.09, [LICHT, "#7C6FE0"][i % 2], n=12)
    with r.part(("tilt", "z", (4.35, 6.0, 0), -48)): taube(r, 4.35, 6.0, 0, 1.1, kopf=(("dreh", "y", (4.35, 5.5, 2.25), 20, "offen", 0.12), ("dreh", "y", (4.35, 5.5, 2.25), -34, "computern", 0.12)))
    for i, (a, c) in enumerate(((-3.6, 11), (-2.2, 12), (5.2, 11.6))): mensch(r, a, c, 0, i + 2, 1.6, 10 - 12 * i, handy=False)
    [r.tree(s * 6.6, 15, 4.0, "#5CC08A", s) for s in (-1, 1)]; stadt(r)


if __name__ == "__main__": w.main()
