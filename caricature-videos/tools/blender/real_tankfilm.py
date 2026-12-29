"""Tank-Video, Echt-Look: bewegliche Szenen (Platten mit Tiefe + Freisteller) für tools/realcomp.py. 1 Einheit = 1 Meter.
    REAL=/tmp/claude-0/real /tmp/claude-0/bpyenv/bin/python tools/blender/real_tankfilm.py ZIEL szene[,szene] [--skala .8] [--proben 40] [--faden 1] [--nur fest_0,blatt] [--bilder 20:40] [--fassung 1,2]"""
import json, math, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import real_tank as T  # noqa: E402
import real_kuba as KB  # noqa: E402
import tank_blatt as TB  # noqa: E402
from real_tank import B, K, bpy, dach, dreh, flaeche, kasten, kugel, laden, leucht, nass, netz, r, regen_boden, rohr, station, stoff, tankszene, tropfen, zapfpistole, zyl  # noqa: E402,F401
S = {}


def szene(**k):
    def d(f): S[f.__name__] = (f, k); return f
    return d


@szene(blicke=[(.03, -.36, 1.40, 90, 0), (-.30, -3.7, 1.47, 92.5, 0), (-.6, -7.2, 1.55, 95, 0)], rand=1.35, licht=.62, frei={"hahn": ((.03, -.40, 1.40, 90, 0), .85), "tropfen": ((.03, -.40, 1.40, 90, 0), 1.3)}, fokus={"hahn": (.40, .0060)})
def nacht(v=0):
    station(22, False); r.himmel(hdri="hansaplatz", kraft=.30, dreh=60)
    with r.ebene("hahn"):
        zapfpistole((-.022, .02, 1.435), (0, 14, 0), "#1F7A3A", [(-.40, .03, .10), (-.52, .06, .12), (-.8, .10, .10)], tropf=False); q = np.random.default_rng(2); P, N = [], []
        for _ in range(90): t = q.uniform(-.085, -.01); a = q.uniform(.15, 2.99); P.append((-.022 + t * math.cos(math.radians(14)), .02 - .034 * math.cos(a), 1.435 + t * math.sin(math.radians(14)) + .039 * math.sin(a))); N.append((0, -math.cos(a), math.sin(a)))
        tropfen(P, N, .0008, .0026)
    with r.ebene("tropfen"): kugel(.150, .02, 1.293, .0066, r.glas("benzin", "#FFDFA0", 0), 1.35)
    for a, k in (((-.7, -.6, 2.2), (.5, 14, "#FFE3B8")), ((.7, .5, 1.75), (.3, 20, "#A9C8FF"))): o = r.lampe(a, (0, 0, 1.4), *k); o["nur"] = "hahn,tropfen"


@szene(blicke=[(1.42, 3.32, 1.50, 90, 1)], rand=1.45, licht=.35, fokus={"fest": (1.11, .010)})
def anzeige(v=0):
    station(); r.himmel(hdri="hansaplatz", kraft=.30, dreh=60); q = np.random.default_rng(5); kasten(.95, 1.75, 4.40, 4.428, 1.16, 1.78, stoff("saeulendunkel", "#22262B", .38), .02); flaeche([(.985, 4.398, 1.195), (1.715, 4.398, 1.195), (1.715, 4.398, 1.745), (.985, 4.398, 1.745)], r.bildstoff("lcd", B / "lcd_leer.png", .12, 1.9, lack=1.0))
    P = [(q.uniform(.97, 1.73), 4.397, q.uniform(1.17, 1.77)) for _ in range(170)]; tropfen(P, [(0, -1, 0)] * len(P), .0022, .0070)


