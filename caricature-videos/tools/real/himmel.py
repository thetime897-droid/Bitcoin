"""Himmels-HDRIs drehen (Sonne links hinter der Kamera wie die Blender-Sonne) und die Sonnenscheibe kappen, sonst doppelte Schatten"""
import cv2,numpy as np
d='/tmp/claude-0/real/'
for q,z,az in (('kloofendal_48d_partly_cloudy_puresky','himmel_puresky',34.2+142),('wasteland_clouds_puresky','himmel_winter',35.9+142)):
    h=cv2.imread(d+f'neu/{q}.hdr',-1); u=(az/360+.5)%1; h=np.roll(h,int(round((.25-u)*h.shape[1])),1); m=np.median(h[:1000]); h=np.minimum(h,m*9)
    if 'puresky' in z: h=h*np.array([1.06,1.02,.90],'f4')
    cv2.imwrite(d+f'tex/{z}.hdr',h)
