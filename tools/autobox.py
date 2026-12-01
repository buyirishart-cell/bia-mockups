from PIL import Image; import numpy as np, sys
from scipy.ndimage import uniform_filter1d
def box(f,band=0.25,th=None,inset=0.006):
    im=Image.open(f).convert('RGB'); g=np.asarray(im.convert('L')).astype(float); H,W=g.shape
    cy0,cy1=int(H*(0.5-band)),int(H*(0.5+band)); cx0,cx1=int(W*(0.5-band)),int(W*(0.5+band))
    colstd=g[cy0:cy1,:].std(0); rowstd=g[:,cx0:cx1].std(1)
    # local texture: mean abs diff
    colt=np.abs(np.diff(g[cy0:cy1,:],axis=0)).mean(0); rowt=np.abs(np.diff(g[:,cx0:cx1],axis=1)).mean(1)
    colt=uniform_filter1d(colt,9); rowt=uniform_filter1d(rowt,9)
    def span(p):
        t=max(p.max()*0.35, np.median(p)*0.6)
        idx=np.where(p>t)[0]; return idx.min(),idx.max()
    x0,x1=span(colt); y0,y1=span(rowt)
    dx=int((x1-x0)*inset); dy=int((y1-y0)*inset)
    return (x0+dx,y0+dy,x1-dx,y1-dy)
if __name__=='__main__':
    for f in sys.argv[1:]:
        b=box(f); im=Image.open(f); print(f,im.size,b,(b[2]-b[0])/(b[3]-b[1]))
