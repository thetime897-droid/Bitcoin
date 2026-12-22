"""Gemeinsame Kamerabahn der Linien-Welt (ohne bpy): Blender rendert damit die Räume, prep_quant.py stellt damit den Panda
physikalisch richtig auf den Boden (Größe + Fußpunkt je Frame)."""
import math

PITCH = 91.5                      # Kamera-Neigung (90 = waagerecht)
LENS, SENS, H, W = 27.0, 36.0, 1920, 1080
F = LENS / SENS * H               # Brennweite in Pixeln
HORIZON = H / 2 + F * math.tan(math.radians(PITCH - 90))
DIST, PUSH, PANDA_M = 6.2, 9.0, 3.5     # Abstand beim Halten, Anflug-Strecke, Panda-Höhe (m)
# Lage in der Welt: Zickzack, damit jeder Flug eine andere Richtung bekommt
SPOT = dict(labor=(0, 0), rechen=(46, 62), kosmos=(110, 100), zentrale=(-20, 130), galerie=(48, 196), fabrik=(-12, 268), boerse=(58, 330),
            labor2=(-14, 396), kuppel=(52, 456), tresor=(-12, 528), achterbahn=(52, 590), buehne=(-10, 656))
# Ruhige Fahrt je Raum: x0 → x1, Höhe0 → Höhe1, Vorschub (m)
HOLD = dict(labor=(0, 0, 3.6, 3.5, 0.5), rechen=(-0.22, 0.22, 3.5, 3.5, 0.4), kosmos=(0.15, -0.15, 3.5, 3.6, 0.4), achterbahn=(0, 0, 3.5, 3.6, 0.5), zentrale=(0, 0, 3.4, 3.7, 0.5), galerie=(0.25, -0.2, 3.5, 3.5, 0.6),
            fabrik=(-0.25, 0.2, 3.6, 3.5, 0.4), boerse=(0.25, -0.2, 3.45, 3.6, 0.6), labor2=(0.2, -0.2, 3.55, 3.5, 0.5),
            kuppel=(-0.2, 0.2, 3.5, 3.6, 0.5), tresor=(0, 0, 3.6, 3.5, 0.7), buehne=(0.15, -0.1, 3.55, 3.5, 0.4))


def ease(u):
    u = min(1, max(0, u)); return u * u * u * (u * (6 * u - 15) + 10)


def out3(u):
    u = min(1, max(0, u)); return 1 - (1 - u) ** 3


def lerp(a, b, u):
    return a + (b - a) * u


def local(s, t):
    """Kamera relativ zum Panda-Standpunkt: (x, Abstand, Höhe)."""
    x0, x1, h0, h1, fwd = HOLD[s["room"]]
    u = min(1.0, max(0.0, (t - s["t0"]) / max(0.1, s["t1"] - s["t0"])))
    push = PUSH * (1 - out3((t - s["t0"]) / 1.9))
    return lerp(x0, x1, u), DIST + push - fwd * u, lerp(h0, h1, u)


def world(s, t):
    x, d, h = local(s, t); ox, oy = SPOT[s["room"]]
    return ox + x, oy - d, h


def camera(plan, t):
    """→ (x, y, z), Gierwinkel, Flug-Anteil 0…1 (0 = Halten), Raum-Index"""
    st, fl = plan["stations"], plan.get("flight", 0.9)
    for i in range(len(st) - 1):
        e = st[i]["t1"]
        if e - fl / 2 <= t < e + fl / 2:
            v = (t - (e - fl / 2)) / fl; u = ease(v)
            a, b = world(st[i], e - fl / 2), world(st[i + 1], e + fl / 2)
            z = lerp(a[2], b[2], u) + math.sin(math.pi * u) * (8.0 if i % 2 else 11.0)
            yaw = math.atan2(-(b[0] - a[0]), b[1] - a[1]) * math.sin(math.pi * u) * 0.75
            return (lerp(a[0], b[0], u), lerp(a[1], b[1], u), z), yaw, math.sin(math.pi * v), i + (u > 0.5)
    i = next((k for k, s in enumerate(st) if t < s["t1"]), len(st) - 1)
    return world(st[i], t), 0.0, 0.0, i


def panda(plan, t):
    """Bildschirm-Position des Pandas: x, Fuß-y, Höhe in px. Im Flug läuft er mit (weich zwischen beiden Räumen)."""
    st, fl = plan["stations"], plan.get("flight", 0.9)
    loc = None
    for i in range(len(st) - 1):
        e = st[i]["t1"]
        if e - fl / 2 <= t < e + fl / 2:
            u = ease((t - (e - fl / 2)) / fl)
            a, b = local(st[i], e - fl / 2), local(st[i + 1], e + fl / 2)
            loc = (lerp(a[0], b[0], u), 1 / lerp(1 / a[1], 1 / b[1], u), lerp(a[2], b[2], u))
    if loc is None:
        i = next((k for k, s in enumerate(st) if t < s["t1"]), len(st) - 1)
        loc = local(st[i], t)
    x, d, h = loc
    return W / 2 - F * x / d, HORIZON + F * h / d, F * PANDA_M / d
