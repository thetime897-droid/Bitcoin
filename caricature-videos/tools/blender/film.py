"""Film: Szenen der weißen Bühne als echte 3D-Animation (Cycles, Bewegungsunschärfe, Physik) statt Standbild.
    python film.py NAME station[,…]|alle [--skala .667] [--proben 8] [--faden 1] [--bereich a:b] [--at sek,sek] [--ziel ORDNER]
NAME → examples/NAME.json (Plan aus prep_story.py) und tools/blender/film_NAME.py mit je einer Funktion pro Station: def szene(F).
Gerechnet wird nur, was sich bewegt: steht alles still und die Kamera ist langsam, rechnet film_komp.py die Zwischenbilder aus der Tiefe.
    F.t0, F.t1, F.E["wort"]        Zeiten in Sekunden         T = F.teil(lambda: kasten(…), um=(x, y, z))   bewegliche Gruppe
    T.auf / T.fall / T.rein / T.raus / T.weg / T.dreh / T.bahn / T.an / T.aus      Bewegungen, beliebig kombinierbar
    F.physik(…)                    Starrkörper (Bullet) mit Zeitlupe"""
import importlib, json, math, os, sys, time
from pathlib import Path
import numpy as np
W0 = Path(__file__).resolve().parent; sys.path[:0] = [str(W0), str(W0.parent)]
import bpy  # noqa: E402
import OpenEXR  # noqa: E402
from mathutils import Euler, Matrix, Quaternion, Vector  # noqa: E402
import real as r  # noqa: E402
import storycam as sc  # noqa: E402
import weiss  # noqa: E402
FPS = 30; ROOT = W0.parents[1]; sm = sc.sm
klemm = lambda u: min(1., max(0., u))
aus3 = lambda u: 1 - (1 - klemm(u)) ** 3
ein3 = lambda u: klemm(u) ** 3
def feder(u, hz=1.5, d=5.5):
    """0 → 1 mit kleinem Überschwingen (u in Einheiten der Dauer)"""
    return 0. if u <= 0 else 1 - math.exp(-d * u) * math.cos(math.tau * hz * u * .5)


class Teil:
    def __init__(s, o): s.o = o; s.f = []; s.v = []; s.b = None; s.L, s.R, s.S = np.array(o.location), np.array(o.rotation_euler), np.array(o.scale)
    def bewegt(s, fn): s.f.append(fn); return s                                            # fn(t) → (Weg, Grad, Größe)
    def an(s, t): s.v.append(lambda q: q >= t - 1e-6); return s
    def aus(s, t): s.v.append(lambda q: q < t - 1e-6); return s
    def auf(s, t, d=.45, achse="z", weich=False):
        """wächst aus dem Nichts (achse z = nach oben, xyz = ganz)"""
        def f(q): k = max(.0015, sm((q - t) / d) if weich else feder((q - t) / d)); return (0, 0, 0), (0, 0, 0), (k if "x" in achse else 1, k if "y" in achse else 1, k)
        return s.an(t).bewegt(f)
    def fall(s, t, h=.5, d=.26, prall=.10, kipp=0.):
        """fällt bis t + d aus der Höhe h, prallt einmal kurz ab"""
        def f(q):
            u = (q - t) / d
            if u < 1: z = h * (1 - klemm(u) ** 2); return (0, 0, z), (kipp * (1 - klemm(u)), 0, 0), (1, 1, 1)
            w = (u - 1) / .8; return (0, 0, 4 * prall * h * w * (1 - w) if w < 1 else 0), (0, 0, 0), (1, 1, 1)
        return s.an(t).bewegt(f)
    def rein(s, t, d=.5, von=(0, 0, .3), dreh=(0, 0, 0), k=1., schwung=True):
        def f(q): u = 1 - (feder((q - t) / d, 1., 5) if schwung else aus3((q - t) / d)); return tuple(a * u for a in von), tuple(a * u for a in dreh), (1 + (k - 1) * u,) * 3
        return s.an(t).bewegt(f)
    def raus(s, t, d=.4, nach=(0, 0, .3), dreh=(0, 0, 0), k=1.):
        def f(q): u = ein3((q - t) / d) if d < 1 else sm((q - t) / d); return tuple(a * u for a in nach), tuple(a * u for a in dreh), (1 + (k - 1) * u,) * 3
        return s.aus(t + d).bewegt(f)
    def weg(s, t, d=.3, achse="xyz"):
        def f(q): k = max(.0015, 1 - ein3((q - t) / d)); return (0, 0, 0), (0, 0, 0), (k if "x" in achse else 1, k if "y" in achse else 1, k if "z" in achse else 1)
        return s.aus(t + d).bewegt(f)
    def dreh(s, fn): return s.bewegt(lambda q: ((0, 0, 0), fn(q), (1, 1, 1)))
    def bahn(s, fn): return s.bewegt(lambda q: (fn(q), (0, 0, 0), (1, 1, 1)))
    def hoehe(s, fn): return s.bewegt(lambda q: ((0, 0, 0), (0, 0, 0), (1, 1, max(.0015, fn(q)))))
    def wert(s, t):
        """→ sichtbar, Ort, Winkel (rad), Größe"""
        if not all(v(t) for v in s.v): return False, s.L, s.R, s.S
        if s.b: a = s.b(t); return (True, *a) if a is not None else (False, s.L, s.R, s.S)
        l, w, k = s.L.copy(), s.R.copy(), s.S.copy()
        for f in s.f: a, b, c = f(t); l += a; w += np.radians(b); k = k * np.asarray(c, float)
        return True, l, w, k


