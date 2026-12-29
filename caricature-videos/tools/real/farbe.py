import numpy as np,cv2,sys
O='/tmp/claude-0/real/sat/'
ton=lambda a: np.clip((a[...,:3].astype('f4')-90)/2600,0,1)**(1/1.9)
def rausch(sh,k,seed):
    r=np.random.default_rng(seed); o=np.zeros(sh,'f4')
    for i,q in enumerate(k): o+=cv2.resize(r.random((sh[0]//q+2,sh[1]//q+2)).astype('f4')-.5,(sh[1],sh[0]),interpolation=cv2.INTER_CUBIC)/(i+1)
    return o
def meer(d):
    P=np.array([0,3,8,20,60,250,900,2500,6000],'f4'); C=np.array([[.22,.58,.62],[.15,.51,.58],[.10,.44,.54],[.065,.35,.48],[.045,.24,.39],[.036,.165,.31],[.028,.12,.25],[.022,.092,.205],[.018,.075,.175]],'f4'); return np.stack([np.interp(d,P,C[:,i]) for i in range(3)],-1).astype('f4')
hav=sys.argv[1]=='h'; sat,h,aus=dict(h=('hav','h_hav2','h_farbe'),k=('kuba','h_kuba','k_farbe'),s=('strasse','h_str','s_farbe'))[sys.argv[1]]
if sys.argv[1]=='s': np.save(O+'h_str',np.load(O+'h_kuba.npy')[3*340:7*340,2*340:7*340])
s=np.load(O+sat+'.npy'); H=cv2.resize(np.load(O+h+'.npy').astype('f4'),(s.shape[1],s.shape[0]),interpolation=cv2.INTER_CUBIC); c=ton(s); da=(s[...,0]>0).astype('u1'); nir=s[...,3].astype('f4')
nd=(s[...,1].astype('f4')-nir)/(s[...,1]+nir+1.); land_h=((nd<.02)&(da>0)).astype('u1'); land_h=cv2.morphologyEx(land_h,cv2.MORPH_OPEN,np.ones((3,3),'u1'))

n,L,S,_=cv2.connectedComponentsWithStats(land_h,connectivity=8); land_h=(S[L,4]>(60000 if hav else 12)).astype('u1')*land_h; land_h[(L>0)&(S[L,4]<=(60000 if hav else 12))]=0
wasser=1-land_h.astype('f4'); dl=cv2.distanceTransform(1-land_h,cv2.DIST_L2,5); de=cv2.distanceTransform(cv2.erode(da,np.ones((3,3),'u1')),cv2.DIST_L2,5)
R=9 if not hav else 70; w=np.exp(-(dl/R)**1.3)*np.clip(de/(10 if not hav else 40),0,1); w=cv2.GaussianBlur(w,(0,0),1.5 if not hav else 6)[...,None]
HF=cv2.GaussianBlur(H,(0,0),3); HG=cv2.GaussianBlur(np.maximum(H,-60),(0,0),16); fl=np.clip((HF+60)/45,0,1); d=np.maximum(-(HF*(1-fl)+(HG-3)*fl),0) if not hav else np.clip(dl-30,0,None)*2.2
d=d*(1+.5*rausch(H.shape,(90,37,14),3)); m=meer(d)
sw=np.clip(c*np.array([.85,1.05,1.02],'f4'),0,1); see=m*(1-w)+sw*w
inland=(cv2.distanceTransform(1-cv2.morphologyEx(land_h,cv2.MORPH_CLOSE,np.ones((41,41),'u1')),cv2.DIST_L2,5)<1)&(da>0) if not hav else np.zeros_like(da,bool)
g=c.mean(-1,keepdims=True); land=np.clip(g+(c-g)*1.18,0,1)*np.array([1.02,.985,.90],'f4'); k=cv2.GaussianBlur(wasser,(0,0),.8)[...,None]; o=land*(1-k)+see*k
cv2.imwrite(O+aus+'.png',(np.clip(o,0,1)[...,::-1]*255+.5).astype('u1')); cv2.imwrite(O+aus+'_w.png',(k[...,0]*255).astype('u1')); np.save(O+aus+'_h',np.where(k[...,0]>.5,0,np.clip(H,2,None)).astype('f4'))
cv2.imwrite(f'p{sys.argv[1]}.jpg',cv2.resize((np.clip(o,0,1)[...,::-1]*255).astype('u1'),None,fx=.3,fy=.3,interpolation=3))
