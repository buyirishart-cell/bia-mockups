from PIL import Image, ImageFilter, ImageDraw; import numpy as np
from scipy.ndimage import uniform_filter1d, gaussian_filter
im=Image.open('src/turret-stairs-03-living.jpg').convert('RGB'); a=np.asarray(im).astype(float)
x0,x1,y0,y1=790,1292,270,1006
out=a.copy(); H=y1-y0; W=x1-x0
L=uniform_filter1d(a[y0-10:y1+10,x0-12:x0].mean(1),21,axis=0); R=uniform_filter1d(a[y0-10:y1+10,x1:x1+12].mean(1),21,axis=0)
T=uniform_filter1d(a[y0-12:y0,x0:x1].mean(0),31,axis=0); B=uniform_filter1d(a[y1:y1+12,x0:x1].mean(0),31,axis=0)
u=np.linspace(0,1,W)[:,None]
for j in range(H):
    v=j/(H-1)
    hor=L[j+10]*(1-u)+R[j+10]*u; ver=T*(1-v)+B*v
    cor=(1-u)*(1-v)*T[0]+u*(1-v)*T[-1]+(1-u)*v*B[0]+u*v*B[-1]
    out[y0+j,x0:x1]=hor+ver-cor
patch=a[60:200,1500:1900]; hp=patch-gaussian_filter(patch,(6,6,0))
ty=np.tile(hp,(H//hp.shape[0]+1,W//hp.shape[1]+1,1))[:H,:W]
out[y0:y1,x0:x1]+=ty*0.7
res=Image.fromarray(np.clip(out,0,255).astype('uint8'))
mask=Image.new('L',im.size,0); ImageDraw.Draw(mask).rectangle((x0+5,y0+5,x1-5,y1-5),fill=255); mask=mask.filter(ImageFilter.GaussianBlur(5))
Image.composite(res,im,mask).save('living_clean.png')
Image.composite(res,im,mask).resize((1024,1024)).save('living_clean_small.jpg')