class Film:
    def __init__(F, plan, i): F.plan, F.i, F.st = plan, i, plan["stations"][i]; F.E = plan["E"]; F.t0, F.t1 = F.st["t0"], F.st["t1"]; F.T = []; F.dt = 1 / FPS
    def teil(F, was, um=(0, 0, 0)):
        """was: Funktion, Objekt oder Liste → Gruppe mit Drehpunkt „um“"""
        if callable(was): alt = set(bpy.data.objects); was(); was = [o for o in bpy.data.objects if o not in alt]
        elif not isinstance(was, (list, tuple)): was = [was]
        e = bpy.data.objects.new("teil", None); bpy.context.scene.collection.objects.link(e); e.location = um
        for o in was:
            if o.parent is None and o.get("ebene") not in ("licht", "boden"): o.parent = e; o.matrix_parent_inverse = Matrix.Translation(-Vector(um))
        T = Teil(e); F.T.append(T); return T
    def obj(F, o): T = Teil(o); F.T.append(T); return T
    def physik(F, los, fest=(), bewegt=(), tempo=None, dauer=3., start=(), boden=0., hz=240, reib=.55, prall=.18, masse=1., form="BOX", luft=(.03, .12), eng=.985, K=12., schlaf=True):
        """los: Objekte fallen frei; start: je Objekt (Geschwindigkeit, Drehung/s) oder None; bewegt: [(Objekt, fn(Sekunden) → Ort)] schieben; tempo(t) → Sekunden der Physik (Zeitlupe). Film-Zeit t → Lage"""
        s = bpy.context.scene; bpy.ops.object.select_all(action="DESELECT")
        if s.rigidbody_world is None: bpy.ops.rigidbody.world_add()
        g0 = tuple(s.gravity); s.gravity = (0, 0, -9.81 * K); merk = [(o, o.location.copy(), o.scale.copy()) for o in [*los, *fest, *(q[0] for q in bewegt)]]      # im Großen gerechnet (kleine Körper zittern sonst)
        for o, l, k_ in merk: o.location = l * K; o.scale = k_ * K * (eng if o in los else 1)
        w = s.rigidbody_world; w.use_split_impulse = True; w.substeps_per_frame = 10; w.solver_iterations = 20; w.time_scale = 1; s.render.fps = 120; n = int(dauer * 120); w.point_cache.frame_start = 1; w.point_cache.frame_end = n + 2; s.frame_set(1)
        def rb(o, art, f="BOX"): bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_add(type=art); o.select_set(False); q = o.rigid_body; q.collision_shape = f; q.friction = reib; q.restitution = prall; q.use_margin = True; q.collision_margin = .00008 * K; return q
        g = r.kasten(-60, 60, -60, 60, -2.5, 2.5, None, 0); g.location = (0, 0, boden * K - 2.5); bpy.context.view_layer.update(); rb(g, "PASSIVE")
        for o in fest: rb(o, "PASSIVE")
        for o, fn in bewegt:
            rb(o, "PASSIVE", "BOX").kinematic = True
            for k in range(1, n + 2): o.location = [c * K for c in fn((k - 1) / 120)]; o.keyframe_insert("location", frame=k)
        for k, o in enumerate(los):
            q = rb(o, "ACTIVE", form); q.mass = masse * float(np.prod(o.dimensions)) / K ** 3 * 1e4 + .02; q.use_deactivation = True; q.use_start_deactivated = schlaf and not start; q.deactivate_linear_velocity = .02 * K; q.linear_damping, q.angular_damping = luft; v = start[k] if k < len(start) else None; l0 = o.location.copy(); r0 = o.rotation_euler.copy()
            if v is not None:                                                                  # Anfangsschwung: erste Bilder geführt, dann frei
                a = int(v[2] * 120) + 1 if len(v) > 2 else 1; q.kinematic = True; q.keyframe_insert("kinematic", frame=1); q.kinematic = True; q.keyframe_insert("kinematic", frame=a + 2); q.kinematic = False; q.keyframe_insert("kinematic", frame=a + 3); o.keyframe_insert("location", frame=1); o.keyframe_insert("rotation_euler", frame=1); o.keyframe_insert("location", frame=a); o.keyframe_insert("rotation_euler", frame=a); o.location = l0 + Vector(v[0]) * (2 * K / 120); o.rotation_euler = [x + y * 2 / 120 for x, y in zip(r0, v[1])]; o.keyframe_insert("location", frame=a + 2); o.keyframe_insert("rotation_euler", frame=a + 2)
                for c in _kurven(o):
                    for p in c.keyframe_points: p.interpolation = "LINEAR" if c.data_path != "rigid_body.kinematic" else "CONSTANT"
        A = np.zeros((n + 1, len(los), 7), "f8")
        for k in range(n + 1):
            s.frame_set(k + 1); dg = bpy.context.evaluated_depsgraph_get()
            for j, o in enumerate(los): m = o.evaluated_get(dg).matrix_world; q = m.to_quaternion(); A[k, j] = (*(m.translation / K), *q)
        for k in range(1, n + 1): f = (A[k, :, 3:] * A[k - 1, :, 3:]).sum(-1) < 0; A[k, f, 3:] *= -1
        s.frame_set(1); bpy.ops.object.select_all(action="DESELECT")
        for o in [*los, *fest, *(q[0] for q in bewegt), g]: bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.rigidbody.object_remove(); o.select_set(False); o.animation_data_clear()
        bpy.data.objects.remove(g); bpy.ops.rigidbody.world_remove(); s.gravity = g0
        for o, l, k_ in merk: o.location = l; o.scale = k_
        s.render.fps = FPS; tempo = tempo or (lambda t: t - F.t0)
        for j, o in enumerate(los):
            o.rotation_mode = "QUATERNION"; T = F.obj(o); T.R = A[0, j, 3:].copy(); S0 = np.array(o.scale)
            def b(t, j=j, S0=S0): x = min(max(0, tempo(t)) * 120, n - 1e-3); k = int(x); u = x - k; a = A[k, j] * (1 - u) + A[k + 1, j] * u; return a[:3], a[3:] / np.linalg.norm(a[3:]), S0
            T.b = b
        return A


