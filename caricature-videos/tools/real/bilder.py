from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,math
B='/tmp/claude-0/real/bild/'; I='/home/user/Bitcoin/caricature-videos/remotion/public/fox/inter.otf'; A='/home/user/Bitcoin/caricature-videos/remotion/public/fox/anton.woff2'; L='/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf'; LB='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
F=lambda p,s: ImageFont.truetype(p,s)
W,H=1000,2123
def kopf(d,y0=190):
    d.text((70,58),'11:09',font=F(LB,46),fill='#111'); d.rounded_rectangle((862,66,926,98),9,outline='#111',width=4); d.rectangle((869,73,910,91),fill='#111')
    for i in range(4): d.rounded_rectangle((780+17*i,96-9*i,791+17*i,100),3,fill='#111')
    d.line((0,y0+190,W,y0+190),fill='#E4E7EC',width=3); d.ellipse((56,y0+18,196,y0+158),fill='#2B62C4'); m=(126,y0+88); d.polygon([(m[0]-34,m[1]-14),(m[0]-6,m[1]-14),(m[0]+32,m[1]-42),(m[0]+32,m[1]+42),(m[0]-6,m[1]+14),(m[0]-34,m[1]+14)],fill='#fff')
    d.text((226,y0+28),'Trump',font=F(I,66),fill='#14171C'); d.text((228,y0+108),'eigener Beitrag · 28. Dez.',font=F(L,38),fill='#717987')
def fuss(d): 
    for i,x in enumerate((150,384,616,850)): d.rounded_rectangle((x-26,1978,x+26,2030),14,outline='#A9B0BC',width=6)
    d.rounded_rectangle((330,2078,670,2090),6,fill='#111')
def leer(): im=Image.new('RGB',(W,H),'#FFFFFF'); return im,ImageDraw.Draw(im)
for v in (1,2,3):
    im,d=leer(); kopf(d); 
    if v>1: d.text((70,430),'„Präzisions-',font=F(I,142),fill='#14171C'); d.text((70,590),'schlag“',font=F(I,176),fill='#C62B33')
    y=840; k=Image.open('/tmp/claude-0/real/p2.jpg').convert('RGB') if False else Image.fromarray(np.array(Image.open('/tmp/claude-0/real/sat/h_farbe.png').convert('RGB'))[760:1660,1500:2360]); k=k.resize((860,900)); mk=Image.new('L',k.size,0); ImageDraw.Draw(mk).rounded_rectangle((0,0,859,899),46,fill=255)
    if v==1: k=k.filter(ImageFilter.GaussianBlur(22))
    im.paste(k,(70,y),mk)
    if v==3:
        s=Image.new('RGBA',(W*2,H*2),(0,0,0,0)); q=ImageDraw.Draw(s); cx,cy=1000,2*(y+430)
        for r_ in (150,290): q.ellipse((cx-r_,cy-r_,cx+r_,cy+r_),outline='#FF3B3B',width=18)
        for a in range(4): c,e=math.cos(a*math.pi/2),math.sin(a*math.pi/2); q.line((cx+c*210,cy+e*210,cx+c*390,cy+e*390),fill='#FF3B3B',width=18)
        q.ellipse((cx-22,cy-22,cx+22,cy+22),fill='#FF3B3B'); s=s.resize((W,H),3); im.paste(s,(0,0),s)
    d.text((70,1772),'Sinngemäß übersetzt, nachgestellte Ansicht',font=F(L,38),fill='#717987'); d.line((0,1930,W,1930),fill='#E4E7EC',width=3); fuss(d); im.save(B+f'schirm{v}.png')
