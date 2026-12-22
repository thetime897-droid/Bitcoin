#!/usr/bin/env python3
"""Rendert die in Blender gebaute Linien-Welt (linerooms.py --export → world.npz) sehr schnell per OpenGL (Mesa, headless).

    python3 tools/linerender.py world.npz plan.json OUTDIR [--frames a:b] [--step n]
Gleiche Kamera (blender/linecam.py) und gleiche Farben/Ferne wie das Blender-Material; Flug-Bewegungsunschärfe aus Zwischenbildern.
"""
import argparse
import json
import math
import sys
from pathlib import Path

import cv2
import moderngl
import numpy as np

sys.path.insert(0, str(Path(__file__).parent / "blender"))
import linecam as lc  # noqa: E402

W, H, SS = lc.W, lc.H, 1.5
VS = """#version 330
in vec3 p; in vec3 n; uniform mat4 mvp; out vec3 q; out float nx;
void main(){ gl_Position = mvp*vec4(p,1.0); q = p; nx = abs(n.x); }"""
FS = """#version 330
in vec3 q; in float nx; uniform vec3 cam; uniform vec3 col; uniform vec2 far; uniform float shade; out vec4 o;
void main(){ float d = distance(q,cam); float u = clamp((d-far.x)/(far.y-far.x),0.,1.); u = u*u*(3.-2.*u); o = vec4(mix(col-shade*nx, vec3(0.985,0.985,0.99), u),1.); }"""
LAYERS = dict(boden=((0.985, 0.985, 0.99), (30, 75), 0), raster=((0.835, 0.84, 0.872), (8, 52), 0),
              flaechen=((0.99, 0.99, 0.995), (30, 75), 0.02), linien=((0.66, 0.67, 0.715), (16, 62), 0))


def mvp(pos, yaw):
    n, f = 0.06, 400.0
    t = lc.SENS / 2 / lc.LENS
    P = np.array([[1 / (t * W / H), 0, 0, 0], [0, 1 / t, 0, 0], [0, 0, -(f + n) / (f - n), -2 * f * n / (f - n)], [0, 0, -1, 0]])
    a = math.radians(lc.PITCH)
    ca, sa, cy, sy = math.cos(a), math.sin(a), math.cos(yaw), math.sin(yaw)
    R = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])
    V = np.eye(4)
    V[:3, :3] = R.T
    V[:3, 3] = -R.T @ np.array(pos)
    return (P @ V).astype("f4")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("world"); ap.add_argument("plan"); ap.add_argument("out")
    ap.add_argument("--frames"); ap.add_argument("--step", type=int, default=1)
    a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text())
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    ctx = moderngl.create_standalone_context(backend="egl")
    pr = ctx.program(vertex_shader=VS, fragment_shader=FS)
    z = np.load(a.world)
    vao = {}
    for k in LAYERS:
        vbo = ctx.buffer(np.concatenate([z[k + "_v"], z[k + "_n"]], 1).astype("f4").tobytes())
        vao[k] = ctx.vertex_array(pr, [(vbo, "3f 3f", "p", "n")])
    w, h = int(W * SS), int(H * SS)
    ms = ctx.framebuffer([ctx.renderbuffer((w, h), 3, samples=4)], ctx.depth_renderbuffer((w, h), samples=4))
    rs = ctx.simple_framebuffer((w, h), 3)
    ctx.enable(moderngl.DEPTH_TEST)

    def shot(t):
        pos, yaw, fly, _ = lc.camera(plan, t)
        ms.use()
        ctx.clear(0.985, 0.985, 0.99, 1.0)
        pr["mvp"].write(mvp(pos, yaw).T.tobytes())
        pr["cam"].value = tuple(pos)
        for k, (c, far, sh) in LAYERS.items():
            pr["col"].value, pr["far"].value, pr["shade"].value = c, far, sh
            vao[k].render()
        ctx.copy_framebuffer(rs, ms)
        im = np.frombuffer(rs.read(components=3, alignment=1), np.uint8).reshape(h, w, 3)[::-1, :, ::-1]
        return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA), fly

    x, y = map(int, a.frames.split(":")) if a.frames else (0, plan["frames"])
    for f in range(x, y, a.step):
        t = f / plan["fps"]
        im, fly = shot(t)
        if fly > 0.02:                       # Bewegungsunschärfe im Flug: 9 Zwischenbilder über den halben Bildabstand
            acc = im.astype("f4")
            for k in range(1, 9):
                acc += shot(t + k / 9 * 0.5 / plan["fps"])[0]
            im = np.clip(acc / 9 + 0.5, 0, 255).astype(np.uint8)
        cv2.imwrite(str(out / f"f_{f:04d}.jpg"), im, [cv2.IMWRITE_JPEG_QUALITY, 93])
    print("fertig", len(range(x, y, a.step)))


if __name__ == "__main__":
    main()