def _kurven(o):
    a = o.animation_data and o.animation_data.action
    if not a: return []
    try: return [c for l in a.layers for s in l.strips for b in s.channelbags for c in b.fcurves]
    except AttributeError: return list(a.fcurves)


def spur(o, pfad, X, f0, konst=None):
    """Werte je Bild als Schlüsselbilder (schnell, ohne keyframe_insert)"""
    X = np.asarray(X, "f4").reshape(len(X), -1); o.animation_data_create(); a = o.animation_data.action
    if a is None: a = bpy.data.actions.new("a"); o.animation_data.action = a
    for i in range(X.shape[1]):
        try: c = a.fcurve_ensure_for_datablock(o, pfad, index=i)
        except TypeError: c = a.fcurve_ensure_for_datablock(o, pfad)
        n = len(X); c.keyframe_points.add(n - len(c.keyframe_points)); q = np.empty(n * 2, "f4"); q[::2] = np.arange(n) + f0; q[1::2] = X[:, i]; c.keyframe_points.foreach_set("co", q); art = np.ones(n, "i4")
        if konst is not None: art[:-1][konst] = 0
        c.keyframe_points.foreach_set("interpolation", art); c.update()


def _weg(o, L, R, S, C):
    """größter Weg der Ecken von o (samt Kindern) je Bild, in Pixeln (Bild 1920 hoch)"""
    K = [o, *o.children_recursive]; P = [(k.matrix_world.translation if k.type != "MESH" and k.type != "FONT" and k.type != "CURVE" else k.matrix_world @ Vector(c)) for k in K for c in (k.bound_box if k.type in ("MESH", "FONT", "CURVE") else [(0, 0, 0)])]; P = np.array(P); lo, hi = P.min(0), P.max(0); E_ = np.array([[(lo, hi)[a >> b & 1][b] for b in range(3)] for a in range(8)]); M = np.array(o.matrix_world.inverted()); E_ = E_ @ M[:3, :3].T + M[:3, 3]; W_ = np.empty((len(L), 8, 3))
    for j in range(len(L)): q = Quaternion(R[j]) if R.shape[1] == 4 else Euler(R[j]).to_quaternion(); W_[j] = (E_ * S[j]) @ np.array(q.to_matrix()).T + L[j]
    d = np.linalg.norm(np.diff(W_, axis=0), axis=-1).max(1); a = np.linalg.norm(W_.mean(1) - C[:, :3], axis=1)[:-1]; return d / np.maximum(a, .05) * sc.F


