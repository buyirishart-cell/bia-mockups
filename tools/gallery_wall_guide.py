from PIL import Image, ImageDraw, ImageFont, ImageFilter
G='/usr/share/fonts/truetype/google-fonts/'
H=ImageFont.truetype(G+'Lora-Variable.ttf',64); H.set_variation_by_axes([600])
S=ImageFont.truetype(G+'Lora-Variable.ttf',44); S.set_variation_by_axes([500])
P=ImageFont.truetype(G+'Poppins-Light.ttf',30); PS=ImageFont.truetype(G+'Poppins-Regular.ttf',26)
W=2048; im=Image.new('RGB',(W,W),(244,241,235)); d=ImageDraw.Draw(im)
ink=(34,34,32); soft=(120,116,108)
arts={k:Image.open(f'src/art_{k}.png').convert('RGB') for k in ['achill','virgin','abstract']}
ab=arts['abstract']; w,h=ab.size; arts['abstract']=ab.crop((int(w*.05),int(h*.03),int(w*.94),int(h*.975)))
def fit(a,ww,hh):
    ar=a.size[0]/a.size[1]; tr=ww/hh
    if ar>tr: nw=int(a.size[1]*tr); a=a.crop(((a.size[0]-nw)//2,0,(a.size[0]-nw)//2+nw,a.size[1]))
    else: nh=int(a.size[0]/tr); a=a.crop((0,(a.size[1]-nh)//2,a.size[0],(a.size[1]-nh)//2+nh))
    return a.resize((ww,hh),Image.LANCZOS)
def ctext(y,t,f,col=ink):
    tw=d.textlength(t,font=f); d.text(((W-tw)/2,y),t,font=f,fill=col)
def row(y,items,px,label,sub):
    gap=5*px; tot=sum(i[1] for i in items)*px+gap*(len(items)-1)
    x=(W-tot)/2; mid=y+max(i[2] for i in items)*px/2
    for k,wc,hc,cap in items:
        ww,hh=int(wc*px),int(hc*px); yy=int(mid-hh/2)
        sh=Image.new('L',im.size,0); ImageDraw.Draw(sh).rectangle((x+6,yy+9,x+ww+6,yy+hh+9),fill=110); sh=sh.filter(ImageFilter.GaussianBlur(10))
        im.paste(Image.new('RGB',im.size,(60,55,48)),(0,0),sh)
        im.paste(fit(arts[k],ww,hh),(int(x),yy)); d.rectangle((x-1,yy-1,x+ww,yy+hh),outline=(30,30,28),width=4)
        tw=d.textlength(cap,font=PS); d.text((x+ww/2-tw/2,yy+hh+16),cap,font=PS,fill=soft)
        x+=ww+gap
    by=y+max(i[2] for i in items)*px+120; x0=(W-tot)/2
    d.line((x0,by,x0+tot,by),fill=ink,width=2); d.line((x0,by-12,x0,by+12),fill=ink,width=2); d.line((x0+tot,by-12,x0+tot,by+12),fill=ink,width=2)
    tw=d.textlength(label,font=P); d.rectangle((W/2-tw/2-14,by-20,W/2+tw/2+14,by+20),fill=(244,241,235)); d.text((W/2-tw/2,by-22),label,font=P,fill=ink)
    ctext(by+40,sub,PS,soft)
ctext(120,'Two ways to hang the Jellett wall',H)
ctext(215,'One frame colour for all three  ·  5 cm between frames',P,soft)
d.text((150,310),'Three at 30 × 45 cm',font=S,fill=ink)
row(400,[('achill',45,30,'Achill Horses'),('abstract',30,45,'Abstract, c.1930'),('virgin',45,30,'The Virgin of Éire')],11.6,'about 1.3 m wide','Hallway, sofa wall, above a sideboard or mantelpiece')
d.line((150,1125,W-150,1125),fill=(214,209,199),width=2)
d.text((150,1185),'Statement — 60 × 90 cm centre',font=S,fill=ink)
row(1290,[('abstract',30,45,'Abstract, c.1930'),('achill',90,60,'Achill Horses · 60 × 90'),('virgin',45,30,'The Virgin of Éire')],8.8,'about 1.75 m wide','A chimney breast or the main wall of a living room')
im.save('out_layout_guide.jpg',quality=92)
