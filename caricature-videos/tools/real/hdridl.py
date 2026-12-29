import sys,ssl,urllib.request,concurrent.futures as cf
Z='/tmp/claude-0/real/neu/'; C=ssl.create_default_context(cafile='/root/.ccr/ca-bundle.crt')
def h(n):
    try:
        b=urllib.request.urlopen(urllib.request.Request(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/{n}_4k.hdr',headers={'User-Agent':'asset-fetch/1.0'}),context=C,timeout=80).read()
        if not b.startswith(b'#?'): return n,'KEIN HDR'
        open(Z+n+'.hdr','wb').write(b); return n,len(b)//1024
    except Exception as e: return n,str(e)[:70]
with cf.ThreadPoolExecutor(4) as p:
    for r in p.map(h,sys.argv[1:]): print(*r)
