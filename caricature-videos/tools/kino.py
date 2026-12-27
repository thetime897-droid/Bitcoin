"""Kino-Licht für die Story-Orte (plan["licht"] == "kino"): Sonne mit echter Schattenkarte, Himmelslicht, Kontaktschatten, spiegelnder Boden,
Tiefenschärfe mit Schärfeverlagerung, Lichtstrahlen, Lichtschein und warme Farbstimmung. Eigenes Material für Federn und Augen (siehe blender/vogel.py).

Material steht in „off“ der glatten/flachen Dreiecke: off = (u, v, Art + Schiller): 1 = Deckfedern (Schiller 0…0,9), 2 = Schwungfeder, 4 = Auge.
Stil je Ort (worlds.json): boden = Spiegelung 0…1, strahl = Lichtstrahlen 0…1.   Station: fokus = [[Zeit, Tiefe y, Unschärfe 0…1], …]
"""
import math

import cv2
import moderngl
import numpy as np

import worldrender as wr
import storycam as sc

LICHT = """
const vec3 L=normalize(vec3(-.60,-.50,.56)); uniform sampler2DShadow sm; uniform mat4 lm; uniform vec3 top; uniform vec3 bot; uniform vec3 gnd; uniform vec3 cam;
vec3 lin3(vec3 c){ return pow(max(c,vec3(0.)),vec3(2.2)); }
float schatten(vec3 q,vec3 N){ vec4 s=lm*vec4(q+N*.05,1.); vec3 p=s.xyz*.5+.5; if(any(lessThan(p.xy,vec2(.01)))||any(greaterThan(p.xy,vec2(.99)))||p.z>1.) return 1.; float a=0.;
 float g=fract(52.98*fract(dot(floor(gl_FragCoord.xy),vec2(.0671,.00584))))*6.283; mat2 R=mat2(cos(g),sin(g),-sin(g),cos(g)); int n=16; for(int j=0;j<16;j++){ int i=(j*7+13)%16; if(j==5&&(a<.001||a>4.999)){ n=5; break; } float k=sqrt((float(i)+.5)/16.),t=float(i)*2.4; a+=texture(sm,vec3(p.xy+R*vec2(cos(t),sin(t))*k*.0024,p.z-.0009)); }
 vec2 e=min(p.xy,1.-p.xy); return mix(1.,a/float(n),smoothstep(.01,.06,min(e.x,e.y))); }
vec3 luft(vec3 c,vec3 q,float d,float dunst){ float h=clamp((q.z+2.)/34.,0.,1.); vec3 r=normalize(q-cam); vec3 air=lin3(mix(bot,top,h*.6)); air+=vec3(.16,.10,.03)*pow(max(dot(r,normalize(vec3(-.55,.75,.35))),0.),3.);
 float f=1.-exp(-max(d-15.,0.)*.0115); f=max(f,dunst*.5*smoothstep(13.,30.,d)); return mix(c,air,f); }
"""
VS = """#version 330
in vec3 p; in vec3 n; in vec3 c; in vec3 off; in float part; in float wave;
uniform mat4 mvp; uniform vec3 cam; uniform float time; uniform float dick; uniform int mode; uniform float flip; uniform sampler2D tex; out vec3 q; out vec3 nn; out vec3 cc; out vec3 uvm;
void main(){ int k=int(part+.5); mat4 M=mat4(texelFetch(tex,ivec2(0,k),0),texelFetch(tex,ivec2(1,k),0),texelFetch(tex,ivec2(2,k),0),texelFetch(tex,ivec2(3,k),0));
 vec3 v=p; v.y+=wave*sin(time*6.-p.x*3.2+p.z*.6)*1.6; v.z+=wave*.35*sin(time*6.-p.x*3.2); vec4 w=M*vec4(v,1.); vec3 N=mat3(M)*n; float l=length(N); N=l>1e-5?N/l:N; float d=distance(w.xyz,cam); uvm=mode==1?vec3(0.):off;
 if(mode==1) w.xyz+=dick*mat3(M)*off*clamp(d/8.,.35,3.2)/max(length(M[0].xyz),1e-3)*step(1e-3,length(M[0].xyz));
 if(mode==2) w.xyz+=dick*N*clamp(d,2.,34.)*.00235*step(1e-3,l);
 if(flip>.5){ w.z=-w.z; N.z=-N.z; } q=w.xyz; nn=N; cc=c*(1.+.20*clamp(wave*5.,0.,1.)*cos(time*6.-p.x*3.2+p.z*.6)); gl_Position=mvp*w; if(mode==2&&off.z>.5) gl_Position=vec4(3.,3.,3.,1.); if(flip>.5) gl_ClipDistance[0]=-w.z+.01; else gl_ClipDistance[0]=1.; }"""
