import subprocess as sp, sys, glob, os, re
# pr.py NAME SKALA "station zeit,zeit" …  → Bogen a.png (Teile parallel, je 2 zugleich)
n,k,*J=sys.argv[1:]; Z=f"/tmp/claude-0/film/probe_{n}"; J=[j.split() for j in J]; D="/home/user/Bitcoin/caricature-videos/tools/blender"; os.makedirs(Z,exist_ok=True)
for s in {j[0] for j in J}: [os.remove(f) for f in glob.glob(f"{Z}/{s}/f_*")]
P=[]; par=int(os.environ.get("PAR","2"))
def warte(m):
    while sum(p.poll() is None for p in P)>m: next(p for p in P if p.poll() is None).wait(timeout=None) if m==0 else __import__("time").sleep(.2)
for i,(s,t) in enumerate(J): warte(par-1); P.append(sp.Popen(["/tmp/claude-0/bpyenv/bin/python","film.py",n,s,"--at",t,"--skala",k,"--proben",os.environ.get("PR","6"),"--faden",str(max(1,4//par)),"--ziel",Z,"--neu"],cwd=D,stdout=open(f"{Z}/l{i}.log","w"),stderr=sp.STDOUT))
warte(0)
for i in range(len(J)):
    t=open(f"{Z}/l{i}.log").read()
    if "Traceback" in t: print(t[t.index("Traceback"):][-900:])
F=[f for s in dict.fromkeys(j[0] for j in J) for f in sorted(glob.glob(f"{Z}/{s}/f_*.jpg"))]
if F: sp.run(["python3","/tmp/claude-0/c/bogen.py","/tmp/claude-0/s/522998949793/scratchpad/a.png",os.environ.get("H","700"),os.environ.get("SP","6"),*F])
