from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scenes import art
G='/usr/share/fonts/truetype/google-fonts/'
def fonts():
    H=ImageFont.truetype(G+'Lora-Variable.ttf',64); H.set_variation_by_axes([600])
    S=ImageFont.truetype(G+'Lora-Variable.ttf',44); S.set_variation_by_axes([500])
    return H,S,ImageFont.truetype(G+'Poppins-Light.ttf',30),ImageFont.truetype(G+'Poppins-Regular.ttf',26)
def fit(a,ww,hh):
    ar=a.size[0]/a.size[1]; tr=ww/hh
    if ar>tr: nw=int(a.size[1]*tr); a=a.crop(((a.size[0]-nw)//2,0,(a.size[0]-nw)//2+nw,a.size[1]))
    else: nh=int(a.size[0]/tr); a=a.crop((0,(a.size[1]-nh)//2,a.size[0],(a.size[1]-nh)//2+nh))
    return a.resize((ww,hh),Image.LANCZOS)
def guide(title,rowlabel,row,rowsub,stlabel,stmt,stsub,out):
    H,S,P,PS=fonts(); W=2048; bg=(244,241,235); im=Image.new('RGB',(W,W),bg); d=ImageDraw.Draw(im)
    ink=(34,34,32); soft=(120,116,108)
    def ctext(y,t,f,col=ink): tw=d.textlength(t,font=f); d.text(((W-tw)/2,y),t,font=f,fill=col)
    def width_m(items): return (sum(w for _,w,_,_ in items)+3.6*len(items)+5*(len(items)-1))/100
    def draw(y,items,px,sub):
        nonlocal im,d
        gap=5*px; tot=sum(i[1] for i in items)*px+gap*(len(items)-1); x=(W-tot)/2; mh=max(i[2] for i in items)*px; mid=y+mh/2
        for k,wc,hc,cap in items:
            ww,hh=int(wc*px),int(hc*px); yy=int(mid-hh/2)
            sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rectangle((x+6,yy+9,x+ww+6,yy+hh+9),fill=110)
            im.paste(Image.new('RGB',im.size,(60,55,48)),(0,0),sh.filter(ImageFilter.GaussianBlur(10)))
            im.paste(fit(art(k),ww,hh),(int(x),yy)); d.rectangle((x-1,yy-1,x+ww,yy+hh),outline=(30,30,28),width=4)
            lines=[cap]
            if d.textlength(cap,font=PS)>ww+gap*0.8:
                ws=cap.replace(' · ','·').split(' '); half=(len(ws)+1)//2; lines=[' '.join(ws[:half]),' '.join(ws[half:]).replace('·',' · ')]
            for li,t in enumerate(lines):
                tw=d.textlength(t,font=PS); d.text((x+ww/2-tw/2,yy+hh+16+li*32),t,font=PS,fill=soft)
            x+=ww+gap
        by=y+mh+140; x0=(W-tot)/2; lab=f'about {width_m(items):.2f}'.rstrip('0').rstrip('.')+' m wide'
        d.line((x0,by,x0+tot,by),fill=ink,width=2); d.line((x0,by-12,x0,by+12),fill=ink,width=2); d.line((x0+tot,by-12,x0+tot,by+12),fill=ink,width=2)
        tw=d.textlength(lab,font=P); d.rectangle((W/2-tw/2-14,by-20,W/2+tw/2+14,by+20),fill=bg); d.text((W/2-tw/2,by-22),lab,font=P,fill=ink)
        ctext(by+40,sub,PS,soft)
    ctext(120,title,H); ctext(215,'One frame colour for all three  ·  5 cm between frames',P,soft)
    d.text((150,310),rowlabel,font=S,fill=ink)
    rmax=max(h for _,_,h,_ in row); px=min(11.6,430/rmax, 1600/(sum(w for _,w,_,_ in row)+10)); draw(400,row,px,rowsub)
    d.line((150,1125,W-150,1125),fill=(214,209,199),width=2)
    d.text((150,1185),stlabel,font=S,fill=ink)
    smax=max(h for _,_,h,_ in stmt); px=min(9.6,540/smax,1700/(sum(w for _,w,_,_ in stmt)+10)); draw(1270,stmt,px,stsub)
    im.save(out,quality=92)