FS = """#version 330
in vec3 q; in vec3 nn; in vec3 cc; in vec3 uvm; uniform int mode; uniform float smo; uniform float dunst; uniform float flip; uniform float time; out vec4 o;
""" + LICHT + """
float zufall(vec2 p){ return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5); }
// Deckfedern wie Dachziegel: vorn liegende Reihe überdeckt die nächste → (Helligkeit, Glanzkante, Kennzahl)
vec3 deck(vec2 p,out vec2 lok){ vec2 px=vec2(length(vec2(dFdx(p.x),dFdy(p.x))),length(vec2(dFdx(p.y),dFdy(p.y)))); float fein=1.-smoothstep(.16,.55,max(px.x,px.y)); float i=floor(p.x); vec3 r=vec3(1.,0.,0.); lok=vec2(0.);
 for(int k=0;k<3;k++){ float z=i-float(k); float y=p.y+.5*mod(z,2.); float j=floor(y); vec2 a=vec2(p.x-z,fract(y)-.5); float id=zufall(vec2(z,j)); a.x-=.10*(id-.5); float rand=.98+.92*sqrt(max(0.,1.-4.*a.y*a.y)); float d=rand-a.x;
  if(d>0.){ float b=clamp(px.x,.03,.4); r=vec3(mix(.80,1.03,smoothstep(1.9,.4,d))*(1.+.10*(id-.5)),smoothstep(.16+b,.02,d),id); r.x*=mix(1.,.93+.07*sin((a.x*.8+abs(a.y)*1.6)*52.),1.-smoothstep(.01,.05,px.x)); lok=vec2(a.y,d); } else r.x*=mix(.60,1.,smoothstep(0.,.30,-d)); }
 float zart=smoothstep(.05,.22,px.x); r.x=mix(r.x,.55*r.x+.43,zart); r.x=mix(.94,r.x,fein); r.y*=fein; return r; }
void main(){ float d=distance(q,cam); if(mode==1||mode==2){ vec3 c=mode==1?mix(lin3(cc),vec3(.05,.055,.09),.25):lin3(cc)*.42; float f=clamp((d-7.)/34.,0.,1.)*(mode==1?.75:.25); o=vec4(mix(luft(c,q,d,dunst),lin3(mix(bot,top,.3)),f),d/100.); return; }
 vec3 N=normalize(nn),V=normalize(cam-q); if(smo<.5&&dot(N,V)<0.) N=-N; vec3 c=lin3(cc); float art=floor(uvm.z+.001),ir=clamp((uvm.z-art)/.9,0.,1.),glanz=smo>.5?.30:.05,rauh=smo>.5?60.:14.,refl=smo>.5?1.:0.; float durch=0.;
 if(art==1.){ vec2 lk; vec3 f=deck(uvm.xy,lk); N=normalize(N+cross(N,V)*lk.x*.22); c*=f.x; c+=lin3(vec3(.55,.60,.70))*f.y*.10; float nv=max(dot(N,V),0.),w=.5+.5*sin(nv*5.2+dot(N,L)*2.6+f.z*1.1+uvm.x*.16); vec3 s=mix(vec3(.055,.24,.19),vec3(.25,.11,.25),smoothstep(.25,.75,w)); s+=vec3(.05,.10,.16)*pow(1.-nv,2.); c=mix(c,s*(.55+.75*f.x*f.x),ir*.80); glanz=.08+.28*ir; rauh=mix(12.,26.,ir); refl=0.; durch=.18; }
 if(art==2.){ float v=uvm.y,b=1.-smoothstep(.02,.09,fwidth(uvm.x)); float s=sin(uvm.x*90.+abs(v)*34.); c*=1.+.10*s*b; c*=mix(1.,.80,smoothstep(.55,1.,abs(v))); c=mix(c,c*1.5+.02,(1.-smoothstep(.03,.07,abs(v)))*.7); glanz=.12; rauh=22.; refl=0.; durch=.30; }
 if(art==4.){ float r=length(uvm.xy),a=atan(uvm.y,uvm.x),e=fwidth(r)+.004; float st=.5+.5*sin(a*46.+sin(a*17.)*3.); vec3 iris=mix(vec3(.92,.33,.04),vec3(.55,.05,.015),smoothstep(.42,.80,r)); iris*=.72+.45*st*smoothstep(.40,.62,r); iris=mix(iris,vec3(1.,.62,.16),.45*(1.-smoothstep(.0,.07,abs(r-.47)))); c=mix(vec3(.004,.004,.006),iris,smoothstep(.43-e,.43+e,r)); c=mix(c,vec3(.05,.02,.02),smoothstep(.76,.84,r)); c=mix(c,vec3(.36,.36,.40),smoothstep(.86-e,.86+e,r)); glanz=1.1; rauh=240.; refl=1.; }
 float nl=dot(N,L),sh=(flip>.5||d>60.)?1.:schatten(q,N); float di=max(nl,0.)*sh; if(durch>0.) di=mix(di,max((nl+.45)/1.45,0.)*mix(.55,1.,sh),durch*1.6); vec3 hell=mix(lin3(gnd)*.55+.10,lin3(mix(vec3(1.),top,.45))*.80,.5+.5*N.z); hell*=mix(.70,1.,smoothstep(0.,1.4,q.z));
 vec3 k=c*(hell*.56+vec3(1.30,1.08,.80)*di); vec3 Hh=normalize(L+V); k+=vec3(1.,.93,.80)*glanz*pow(max(dot(N,Hh),0.),rauh)*sh;
 float F=pow(1.-max(dot(N,V),0.),4.); if(refl>.5){ vec3 R=reflect(-V,N); vec3 hi=mix(lin3(gnd)*.6,lin3(mix(bot,top,smoothstep(.05,.8,R.z))),smoothstep(-.10,.14,R.z)); hi+=vec3(1.3,1.2,1.)*smoothstep(.88,.97,dot(R,normalize(vec3(-.45,-.55,.70)))); k=mix(k,hi,min(.05+.55*F+(art==4.?.05:0.),.6)); } else k+=lin3(mix(bot,top,.4))*F*(art>.5?.16:.05);
 o=vec4(luft(k,q,d,dunst),d/100.); }"""