@szene(blicke=[(0, -1.95, 1.45, 90, 0)], rand=1.35, licht=1.15, fokus={"fest": (2.47, .008)}, frei={"blatt": ((0, -1.95, 1.45, 90, 0), 1.0)}, folge={"blatt": TB.BILDER})
def kalender(v=0):
    T.S["kalender"][0]()
    M = r.bildstoff("blatt29", B / "kalender29.png", .8, relief=(40, .08), durch=.12); nx, ny = 14, 26
    for j in range(TB.BILDER):
        with r.ebene(f"blatt.{j}"):
            P = TB.flaeche(j / TB.FPS, nx, ny).reshape(-1, 3); f = [(a, a + 1, a + nx + 2, a + nx + 1) for y in range(ny) for a in range(y * (nx + 1), y * (nx + 1) + nx)]; o = netz(P, f, M, glatt=True); l = o.data.uv_layers.new()
            for q in o.data.loops: i = q.vertex_index; l.data[q.index].uv = ((i % (nx + 1)) / nx, (i // (nx + 1)) / ny)


@szene(blicke=[(0, -.34, 1.10, 91, 0)], rand=1.6, licht=.42, fest=3)
def tacho(v=0):
    q = np.random.default_rng(6); n = r.Vector((0, -.72, .69)); P = []                          # Regentropfen auf der schrägen Scheibe
    for _ in range(420): s = q.uniform(0, 1); P.append((q.uniform(-.75, .75), .93 - .60 * s, 1.24 + .62 * s))
    tropfen(P, [n] * len(P), .0014, .0050, 5)
    D = stoff("armatur", "#1B1D21", .58, relief=.55, fleck=.2, koernung=190); C = stoff("chromring", "#BFC3C7", .16, 1, relief=.03, fleck=.1); LE = stoff("leder", "#141517", .46, 0, relief=.7, fleck=.25, koernung=260, lack=.15); NT = stoff("naht", "#8B8F95", .7, 0, relief=.1)
    flaeche([(-.115, .12, .925), (.115, .12, .925), (.115, .135, 1.153), (-.115, .135, 1.153)], r.bildstoff("tacho", B / "tacho.png", .35, 1.8)); W = np.linspace(0, math.tau, 96, endpoint=False)
    r.loft([[(q * math.cos(t), y, 1.04 + q * math.sin(t)) for t in W] for q, y in ((.106, .118), (.110, .108), (.114, .106), (.118, .112))], C, False)
    r.loft([[(q * math.cos(t), y, min(1.218, 1.04 + q * math.sin(t) * (1.0 if math.sin(t) < 0 else 1 + .06 * k))) for t in W] for q, y, k in ((.117, .112, 0), (.122, .08, .2), (.130, .02, 1), (.142, .0, 1.2), (.17, .02, 1.3), (.24, .10, 1.0), (.6, .2, .4))], D, False)
    zyl(0, 1.012, .092, .116, .013, stoff("nabe", "#0E0F10", .3, .2, lack=.5), achse="y"); kasten(-3, 3, .16, .95, .9, 1.216, D, .03); [rohr([(-1.5, y, 1.217), (1.5, y, 1.217)], .0016, NT, 6) for y in (.205, .215)]
    zb = .775; R = .188; rohr([(R * math.cos(t), -.055 + .05 * (1 - math.sin(t)) * .3, zb + R * math.sin(t)) for t in np.linspace(-.6, math.pi + .6, 80)], .0165, LE, 24); [rohr([(R * math.cos(t) , -.055 - .0168 + .05 * (1 - math.sin(t)) * .3, zb + R * math.sin(t)), ((R - .004) * math.cos(t + .012), -.055 - .0172 + .05 * (1 - math.sin(t)) * .3, zb + (R - .004) * math.sin(t + .012))], .0005, NT, 5) for t in np.arange(.2, 2.95, .022)]
    regen_boden(60, 2, 120); dach(-9.5, -1.0, 7.5, 18, 4.8, 22); [zyl(x, 9, 0, 4.8, .15, stoff("stuetze", "#C9CDD0", .32, .6)) for x in (-6.5, -3)]
    for i, (x, y, w, g, c, k) in enumerate(((-1.5, 30, 27, .30, "#FFB45A", 60), (4.5, 26, 30, .26, "#FFB45A", 60), (9, 34, 24, .34, "#FFB45A", 55), (3.4, 40, 21, .34, "#FF3A2A", 34), (5.6, 44, 20, .36, "#7FB0FF", 30), (12, 40, 31, .30, "#FFE7C0", 44), (1.2, 60, 33, .5, "#FFD08A", 34), (7.4, 60, 36, .5, "#FFE7C0", 30), (-3.4, 60, 36, .42, "#FFC880", 34), (3.9, 40, 23.2, .30, "#3BE07A", 0))): k and kugel(x, y, 1.1 + y * math.tan(math.radians(w)), g, leucht(f"licht{i}", c, k))
    A = stoff("mastblau", "#123A63", .30, .15, relief=.04, fleck=.12, lack=.6); G = stoff("mastgrau", "#8D9296", .35, .8, relief=.06, fleck=.2); [kasten(.76 + s * .9 - .08, .76 + s * .9 + .08, 9.93, 10.07, 0, 5.4, G, .01) for s in (-1, 1)]; kasten(-.72, 2.24, 9.86, 10.14, 5.00, 6.92, A, .04); flaeche([(-.64, 9.855, 5.08), (2.16, 9.855, 5.08), (2.16, 9.855, 6.84), (-.64, 9.855, 6.84)], r.bildstoff("tafel", B / "tafel_leer.png", .75, 2.6))
    r.himmel(hdri="hansaplatz", kraft=.45, dreh=30)
    if v == 0: r.lampe((-.5, -.3, 1.7), (0, .1, 1), .3, 2.2, "#9DBBEA"); r.lampe((.6, -.1, 1.6), (0, .1, 1.05), .2, 1.6, "#FFD6A0")
    if v == 1: r.lampe((-1.3, .5, 2.0), (0, .05, 1.0), .16, 30, "#FFC27A")                      # Laterne zieht links vorbei
    if v == 2: r.lampe((1.3, .2, 2.0), (0, .05, 1.0), .16, 30, "#FFC27A")


@szene(blicke=[(0, -2.6, 1.25, 99, 0)], rand=1.4, licht=.55, fokus={"fest": (7.4, .010)})
def mast(v=0): T.S["mast"][0]()


@szene(blicke=[(.28, -.24, 1.13, 90, 0)], rand=1.45, licht=1.0, fest=2, fokus={"fest": (.73, .0055)}, frei={"kappe": ((.28, -.24, 1.13, 90, 0), 1.0)}, folge={"kappe": 24})
def deckel(v=0):
    """offener Tank, v0 grau (1. bis 6. Januar), v1 warm (Deckel gilt); die Kappe ist eine eigene Bildfolge: hängen, hochschwenken, zudrehen"""
    from mathutils import Matrix
    T.tankszene(bool(v), False)
    if v: return
    x, z = .25, 1.12; y = .5 + .16 * ((z - 1.28) / .9) ** 2; G = stoff("gummischwarz", "#121315", .6, relief=.2, koernung=80); a = set(bpy.data.objects); T.tankdeckel(0, 0, 0); V = [o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); s = lambda u, p, q: (lambda w: w * w * (3 - 2 * w))(min(1, max(0, (u - p) / (q - p)))); A = r.Vector((x + .02, y + .05, z - .06))
    for j in range(24):
        u = j / 23; h, e, k = s(u, 0, .42), s(u, .40, .80), s(u, .36, 1); P = r.Vector((x - .035 * (1 - h), y - .030 - .060 * math.sin(math.pi * min(1, u / .62)) ** 1 * (1 - e) + .070 * e, z - .150 * (1 - h))); M = Matrix.Translation(P) @ Matrix.Rotation(-math.tau * k, 4, "Y")
        for o in V: c = o.copy(); bpy.context.collection.objects.link(c); c.matrix_world = M @ o.matrix_world; c["ebene"] = f"kappe.{j}"
        with r.ebene(f"kappe.{j}"): E_ = P + r.Vector((.015 * (1 - h), -.005, .025 * (1 - h) - .047 * h)); m = (A + E_) / 2; rohr([tuple(A), (A.x * .7 + m.x * .3 + .01, m.y - .02, A.z * .6 + m.z * .4), (m.x + .012, m.y - .03 + .02 * e, m.z - .012 * h), tuple(E_)], .0028, G)
    for o in V: bpy.data.objects.remove(o)


@szene(blicke=[(0, -3.2, 1.7, 94, 0)], rand=1.4, licht=.85)
def tanklager(v=0): T.tanklager()


@szene(blicke=[(-.22, -2.4, 1.6, 95, 0)], rand=1.35, licht=.6)
def autobahn(v=0): T.autobahn(True)


ZETTEL = 32
@szene(blicke=[(.29, -.46, 1.31, 90, 0)], rand=1.4, licht=1.0, fokus={"fest": (.66, .006)}, frei={"zettel": ((.29, -.46, 1.31, 90, 0), 1.0)}, folge={"zettel": ZETTEL})
def bon(v=0):
    """Bon schiebt sich aus dem Drucker: Bild j zeigt den Anteil (j+1)/ZETTEL, oben kommt zuerst"""
    T.bon(True); M = r.bildstoff("bon", B / "bon.png", .6, .30, relief=(60, .05), durch=.2); n = 40
    for j in range(ZETTEL):
        u = (j + 1) / ZETTEL; X, f = [], []
        for i in range(n + 1): t = u * i / n; X += [(.19 + .01 * t, .215 - .20 * t ** 2.2, 1.15 + .36 * t - .05 * t ** 4), (.39 + .012 * t, .215 - .19 * t ** 2.2, 1.15 + .36 * t - .045 * t ** 4)]
        for i in range(n): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
        with r.ebene(f"zettel.{j}"):
            o = netz(X, f, M, glatt=True); l = o.data.uv_layers.new()
            for q in o.data.loops: i = q.vertex_index; l.data[q.index].uv = (i % 2, 1 - u + u * (i // 2) / n)


def main():
    a = sys.argv; opt = lambda n, d: type(d)(a[a.index(n) + 1]) if n in a else d; ziel = Path(a[1]); sk, pr, fa = opt("--skala", .8), opt("--proben", 40), opt("--faden", 1); nur = opt("--nur", "").split(",") if "--nur" in a else None
    for n in a[2].split(","):
        f, k = S[n]; Z = ziel / n; Z.mkdir(parents=True, exist_ok=True); mp = Z / "meta.json"; meta = json.loads(mp.read_text()) if mp.exists() else {}; meta.update(rand=k["rand"], blicke=k["blicke"], anker={}, wasser=False, skala=sk); meta.setdefault("frei", {}); fk = k.get("fokus", {})
        for v in range(k.get("fest", 1)):
            if "--fassung" in a and v not in map(int, opt("--fassung", "").split(",")): continue
            r.neu(); f(v); r.werte(pr, k["licht"], faden=fa); bpy.context.view_layer.update(); L = [(o, o["nur"].split(","), o.data.energy) for o in bpy.data.objects if o.get("nur")]
            def licht(e): [setattr(o.data, "energy", w if e in q else 0) for o, q, w in L]
            for i, c in enumerate(k["blicke"]):
                if nur and f"fest_{i}" not in nur: continue
                licht("fest"); fo = fk.get("fest", (None, 0)); r.kamera(c, k["rand"], *(fo[i] if isinstance(fo, list) else fo), sk); r.sichtbar(lambda e: (e == "fest",) * 2); r.rendern(Z / f"fest_{i}_{v}.png")
                if v == 0: r.tiefe(Z / f"fest_{i}_z.exr"); KB.exr_npy(Z / f"fest_{i}_z.exr")
            if v: continue
            for e, (c, fein) in k.get("frei", {}).items():
                if nur and e not in nur: continue
                licht(e); fl = k.get("folge", {}).get(e); r.kamera(c, k["rand"], *fk.get(e, (None, 0)), sk * fein); namen = [f"{e}.{i}" for i in range(fl)] if fl else [e]; rm = [KB.ecken(x) for x in namen]; s = bpy.context.scene.render; W, H = s.resolution_x, s.resolution_y; q = [g([m[0][i] for m in rm]) for i, g in enumerate((min, max, min, max))]; ra = tuple(round(x * y) / y for x, y in zip(q, (W, W, H, H)))
                meta["frei"][e] = dict(rahmen=[round(ra[0] * W), round((1 - ra[3]) * H)], voll=[W, H], blick=list(c), mitte=rm[0][1], folge=None, bilder=fl)
                if fl: bpy.context.scene.cycles.samples = max(16, pr // 2)
                for j, x in list(enumerate(namen))[slice(*[int(q) if q else None for q in opt("--bilder", ":").split(":")])]: r.sichtbar(lambda y: (y == x, y in (x, "fest"))); r.rendern(Z / f"{e}_{j}.png", True, ra)
                bpy.context.scene.cycles.samples = pr
        if mp.exists(): meta["frei"] = {**json.loads(mp.read_text()).get("frei", {}), **{e: q for e, q in meta["frei"].items() if not nur or e in nur}}      # parallele Läufe ergänzen sich
        mp.write_text(json.dumps(meta)); print("fertig", n, flush=True)


if __name__ == "__main__": main()
