from PIL import Image, ImageFilter, ImageDraw, ImageChops; import numpy as np, sys
room=Image.open('room_clean.png').convert('RGB')
# texture: high-pass from clean wall patch, tiled into patched area
a=np.asarray(Image.open('src/room_georgian_used.jpg').convert('RGB')).astype(float)
patch=a[880:990,760:1150]; from scipy.ndimage import gaussian_filter
hp=patch-gaussian_filter(patch,(6,6,0))
r=np.asarray(room).astype(float)
x0,x1,y0,y1=584,1372,286,844
H,W=y1-y0,x1-x0
ty=np.tile(hp,(H//hp.shape[0]+1,W//hp.shape[1]+1,1))[:H,:W]
r[y0:y1,x0:x1]+=ty*0.6
room=Image.fromarray(np.clip(r,0,255).astype('uint8'))
PX=600/100  # px per cm
FRAMES={'black':((28,27,26),(55,53,50)),'wood':((150,108,68),(181,140,95)),'white':((236,234,229),(250,249,246))}
def framed(art,wcm,hcm,style,fcm=1.8):
    fw,fh=round((wcm+2*fcm)*PX),round((hcm+2*fcm)*PX); f=round(fcm*PX)
    base,hi=FRAMES[style]
    im=Image.new('RGB',(fw,fh),base); d=ImageDraw.Draw(im)
    d.rectangle((0,0,fw-1,3),fill=hi); d.rectangle((0,0,3,fh-1),fill=hi); d.rectangle((f-3,f-3,fw-f+2,fh-f+2),outline=tuple(max(0,c-15) for c in base),width=3)  # lit edges top/left
    if style=='wood':
        n=np.asarray(im).astype(float); g=np.random.default_rng(3).normal(0,1,(fh,1,1))*6; im=Image.fromarray(np.clip(n+g,0,255).astype('uint8'))
    aw,ah=fw-2*f,fh-2*f
    # cover-crop art to target ratio
    ar=art.size[0]/art.size[1]; tr=aw/ah
    if ar>tr: nw=int(art.size[1]*tr); art=art.crop(((art.size[0]-nw)//2,0,(art.size[0]-nw)//2+nw,art.size[1]))
    else: nh=int(art.size[0]/tr); art=art.crop((0,(art.size[1]-nh)//2,art.size[0],(art.size[1]-nh)//2+nh))
    art=art.resize((aw,ah),Image.LANCZOS)
    # inner shadow from frame lip
    sh=Image.new('L',(aw,ah),0); ImageDraw.Draw(sh).rectangle((0,0,aw-1,8),fill=90); ImageDraw.Draw(sh).rectangle((0,0,7,ah-1),fill=70)
    sh=sh.filter(ImageFilter.GaussianBlur(5))
    art=Image.composite(Image.new('RGB',(aw,ah),(0,0,0)),art,sh)
    im.paste(art,(f,f)); return im
def place(canvas,piece,cx,cy):
    w,h=piece.size; x=round(cx-w/2); y=round(cy-h/2)
    sh=Image.new('L',canvas.size,0); ImageDraw.Draw(sh).rectangle((x+16,y+22,x+w+16,y+h+22),fill=120)
    sh=sh.filter(ImageFilter.GaussianBlur(24))
    canvas=Image.composite(Image.new('RGB',canvas.size,(25,28,24)),canvas,sh)
    canvas.paste(piece,(x,y)); return canvas
arts={k:Image.open(f'src/art_{k}.png').convert('RGB') for k in ['achill','virgin','abstract']}
ab=arts['abstract']; w,h=ab.size; arts['abstract']=ab.crop((int(w*.05),int(h*.03),int(w*.94),int(h*.975)))
K=2048/1100; CX0,CY0=978-550,700-550
room=room.crop((CX0,CY0,CX0+1100,CY0+1100)).resize((2048,2048),Image.LANCZOS)
PX=600/100*K
style=sys.argv[1] if len(sys.argv)>1 else 'black'
c=room.copy(); cx=(978-CX0)*K; cy=(690-CY0)*K; gap=6*PX
L=framed(arts['achill'],45,30,style); M=framed(arts['abstract'],30,45,style); R=framed(arts['virgin'],45,30,style)
c=place(c,M,cx,cy)
c=place(c,L,cx-M.size[0]/2-gap-L.size[0]/2,cy)
c=place(c,R,cx+M.size[0]/2+gap+R.size[0]/2,cy)
c.save(f'out_trio_{style}.jpg',quality=92)