FQ = """#version 330
in vec2 u; uniform mat3 rot; uniform vec2 fov; uniform vec3 line; uniform float tile; uniform float isvoid; uniform vec2 ofs; uniform sampler2D spg; uniform float boden; uniform float nur; out vec4 o;
""" + LICHT + """
float n1(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); vec4 h=fract(sin(vec4(dot(i,vec2(127.1,311.7)),dot(i+vec2(1,0),vec2(127.1,311.7)),dot(i+vec2(0,1),vec2(127.1,311.7)),dot(i+vec2(1,1),vec2(127.1,311.7))))*43758.5); return mix(mix(h.x,h.y,f.x),mix(h.z,h.w,f.x),f.y); }
void main(){ vec3 r=normalize(rot*vec3((u-ofs)*fov,-1.)); vec3 sky=lin3(mix(bot,top,smoothstep(-.02,.62,r.z))); sky+=vec3(.20,.12,.03)*pow(max(dot(r,normalize(vec3(-.55,.75,.35))),0.),4.); float d=99.;
 if(r.z<-1e-4&&isvoid<.5){ float t=-cam.z/r.z; vec3 q=cam+r*t; vec2 g=q.xy; vec3 c=lin3(gnd); if(tile>0.){ vec2 k=abs(fract(g/tile-.5)-.5)*tile; vec2 w=fwidth(g)*.9+.008; vec2 e=smoothstep(w*1.6,w*.6,k); vec2 z=floor(g/tile); c*=1.+.05*(n1(z*3.7)-.5)*clamp(1.-t/40.,0.,1.); c=mix(c,lin3(line),max(e.x,e.y)*clamp(1.-t/40.,0.,1.)); }
   else { float s=n1(g*.35)*.6+n1(g*1.7)*.3+n1(g*7.)*.25*clamp(1.-t/22.,0.,1.); c=mix(c,lin3(line),smoothstep(.45,.75,s)*.8*clamp(1.-t/50.,0.,1.)); }
   float sh=t>60.?1.:schatten(q,vec3(0,0,1)); c*=lin3(mix(vec3(1.),top,.45))*.46+vec3(1.24,1.05,.80)*.56*sh; c*=1.+.05*(n1(g*2.3)-.5);
   if(boden>0.){ vec2 s=u*.5+.5; vec3 m=vec3(0.); float w=0.; for(int i=0;i<7;i++){ float k=(float(i)-3.)*.0035; vec4 a=texture(spg,s+vec2(k*.35,k*1.6)); m+=a.rgb; w+=1.; } float F=boden*mix(.24,.75,pow(1.-clamp(-r.z,0.,1.),4.)); c=mix(c,m/w,F); }
   sky=mix(c,lin3(bot),smoothstep(18.,95.,t)); d=min(t,99.); }
 o=vec4(sky,d/100.); }"""
