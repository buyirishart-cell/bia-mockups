from PIL import Image, ImageFilter, ImageDraw; import numpy as np, sys, json
from scipy.ndimage import gaussian_filter
from autobox import box
def trimbox(f,t=0.03):
    b=box(f); w=b[2]-b[0]; h=b[3]-b[1]; return (b[0]+int(w*t),b[1]+int(h*t),b[2]-int(w*t),b[3]-int(h*t))
ART={
 'turret':('flat/turret_k.png',None),'shades':('flat/shades_k.png',None),'terrace':('flat/terrace_x.png',None),
 'cass':('flat/cass.jpg','auto0.01'),'faucit':('flat/faucit.jpg','auto0.01'),
 'autumn':('flat/autumn_b.jpg','auto0.035'),'rooftops':('flat/rooftops_a.jpg','auto0.035'),
 'boats':('flat/boats_a.jpg','auto0.005'),'fez':('flat/fez_a.jpg','auto0.005'),
 'joyce':('flat/joyce.jpg','auto0.005'),'wilde':('flat/wilde.jpg','auto0.005'),'yeats':('flat/yeats_u.jpg','auto0.005'),
}
_cache={}
def art(k):
    if k in _cache: return _cache[k]
    f,mode=ART[k]; im=Image.open(f).convert('RGB')
    if mode and mode.startswith('auto'): im=im.crop(trimbox(f,float(mode[4:])))
    _cache[k]=im; return im
FRAMES={'black':((28,27,26),(55,53,50)),'wood':((150,108,68),(181,140,95)),'white':((236,234,229),(250,249,246))}
def framed(a,wcm,hcm,style,PX,fcm=1.8):
    fw,fh=round((wcm+2*fcm)*PX),round((hcm+2*fcm)*PX); f=round(fcm*PX)
    base,hi=FRAMES[style]; im=Image.new('RGB',(fw,fh),base); d=ImageDraw.Draw(im)
    d.rectangle((0,0,fw-1,3),fill=hi); d.rectangle((0,0,3,fh-1),fill=hi)
    d.rectangle((f-3,f-3,fw-f+2,fh-f+2),outline=tuple(max(0,c-15) for c in base),width=3)
    if style=='wood':
        n=np.asarray(im).astype(float); g=np.random.default_rng(3).normal(0,1,(fh,1,1))*6; im=Image.fromarray(np.clip(n+g,0,255).astype('uint8'))
    aw,ah=fw-2*f,fh-2*f
    ar=a.size[0]/a.size[1]; tr=aw/ah
    if ar>tr: nw=int(a.size[1]*tr); a=a.crop(((a.size[0]-nw)//2,0,(a.size[0]-nw)//2+nw,a.size[1]))
    else: nh=int(a.size[0]/tr); a=a.crop((0,(a.size[1]-nh)//2,a.size[0],(a.size[1]-nh)//2+nh))
    a=a.resize((aw,ah),Image.LANCZOS)
    sh=Image.new('L',(aw,ah),0); dd=ImageDraw.Draw(sh); dd.rectangle((0,0,aw-1,8),fill=90); dd.rectangle((0,0,7,ah-1),fill=70)
    a=Image.composite(Image.new('RGB',(aw,ah),(0,0,0)),a,sh.filter(ImageFilter.GaussianBlur(5)))
    im.paste(a,(f,f)); return im
def place(c,p,cx,cy,sx=16,sy=22,blur=24,op=120):
    w,h=p.size; x=round(cx-w/2); y=round(cy-h/2)
    sh=Image.new('L',c.size,0); ImageDraw.Draw(sh).rectangle((x+sx,y+sy,x+w+sx,y+h+sy),fill=op)
    c=Image.composite(Image.new('RGB',c.size,(25,28,24)),c,sh.filter(ImageFilter.GaussianBlur(blur))); c.paste(p,(x,y)); return c
def scene(room,crop,pxcm,center,items,style,out,gapcm=5,texture=None):
    """room: file; crop: (cx,cy,size) in room px; pxcm: room px per cm; center: (x,y) room px; items: [(artkey,wcm,hcm)] left->right"""
    R=Image.open(room).convert('RGB')
    cx,cy,S=crop; K=2048/S
    R=R.crop((cx-S//2,cy-S//2,cx-S//2+S,cy-S//2+S)).resize((2048,2048),Image.LANCZOS)
    PX=pxcm*K; X=(center[0]-(cx-S//2))*K; Y=(center[1]-(cy-S//2))*K
    pieces=[framed(art(k),w,h,style,PX) for k,w,h in items]
    tot=sum(p.size[0] for p in pieces)+gapcm*PX*(len(pieces)-1)
    x=X-tot/2
    for p in pieces:
        R=place(R,p,x+p.size[0]/2,Y,sx=int(8*K),sy=int(11*K),blur=int(12*K)); x+=p.size[0]+gapcm*PX
    R.save(out,quality=92)
