from PIL import Image, ImageFilter; import numpy as np
im=Image.open('src/room_georgian_used.jpg').convert('RGB'); a=np.asarray(im).astype(float)
x0,x1,y0,y1=578,1378,280,850
out=a.copy()
# smooth reference columns
L=a[y0-10:y1+10,x0-14:x0].mean(1); R=a[y0-10:y1+10,x1:x1+14].mean(1)
T=a[y0-14:y0,x0:x1].mean(0); B=a[y1:y1+14,x0:x1].mean(0)
from scipy.ndimage import uniform_filter1d
L=uniform_filter1d(L,15,axis=0); R=uniform_filter1d(R,15,axis=0)
T=uniform_filter1d(T,25,axis=0); B=uniform_filter1d(B,25,axis=0)
H=y1-y0; W=x1-x0
for j in range(H):
    v=j/(H-1)
    l=L[j+10]; r=R[j+10]
    u=np.linspace(0,1,W)[:,None]
    hor=l*(1-u)+r*u
    ver=T*(1-v)+B*v
    # blend: Coons-like patch
    corner=( (1-u)*(1-v)*T[0]+u*(1-v)*T[-1]+(1-u)*v*B[0]+u*v*B[-1])
    out[y0+j,x0:x1]=hor+ver-corner
rng=np.random.default_rng(1)
noise=rng.normal(0,1.6,(H,W,1))
out[y0:y1,x0:x1]+=noise
res=Image.fromarray(np.clip(out,0,255).astype('uint8'))
# feather edges
mask=Image.new('L',im.size,0); 
from PIL import ImageDraw; ImageDraw.Draw(mask).rectangle((x0+6,y0+6,x1-6,y1-6),fill=255); mask=mask.filter(ImageFilter.GaussianBlur(5))
final=Image.composite(res,im,mask); final.save('room_clean.png')
final.crop((450,200,1550,1100)).save('room_clean_crop.jpg')
