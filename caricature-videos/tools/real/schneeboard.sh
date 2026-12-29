#!/bin/bash
# Schnee-Storyboard: schneeboard.sh PLATTENORDNER → Bilder mit Panda und Schrift in /tmp/claude-0/story/schnee/st
cd "$(dirname "$0")/../.."; W=/tmp/claude-0/story/schnee; mkdir -p remotion/public/schnee $W/st $W/pub; rm -f $W/st/*
python3 - "$1" <<'P'
import cv2,glob,os,sys,numpy as np
q=np.random.default_rng(4)
for f in glob.glob(sys.argv[1]+'/*.png'):
    n=os.path.basename(f)[:-4]; i=cv2.resize(cv2.imread(f),(1080,1920),interpolation=cv2.INTER_CUBIC).astype('f4')/255
    if n!='modelle':                                                               # Schnee in drei Tiefen, im Tal und beim Windsack anders
        o=np.zeros((1920,1080),'f4'); wind=2.6 if n=='windsack' else .25
        for g,(m,r0,r1,bl) in enumerate(((500,.8,2.0,.7),(160,2.0,4.2,1.4),(26,7,15,7))):
            q2=np.zeros_like(o)
            for _ in range(m):
                x,y,r=q.uniform(0,1080),q.uniform(0,1920),q.uniform(r0,r1); l=r*(3 if n=='windsack' else .8)
                if n=='berge' and y>1000:
                    if g<2: cv2.line(q2,(int(x),int(y)),(int(x-4),int(y+30+20*g)),float(q.uniform(.12,.3)),1,cv2.LINE_AA)
                    continue
                cv2.line(q2,(int(x*8),int(y*8)),(int((x+l*wind)*8),int((y+l)*8)),float(q.uniform(.35,.9)),max(1,int(r*1.6)),cv2.LINE_AA,3)
            o=np.maximum(o,cv2.GaussianBlur(q2,(0,0),bl)*(1 if g<2 else .75))
        i=i*(1-o[...,None])+o[...,None]*np.array([.98,.95,.92],'f4')*min(1,.35+i.mean()*1.5)
    i=i*(1.0 if n in('rakete',) else 1.22)
    h=cv2.GaussianBlur(np.clip(i-.75,0,1),(0,0),22); i=i+h*.55; g=i.mean(2,keepdims=True); i=np.clip(i,0,1)**.92; y,x=np.mgrid[0:1920,0:1080]; v=1-.22*np.clip(np.hypot((x-540)/760,(y-960)/1240)-.5,0,None)[...,None]; i=i*v+q.normal(0,.010,(1920,1080,1))
    cv2.imwrite(f'remotion/public/schnee/{n}.jpg',np.clip(i*255,0,255).astype('u1'),[1,94])
P
rm -rf $W/pub $W/b; mkdir -p $W/pub; cp -r remotion/public/{fox,actor,quant,schnee} $W/pub/; cd remotion; npx remotion bundle src/puppet/entry_schneeboard.tsx --out-dir=$W/b --public-dir=$W/pub --log=error >/dev/null
node sheet.cjs $W/b SchneeBoard $W/st $(python3 -c "print(','.join(str(i*60+45) for i in range(10)))") ${2:-0.6} 2>&1 | grep -E "Error" | head -3; ls $W/st | wc -l