T=[('Angriff auf','Kuba.','#C62B33','28. Dez.'),('Havanna will','reden.','#2B62C4','28. Dez.'),('Keine weiteren','Schläge geplant.','#B07A12','28. Dez.')]
for n in range(4):
    im,d=leer(); kopf(d); y=430
    for i in range(n):
        a,b,c,z=T[i]; d.rounded_rectangle((50,y,950,y+430),44,fill='#F3F5F8'); d.rounded_rectangle((50,y,72,y+430),11,fill=c); d.text((112,y+44),a,font=F(I,96),fill='#14171C'); d.text((112,y+152),b,font=F(I,96),fill=c)
        d.text((114,y+300),z,font=F(L,38),fill='#717987'); hx,hy=760,y+322; d.polygon([(hx+q*1.25*16*math.sin(t)**3/1,hy-q*1.25*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for q in (1.6,) for t in np.linspace(0,6.28,50)],fill='#D9434E'); d.rounded_rectangle((830,y+298,890,y+338),14,outline='#8A92A0',width=6); y+=476
    d.text((70,1866),'Sinngemäß, nachgestellte Ansicht',font=F(L,36),fill='#717987'); d.line((0,1930,W,1930),fill='#E4E7EC',width=3); fuss(d); im.save(B+f'feed{n}.png')
# Etikett
im=Image.new('RGB',(1000,555),'#F2EFE6'); d=ImageDraw.Draw(im); d.rectangle((22,22,978,533),outline='#1B1B1B',width=10); d.text((500,250),'BEWEISE',font=F(A,300),fill='#1B1B1B',anchor='mm'); d.text((500,470),'Drohnenbau Havanna',font=F(LB,54),fill='#55504A',anchor='mm'); im.save(B+'beweise.png')
# Maßband
im=Image.new('RGB',(4000,400),'#C98A00'); d=ImageDraw.Draw(im)
for i in range(141):
    x=20+i*3960/140; h=170 if i%10==0 else 110 if i%5==0 else 66; d.rectangle((x-3,0,x+3,h),fill='#17171A')
    if i%20==0 and 0<i<140: d.text((x,285),str(i),font=F(LB,150),fill='#C22222' if i==0 else '#17171A',anchor='mm')
d.rectangle((0,392,4000,400),fill='#17171A'); im.save(B+'massband.png')
# Tafel
S=(1200,1467); im=Image.new('RGB',S,'#B7AFA0'); r=np.random.default_rng(1); a=np.array(im).astype('f4'); n=np.array(Image.fromarray((r.random((60,49))*255).astype('u1')).resize(S,3)).astype('f4')/255-.5; n2=r.normal(0,5,(S[1],S[0])); a+=(n*34+n2)[...,None]
def grav(a,t,xy,f):
    m=Image.new('L',S,0); ImageDraw.Draw(m).text(xy,t,font=f,fill=255,anchor='mm'); k=np.array(m).astype('f4')/255; b=np.array(m.filter(ImageFilter.GaussianBlur(5))).astype('f4')/255; hi=np.clip(np.roll(b,(-6,-6),(0,1))-b,-1,1); return a*(1-.62*k[...,None])+np.array([30,24,18])*.35*k[...,None]-hi[...,None]*46*(1)
a=grav(a,'§',(600,560),F(I,620)); a=grav(a,'VÖLKER-',(600,1010),F(I,190)); a=grav(a,'RECHT',(600,1200),F(I,190)); Image.fromarray(np.clip(a,0,255).astype('u1')).save(B+'tafel.png')
# Wandschrift: abgenutzte Farbe
def wand(n,t,w,h,c):
    m=Image.new('L',(w,h),0); f=F(A,int(h*.80)); l=f.getlength(t); 
    if l>w*.98: f=F(A,int(h*.80*w*.98/l))
    ImageDraw.Draw(m).text((w/2,h/2),t,font=f,fill=255,anchor='mm'); k=np.array(m).astype('f4')/255; q=sum(np.array(Image.fromarray((r.random((h//s+2,w//s+2))*255).astype('u1')).resize((w,h),3)).astype('f4')/255*g for s,g in ((60,.35),(14,.35),(3,.30))); al=k*np.clip(1.25-np.clip((q-.60)*7,0,1),0,1)*.94; o=np.zeros((h,w,4),'f4'); o[...,:3]=np.array(c)*(.88+.24*q[...,None]); o[...,3]=np.clip(al,0,1)*255; Image.fromarray(np.clip(o,0,255).astype('u1')).save(B+n+'.png')
wand('wort1','„VATERLAND',1600,420,(158,28,30)); wand('wort2','ODER',1600,288,(36,48,66)); wand('wort3','TOD“',1600,500,(158,28,30))
# Flaggen
def stern(d,x,y,r_,c,w=0): d.polygon([(x+(r_ if i%2==0 else r_*.382)*math.sin(i*math.pi/5+w),y-(r_ if i%2==0 else r_*.382)*math.cos(i*math.pi/5+w)) for i in range(10)],fill=c)
im=Image.new('RGB',(2000,1000),'#fff'); d=ImageDraw.Draw(im); [d.rectangle((0,i*400,2000,i*400+200),fill='#0A2F8C') for i in range(3)]; d.polygon([(0,0),(866,500),(0,1000)],fill='#C41230'); stern(d,289,500,167,'#fff'); im.save(B+'kuba.png')
im=Image.new('RGB',(1500,1000),'#fff'); d=ImageDraw.Draw(im); d.rectangle((0,333,1500,667),fill='#1C3F94'); d.rectangle((0,667,1500,1000),fill='#C8201F'); im.save(B+'russland.png')
im=Image.new('RGB',(1900,1001),'#fff'); d=ImageDraw.Draw(im); [d.rectangle((0,i*154,1900,i*154+77),fill='#B22234') for i in range(7)]; d.rectangle((0,0,760,539),fill='#3C3B6E'); [stern(d,63.3*(c+1),53.9*(l+1),31,'#fff') for l in range(9) for c in range(11) if (l+c)%2==0]; im.save(B+'usa.png')
