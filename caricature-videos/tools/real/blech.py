"""Blechkarte für den Jet (Draufsicht): Fugen, Nieten, Klappen, Schlieren. Heller = sauberer Lack; zweite Datei nur Fugen fürs Relief"""
import numpy as np,cv2
P=960; W,H=int(3.2*P),int(4.7*P); r=np.random.default_rng(4); X=lambda x:int(round((x+1.6)*P*16)); Y=lambda y:int(round((y+2.35)*P*16)); f=np.zeros((H,W),'f4')
def L(p,b=3,s=1.0,niet=True,zu=False):
    p=[(X(a),Y(c)) for a,c in p]; cv2.polylines(f,[np.array(p)],zu,s,b,cv2.LINE_AA,4)
    if niet:
        for (a,c),(d,e) in zip(p,p[1:]+(p[:1] if zu else [])):
            n=int(np.hypot(d-a,e-c)/16/17); q=np.array([-(e-c),d-a],float); q/=np.linalg.norm(q)+1e-6
            for i in range(1,n):
                for g in (-9*16,): cv2.circle(f,(int(a+(d-a)*i/n+q[0]*g),int(c+(e-c)*i/n+q[1]*g)),2*16,.38,-1,cv2.LINE_AA,4)
def zack(x0,x1,y,z=.05,n=4): return [(x0+(x1-x0)*i/(2*n),y+(z if i%2 else 0)) for i in range(2*n+1)]
for s in (-1,1):
    S=lambda p:[(s*a,b) for a,b in p]
    L(S([(.30,-.62),(1.36,.46),(1.36,.72)])); L(S([(.50,.80),(1.34,.575)]),6,niet=False); L(S([(.92,.695),(.95,.86)]),6,niet=False); L(S([(.62,-.22),(.62,.77)])); L(S([(.92,.10),(.92,.69)])); L(S([(.62,.22),(1.36,.60)]),2)
    L(S([(.40,1.33),(.86,1.60)])); L(S([(.62,1.40),(.60,1.75)]),2); L(S([(.20,-1.6),(.24,-.9),(.24,1.6)])); L(S([(.40,-.7),(.42,1.3)]))
    for a,b,c,d in ((.27,-.30,.36,-.12),(.27,.30,.38,.52),(.70,.30,.84,.44),(.28,.95,.37,1.1),(1.02,.40,1.16,.50),(.07,1.15,.17,1.32)): L(S([(a,b),(c,b),(c,d),(a,d)]),2,.8,False,True)
    L(S([(.70,-.02),(.80,.05),(.80,.18),(.70,.18)]),2,.8,False,True)
for y in (-1.62,-.62,-.05,.62,1.15,1.52): L(zack(-.5,.5,y,.045,6),3,niet=False)
for y in (-.35,.30,.90): L([(-.24,y),(.24,y)],2)
L([(-.10,-.45),(.10,-.45),(.13,-.1),(-.13,-.1)],3,.9,False,True); L([(0,-2.1),(0,-1.55)],2,.5,False)
def rausch(sy,sx,a): n=r.random((H//sy+2,W//sx+2)).astype('f4'); return (cv2.resize(n,(W,H),interpolation=3)-.5)*a
k=1+rausch(400,400,.16)+rausch(90,90,.10)+rausch(420,14,.16)+rausch(160,6,.08)+rausch(8,8,.05)
ys,xs=np.mgrid[0:H,0:W].astype('f4'); x=xs/P-1.6; y=ys/P-2.35; ax=np.abs(x)
vor=np.where((ax>.3)&(y<.76),np.abs((y-(-.75))-(ax-.30)*1.045),9); k*=1-.20*np.clip(1-(vor-.05)/.012,0,1)*(ax<1.45); k*=1-.26*np.clip((-1.62-y)/.015,0,1)          # Radarbug, Vorderkanten dunkler
k*=1-.35*np.clip((y-1.45)/.5,0,1)*np.clip(1-ax/.30,0,1)
ru=cv2.GaussianBlur(f,(0,0),7); sch=np.zeros_like(f)                                  # Schmutz läuft hinter den Fugen nach hinten
z=np.zeros(W,'f4'); q=cv2.resize(r.random((1,W//5)).astype('f4'),(W,1),interpolation=3)[0]
for i in range(H): z=np.maximum(z*.988,f[i]*q); sch[i]=z
k*=1-.42*np.clip(f,0,1); k*=1-.16*np.clip(ru*1.6,0,1); k*=1-.15*cv2.GaussianBlur(sch,(0,0),1.5)
cv2.imwrite('/tmp/claude-0/real/bild/blech.png',np.clip(k*.80*255,0,255).astype('u1')[::-1]); cv2.imwrite('/tmp/claude-0/real/bild/blech_f.png',np.clip(255-cv2.GaussianBlur(f,(0,0),1.1)*255,0,255).astype('u1')[::-1])
