"""Lädt ESA-WorldCover-Sentinel-2-Jahresmittel (CC BY 4.0) und Höhenkacheln (Mapzen/Tilezen, Open Data auf AWS) als Ausschnitte."""
import sys,io,math,ssl,os,urllib.request; sys.path.insert(0,'/tmp/claude-0/real/env')
import numpy as np,cv2,tifffile
from concurrent.futures import ThreadPoolExecutor as TP
CTX=ssl.create_default_context(cafile=os.environ.get('SSL_CERT_FILE') or '/root/.ccr/ca-bundle.crt'); O='/tmp/claude-0/real/sat/'
def get(u,h={}):
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=40,context=CTX) as r: return r.headers,r.read()
        except urllib.error.HTTPError as e:
            if e.code in(403,404): return None
        except Exception: pass
class H(io.RawIOBase):
    B=1<<17
    def __init__(s,u):
        s.u,s.p,s.c=u,0,{}; r=get(u,{'Range':'bytes=0-%d'%(s.B-1)}); s.ok=r is not None
        if s.ok: s.n=int(r[0]['Content-Range'].split('/')[1]); s.c[0]=r[1]
    def seekable(s): return True
    def readable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o; return s.p
    def read(s,n=-1):
        if n<0: n=s.n-s.p
        a,b=s.p,min(s.n,s.p+n)
        if b<=a: return b''
        i,j=a//s.B,(b-1)//s.B; m=[k for k in range(i,j+1) if k not in s.c]
        if m: d=get(s.u,{'Range':'bytes=%d-%d'%(m[0]*s.B,min(s.n,(m[-1]+1)*s.B)-1)})[1]; [s.c.__setitem__(k,d[(k-m[0])*s.B:(k-m[0]+1)*s.B]) for k in range(m[0],m[-1]+1)]
        d=b''.join(s.c[k] for k in range(i,j+1))[a-i*s.B:b-i*s.B]; s.p=b; return d
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
def tile(la,lo,lv,win=None):
    u=f'https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/N{la:02d}/ESA_WorldCover_10m_2021_v200_N{la:02d}W{-lo:03d}_S2RGBNIR.tif'
    h=H(u)
    if not h.ok: return None
    with tifffile.TiffFile(h) as t:
        p=t.pages[0] if lv==0 else t.series[0].levels[lv].pages[0]
        if win is None: return p.asarray()
        import zarr
def mosaic(name,lo0,lo1,la0,la1,lv,px):
    A=np.zeros(((la1-la0)*px,(lo1-lo0)*px,4),np.float32)
    def f(q):
        la,lo=q; a=tile(la,lo,lv)
        if a is not None: a=cv2.resize(a.astype(np.float32),(px,px),interpolation=cv2.INTER_AREA); y,x=(la1-1-la)*px,(lo-lo0)*px; A[y:y+px,x:x+px]=a
        return a is not None
    with TP(12) as e: r=list(e.map(f,[(a,b) for a in range(la0,la1) for b in range(lo0,lo1)]))
    np.save(O+name,A.astype(np.uint16)); print(name,A.shape,sum(r),'Kacheln',np.percentile(A[A[...,0]>0],[2,50,98],axis=0) if A.any() else 0)
def hoehe(name,z,lo0,lo1,la0,la1):
    n=2**z; X=lambda lo:(lo+180)/360*n; Y=lambda la:(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*n
    x0,x1,y0,y1=int(X(lo0)),int(X(lo1)),int(Y(la1)),int(Y(la0)); M=np.zeros(((y1-y0+1)*256,(x1-x0+1)*256),np.float32)
    def f(q): x,y=q; d=get(f'https://elevation-tiles-prod.s3.amazonaws.com/terrarium/{z}/{x}/{y}.png')[1]; i=cv2.imdecode(np.frombuffer(d,np.uint8),1).astype(np.float32); M[(y-y0)*256:(y-y0+1)*256,(x-x0)*256:(x-x0+1)*256]=i[...,2]*256+i[...,1]+i[...,0]/256-32768
    with TP(12) as e: list(e.map(f,[(x,y) for x in range(x0,x1+1) for y in range(y0,y1+1)]))
    W,Hh=int((lo1-lo0)*PX[name]),int((la1-la0)*PX[name]); lon=lo0+(np.arange(W)+.5)/PX[name]; lat=la1-(np.arange(Hh)+.5)/PX[name]
    mx=((lon+180)/360*n-x0)*256-.5; my=((1-np.arcsinh(np.tan(np.radians(lat)))/np.pi)/2*n-y0)*256-.5
    np.save(O+name,cv2.remap(M,np.tile(mx.astype('f4'),(Hh,1)),np.tile(my.astype('f4')[:,None],(1,W)),cv2.INTER_CUBIC)); print(name,(Hh,W),M.min(),M.max())
PX={'h_kuba':340,'h_hav2':3000}
if __name__=='__main__':
    w=sys.argv[1]
    if w=='info':
        h=H('https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/N23/ESA_WorldCover_10m_2021_v200_N23W083_S2RGBNIR.tif'); t=tifffile.TiffFile(h); print([(l.shape,l.pages[0].compression,l.pages[0].tile) for l in t.series[0].levels])
    if w=='kuba': mosaic('kuba',-86,-73,19,29,4,340)
    if w=='strasse': mosaic('strasse',-84,-79,22,26,3,700)
    if w=='hkuba': hoehe('h_kuba',7,-86,-73,19,29)
    if w=='hav': np.save(O+'hav23',tile(23,-83,0)); print('hav23')
    if w=='hhav': hoehe('h_hav2',12,-82.52,-82.18,23.0,23.24)
