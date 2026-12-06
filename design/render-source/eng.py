import colorsys, math, random
from PIL import Image, ImageDraw, ImageFilter
W,H,HZ=8,4,5
def hx(c):
    c=c.lstrip('#'); return tuple(int(c[i:i+2],16)/255 for i in (0,2,4))
def shade(c,k):
    r,g,b=hx(c) if isinstance(c,str) else c
    h,l,s=colorsys.rgb_to_hls(r,g,b)
    # hue shift: light->toward yellow(1/6), dark->toward blue/purple(0.7)
    tgt=1/6 if k>0 else 0.72
    d=((tgt-h+0.5)%1)-0.5
    h=(h+d*min(abs(k)*0.06,0.3))%1
    l=max(0,min(1,l+k*0.075))
    s=max(0,min(1,s*(1+0.04*k if k<0 else 1-0.05*k)))
    r,g,b=colorsys.hls_to_rgb(h,l,s)
    return (int(r*255),int(g*255),int(b*255))
class V:
    def __init__(s): s.v={}
    def put(s,x,y,z,c,e=False,a=255):
        s.v[(int(round(x)),int(round(y)),int(round(z)))]=(c,e,a)
    def box(s,x0,y0,z0,x1,y1,z1,c,e=False,a=255):
        for x in range(x0,x1+1):
            for y in range(y0,y1+1):
                for z in range(z0,z1+1): s.put(x,y,z,c,e,a)
    def line(s,p,q,c,e=False,t=0,a=255):
        n=int(max(abs(q[i]-p[i]) for i in range(3)))+1
        for i in range(n+1):
            f=i/max(n,1); x,y,z=[p[j]+(q[j]-p[j])*f for j in range(3)]
            for dx in range(t+1):
                for dy in range(t+1): s.put(x+dx,y+dy,z,c,e,a)
    def render(s,scale=2,glow=True,seed=1):
        rnd=random.Random(seed)
        P=lambda x,y,z:((x-y)*W/2,(x+y)*H/2-z*HZ)
        pts=[P(x+a,y+b,z+c) for (x,y,z) in s.v for a in (0,1) for b in (0,1) for c in (0,1)]
        mnx=min(p[0] for p in pts);mny=min(p[1] for p in pts)
        mxx=max(p[0] for p in pts);mxy=max(p[1] for p in pts)
        pad=10; ox=-mnx+pad; oy=-mny+pad
        Wd=int(mxx-mnx+2*pad); Hd=int(mxy-mny+2*pad)
        img=Image.new('RGBA',(Wd,Hd),(0,0,0,0)); em=Image.new('RGBA',(Wd,Hd),(0,0,0,0))
        d=ImageDraw.Draw(img); de=ImageDraw.Draw(em)
        Q=lambda x,y,z:(lambda p:(p[0]+ox,p[1]+oy))(P(x,y,z))
        for (x,y,z) in sorted(s.v,key=lambda k:(k[0]+k[1]+k[2],k[2])):
            c,e,a=s.v[(x,y,z)]
            n=rnd.random(); jit=1 if n<0.12 else (-1 if n<0.24 else 0)
            faces=[]
            if (x,y,z+1) not in s.v: faces.append(([Q(x,y,z+1),Q(x+1,y,z+1),Q(x+1,y+1,z+1),Q(x,y+1,z+1)],2))
            if (x,y+1,z) not in s.v: faces.append(([Q(x,y+1,z),Q(x+1,y+1,z),Q(x+1,y+1,z+1),Q(x,y+1,z+1)],0))
            if (x+1,y,z) not in s.v: faces.append(([Q(x+1,y,z),Q(x+1,y+1,z),Q(x+1,y+1,z+1),Q(x+1,y,z+1)],-2))
            for poly,k in faces:
                kk=(k*0.5+1 if e else k)+(0 if e else jit)
                col=shade(c,kk)+(a,)
                if a<255:
                    tmp=Image.new('RGBA',img.size,(0,0,0,0)); ImageDraw.Draw(tmp).polygon(poly,fill=col,outline=col)
                    img=Image.alpha_composite(img,tmp); d=ImageDraw.Draw(img)
                else: d.polygon(poly,fill=col,outline=col)
                if e: de.polygon(poly,fill=shade(c,2)+(255,))
                else: de.polygon(poly,fill=(0,0,0,0))
        # outline
        al=img.split()[3].point(lambda v:255 if v>40 else 0)
        dil=al.filter(ImageFilter.MaxFilter(3))
        ol=Image.new('RGBA',img.size,(14,10,22,255)); base=Image.new('RGBA',img.size,(0,0,0,0))
        base.paste(ol,(0,0),dil)
        base=Image.alpha_composite(base,img)
        if glow:
            g=em.filter(ImageFilter.GaussianBlur(3))
            g2=Image.new('RGBA',g.size); g2.paste(g,(0,0)); 
            r,gg,b,aa=g.split(); aa=aa.point(lambda v:int(v*0.55)); g=Image.merge('RGBA',(r,gg,b,aa))
            base=Image.alpha_composite(g,base)
        return base.resize((base.width*scale,base.height*scale),Image.NEAREST)

