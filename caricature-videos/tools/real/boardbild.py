"""Storyboard-Platten veredeln: python3 tools/real/boardbild.py PLATTEN ZIEL → ZIEL/name.jpg, bei „vorn“ dazu name_vorn.png (liegt vor dem Panda), „nebel“ aus der Entfernung"""
import glob, json, os, subprocess, sys
import cv2
import numpy as np
P, Z = sys.argv[1:3]; HELL = "hell" in sys.argv[3:]; os.makedirs(Z, exist_ok=True); q = np.random.default_rng(4); y, x = np.mgrid[0:1920, 0:1080]
E = [e for e in glob.glob(P + "/*_t.exr") if not os.path.exists(e[:-4] + ".npy") or os.path.getmtime(e) > os.path.getmtime(e[:-4] + ".npy")]  # OpenCV liest hier kein EXR, Blender schon
if E: subprocess.run(["/tmp/claude-0/bpyenv/bin/python", "-c", "import bpy,sys,numpy as np\nfor e in sys.argv[1:]:\n i=bpy.data.images.load(e);a=np.empty(len(i.pixels),'f4');i.pixels.foreach_get(a);np.save(e[:-4]+'.npy',a.reshape(i.size[1],i.size[0],-1)[::-1,:,0])", *E], check=True, stdout=subprocess.DEVNULL)
for f in sorted(glob.glob(P + "/*.png")):
    n = os.path.basename(f)[:-4]; m = json.load(open(P + f"/{n}.json")) if os.path.exists(P + f"/{n}.json") else {}; i = cv2.resize(cv2.imread(f), (1080, 1920), interpolation=cv2.INTER_CUBIC).astype("f4") / 255; t = None
    if "vorn" in m or "nebel" in m: t = np.load(P + f"/{n}_t.npy")
    if "nebel" in m: a, b, c = m["nebel"]; k = np.clip((cv2.resize(t, (1080, 1920)) - a) / (b - a), 0, 1)[..., None]; k = cv2.GaussianBlur(k, (0, 0), 6)[..., None] ** .7; i = i * (1 - k) + np.array([int(c[j:j + 2], 16) / 255 for j in (5, 3, 1)], "f4") * k
    if not HELL: i = i * 1.12; h = cv2.GaussianBlur(np.clip(i - .75, 0, 1), (0, 0), 22); i = np.clip(i + h * .5, 0, 1) ** .90; i = i * (1 - .20 * np.clip(np.hypot((x - 540) / 760, (y - 960) / 1240) - .5, 0, None)[..., None]) + q.normal(0, .008, (1920, 1080, 1))
    i = np.clip(i * (1.055 if HELL else 1), 0, 1)
    o = np.clip(i * 255, 0, 255).astype("u1"); cv2.imwrite(f"{Z}/{n}.jpg", o, [1, 94])
    if "vorn" in m: g = cv2.GaussianBlur(cv2.resize((t < m["vorn"]).astype("f4"), (1080, 1920), interpolation=cv2.INTER_LINEAR), (0, 0), .9); cv2.imwrite(f"{Z}/{n}_vorn.png", np.dstack([o, (np.clip((g - .25) / .6, 0, 1) * 255).astype("u1")]))
print(len(glob.glob(Z + "/*.jpg")), "Bilder")
