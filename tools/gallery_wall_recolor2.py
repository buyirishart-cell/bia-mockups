from PIL import Image; import numpy as np, sys
from skimage import color
from scipy.ndimage import gaussian_filter, binary_opening, binary_closing
def recolor(src,target,out):
    im=np.asarray(Image.open(src).convert('RGB')).astype(float)/255
    lab=color.rgb2lab(im); L,a,b=lab[...,0],lab[...,1],lab[...,2]
    H,W=L.shape; yy,xx=np.mgrid[0:H,0:W]
    ref=lab[400:1200,500:1500].reshape(-1,3); ra,rb=np.median(ref[:,1]),np.median(ref[:,2])
    reg=(xx>=150)&(yy>=88)
    m=reg&(np.hypot(a-ra,b-rb)<9)&(L>20)&(L<85)
    m=binary_closing(binary_opening(m,iterations=1),iterations=3)
    m=gaussian_filter(m.astype(float),1.0)
    t=color.rgb2lab(np.array([[target]])/255)[0,0]
    sel=m>0.5; wL=np.median(L[sel])
    new=lab.copy(); new[...,0]=t[0]+(L-wL)*(0.55+0.45*t[0]/wL); new[...,1]=t[1]+(a-ra)*0.5; new[...,2]=t[2]+(b-rb)*0.5
    rgb=color.lab2rgb(new); res=im*(1-m[...,None])+rgb*m[...,None]
    Image.fromarray((np.clip(res,0,1)*255).astype('uint8')).save(out)
if __name__=='__main__':
    recolor(sys.argv[1],tuple(int(x) for x in sys.argv[2].split(',')),sys.argv[3])