def render_front(s,scale=2,glow=True,seed=1,S=6,D=2):
    rnd=random.Random(seed)
    P=lambda x,y,z:(x*S+y*D, -z*S - y*D)
    pts=[P(x+a,y+b,z+c) for (x,y,z) in s.v for a in (0,1) for b in (0,1) for c in (0,1)]
    mnx=min(p[0] for p in pts);mny=min(p[1] for p in pts);mxx=max(p[0] for p in pts);mxy=max(p[1] for p in pts)
    pad=12; ox=-mnx+pad; oy=-mny+pad
    img=Image.new('RGBA',(int(mxx-mnx+2*pad),int(mxy-mny+2*pad)),(0,0,0,0)); em=img.copy()
    d=ImageDraw.Draw(img); de=ImageDraw.Draw(em)
    Q=lambda x,y,z:(lambda p:(p[0]+ox,p[1]+oy))(P(x,y,z))
    for (x,y,z) in sorted(s.v,key=lambda k:(-k[1],k[2],k[0])):
        c,e,a=s.v[(x,y,z)]
        n=rnd.random(); jit=1 if n<0.12 else (-1 if n<0.22 else 0)
        faces=[]
        if (x,y,z+1) not in s.v: faces.append(([Q(x,y,z+1),Q(x+1,y,z+1),Q(x+1,y+1,z+1),Q(x,y+1,z+1)],2))
        if (x+1,y,z) not in s.v: faces.append(([Q(x+1,y,z),Q(x+1,y+1,z),Q(x+1,y+1,z+1),Q(x+1,y,z+1)],-2))
        if (x,y-1,z) not in s.v: faces.append(([Q(x,y,z),Q(x+1,y,z),Q(x+1,y,z+1),Q(x,y,z+1)],0))
        for poly,k in faces:
            kk=(k*0.4+1 if e else k)+(0 if e else jit)
            col=shade(c,kk)+(a,)
            if a<255:
                tmp=Image.new('RGBA',img.size,(0,0,0,0)); ImageDraw.Draw(tmp).polygon(poly,fill=col,outline=col)
                img=Image.alpha_composite(img,tmp); d=ImageDraw.Draw(img)
            else: d.polygon(poly,fill=col,outline=col)
            de.polygon(poly,fill=(shade(c,2)+(255,)) if e else (0,0,0,0))
    al=img.split()[3].point(lambda v:255 if v>40 else 0)
    dil=al.filter(ImageFilter.MaxFilter(3))
    base=Image.new('RGBA',img.size,(0,0,0,0)); base.paste(Image.new('RGBA',img.size,(14,10,22,255)),(0,0),dil)
    base=Image.alpha_composite(base,img)
    if glow:
        g=em.filter(ImageFilter.GaussianBlur(3)); r,gg,b,aa=g.split(); g=Image.merge('RGBA',(r,gg,b,aa.point(lambda v:int(v*0.6))))
        base=Image.alpha_composite(g,base)
    return base.resize((base.width*scale,base.height*scale),Image.NEAREST)
V.render_front=render_front
