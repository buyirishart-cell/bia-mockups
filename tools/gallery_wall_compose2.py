import sys
sys.path.insert(0,'/home/claude/bia-mockups/tools')
from PIL import Image, ImageFilter, ImageDraw
import gallery_wall_scenes as G
G.ART.clear()
for k in ['luke','sinead','rory','murlough','fairhead','cushbeach','decoration','winepress','abstract1930','abstractblue','figures']:
    G.ART[k]=(f'/home/claude/gw/flat/{k}.png',None)
framed,place=G.framed,G.place
def load(room,crop):
    R=Image.open(room).convert('RGB'); cx,cy,S=crop; K=2048/S
    R=R.crop((cx-S//2,cy-S//2,cx-S//2+S,cy-S//2+S)).resize((2048,2048),Image.LANCZOS); return R,K,(cx-S//2,cy-S//2)
def row(room,crop,pxcm,center,items,style,out,gap=5):
    R,K,o=load(room,crop); PX=pxcm*K; X=(center[0]-o[0])*K; Y=(center[1]-o[1])*K
    ps=[framed(G.art(k),w,h,style,PX) for k,w,h in items]
    tot=sum(p.size[0] for p in ps)+gap*PX*(len(ps)-1); x=X-tot/2
    for p in ps:
        R=place(R,p,x+p.size[0]/2,Y,sx=int(8*K),sy=int(11*K),blur=int(12*K)); x+=p.size[0]+gap*PX
    R.save(out,quality=92); return R
def grid(room,crop,pxcm,center,centre_item,left,right,style,out,gap=5):
    """centre_item=(k,w,h); left/right = [(k,w,h),(k,w,h)] stacked top->bottom"""
    R,K,o=load(room,crop); PX=pxcm*K; X=(center[0]-o[0])*K; Y=(center[1]-o[1])*K
    C=framed(G.art(centre_item[0]),centre_item[1],centre_item[2],style,PX)
    Ls=[framed(G.art(k),w,h,style,PX) for k,w,h in left]; Rs=[framed(G.art(k),w,h,style,PX) for k,w,h in right]
    g=gap*PX; colw=max(p.size[0] for p in Ls)
    def stack(col,cx):
        nonlocal R
        th=sum(p.size[1] for p in col)+g*(len(col)-1); y=Y-th/2
        for p in col:
            R=place(R,p,cx,y+p.size[1]/2,sx=int(8*K),sy=int(11*K),blur=int(12*K)); y+=p.size[1]+g
    R=place(R,C,X,Y,sx=int(8*K),sy=int(11*K),blur=int(12*K))
    stack(Ls,X-C.size[0]/2-g-colw/2); stack(Rs,X+C.size[0]/2+g+colw/2)
    R.save(out,quality=92); return R
