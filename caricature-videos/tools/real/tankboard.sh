#!/bin/bash
# Tank-Storyboard: tankboard.sh PLATTENORDNER → Bilder mit Panda und Schrift in /tmp/claude-0/story/tank/st
cd "$(dirname "$0")/../.."; W=/tmp/claude-0/story/tank; mkdir -p remotion/public/tank $W/st $W/pub; rm -f $W/st/*
python3 - "$1" <<'P'
import cv2,glob,os,sys,numpy as np
q=np.random.default_rng(4)
for f in glob.glob(sys.argv[1]+'/*.png'):
    n=os.path.basename(f)[:-4]; i=cv2.resize(cv2.imread(f),(1080,1920),interpolation=cv2.INTER_CUBIC).astype('f4')/255
    if n in('nacht',):                                                            # Regen im Gegenlicht
        r=np.zeros((1920,1080),'f4')
        for _ in range(420): x,y,l=q.uniform(0,1080),q.uniform(0,1500),q.uniform(18,75); cv2.line(r,(int(x),int(y)),(int(x-l*.10),int(y+l)),float(q.uniform(.10,.40)),1,cv2.LINE_AA)
        i=i+cv2.GaussianBlur(r,(0,0),.8)[...,None]*(.25+cv2.GaussianBlur(i,(0,0),40)*1.5)
    h=cv2.GaussianBlur(np.clip(i-.75,0,1),(0,0),22); i=i+h*.55; g=i.mean(2,keepdims=True); i=np.clip(i,0,1)**.92; y,x=np.mgrid[0:1920,0:1080]; v=1-.22*np.clip(np.hypot((x-540)/760,(y-960)/1240)-.5,0,None)[...,None]; i=i*v+q.normal(0,.010,(1920,1080,1))
    cv2.imwrite(f'remotion/public/tank/{n}.jpg',np.clip(i*255,0,255).astype('u1'),[1,94])
P
rm -rf $W/pub $W/b; mkdir -p $W/pub; cp -r remotion/public/{fox,actor,quant,tank} $W/pub/; cd remotion; npx remotion bundle src/puppet/entry_tankboard.tsx --out-dir=$W/b --public-dir=$W/pub --log=error >/dev/null
node sheet.cjs $W/b TankBoard $W/st $(python3 -c "print(','.join(str(i*60+45) for i in range(11)))") ${2:-0.6} 2>&1 | grep -E "Error" | head -3; ls $W/st | wc -l
