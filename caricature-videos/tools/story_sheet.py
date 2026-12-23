import glob,sys
from PIL import Image,ImageDraw
d,n=sys.argv[1],int(sys.argv[2]); f=sorted(glob.glob(d+'/s_*.jpeg'))
for p in range(0,len(f),n):
    im=[Image.open(x) for x in f[p:p+n]]; w,h=im[0].size; c=(n+1)//2
    s=Image.new('RGB',(c*(w+6),2*(h+6)),'red')
    for i,x in enumerate(im):
        ImageDraw.Draw(x).text((6,4),f[p+i][-9:-5],fill='red'); s.paste(x,((i%c)*(w+6),(i//c)*(h+6)))
    s.save(f'{d}/sheet{p//n}.png')
