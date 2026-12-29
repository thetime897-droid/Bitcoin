"""CC0-Texturen von dl.polyhaven.org laden und prüfen (nur Bilddateien, Kopfbytes + vollständiges Dekodieren)"""
import sys,ssl,urllib.request,concurrent.futures as cf,hashlib,os
from PIL import Image
Z='/tmp/claude-0/real/neu/'; C=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def h(n,a):
    f=f'{n}_{a}_2k.jpg'
    if os.path.exists(Z+f): return n,a,'da'
    try:
        q=urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/{n}/{f}',headers={'User-Agent':'asset-fetch/1.0'}); b=urllib.request.urlopen(q,context=C,timeout=40).read()
        if b[:3]!=b'\xff\xd8\xff': return n,a,'KEIN JPG'
        open(Z+f,'wb').write(b); i=Image.open(Z+f); i.load(); return n,a,f'{len(b)//1024} KB {i.size} {i.format} {hashlib.sha256(b).hexdigest()[:12]}'
    except Exception as e: return n,a,str(e)[:60]
with cf.ThreadPoolExecutor(6) as p:
    for r in p.map(lambda x:h(*x),[(n,a) for n in sys.argv[1:] for a in ('diff','rough','disp')]): print(*r)