VQ = "#version 330\nin vec2 a; out vec2 u; void main(){ u=a; gl_Position=vec4(a,.99999,1.); }"
# Kontaktschatten (rgb frei, a = Verdeckung) aus der Tiefe: Probenpaare, damit schräge Flächen sauber bleiben
AO = """#version 330
in vec2 u; uniform sampler2D bild; uniform vec2 px; uniform float brenn; out vec4 o;
void main(){ vec2 s=u*.5+.5; float d=texture(bild,s).a*100.; if(d>55.){ o=vec4(1.); return; } float g=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*3.1416,a=0.; for(int i=0;i<8;i++){ float k=(float(i)+.6)/8.; float t=g+float(i)*2.4; vec2 v=vec2(cos(t),sin(t))*k*min(.75*brenn/d,90.)*px; float x=d-texture(bild,s+v).a*100.,y=d-texture(bild,s-v).a*100.; float z=.5*(clamp(x,-1.2,1.2)+clamp(y,-1.2,1.2)); a+=smoothstep(.012,.34,z)*(x>2.4||y>2.4?.25:1.); } o=vec4(vec3(1.-a/8.*.95),1.); }"""
# Tiefenschärfe: Scheibe mit Goldwinkel, scharfe Ränder laufen nicht in den unscharfen Hintergrund
DOF = """#version 330
in vec2 u; uniform sampler2D bild; uniform sampler2D ao; uniform vec2 px; uniform float fok; uniform float blende; out vec4 o;
float coc(float d){ d*=100.; return clamp(blende*(d>fok?smoothstep(.12,1.6,(d-fok)/fok):smoothstep(.12,.7,(fok-d)/fok)),0.,1.); }
void main(){ vec2 s=u*.5+.5; vec4 m=texture(bild,s); float c=coc(m.a); vec3 k=m.rgb*mix(1.,texture(ao,s).r,.85); float w=1.; if(blende>.01) for(int i=1;i<30;i++){ float r=sqrt(float(i)/30.),t=float(i)*2.39996; vec4 b=texture(bild,s+vec2(cos(t),sin(t))*r*21.*px); float e=coc(b.a); float g=smoothstep(r-.08,r+.08,b.a>m.a?min(e,c):e); vec3 z=b.rgb; g*=1.+2.*smoothstep(.75,1.2,dot(z,vec3(.33))); k+=z*g; w+=g; } o=vec4(k/w,c); }"""
END = """#version 330
in vec2 u; uniform sampler2D bild; uniform sampler2D weich; uniform sampler2D ao; uniform float zeit; uniform float strahl; uniform vec3 top; out vec4 o;
vec3 film(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
void main(){ vec2 s=u*.5+.5; vec4 a=texture(bild,s); vec4 b=texture(weich,s); float occ=0.; vec2 h=1./vec2(textureSize(ao,0)); for(int i=-2;i<=1;i++) for(int j=-2;j<=1;j++) occ+=texture(ao,s+(vec2(i,j)+.5)*h).r/16.; vec3 c=mix(a.rgb*mix(1.,occ,.85),b.rgb,smoothstep(.04,.22,b.a));
 vec3 bl=(textureLod(weich,s,3.).rgb+textureLod(weich,s,4.).rgb+textureLod(weich,s,5.).rgb+textureLod(weich,s,6.).rgb)/4.; c+=max(bl-.55,0.)*.22; c=mix(c,bl,.035);
 if(strahl>0.){ vec2 v=s-vec2(-.25,1.25); float w=atan(v.y,v.x),q=.5+.5*sin(w*31.+zeit*.10); q*=.5+.5*sin(w*17.-zeit*.07+1.); c+=vec3(1.,.86,.60)*q*strahl*.13*smoothstep(1.7,.1,length(v))*smoothstep(.04,.30,a.a); }
 c=pow(film(c*1.06)*1.03,vec3(1./2.2)); float l=dot(c,vec3(.3,.59,.11)); c=pow(max(mix(vec3(l),c,1.20),0.),vec3(1.20)); c+=mix(vec3(-.012,.000,.020),vec3(.014,.004,-.014),smoothstep(.25,.85,l)); c=mix(c,smoothstep(0.,1.,c),.34); c*=1.-.05*smoothstep(.45,1.25,length((s-.5)*vec2(1.,1.35))*1.6);
 c+=(fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5)/255.; o=vec4(c,1.); }"""


