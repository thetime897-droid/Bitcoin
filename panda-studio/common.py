"""Gemeinsame Helfer: Konfiguration, Easing, Farben, Fonts."""
import json, os, math

ROOT = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(ROOT, "build")
CFG = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
FPS = CFG["render"]["fps"]
DUR = CFG["render"]["duration"]
NFRAMES = int(round(DUR * FPS))
FONT_DIR = "/usr/share/fonts/opentype/inter/"
F_BLACK = FONT_DIR + "InterDisplay-Black.otf"
F_XB = FONT_DIR + "InterDisplay-ExtraBold.otf"
F_BOLD = FONT_DIR + "Inter-Bold.otf"
F_SEMI = FONT_DIR + "Inter-SemiBold.otf"
F_MED = FONT_DIR + "Inter-Medium.otf"


def scene_at(t):
    for s in CFG["scenes"]:
        if s["t0"] <= t < s["t1"]:
            return s
    return CFG["scenes"][-1]


def scene(id_):
    return next(s for s in CFG["scenes"] if s["id"] == id_)


def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lin(t, t0, t1):
    if t1 <= t0:
        return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))


def ease_io(x):  # cubic in-out
    x = clamp(x)
    return 4 * x * x * x if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x, p=3):
    x = clamp(x)
    return 1 - (1 - x) ** p


def ease_in(x, p=3):
    x = clamp(x)
    return x ** p


def ease_out_back(x, s=1.7):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def ease_out_expo(x):
    x = clamp(x)
    return 1.0 if x >= 1 else 1 - 2 ** (-10 * x)


def spring(x, freq=3.2, damp=6.0):
    """0 -> 1 mit leichtem Nachschwingen."""
    if x <= 0:
        return 0.0
    return 1 - math.exp(-damp * x) * math.cos(freq * 2 * math.pi * x)


def mix(a, b, f):
    return a + (b - a) * f


def hexc(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


COL = {k: hexc(v) for k, v in CFG["colors"].items() if isinstance(v, str)}


def de_num(x, dec=2):
    s = f"{x:,.{dec}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")
