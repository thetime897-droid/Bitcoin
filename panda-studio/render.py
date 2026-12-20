"""Rendert Frames aus build/scene.blend.

  python3 render.py 1 588            # Bereich (inklusive)
  python3 render.py --frames 10,60   # einzelne Frames
  SAMPLES=6 python3 render.py ...    # Vorschau-Qualität
Bereits vorhandene Frames werden übersprungen (Fortsetzen nach Abbruch).
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from common import BUILD

bpy.ops.wm.open_mainfile(filepath=os.path.join(BUILD, "scene.blend"))
sc = bpy.context.scene
if os.environ.get("SAMPLES"):
    sc.cycles.samples = int(os.environ["SAMPLES"])
out = os.environ.get("OUT", os.path.join(BUILD, "frames"))
os.makedirs(out, exist_ok=True)
args = sys.argv[1:]
if args and args[0] == "--frames":
    frames = [int(x) for x in args[1].split(",")]
else:
    a, b = (int(args[0]), int(args[1])) if args else (sc.frame_start, sc.frame_end)
    frames = list(range(a, b + 1))
for f in frames:
    p = os.path.join(out, f"r_{f:04d}.png")
    if os.path.exists(p) and not os.environ.get("FORCE"):
        continue
    sc.frame_set(f)
    sc.render.filepath = p
    t = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"frame {f} {time.time() - t:.1f}s", flush=True)