def mixin(Story):
    class Kino(Story):
        G = 1.1

        def __init__(s, world):
            super().__init__(world, 0.25); c = s.ctx; W, H = wr.W, wr.H; Q = c.buffer(np.array([-1, -1, 1, -1, -1, 1, 1, 1], "f4").tobytes())
            s.pr = c.program(vertex_shader=VS, fragment_shader=FS); s.dp = c.program(vertex_shader=VS, fragment_shader="#version 330\nvoid main(){}"); s.P = {k: c.program(vertex_shader=VQ, fragment_shader=f) for k, f in dict(sky=FQ, ao=AO, dof=DOF, end=END).items()}; s.Q = {k: c.vertex_array(p, [(Q, "2f", "a")]) for k, p in s.P.items()}
            s.st_ = c.depth_texture((2048, 2048)); s.st_.compare_func = "<="; s.st_.repeat_x = s.st_.repeat_y = False; s.sf = c.framebuffer(depth_attachment=s.st_)
            def satz(k):
                w, h = int(W * k), int(H * k); T = lambda a, b: c.texture((a, b), 4, dtype="f2"); F = lambda t: c.framebuffer([t]); b, d, a = T(w, h), T(w // 2, h // 2), T(w // 2, h // 2); g = T(w // 2, h // 2)
                for t in (b, d, a, g): t.repeat_x = t.repeat_y = False
                d.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR); return dict(w=w, h=h, ms=c.framebuffer([c.renderbuffer((w, h), 4, samples=4, dtype="f2")], c.depth_renderbuffer((w, h), samples=4)), bild=b, bf=F(b), weich=d, wf=F(d), ao=a, af=F(a), spg=g, gf=c.framebuffer([g], c.depth_renderbuffer((w // 2, h // 2))), aus=c.simple_framebuffer((w, h), 3))
            s.gr, s.kl = satz(s.G), satz(0.75); s.f = s.gr

        def quality(s, big): s.f = s.gr if big else s.kl

        def room(s, n):
            neu = n not in s.rooms; r = super().room(n)
            if neu:
                z = np.load(s.dir / f"{n}.npz"); r["dv"] = [s.ctx.vertex_array(s.dp, [(s.ctx.buffer(z[k].tobytes()), "3f 3x4 3x4 3x4 1f 1f", "p", "part", "wave")]) for k in ("flat", "smooth") if len(z[k])]
            return r

        def draw(s, n, t, pos, yaw, tg):
            r = s.room(n); st, pr, c, f, va = r["st"], s.pr, s.ctx, s.f, r["va"]; hx = wr.hexv; pos = np.array(pos, float)
            M = np.stack([np.linalg.multi_dot([np.eye(4), np.eye(4), *[wr.op(o, t) for o in p]]) if p else np.eye(4) for p in r["parts"]]); r["tex"].write(M.transpose(0, 2, 1).astype("f4").tobytes())
            P, R = wr.lens(yaw); V = np.eye(4); V[:3, :3] = R.T; V[:3, 3] = -R.T @ pos; k_, ox, oy = wr.VIEW; P = np.array([[k_, 0, 0, ox], [0, k_, 0, oy], [0, 0, 1, 0], [0, 0, 0, 1]]) @ P; mvp = (P @ V).T.astype("f4").tobytes()
            z = np.array((-0.60, -0.50, 0.56)); z /= np.linalg.norm(z); x = np.cross((0, 0, 1), z); x /= np.linalg.norm(x); y = np.cross(z, x); m = np.array((0.5, 11.0, 5.0)); A = np.eye(4); A[:3, :3] = np.stack([x, y, z]); A[:3, 3] = -A[:3, :3] @ m; q = 17.0; lm = (np.diag([1 / q, 1 / q, -1 / 45, 1]) @ A).T.astype("f4").tobytes()
            def setz(p, **kw):
                for a, v in kw.items():
                    if a in p:
                        if isinstance(v, bytes): p[a].write(v)
                        else: p[a].value = v
            fix = dict(top=hx(st["top"]), bot=hx(st["bot"]), gnd=hx(st["gnd"]), cam=tuple(pos), lm=lm, time=tg, tex=0, sm=1, spg=2, dunst=float(st.get("dunst", 0)), dick=0.42)
            r["tex"].use(0); c.disable(moderngl.BLEND); c.disable(moderngl.CULL_FACE); c.enable(moderngl.DEPTH_TEST)
            s.sf.use(); s.sf.clear(depth=1.0); setz(s.dp, mvp=lm, mode=0, flip=0.0, time=tg, tex=0, cam=tuple(pos)); [v.render() for v in r["dv"]]
            s.st_.use(1); setz(pr, **fix, mvp=mvp); sky = s.P["sky"]; t_ = sc.SENS / 2 / sc.LENS / k_; bo = float(st.get("boden", 0.0)); setz(sky, **fix, ofs=(ox, oy), rot=R.T.astype("f4").tobytes(), fov=(t_ * wr.W / wr.H, t_), line=hx(st["line"]), tile=float(st["tile"]), isvoid=float(st.get("void", 0)))
            def welt(flip, linien=True):
                for k in ("flat", "smooth"):
                    if k in va: setz(pr, mode=0, smo=float(k == "smooth"), flip=flip); va[k].render()
                if linien:
                    if "smooth" in va: setz(pr, mode=2); c.enable(moderngl.CULL_FACE); c.cull_face = "front"; va["smooth"].render(); c.disable(moderngl.CULL_FACE)
                    if "line" in va: setz(pr, mode=1); va["line"].render()
            if bo > 0:                                                                     # Spiegelbild des Ortes für den Boden
                f["gf"].use(); f["gf"].clear(*[a ** 2.2 for a in fix["bot"]], 1); c.enable_direct(0x3000); welt(1.0, False); c.disable_direct(0x3000)
            f["ms"].use(); f["ms"].clear(1, 1, 1, 1); c.disable(moderngl.DEPTH_TEST); f["spg"].use(2); setz(sky, boden=bo); s.Q["sky"].render(moderngl.TRIANGLE_STRIP); c.enable(moderngl.DEPTH_TEST); welt(0.0)
            c.copy_framebuffer(f["bf"], f["ms"]); c.disable(moderngl.DEPTH_TEST); px = (1 / f["w"], 1 / f["h"]); f["bild"].use(3); fo, bl = s.fokus
            f["af"].use(); setz(s.P["ao"], bild=3, px=px, brenn=sc.F * k_ * f["h"] / wr.H); s.Q["ao"].render(moderngl.TRIANGLE_STRIP); f["ao"].use(4)
            f["wf"].use(); k = f["w"] / wr.W; setz(s.P["dof"], bild=3, ao=4, px=(px[0] * k, px[1] * k), fok=fo, blende=bl); s.Q["dof"].render(moderngl.TRIANGLE_STRIP); f["weich"].build_mipmaps(); f["weich"].use(5)
            f["aus"].use(); setz(s.P["end"], bild=3, weich=5, ao=4, zeit=tg, strahl=float(st.get("strahl", 0.0)), top=fix["top"]); s.Q["end"].render(moderngl.TRIANGLE_STRIP); r["tex"].use(0)
            im = np.frombuffer(f["aus"].read(components=3, alignment=1), np.uint8).reshape(f["h"], f["w"], 3)[::-1, :, ::-1]
            return cv2.resize(im, (wr.W, wr.H), interpolation=cv2.INTER_AREA if f["w"] > wr.W else cv2.INTER_LINEAR).astype("f4")

        def frame(s, plan, t, i=None):
            """Schärfe: fokus = [[Zeit, Tiefe y in der Welt, Unschärfe], …], dazwischen weich überblendet"""
            c = sc.camera(plan, t, i); F = plan["stations"][c[5]].get("fokus") or [[0, 7.0, 0.35]]; y, b = F[0][1:]
            for a, e in zip(F, F[1:]):
                if t >= a[0]: u = sc.sm((t - a[0]) / max(1e-3, e[0] - a[0])); y, b = a[1] + (e[1] - a[1]) * u, a[2] + (e[2] - a[2]) * u
            s.fokus = (max(1.0, y - c[1]), b); return super().frame(plan, t, i)
    return Kino
