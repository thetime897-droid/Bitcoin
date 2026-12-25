#!/usr/bin/env python3
"""Rendert die in Blender gebauten Orte (blender/worlds.py → WORLD/<raum>.npz) per OpenGL: flache Zeichentrick-Farben in 3 Stufen,
Konturen (Kanten + Umriss runder Formen), Schlagschatten am Boden, Himmel-Verlauf, bewegte Teile, Überblendung im Kameraflug.

    python3 tools/worldrender.py WORLD plan.json OUTDIR [--frames a:b] [--step n] [--still raum:sek,raum:sek]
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
VIEW = (1.0, 0.0, 0.0)            # Ausschnitt: Maßstab und Versatz der ganzen Szene im Bild (Safezone), siehe storycam.SAFE
VS = """#version 330
in vec3 p; in vec3 n; in vec3 c; in vec3 off; in float part; in float wave;
uniform mat4 mvp; uniform vec3 cam; uniform float time; uniform float dick; uniform int mode; uniform sampler2D tex; out vec3 q; out vec3 nn; out vec3 cc;
void main(){ int k=int(part+.5); mat4 M=mat4(texelFetch(tex,ivec2(0,k),0),texelFetch(tex,ivec2(1,k),0),texelFetch(tex,ivec2(2,k),0),texelFetch(tex,ivec2(3,k),0));
 vec3 v=p; v.y+=wave*sin(time*6.-p.x*3.2+p.z*.6)*1.6; v.z+=wave*.35*sin(time*6.-p.x*3.2); vec4 w=M*vec4(v,1.); vec3 N=mat3(M)*n; float l=length(N); N=l>1e-5?N/l:N; float d=distance(w.xyz,cam);
 if(mode==1) w.xyz+=dick*mat3(M)*off*clamp(d/8.,.35,3.2)/max(length(M[0].xyz),1e-3)*step(1e-3,length(M[0].xyz));
 if(mode==2) w.xyz+=dick*N*clamp(d,2.,34.)*.00235*step(1e-3,l);
 if(mode>=3){ float z=max(w.z,0.); w.xyz=vec3(w.x+z*.62,w.y+z*.30,.008+.0004*d*.1); }
 q=w.xyz; nn=N; cc=c*(1.+.20*clamp(wave*5.,0.,1.)*cos(time*6.-p.x*3.2+p.z*.6)-.06*clamp(wave*5.,0.,1.)); gl_Position=mvp*w; }"""
FS = """#version 330
in vec3 q; in vec3 nn; in vec3 cc; uniform vec3 cam; uniform int mode; uniform vec3 top; uniform vec3 bot; uniform vec3 gnd; uniform float hz; uniform float smo; uniform float echt; uniform float dunst; out vec4 o;
void main(){ float d=distance(q,cam); float h=clamp((q.z+2.)/34.,0.,1.); vec3 air=mix(bot,top,h*.55); float f=clamp((d-14.)/62.,0.,1.); f=f*.78; f=max(f,dunst*smoothstep(12.5,21.,d));
 vec3 c=cc; if(mode==4){ if(d>46.) discard; o=vec4(.62*(1.-clamp((d-9.)/40.,0.,1.))); return; } if(mode==3){ if(d>46.) discard; c=gnd*vec3(.86,.87,.93); f=clamp((d-9.)/40.,0.,1.);air=gnd; }
 else if(mode==1){ f=clamp((d-8.)/46.,0.,1.)*.86; }
 else if(mode==2){ c=vec3(.165,.18,.27); f=clamp((d-8.)/46.,0.,1.)*.86; }
 else if(echt>.5){ vec3 N=normalize(nn); vec3 V=normalize(cam-q); if(smo<.5&&dot(N,V)<0.) N=-N; vec3 L=normalize(vec3(-.52,-.62,.60)); float w=.5+.5*dot(N,L); float s=mix(.70,1.0,smoothstep(.12,.80,w))+.03*max(N.z,0.); s*=mix(.86,1.,smoothstep(0.,1.3,q.z)); float g=pow(max(dot(N,normalize(L+V)),0.),36.)*(smo>.5?.16:.05);
  vec3 k=c*s; k=mix(k*vec3(.90,.94,1.08),k*vec3(1.006,1.0,.996),smoothstep(.72,1.,s)); if(echt>1.5&&smo>.5){ vec3 R=reflect(-V,N); float F=.05+.60*pow(1.-max(dot(N,V),0.),4.); vec3 hi=mix(gnd*.80,mix(bot,top,smoothstep(.05,.8,R.z)),smoothstep(-.10,.14,R.z)); hi+=vec3(.9)*smoothstep(.90,.975,dot(R,normalize(vec3(-.45,-.55,.70)))); k=mix(k,hi,min(F+.05,.62)); }
  c=min(k+g,vec3(1.)); }
 else { vec3 N=normalize(nn); float l=dot(N,normalize(vec3(-.52,-.62,.60))); float s; if(smo>.5) s= l>.62?1.07:(l>.02?1.:.86); else s= N.z>.6?1.05:(l>.25?1.:(l>-.15?.91:.83)); s*=mix(.93,1.,smoothstep(0.,1.6,q.z)); c=min(c*s,vec3(1.)); if(s<.9){ float warm=smoothstep(.25,.6,cc.r-cc.b); c=mix(mix(c,c*vec3(.93,.94,1.06),.8), c*vec3(1.12,1.0,.72), warm); } }
 o=vec4(mix(c,air,f),1.); }"""
VQ = "#version 330\nin vec2 a; out vec2 u; void main(){ u=a; gl_Position=vec4(a,.99999,1.); }"
FQ = """#version 330
in vec2 u; uniform vec3 cam; uniform mat3 rot; uniform vec2 fov; uniform vec3 top; uniform vec3 bot; uniform vec3 gnd; uniform vec3 lin; uniform float tile; uniform float isvoid; uniform vec2 ofs; out vec4 o;
void main(){ vec3 r=normalize(rot*vec3((u-ofs)*fov,-1.)); vec3 sky=mix(bot,top,smoothstep(-.02,.62,r.z)); if(r.z<0.&&isvoid>.5) sky=mix(bot,top,smoothstep(0.,.7,-r.z)*.55);
 if(r.z<-1e-4&&isvoid<.5){ float t=-cam.z/r.z; vec2 g=(cam+r*t).xy; vec3 c=gnd; if(tile>0.){ vec2 k=abs(fract(g/tile-.5)-.5)*tile; vec2 w=fwidth(g)*.9+.008; vec2 e=smoothstep(w*1.6,w*.6,k); c=mix(c,lin,max(e.x,e.y)*clamp(1.-t/40.,0.,1.)); }
  else { float s=sin(g.x*.55+sin(g.y*.31)*1.7)*sin(g.y*.42+1.3); c=mix(c,lin,smoothstep(.55,.6,s)*.55*clamp(1.-t/36.,0.,1.)); } sky=mix(c,bot,smoothstep(12.,70.,t)); }
 o=vec4(sky,1.); }"""


# weicher Schatten: Maske in eigener Textur, mit der Entfernung schwächer verwischt, auf den Boden gelegt
FB = """#version 330
in vec2 u; uniform sampler2D m; out vec4 o;
void main(){ vec2 c=u*.5+.5; float a=0.,w=0.,r=mix(.0135,.0028,smoothstep(.0,.52,c.y)); for(int i=0;i<40;i++){ float k=sqrt((float(i)+.5)/40.); float t=float(i)*2.39996; float g=1.-.55*k; a+=g*texture(m,c+vec2(cos(t),sin(t)*.5625)*r*k).r; w+=g; } o=vec4(a/w); }"""
FP = "#version 330\nin vec2 u; uniform sampler2D m; uniform vec3 sc; out vec4 o; void main(){ o=vec4(sc,texture(m,u*.5+.5).r); }"


def hexv(c): c = c.lstrip("#"); return tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
def T(v): M = np.eye(4); M[:3, 3] = v; return M
def S(k): M = np.eye(4) * k; M[3, 3] = 1; return M
def Rot(ax, d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a); M = np.eye(4); i, j = {"x": (1, 2), "y": (0, 2), "z": (0, 1)}[ax]; M[i, i] = M[j, j] = c; M[i, j] = -s; M[j, i] = s; return M
def around(M, p): p = np.array(p, float); return T(p) @ M @ T(-p)
def sm(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def coaster(x): return (13.5 if x < -7 else 13.5 - 11.8 * sm((x + 7) / 11)) + (2.6 * math.sin((x - 4) * 0.75) if x > 4 else 0)


def back(t):                    # Uhren/Zahnräder im Zeit-Museum: erst rasend zurück („Damals“), dann vorwärts
    a = min(t, 1.9); r = 520 * a if t < 1.9 else 520 * 1.9 - 160 * sm((t - 1.9) / 0.5) - 330 * max(0, t - 2.2); return r


def op(o, t):
    k = o[0]
    if k == "spin": return around(Rot(o[1], o[3] * t + o[4]), o[2])
    if k == "tilt": return around(Rot(o[1], -o[3] if o[1] == "y" else o[3]), o[2])
    if k == "swing": return around(Rot(o[1], o[3] * math.sin(math.tau * o[4] * t + o[5])), o[2])
    if k == "bob": return T(np.array(o[1]) * math.sin(math.tau * o[2] * t + o[3]))
    if k == "loop": u = (t / o[2] + o[3]) % 1; return T(np.array(o[1]) * u)
    if k == "puff": u = (t / o[2] + o[3]) % 1; s = (o[5] + (o[6] - o[5]) * u) * min(1, u * 7) * min(1, (1 - u) * 4); return T(np.array(o[1]) * (1 - (1 - u) ** 1.6)) @ around(S(max(s, 1e-4)), o[4])
    if k == "blink": return around(S(1.0 if math.sin(math.tau * o[2] * t + o[3]) > -0.35 else 1e-4), o[1])
    if k == "pulse": return around(S(1 + o[2] * math.sin(math.tau * o[3] * t + o[4])), o[1])
    if k == "grow": M = np.eye(4); M[2, 2] = 0.65 + 0.35 * math.sin(math.tau * o[2] * t + o[4]) * 1.0; return around(M, o[1])
    if k == "turnto": return around(Rot(o[1], o[3] + (o[4] - o[3]) * sm((t - o[5]) / o[6])), o[2])
    if k == "zeit": return around(Rot("y", back(t) * o[2] * (1 if o[2] > 0.5 else 1)), o[1])
    if k == "tick": return around(Rot("y", -40 * t * o[2] - 60), o[1])
    if k == "zspin": return around(Rot("y", back(t) * o[2] * 0.28), o[1])
    if k == "jet": u = (t / o[5] + o[6]) % 1; return T((math.cos(o[2]) * o[3] * u, math.sin(o[2]) * o[3] * u, o[4] * 4 * u * (1 - u) - 1.2 * u * u)) 
    if k == "orbit": a = math.tau * o[4] * t + o[5]; return T((o[2] * math.cos(a), 0, o[3] * math.sin(a * 1.7)))
    if k == "wheel": a = math.radians(-o[3] * -t + o[4]); return T((o[1][0] + o[2] * math.cos(a), 0, o[1][2] + o[2] * math.sin(a)))
    if k == "ride":
        u = (max(0.0, t) / o[4]) % 1; x = o[1] + (o[2] - o[1]) * (0.22 * u + 0.78 * u * u) + o[3]; d = (coaster(x + 0.3) - coaster(x - 0.3)) / 0.6; return T((x, 0, coaster(x))) @ Rot("y", math.degrees(math.atan(d)))
    if k == "launch": u = max(0.0, t - o[1]); return T((0.05 * math.sin(t * 60) * (u < 1.5), 0, 0.85 * u ** 2.3))
    raise SystemExit(k)


class Scene:
    def __init__(s, world, scale=SS):
        s.w, s.h = int(W * scale), int(H * scale); s.dir = Path(world); s.meta = json.loads((s.dir / "worlds.json").read_text()); s.ctx = c = moderngl.create_standalone_context(backend="egl")
        s.pr = c.program(vertex_shader=VS, fragment_shader=FS); s.sky = c.program(vertex_shader=VQ, fragment_shader=FQ); s.vq = c.vertex_array(s.sky, [(c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes()), "2f", "a")])
        s.ms = c.framebuffer([c.renderbuffer((s.w, s.h), 3, samples=4)], c.depth_renderbuffer((s.w, s.h), samples=4)); s.rs = c.simple_framebuffer((s.w, s.h), 3); s.rooms = {}
        s.weich = s.echt = False; s.shp = c.program(vertex_shader=VQ, fragment_shader=FB); s.shq = c.vertex_array(s.shp, [(c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes()), "2f", "a")]); s.sht = c.texture((W // 2, H // 2), 1); s.shf = c.framebuffer([s.sht]); s.wet = c.texture((W // 2, H // 2), 1); s.wef = c.framebuffer([s.wet]); s.app = c.program(vertex_shader=VQ, fragment_shader=FP); s.apq = c.vertex_array(s.app, [(c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes()), "2f", "a")])
        s.big = (s.w, s.h, s.ms, s.rs); s.small = (W * 3 // 4, H * 3 // 4, c.framebuffer([c.renderbuffer((W * 3 // 4, H * 3 // 4), 3, samples=4)], c.depth_renderbuffer((W * 3 // 4, H * 3 // 4), samples=4)), c.simple_framebuffer((W * 3 // 4, H * 3 // 4), 3))

    def quality(s, big): s.w, s.h, s.ms, s.rs = s.big if big else s.small

    def room(s, n):
        if n not in s.rooms:
            z = np.load(s.dir / f"{n}.npz"); m = s.meta[n]
            va = {k: s.ctx.vertex_array(s.pr, [(s.ctx.buffer(z[k].tobytes()), "3f 3f 3f 3f 1f 1f", "p", "n", "c", "off", "part", "wave")]) for k in ("flat", "smooth", "line") if len(z[k])}
            s.rooms[n] = dict(va=va, st=m["style"], parts=m["parts"], tex=s.ctx.texture((4, len(m["parts"])), 4, dtype="f4"))
            s.rooms[n]["tex"].filter = (moderngl.NEAREST, moderngl.NEAREST)
        return s.rooms[n]

    def draw(s, n, t, pos, yaw, tg):
        """pos relativ zum Raum, t = Sekunden seit Ankunft"""
        r, pr, st = s.room(n), s.pr, None; st = r["st"]; c = s.ctx
        M = np.stack([np.linalg.multi_dot([np.eye(4), np.eye(4), *[op(o, t) for o in p]]) if p else np.eye(4) for p in r["parts"]]); r["tex"].write(M.transpose(0, 2, 1).astype("f4").tobytes())
        P, R = lens(yaw); V = np.eye(4); V[:3, :3] = R.T; V[:3, 3] = -R.T @ np.array(pos); s.ms.use(); c.disable(moderngl.CULL_FACE); c.enable(moderngl.DEPTH_TEST); s.ms.clear(1, 1, 1, 1)
        for q in (pr, s.sky):
            for k, v in dict(top=hexv(st["top"]), bot=hexv(st["bot"]), gnd=hexv(st["gnd"]), cam=tuple(pos)).items():
                if k in q: q[k].value = v
        k_, ox, oy = VIEW; t_ = lc.SENS / 2 / lc.LENS / k_; P = np.array([[k_, 0, 0, ox], [0, k_, 0, oy], [0, 0, 1, 0], [0, 0, 0, 1]]) @ P; s.sky["ofs"].value = (ox, oy); s.sky["rot"].write(R.T.astype("f4").tobytes()); s.sky["fov"].value = (t_ * W / H, t_); s.sky["lin"].value = hexv(st["line"]); s.sky["tile"].value = float(st["tile"]); s.sky["isvoid"].value = float(st.get("void", 0))
        c.disable(moderngl.DEPTH_TEST); s.vq.render(moderngl.TRIANGLE_STRIP); c.enable(moderngl.DEPTH_TEST)
        r["tex"].use(0); pr["tex"].value = 0; pr["mvp"].write((P @ V).T.astype("f4").tobytes()); pr["time"].value = tg; pr["dick"].value = 0.6 if s.echt else 1.0; pr["echt"].value = float(s.echt); pr["dunst"].value = float(st.get("dunst", 0))
        if s.weich and not st.get("void"):
            s.shf.use(); s.shf.clear(0, 0, 0, 1); c.disable(moderngl.DEPTH_TEST); pr["mode"].value = 4; [r["va"][k].render() for k in ("flat", "smooth") if k in r["va"]]
            s.wef.use(); s.sht.use(1); s.shp["m"].value = 1; s.shq.render(moderngl.TRIANGLE_STRIP); s.ms.use(); s.wet.use(1); s.app["m"].value = 1; s.app["sc"].value = tuple(a * b for a, b in zip(hexv(st["gnd"]), (0.62, 0.64, 0.78))); c.enable(moderngl.BLEND); c.blend_func = moderngl.SRC_ALPHA, moderngl.ONE_MINUS_SRC_ALPHA; s.apq.render(moderngl.TRIANGLE_STRIP); c.disable(moderngl.BLEND); c.enable(moderngl.DEPTH_TEST); r["tex"].use(0)
        elif not st.get("void"):
            pr["mode"].value = 3; [r["va"][k].render() for k in ("flat", "smooth") if k in r["va"]]
        for k in ("flat", "smooth"):
            if k in r["va"]: pr["mode"].value = 0; pr["smo"].value = float(k == "smooth"); r["va"][k].render()
        if "smooth" in r["va"]: pr["mode"].value = 2; c.enable(moderngl.CULL_FACE); c.cull_face = "front"; r["va"]["smooth"].render(); c.disable(moderngl.CULL_FACE)
        if "line" in r["va"]: pr["mode"].value = 1; r["va"]["line"].render()
        c.copy_framebuffer(s.rs, s.ms); im = np.frombuffer(s.rs.read(components=3, alignment=1), np.uint8).reshape(s.h, s.w, 3)[::-1, :, ::-1]
        return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA if s.w > W else cv2.INTER_LINEAR).astype("f4")

    def shot(s, plan, t):
        pos, yaw, fly, i = lc.camera(plan, t); st, fl = plan["stations"], plan.get("flight", 0.9)
        rel = lambda k: (st[k]["room"], t - st[k]["t0"], np.subtract(pos, (*lc.SPOT[st[k]["room"]], 0)))
        for k in range(len(st) - 1):
            e = st[k]["t1"]
            if e - fl / 2 <= t < e + fl / 2:
                u = lc.ease((t - e + fl / 2) / fl); m = sm((u - 0.3) / 0.4)
                a = s.draw(*rel(k)[:2], rel(k)[2], yaw, t) if m < 1 else None; b = s.draw(*rel(k + 1)[:2], rel(k + 1)[2], yaw, t) if m > 0 else None
                im = a if b is None else b if a is None else a * (1 - m) + b * m
                return im + (np.array([255, 253, 250], "f4") - im) * 0.62 * math.sin(math.pi * u) ** 2, fly
        n, tl, p = rel(i); return s.draw(n, tl, p, yaw, t), fly


def lens(yaw):
    n, f = 0.08, 260.0; t = lc.SENS / 2 / lc.LENS; P = np.array([[1 / (t * W / H), 0, 0, 0], [0, 1 / t, 0, 0], [0, 0, -(f + n) / (f - n), -2 * f * n / (f - n)], [0, 0, -1, 0]])
    a = math.radians(lc.PITCH); ca, sa, cy, sy = math.cos(a), math.sin(a), math.cos(yaw), math.sin(yaw)
    return P, np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("world"); ap.add_argument("plan"); ap.add_argument("out"); ap.add_argument("--frames"); ap.add_argument("--step", type=int, default=1); ap.add_argument("--still"); a = ap.parse_args()
    plan = json.loads(Path(a.plan).read_text()); out = Path(a.out); out.mkdir(parents=True, exist_ok=True); sc = Scene(a.world)
    if a.still:
        for q in a.still.split(","):
            n, t = q.split(":"); t = float(t); im = sc.draw(n, t, (0, -lc.DIST - lc.PUSH * (1 - lc.out3(t / 1.9)), 3.55), 0, t); cv2.imwrite(str(out / f"{n}.jpg"), np.clip(im, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
        return
    x, y = map(int, a.frames.split(":")) if a.frames else (0, plan["frames"])
    for f in range(x, y, a.step):
        t = f / plan["fps"]; fly = lc.camera(plan, t)[2]; sc.quality(fly < 0.3); im = sc.shot(plan, t)[0]      # starke Unschärfe → kleinere Zwischenbilder
        if fly > 0.02:
            for k in range(1, 12): im = im + sc.shot(plan, t + k / 12 * 0.5 / plan["fps"])[0]
            im = im / 12
        cv2.imwrite(str(out / f"f_{f:04d}.jpg"), np.clip(im + 0.5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
    print("fertig", len(range(x, y, a.step)))


if __name__ == "__main__":
    main()
