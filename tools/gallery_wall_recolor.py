from PIL import Image; import numpy as np, sys
from skimage import color
from scipy.ndimage import gaussian_filter, binary_opening, binary_closing
def recolor(src,target_rgb,out):
    im=np.asarray(Image.open(src).convert('RGB')).astype(float)/255
    lab=color.rgb2lab(im); Lc,a,b=lab[...,0],lab[...,1],lab[...,2]
    H,W=Lc.shape; yy,xx=np.mgrid[0:H,0:W]
    reg=((xx>=519)&(xx<=1497)&(yy>=212)&(yy<=1078)) | (((xx>=519)&(xx<=566))|((xx>=1406)&(xx<=1497)))&(yy>=1078)&(yy<=1558)
    C=np.hypot(a,b)
    m=reg&(Lc<78)&(C<13)
    m=binary_closing(binary_opening(m,iterations=1),iterations=3)
    m=gaussian_filter(m.astype(float),1.0)
    t=color.rgb2lab(np.array([[target_rgb]])/255)[0,0]
    sel=m>0.5; wL=np.median(Lc[sel]); wa=np.median(a[sel]); wb=np.median(b[sel])
    new=lab.copy()
    new[...,0]=t[0]+(Lc-wL)*(0.55+0.45*t[0]/wL)
    new[...,1]=t[1]+(a-wa); new[...,2]=t[2]+(b-wb)
    rgb=color.lab2rgb(new)
    res=im*(1-m[...,None])+rgb*m[...,None]
    Image.fromarray((np.clip(res,0,1)*255).astype('uint8')).save(out)
if __name__=='__main__':
    recolor(sys.argv[1],tuple(int(x) for x in sys.argv[2].split(',')),sys.argv[3])
