import sys; sys.path.insert(0,'/home/claude/gw'); sys.path.insert(0,'/home/claude/bia-mockups/tools')
import gallery_wall_guide2 as GG
from scenes import art
from PIL import Image, ImageDraw, ImageFilter
H,S,P,PS=GG.fonts(); W=2048; bg=(244,241,235); ink=(34,34,32); soft=(120,116,108)
im=Image.new('RGB',(W,W),bg); d=ImageDraw.Draw(im)
def ctext(y,t,f,col=ink): tw=d.textlength(t,font=f); d.text(((W-tw)/2,y),t,font=f,fill=col)
def piece(k,x,y,ww,hh,cap=None,lines=1):
    global im,d
    sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rectangle((x+6,y+9,x+ww+6,y+hh+9),fill=110)
    im.paste(Image.new('RGB',im.size,(60,55,48)),(0,0),sh.filter(ImageFilter.GaussianBlur(10)))
    im.paste(GG.fit(art(k),ww,hh),(int(x),int(y))); d=ImageDraw.Draw(im); d.rectangle((x-1,y-1,x+ww,y+hh),outline=(30,30,28),width=4)
    if cap:
        tw=d.textlength(cap,font=PS); d.text((x+ww/2-tw/2,y+hh+14),cap,font=PS,fill=soft)
def measure(y,x0,x1,lab,sub):
    d.line((x0,y,x1,y),fill=ink,width=2); d.line((x0,y-12,x0,y+12),fill=ink,width=2); d.line((x1,y-12,x1,y+12),fill=ink,width=2)
    tw=d.textlength(lab,font=P); d.rectangle((W/2-tw/2-14,y-20,W/2+tw/2+14,y+20),fill=bg); d.text((W/2-tw/2,y-22),lab,font=P,fill=ink)
    ctext(y+40,sub,PS,soft)
ctext(110,'Two ways to hang the Jellett wall',H); ctext(205,'One frame colour for all five  ·  5 cm between frames',P,soft)
d.text((150,290),'Five in a row at 30 × 45 cm',font=S,fill=ink)
items=[('figures','Fountain'),('decoration','Decoration'),('winepress','Winepress'),('abstract1930','Abstract'),('abstractblue','Blue Composition')]
px=8.4; ww,hh=int(30*px),int(45*px); gap=5*px; tot=5*ww+4*gap; x=(W-tot)/2; y=380
for k,c in items: piece(k,x,y,ww,hh,c); x+=ww+gap
measure(y+hh+110,(W-tot)/2,(W+tot)/2,'about 1.88 m wide','A long hallway, a landing, the wall behind a long sofa')
d.line((150,1080,W-150,1080),fill=(214,209,199),width=2)
d.text((150,1130),'Gallery grid — 60 × 90 cm centre',font=S,fill=ink)
px=6.0; cw,ch=int(60*px),int(90*px); sw,sh_=int(30*px),int(45*px); g=5*px
tot=cw+2*sw+2*g; x0=(W-tot)/2; ytop=1230
cx=x0+sw+g; piece('winepress',cx,ytop,cw,ch)
stackh=2*sh_+g; sy=ytop+(ch-stackh)/2
piece('figures',x0,sy,sw,sh_); piece('decoration',x0,sy+sh_+g,sw,sh_)
piece('abstract1930',cx+cw+g,sy,sw,sh_); piece('abstractblue',cx+cw+g,sy+sh_+g,sw,sh_)
tw=d.textlength('The Winepress · 60 × 90',font=PS); d.text((cx+cw/2-tw/2,ytop+ch+14),'The Winepress · 60 × 90',font=PS,fill=soft)
measure(ytop+ch+95,x0,x0+tot,'about 1.41 m wide · 1.02 m high','A chimney breast, or above a sofa or sideboard')
im.save('/home/claude/bia-mockups/gallery-walls/jellett-five/jellett5_guide.jpg',quality=92)
