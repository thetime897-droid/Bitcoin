import numpy as np, wave, math
SR=48000
rng=np.random.default_rng(7)
def env(n,att,dec):
    t=np.arange(n)/SR; a=np.minimum(1,t/att) if att>0 else np.ones(n); return a*np.exp(-t/dec)
def biquad(x,typ,f,q=0.707):
    w=2*math.pi*f/SR; c=math.cos(w); s=math.sin(w); al=s/(2*q)
    if typ=='lp': b=[(1-c)/2,1-c,(1-c)/2]
    elif typ=='hp': b=[(1+c)/2,-(1+c),(1+c)/2]
    elif typ=='bp': b=[al,0,-al]
    a=[1+al,-2*c,1-al]; b=[v/a[0] for v in b]; a=[v/a[0] for v in a]
    y=np.zeros_like(x); x1=x2=y1=y2=0.0
    for i in range(len(x)):
        v=b[0]*x[i]+b[1]*x1+b[2]*x2-a[1]*y1-a[2]*y2; x2,x1=x1,x[i]; y2,y1=y1,v; y[i]=v
    return y
def noise(n): return rng.standard_normal(n)
def sine(n,f0,f1,dur):
    t=np.arange(n)/SR; f=f1+(f0-f1)*np.exp(-t/dur); return np.sin(2*np.pi*np.cumsum(f)/SR)
def room(x,amt=0.15):
    y=x.copy()
    for d,g in [(0.023,0.5),(0.031,0.4),(0.047,0.3),(0.061,0.22),(0.083,0.15)]:
        k=int(d*SR); y[k:]+=x[:-k]*g*amt*4
    return y
def norm(x,peak=0.95): return x/np.max(np.abs(x))*peak
def save(name,x):
    x=np.concatenate([x,np.zeros(int(0.05*SR))]); x=norm(x)
    d=(x*32767).astype(np.int16)
    with wave.open(name,'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes())
N=int(0.4*SR)
# 1 klassischer Ballon
x=biquad(noise(N),'hp',250)*env(N,0.0004,0.035)+0.6*sine(N,220,120,0.05)*env(N,0.001,0.05)
save('pop1.wav',room(x,0.12))
# 2 großer Ballon (tiefer, voller)
x=biquad(biquad(noise(N),'lp',3500),'hp',80)*env(N,0.0006,0.07)+0.9*sine(N,140,70,0.08)*env(N,0.001,0.09)
save('pop2.wav',room(x,0.2))
# 3 kleiner, knackiger Ballon
x=biquad(noise(N),'hp',600)*env(N,0.0002,0.018)+0.3*sine(N,400,250,0.02)*env(N,0.0005,0.025)
save('pop3.wav',room(x,0.08))
# 4 Pop mit Knall + Bass (TikTok-Style)
x=biquad(noise(N),'hp',200)*env(N,0.0003,0.03)+1.1*sine(N,180,55,0.06)*env(N,0.001,0.11)
save('pop4.wav',room(x,0.15))
# 5 Ballon mit Raumhall
x=biquad(biquad(noise(N),'hp',180),'lp',7000)*env(N,0.0004,0.045)+0.5*sine(N,200,110,0.05)*env(N,0.001,0.06)
save('pop5.wav',room(x,0.45))
# 6 doppelter Knall (Ballon reißt)
a=biquad(noise(N),'hp',300)*env(N,0.0003,0.025)
b=np.zeros(N); k=int(0.012*SR); b[k:]=a[:-k]*0.7
x=a+b+0.6*sine(N,200,100,0.05)*env(N,0.001,0.06)
save('pop6.wav',room(x,0.15))