def ton(a):
    """Szenenlicht → Bild wie „Khronos PBR Neutral“, Weiß wird ganz weiß"""
    a = np.maximum(a, 0); x = a.min(-1, keepdims=True); o = np.where(x < .08, x - 6.25 * x * x, .04); a = a - o; p = a.max(-1, keepdims=True); s = .8 - .04; d = 1 - s; q = 1 - d * d / (np.maximum(p, 1e-6) + d - s); h = np.where(p < s, 1, q / np.maximum(p, 1e-6)); b = a * h; g = 1 - 1 / (.15 * (p - q) + 1); b = np.where(p < s, a, b * (1 - g) + q * g)
    b = np.clip(b, 0, 1); b = np.where(b <= .0031308, b * 12.92, 1.055 * b ** (1 / 2.4) - .055); return np.clip(b * 1.055, 0, 1)


def hauptteil():
    global FPS; a = sys.argv; opt = lambda n, d: type(d)(a[a.index(n) + 1]) if n in a else d; name = a[1]; plan = json.loads((ROOT / f"remotion/public/{name}/plan.json").read_text()); FPS = plan["fps"]; k30 = FPS / 30; mod = importlib.import_module(f"film_{name}"); Z = Path(opt("--ziel", f"/tmp/claude-0/film/{name}")); os.environ.setdefault("REAL", "/tmp/claude-0/real"); import cv2_ersatz as cv  # noqa: F401
    st = plan["stations"]; bw = plan.get("mischung", .16); welche = [s["room"] for s in st] if a[2] == "alle" else a[2].split(","); tmp = Z / f"_{os.getpid()}.exr"
    for n in welche:
        i = next(k for k, s in enumerate(st) if s["room"] == n); s_ = st[i]; O = Z / n; O.mkdir(parents=True, exist_ok=True); t_ = time.time(); r.neu(); F = Film(plan, i); getattr(mod, n)(F); s = bpy.context.scene
        f0 = 0 if i == 0 else int(math.floor((s_["t0"] - bw) * FPS)); f1 = plan["frames"] if i == len(st) - 1 else int(math.ceil((s_["t1"] + bw) * FPS)) + 1; N = f1 - f0 + 2; tt = [(f0 + k) / FPS for k in range(N)]
        # Bewegungen in Schlüsselbilder
        neu_ = np.zeros(N, bool); C = np.array([sc.camera(plan, t, i)[:5] for t in tt]); PX = np.zeros(N); bpy.context.view_layer.update()   # PX: schnellster Weg eines Teils von Bild j zu j + 1 in Pixeln
        for T in F.T:
            if not (T.f or T.v or T.b): continue
            w = [T.wert(t) for t in tt]; vis = np.array([q[0] for q in w]); L = np.array([q[1] for q in w], "f8"); R = np.array([q[2] for q in w], "f8"); S = np.array([q[3] for q in w], "f8"); X = np.concatenate([L, R, S], 1); X[~vis] = 0; neu_[1:] |= (np.abs(np.diff(X, axis=0)).max(1) > 2e-5) | (vis[1:] != vis[:-1]); ko = vis[1:] != vis[:-1]; PX[:-1] = np.maximum(PX[:-1], np.where(ko, 1e3, _weg(T.o, L, R, S, C) * (vis[1:] & vis[:-1]))); L[~vis] = (0, 0, -30)
            spur(T.o, "location", L, f0, ko); spur(T.o, "rotation_quaternion" if R.shape[1] == 4 else "rotation_euler", R, f0, ko); spur(T.o, "scale", S, f0, ko)
        r.werte(opt("--proben", 8), 0, faden=opt("--faden", 1), stufen=4); weiss.werte(0); fo = np.array(s_.get("fokus_welt", (0, 0, .15)), float); q = opt("--skala", .667); k = r.kamera(C[0], 1.0, 1.0, s_.get("blende", .002), q); k.data.clip_start = .005; D = np.linalg.norm(C[:, :3] - fo, axis=1); D = np.maximum(D, .02)
        spur(k, "location", C[:, :3], f0); spur(k, "rotation_euler", np.stack([np.radians(C[:, 3]), np.zeros(N), np.radians(C[:, 4])], 1), f0); spur(k.data, "dof.focus_distance", D, f0)
        cy = s.cycles; cy.denoising_quality = "FAST"; cy.denoising_prefilter = "FAST"; cy.diffuse_bounces = 2; cy.glossy_bounces = 3; cy.transmission_bounces = s_.get("glas", 4); cy.max_bounces = max(4, s_.get("glas", 4)); cy.seed = 3; cy.use_animated_seed = False; s.render.use_motion_blur = True; s.render.motion_blur_shutter = .5 * k30; s.render.motion_blur_position = "START"; s.view_layers[0].use_pass_z = True; r.sichtbar(lambda e: (e != "vorlage",) * 2)
        im = s.render.image_settings; im.media_type = "MULTI_LAYER_IMAGE"; im.file_format = "OPEN_EXR_MULTILAYER"; im.color_depth = "32"; im.exr_codec = "NONE"; s.render.filepath = str(tmp)
        # Auswahl: schnelle Bewegung jedes Bild, langsame und reine Kamerafahrten mit Lücken (film_komp.py rechnet die Bilder dazwischen)
        gr_ = opt("--sprung", 15.); ma = s_.get("mass", 1.); weg = lambda x, y: sc.F * math.radians(abs(x[3] - y[3]) + abs(x[4] - y[4])) + sc.F * math.dist(x[:3], y[:3]) / (s_.get("nah", 2.2) * ma); B, letzt = [], None
        for j in range(N - 2):
            if letzt is None or PX[letzt:j + 1].sum() > gr_ or j - letzt >= 8 * k30 or weg(C[j], C[letzt]) > 34 or weg(C[j + 1], C[j]) > 13 / k30 or j == N - 3: B.append(f0 + j); letzt = j
        vh = O / "vorher.json"; da = set(json.loads(vh.read_text())) if vh.exists() else {int(z.stem[2:]) for z in O.glob("f_*.jpg")}; B = [f for f in B if f in da or not ({f - 1, f + 1} & da and PX[f - f0] < 3 and weg(C[f - f0 + 1], C[f - f0]) < 4)] if k30 > 1 else B
        if "--at" in a: B = [int(float(x) * FPS) for x in opt("--at", "").split(",")]; B = [f for f in B if f0 <= f < f1]
        if "--bereich" in a: x, y = map(int, opt("--bereich", "").split(":")); B = [f for f in B if x <= f < y]
        if "--teil" in a: x, y = map(int, opt("--teil", "").split("/")); B = B[x::y]
        if "--zaehl" in a: print(n, len(B), "von", N - 2, "Bildern, neu", sum(not (O / f"f_{f:04d}.jpg").exists() for f in B), round(time.time() - t_, 1), "s Aufbau", flush=True); continue
        (O / "meta.json").write_text(json.dumps(dict(f0=f0, f1=f1, pult=weiss.PULT[0])))
        for f in B:
            z = O / f"f_{f:04d}.jpg"
            if z.exists() and "--neu" not in a: continue
            s.frame_set(f); bpy.ops.render.render(write_still=True); ka = {x.split(".", 1)[-1]: y.pixels for te in OpenEXR.File(str(tmp), separate_channels=True).parts for x, y in te.channels.items()}; os.environ.get("KANAELE") and print(list(ka)); b = np.stack([ka[f"Combined.{x}"] for x in "RGB"], -1); d = next(y for x, y in ka.items() if "Depth" in x or x.endswith((".Z", ".V")) or x in ("Z", "V")); np.save(O / f"f_{f:04d}.npy", np.minimum(d, 900).astype("f2")); cv.schreibe(z, ton(b))
        print("fertig", n, len(B), "Bilder", round(time.time() - t_, 1), "s", flush=True)
    tmp.unlink(missing_ok=True)


if __name__ == "__main__": sys.modules["film"] = sys.modules["__main__"]; hauptteil()
