import math, random, os
from eng import V
from wings import pip, segpts
from models2 import plate
from PIL import Image

OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cosmetics')

def raster(g,bbox,fn):
    u0,z0,u1,z1=bbox
    for u in range(u0,u1+1):
        for z in range(z0,z1+1):
            r=fn(u+.5,z+.5)
            if r: g[(u,z)]=r

# ---------------- b2 twin curved swords ----------------
def _sword(phi,cross,ac=19,L=44,flip=1):
    d=(math.cos(phi),math.sin(phi)); n=(-d[1]*flip,d[0]*flip)
    O=(cross[0]-ac*d[0],cross[1]-ac*d[1])
    def bc(a): return 9.5*(max(a,0)/L)**2
    def fn(u,z):
        px,pz=u-O[0],z-O[1]; a=px*d[0]+pz*d[1]; b=px*n[0]+pz*n[1]
        # pommel
        if -12<=a<-9.5 and abs(b)<=2.2:
            if abs(b)<1 and -11.5<a<-10: return ('#3ef0e0',True)
            return ('#e8bc52' if b>0 else '#a8761e',False)
        # grip
        if -9.5<=a<-1 and abs(b)<=1.5:
            return ('#3a2418' if int(a+b*0.8)%3 else '#d6a640',False)
        # guard
        if -1<=a<1.6 and abs(b)<=4.6:
            if abs(b)>3.6: return ('#f3d27a',False)
            return ('#d6a640' if a>0 else '#a8761e',False)
        if 1.6<=a<4 and abs(b)<=2.2: return ('#c8962e',False)
        if 4<=a<=L:
            t=(a-4)/(L-4); w=2.8+1.4*math.sin(math.pi*min(t*1.1,1)*0.9) if t<0.78 else (2.8+1.4*math.sin(math.pi*0.78*1.1*0.9))*(1-(t-0.78)/0.22)
            w=max(w,0); c=bc(a); bb=b-c
            # tip clip: back edge slopes into point
            lo=-w; hi=w*0.75 if t<0.78 else w*0.75*(1-(t-0.78)/0.22)
            if hi-lo<1.2 and t>0.97: return None
            if lo<=bb<=hi:
                if bb<lo+1.1: return ('#c9c3d6',False)       # honed edge
                if bb<lo+2.0: return ('#6e6a7c',False)
                if bb>hi-1.0: return ('#141018',False)        # spine
                if int(a)%9==4 and abs(bb-(lo+hi)/2)<0.6: return ('#4a4558',False)
                return ('#2c2834',False)
        return None
    return fn
def b2():
    v=V(); cross=(30,30)
    gA={}; raster(gA,(-20,-20,80,70),_sword(math.radians(-58),cross,flip=1))
    gB={}; raster(gB,(-20,-20,80,70),_sword(math.radians(-122),cross,flip=-1))
    plate(v,gB,th=1,y0=3); plate(v,gA,th=1,y0=0)
    # leather harness strap tying both at the cross
    for u in range(cross[0]-4,cross[0]+5):
        for z in range(cross[1]-2,cross[1]+2):
            v.put(u,-1,z,'#5a3a24' if z!=cross[1]-2 else '#3a2418')
    v.box(cross[0]-1,-2,cross[1]-1,cross[0]+1,-2,cross[1],'#d6a640'); v.put(cross[0],-2,cross[1],'#f3d27a')
    return v

# ---------------- b3 tattered storm cape ----------------
def b3():
    rnd=random.Random(11); v=V()
    W0,W1,H=12,24,46   # half width top / bottom, height
    cx=22
    hem={u:rnd.randint(0,5)+(3 if u%7 in (2,3) else 0) for u in range(-30,31)}
    holes=[(cx-9,11),(cx+11,14),(cx+4,9)]
    for z in range(0,H+1):
        hw=W0+(W1-W0)*((H-z)/H)**0.8
        for u in range(int(cx-hw),int(cx+hw)+1):
            du=u-cx
            if z<hem[du]: continue
            if any(math.hypot(u-hx,z-hz)<1.6 for hx,hz in holes): continue
            fold=math.sin(du*0.55)
            if z>=H-4: c='#1a1d33' if z<H else '#2a2e4a'          # collar
            else:
                c='#33407a' if fold>0.6 else ('#28336a' if fold>0.1 else ('#1e2650' if fold>-0.5 else '#151a38'))
                if z<hem[du]+2: c='#141832'                     # frayed dark edge
                if z==hem[du]+4 and du%2==0: c='#b8733e'           # copper stitch line
            y=round(1.6*math.cos(du*0.55)*min(1,(H-z)/12)) if z<H-4 else 0
            for dy in (0,1): v.put(u,y+dy,z,c)
    # threads hanging from hem
    for du in (-17,-11,-4,5,12,18):
        z=hem[du]
        for k in range(1,3): v.put(cx+du,round(1.2*math.cos(du*.55)),z-k,'#202a52')
    # faded lightning emblem
    bolt=[(0,0),(1,0),(1,-1),(2,-1),(2,-2),(1,-3),(0,-3),(0,-4),(1,-4),(1,-5),(0,-6),(-1,-5)]
    boltp=[(2,0),(6,0),(3,-5),(6,-5),(-1,-14),(1,-7),(-2,-7)]
    for du in range(-4,8):
        for dz in range(-15,2):
            if pip(boltp,du+.5,dz+.5):
                c='#6a9ac8' if dz>-7 else '#4a78a8'
                if du+dz*0.1>3: c='#3e5f8c'
                v.put(cx-2+du,-1,32+dz,c)
    for (du,dz) in [(3,-1),(2,-3),(1,-5)]: v.put(cx-2+du,-2,32+dz,'#bfefff',True)
    # copper brooches at both shoulder corners + chain between
    for s in (-1,1):
        bx=cx+s*11
        for (du,dz) in [(a,b) for a in range(-2,3) for b in range(-2,3) if a*a+b*b<=5]:
            c='#d68a4a' if du+dz<0 else '#9a5a2a'
            if du*du+dz*dz>=4: c='#6e3e1e'
            v.put(bx+du,-2,H-2+dz,c)
        v.put(bx,-3,H-2,'#8fe6ff',True); v.put(bx-1,-3,H-1,'#e8a868')
    for u in range(cx-9,cx+10):
        v.put(u,-2,H-3-round(1.6*math.sin(math.pi*(u-cx+9)/18)),'#c07a3e' if u%2 else '#8a5228')
    return v

# ---------------- b6 honey bear backpack ----------------
def b6():
    v=V(); D=7
    fur,furD,furL='#c8955a','#a87442','#ddb07a'
    cx,cz=18,17
    for x in range(0,37):
        for z in range(0,35):
            dx=(x+.5-cx)/17; dz=(z+.5-cz)/16.5
            if dx**4+dz**4>1: continue
            depth=D-round(3*max(abs(dx),abs(dz))**4)
            for y in range(0,depth):
                c=fur if (x*3+z*5)%7 else furL
                if z<4: c=furD
                v.put(x,y,z,c)
    # ears
    for s in (-1,1):
        ex,ez=cx+s*12,31
        for x in range(ex-5,ex+6):
            for z in range(ez-4,ez+6):
                r=math.hypot(x+.5-ex,z+.5-ez)
                if r<5.2:
                    for y in range(1,5): v.put(x,y,z,furD if r>4.3 else fur)
                    if r<2.8: v.put(x,0,z,'#f0b8a6')
    # muzzle
    for x in range(cx-7,cx+8):
        for z in range(5,15):
            if ((x+.5-cx)/7.3)**2+((z+.5-9.5)/5)**2<=1:
                v.put(x,-1,z,'#f6e6c8' if z>7 else '#ead4ae')
    v.box(cx-2,-2,11,cx+1,-2,12,'#3a2a2e'); v.box(cx-1,-2,10,cx,-2,10,'#3a2a2e'); v.put(cx-1,-3,12,'#7a6470')
    for (x,z) in [(cx-3,8),(cx-2,7),(cx-1,7),(cx,7),(cx+1,7),(cx+2,8)]:
        if x not in (cx-1,cx): v.put(x,-2,z,'#5a3e38')
    v.put(cx-1,-2,7,'#5a3e38'); v.put(cx,-2,7,'#5a3e38')
    # eyes
    for s in (-1,1):
        ex=cx+s*7-(1 if s>0 else 0)
        v.box(ex,-1,17,ex+1,-1,19,'#2a1e24'); v.put(ex+(0 if s<0 else 0),-2,19,'#ffffff')
        v.box(cx+s*11-(1 if s>0 else 0),-1,11,cx+s*11+(0 if s<0 else 1)-(1 if s>0 else 0)+1,-1,12,'#f0a8a0')
    # zipper arc + pull
    for x in range(4,33):
        z=26+round(4*math.sin(math.pi*(x-4)/28))
        v.put(x,-1,z,'#e8d6b4' if x%2 else '#b89a70')
    v.box(cx,-2,29,cx,-2,31,'#d6a640'); v.put(cx,-2,28,'#f3d27a')
    # top carry handle
    for x in range(cx-5,cx+6):
        z=35+round(3*math.sin(math.pi*(x-cx+5)/10)); v.box(x,2,z,x,3,z,'#7a4e2e')
    # side pocket with honey jar (right side)
    for x in range(34,41):
        for z in range(2,15):
            for y in range(1,6): v.put(x,y,z,'#a87442' if z==14 or x==40 else '#bd8650')
    # pocket flap stitching
    for z in range(3,14,2): v.put(34,0,z,'#e8d6b4')
    jx=39; jy=-3
    for x in range(jx-4,jx+5):
        for z in range(11,24):
            r=abs(x+.5-jx)
            if z<22 and r<4.6 and not (z in (11,21) and r>3.4):
                c='#f0b440' if r<1.8 else ('#e09a2a' if r<3.4 else '#b86e18')
                if x==jx-3 and 13<z<19: c='#ffe8a0'
                for y in range(jy,jy+5): v.put(x,y,z,c)
    v.put(jx-3,jy-1,17,'#fff6c8',True); v.put(jx-3,jy-1,16,'#fff6c8',True)
    for x in range(jx-4,jx+5): v.box(x,jy,22,x,jy+4,24,'#f4e8d8' if x%2 else '#e8a0a0')
    for x in range(jx-4,jx+5): v.put(x,jy-1,22,'#c86a6a')
    v.box(jx-1,jy-1,25,jx+1,jy+2,25,'#e8a0a0'); v.put(jx,jy-1,26,'#f4e8d8')
    # label "honey" swatch
    v.box(jx-2,jy-1,14,jx+2,jy-1,18,'#f6ead0')
    for (x,z) in [(jx-1,16),(jx,16),(jx+1,16),(jx,17),(jx,15)]: v.put(x,jy-2,z,'#c47a1c')
    # honey drip running down jar
    v.box(jx+2,jy-1,19,jx+2,jy-1,21,'#ffcc50'); v.put(jx+2,jy-1,18,'#ffcc50')
    return v

# ---------------- chain helper ----------------
def chain(v,pts,col,colH,colD,step=5.0,big=3.4,small=2.2,start=0):
    # walk polyline, place alternating face/edge links
    segs=[];tot=0
    for i in range(len(pts)-1):
        p,q=pts[i],pts[i+1]; L=math.dist(p,q); segs.append((p,q,L,tot)); tot+=L
    k=start; s=0
    while s<=tot:
        for p,q,L,t0 in segs:
            if t0<=s<=t0+L+1e-6:
                f=(s-t0)/max(L,1e-6); c=[p[j]+(q[j]-p[j])*f for j in range(3)]
                tx,tz=(q[0]-p[0])/L,(q[2]-p[2])/L
                break
        face=(k%2==0)
        for a in range(0,360,12):
            t=math.radians(a); ca,sa=math.cos(t),math.sin(t)
            for rr in (0.0,-0.6):
                ax=(big+rr)*ca; bx=(small+rr)*sa
                if face: x=c[0]+ax*tx-bx*tz; z=c[2]+ax*tz+bx*tx; y=c[1]
                else: x=c[0]+ax*tx; z=c[2]+ax*tz; y=c[1]+bx
                cc=colH if sa>0.3 and face else (colD if sa<-0.4 else col)
                if not face: cc=colD if ca<0 else col
                v.put(x,y,z,cc)
        k+=1; s+=step

# ---------------- w1 rusty seal chain ----------------
RUST=['#8a4a2a','#b0683a','#6e3a22']
def link(v,x,z,horiz,face,rnd,y=0):
    """pixel-sprite chain link. face: open oval 7x5 ; edge: 7x2 bar (seen side-on)"""
    L,Wd=(7,5) if face else (7,2)
    if not horiz: L,Wd=Wd,L
    for i in range(L):
        for j in range(Wd):
            corner=(i in (0,L-1)) and (j in (0,Wd-1))
            if face and corner: continue
            inner=face and 0<i<L-1 and 0<j<Wd-1
            if inner: continue
            top=(j==Wd-1) if horiz else (i==0)
            bot=(j==0) if horiz else (i==L-1)
            c='#a8968a' if top else ('#3e3236' if bot else '#6e605c')
            if not face: c='#8a7a74' if top else '#4a3c3e'
            if rnd.random()<0.16: c=rnd.choice(RUST)
            for dy in (0,1): v.put(x+i,y+dy+(0 if face else -1),z+j,c)
def chain_h(v,x0,x1,zf,rnd,y=0):
    k=0
    for x in range(x0,x1,5):
        z=round(zf(x+3)); face=k%2==0
        link(v,x,z if face else z+2-1,True,face,rnd,y); k+=1
def chain_v(v,x,z0,z1,rnd,y=0,k=1):
    for z in range(z0,z1,-5):
        face=k%2==0
        link(v,x if face else x+1-0,z-6,False,face,rnd,y); k+=1
def w1():
    v=V(); rnd=random.Random(3)
    sag=lambda x: 30-7*math.sin(math.pi*x/50)
    chain_h(v,0,50,sag,rnd)
    # padlock seal at front-centre
    px,pz=26,round(sag(26))-1
    for a in range(0,181,15):
        t=math.radians(a); v.put(px+2.4*math.cos(t),-3,pz-1+3.4*math.sin(t),'#a8968a' if a<90 else '#6e605c')
    for x in range(px-4,px+5):
        for z in range(pz-9,pz-1):
            c='#7a6258' if x<px+1 else '#54443e'
            if z==pz-2: c='#a08a7e'
            if x==px-4: c='#8a7268'
            if (x*3+z)%7==0: c=RUST[0]
            for y in (-3,-2): v.put(x,y,z,c)
    v.box(px,-4,pz-7,px,-4,pz-4,'#ff6a3a',True); v.put(px,-4,pz-3,'#ffb08a',True)
    # paper seal talisman under the lock
    for z in range(pz-19,pz-9):
        for x in range(px-1,px+2):
            c='#ece0c4' if (x+z)%4 else '#d6c8a6'
            if x==px and z in (pz-12,pz-13,pz-15,pz-17): c='#a8281e'
            v.put(x,-3,z,c)
    v.put(px+2,-3,pz-18,'#d6c8a6'); v.put(px-2,-3,pz-19,'#d6c8a6')
    # two hanging iron shackle rings on the right hip
    for (hx,ln,R) in [(36,1,4.6),(45,3,4.2)]:
        top=round(sag(hx))
        chain_v(v,hx-1,top,top-5*ln,rnd,k=1)
        cz=top-5*ln-6-R+1
        for a in range(0,360,4):
            t=math.radians(a)
            for rr in (0,0.9):
                sn=math.sin(t)
                c='#a8968a' if sn>0.3 else ('#3e3236' if sn<-0.5 else '#6e605c')
                if math.cos(t)<-0.7: c='#8a7a74'
                if a%52==0: c=RUST[1]
                for dy in (0,1): v.put(hx+(R+rr)*math.cos(t),dy,cz+(R+rr)*math.sin(t),c)
    # loose dangling end on the left
    chain_v(v,0,round(sag(0)),round(sag(0))-16,rnd,k=1)
    return v

# ---------------- w2 soul lantern belt charm ----------------
def w2():
    v=V(); iron,ironD,ironH='#3a3a48','#24232e','#6a6a7c'
    # belt strip
    for x in range(0,37):
        z=40+round(1.5*math.sin(math.pi*x/36))
        for dz in range(0,4):
            c='#5a3a28' if dz in (1,2) else '#3e2618'
            if dz in (1,2) and x%4==0: c='#7a5236'
            for y in (0,1): v.put(x,y,z+dz,c)
    v.box(16,-1,40,21,-1,45,'#b8862e'); v.box(17,-2,41,20,-2,44,'#24232e'); v.box(18,-2,42,19,-2,43,'#d6a640')
    # hook + chain down to lantern
    chain(v,[(18,-1,40),(18,-1,33)],iron,ironH,ironD,step=3,big=1.8,small=1.1)
    # handle loop
    for a in range(0,181,10):
        t=math.radians(a); v.put(18+3*math.cos(t),0,28+2.6*math.sin(t),ironH)
    cx=18
    # cap
    v.box(cx-4,-3,26,cx+4,3,27,iron); v.box(cx-3,-2,28,cx+3,2,28,ironD); v.box(cx-4,-3,27,cx+4,-3,27,ironH)
    # body frame
    for z in range(12,26):
        for x in range(cx-4,cx+5):
            for y in range(-3,4):
                edge=(x in (cx-4,cx+4)) + (y in (-3,3))
                if edge>=2: v.put(x,y,z,iron if x==cx-4 else ironD)
                elif y==-3 and x not in (cx-4,cx+4):
                    # glass front with flame
                    dz=z-12; dx=x-cx
                    fw=3.2-dz*0.18
                    if abs(dx)<=fw and dz<12 and not (dz>8 and abs(dx)>1) and not (dz>10 and dx!=0):
                        c='#7ff6ea' if abs(dx)<=fw-1.5 else '#2ec8c0'
                        if dx==0 and 2<=dz<=6: c='#e6fffb'
                        if dz<2: c='#1a8c94'
                        v.put(x,y,z,c,True)
                    else: v.put(x,y,z,'#16343a')
    v.box(cx-4,-3,24,cx+4,-3,25,iron); v.box(cx-4,-3,12,cx+4,-3,13,iron)
    for z in range(12,26): v.put(cx-4,-3,z,ironH)
    # base
    v.box(cx-5,-4,10,cx+5,4,11,iron); v.box(cx-5,-4,11,cx+5,-4,11,ironH); v.box(cx-3,-2,9,cx+3,2,9,ironD)
    # rivets / soul mark
    for (x,z) in [(cx-4,24),(cx+4,24),(cx-4,12),(cx+4,12)]: v.put(x,-4,z,'#8a8a9e')
    # wisp motes
    for (x,y,z) in [(cx-8,-3,21),(cx+8,-3,17),(cx+7,-3,26),(cx-7,-3,14)]: v.put(x,y,z,'#9ffff2',True)
    # little tassel hanging below
    v.box(cx,-1,5,cx,-1,8,'#1a8c94'); v.put(cx-1,-1,5,'#1a8c94'); v.put(cx+1,-1,5,'#1a8c94'); v.put(cx,-1,4,'#2a6a70')
    return v

# ---------------- w3 leather quiver belt ----------------
def w3():
    v=V(); g={}
    lea,leaD,leaL='#8a5a36','#5e3a22','#b07c4c'
    # quiver: diagonal rounded box from (8,4) to (30,40)
    A=(10,0); B=(26,30); L=math.dist(A,B); d=((B[0]-A[0])/L,(B[1]-A[1])/L); n=(-d[1],d[0])
    def q(u,z):
        px,pz=u-A[0],z-A[1]; a=px*d[0]+pz*d[1]; b=px*n[0]+pz*n[1]
        w=6.2 if a>3 else 4.2+a*0.65
        if 0<=a<=L and abs(b)<=w:
            if L-3<a: return ('#3e2618' if abs(b)<w-0.8 else leaD,False)       # rim (opening)
            if abs(a-(L-6))<1.2 or abs(a-8)<1.2: return ('#d6a640' if abs(b)<0.8 else leaD,False)
            if abs(b)>w-1.1: return (leaD,False)
            c=lea if b<1.5 else leaL
            if b<-2.5: c='#734a2c'
            if int(a)%4==0 and abs(b-2.6)<0.5: c='#e8d6b4'      # stitching
            return (c,False)
    raster(g,(0,-4,42,48),q)
    plate(v,g,th=3,y0=1)
    # arrows sticking out of the top
    top=(A[0]+d[0]*(L-1),A[1]+d[1]*(L-1))
    fl=[('#f6ecdd','#d8c8b0'),('#c84a3a','#8e2e26'),('#f6ecdd','#d8c8b0'),('#5aa8a0','#3a7a76')]
    for i,off in enumerate((-3.8,-1.3,1.3,3.8)):
        ang=math.atan2(d[1],d[0])+(i-1.5)*0.16
        dd=(math.cos(ang),math.sin(ang)); base=(top[0]+n[0]*off,top[1]+n[1]*off)
        ln=15+(i%2)*4
        tip=(base[0]+dd[0]*ln,base[1]+dd[1]*ln)
        for (u,z) in segpts(base,tip): v.put(u,0,z,'#d8b884'); v.put(u+1,1,z,'#a8865a')
        fa,fb=fl[i]
        for j in range(ln-6,ln+1):
            p=(base[0]+dd[0]*j,base[1]+dd[1]*j)
            for s in (-1,1):
                w=2 if j<ln-1 else 1
                if j==ln-6: w=1
                for k in range(1,w+1): v.put(p[0]+(-dd[1])*k*s,-1,p[1]+dd[0]*k*s,fa if s>0 else fb)
        v.put(tip[0],-1,tip[1],fa)
    # belt (horizontal, slightly curved) passing in front of the quiver bottom
    for x in range(-4,46):
        z=8+round(2*math.sin(math.pi*(x+4)/50))
        for dz in range(0,4):
            c=leaD if dz in (0,3) else lea
            if dz in (1,2) and x%5==0: c='#a87448'
            for y in (-1,0): v.put(x,y,z+dz,c)
    # buckle
    bx=12
    for x in range(bx-2,bx+3):
        for z in range(8,14):
            if x in (bx-2,bx+2) or z in (8,13): v.put(x,-2,z,'#d6a640' if z>10 else '#a8761e')
    v.box(bx,-2,9,bx,-2,12,'#e8c060')
    # diagonal strap crossing to quiver top
    for (u,z) in segpts((1,12),(16,26)):
        for w in (0,1,2): v.put(u+w,-1,z,leaD if w==2 else lea)
    # dagger sheath on right hip
    sx=36
    for z in range(-12,9):
        w=2 if z>-6 else (1 if z>-10 else 0)
        for x in range(sx-w,sx+w+1):
            c='#3a2a2e' if abs(x-sx)<w else '#241a1e'
            if z in (0,-6): c='#c0b8c8'
            for y in (-2,-1): v.put(x,y,z,c)
    v.put(sx,-3,-12,'#c0b8c8')
    v.box(sx-3,-3,9,sx+3,-3,10,'#a8761e'); v.box(sx-3,-3,10,sx+3,-3,10,'#d6a640')
    for z in range(11,17): v.put(sx,-3,z,'#3a2418' if z%2 else '#6a4628'); v.put(sx+1,-3,z,'#2a1810')
    v.box(sx,-3,17,sx+1,-3,18,'#d6a640'); v.put(sx,-4,18,'#e85a4a',True)
    return v

# ---------------- w5 black cat tail ----------------
def w5():
    v=V()
    # centreline: base low-left, sweeps right and up, tip curls back
    P=[(0,0),(7,4),(11,13),(10,23),(7,32),(9,41),(15,46),(21,45),(22,40),(19,38)]
    def bez(pts,t):
        while len(pts)>1: pts=[(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for a,b in zip(pts,pts[1:])]
        return pts[0]
    # Catmull-Rom through points
    cl=[]
    for i in range(len(P)-1):
        p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,len(P)-1)]
        for k in range(12):
            t=k/12;t2=t*t;t3=t2*t
            cl.append(tuple(0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in range(2)))
    cl.append(P[-1])
    N=len(cl)
    for i,(u,z) in enumerate(cl):
        t=i/(N-1); r=3.3-1.3*t
        if t>0.95: r=2.0-(t-0.95)*10
        for du in range(-4,5):
            for dz in range(-4,5):
                for dy in range(-4,5):
                    if du*du+dz*dz+dy*dy<=r*r:
                        lit=(-du+dz-dy)/max(r,1)
                        c='#6a5c88' if lit>1.1 else ('#41375a' if lit>0.1 else ('#2c2440' if lit>-0.9 else '#1c1726'))
                        if t>0.94 and lit>0.5: c='#6a5a86'
                        v.put(u+du,dy,z+dz,c)
    # lavender ribbon bow + small gold bell near base
    bx,bz=map(round,cl[9])
    for (du,dz) in [(-3,1),(-2,1),(-3,0),(-2,0),(-1,0),(-3,-1),(-2,-1),(1,0),(2,1),(3,1),(2,0),(3,0),(2,-1),(3,-1)]:
        v.put(bx+du,-4,bz+dz,'#c9a8e8' if dz>=0 else '#a888cc')
    v.put(bx,-4,bz,'#e0c8f6'); v.put(bx-1,-4,bz-2,'#a888cc'); v.put(bx+1,-4,bz-2,'#a888cc')
    v.box(bx-1,-5,bz-5,bx+1,-5,bz-3,'#e0b84a'); v.put(bx-1,-5,bz-3,'#f6dc8a'); v.put(bx,-5,bz-5,'#8a6420')
    return v

# ---------------- w6 pixel balloon on string ----------------
def w6():
    v=V(); cx,cz,R=14,46,10.5
    for x in range(cx-12,cx+13):
        for y in range(-11,12):
            for z in range(cz-14,cz+13):
                dz=(z+.5-cz); k=1.12 if dz<0 else 1.0
                if (x+.5-cx)**2+y**2+(dz*k)**2*0.82<=R*R:
                    lit=(-(x-cx)+(z-cz)*0.8-y)/R
                    c='#ffc2b6' if lit>0.7 else ('#f6a6a0' if lit>-0.1 else ('#e08890' if lit>-0.8 else '#c47088'))
                    v.put(x,y,z,c)
    # shine
    for (dx,dz) in [(-5,5),(-6,4),(-5,4),(-6,3),(-4,6),(-6,1)]: v.put(cx+dx,-11,cz+dz,'#fff4ec')
    v.put(cx-3,-11,cz+7,'#fff4ec')
    # little heart print (dye-able base keeps the cream heart)
    for (dx,dz) in [(2,0),(3,0),(5,0),(6,0),(1,-1),(2,-1),(3,-1),(4,-1),(5,-1),(6,-1),(7,-1),(2,-2),(3,-2),(4,-2),(5,-2),(6,-2),(3,-3),(4,-3),(5,-3),(4,-4)]:
        v.put(cx-1+dx,-12,cz-1+dz,'#fff0e4' if dz>-2 else '#fbe2d4')
    # knot
    kz=cz-14
    v.box(cx-1,-1,kz,cx+1,1,kz+1,'#e08890'); v.box(cx-2,-1,kz-1,cx+2,1,kz-1,'#c47088'); v.put(cx,0,kz-2,'#c47088')
    # wavy string down to belt loop
    prev=None
    for z in range(kz-3,4,-1):
        x=cx+round(2.2*math.sin((kz-z)*0.32))
        v.put(x,0,z,'#f6ecdd' if z%3 else '#d8c8b0')
        if prev is not None and abs(prev-x)>0: v.put(prev,0,z,'#f6ecdd')
        prev=x
    # small bow on the belt + belt piece
    for x in range(cx-9,cx+10):
        for dz in range(0,4):
            for y in (0,1): v.put(x,y,dz,'#b8a0d8' if dz in (1,2) else '#9a82c0')
    sx=cx+round(2.2*math.sin((kz-4)*0.32))
    for (du,dz) in [(-3,5),(-2,5),(-3,4),(-2,4),(-1,4),(-3,3),(-2,3),(1,4),(2,5),(3,5),(2,4),(3,4),(2,3),(3,3),(0,4)]:
        v.put(sx+du,-1,dz,'#bfeadc' if dz>=4 else '#94cdbd')
    v.put(sx-1,-1,2,'#94cdbd'); v.put(sx+1,-1,1,'#94cdbd')
    return v

MODELS={'b2':(b2,'front'),'b3':(b3,'front'),'b6':(b6,'front'),'w1':(w1,'front'),
        'w2':(w2,'front'),'w3':(w3,'front'),'w5':(w5,'front'),'w6':(w6,'front')}
NAMES={'b2':'등에 멘 쌍곡검','b3':'폭풍수호자 낡은 망토','b6':'꿀단지 곰돌이 배낭','w1':'녹슨 봉인의 사슬',
       'w2':'영혼 등불 허리장식','w3':'가죽 화살통 벨트','w5':'까만 고양이 꼬리','w6':'끈 묶은 픽셀 풍선'}

def cell(im,Wc=360,Hc=360):
    s=min((Wc-20)/im.width,(Hc-20)/im.height,1.0)
    if s<1: im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),Image.NEAREST)
    c=Image.new('RGBA',(Wc,Hc),(0,0,0,0)); c.paste(im,((Wc-im.width)//2,(Hc-im.height)//2),im); return c

if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); cells=[]
    for k,(f,mode) in MODELS.items():
        v=f(); im=v.render_front(scale=2) if mode=='front' else v.render(scale=2)
        c=cell(im); c.save(os.path.join(OUT,f'{k}.png')); cells.append(c)
    sh=Image.new('RGBA',(360*4,360*2),(28,30,42,255))
    for i,c in enumerate(cells): sh.paste(c,((i%4)*360,(i//4)*360),c)
    sh.save(os.path.join(OUT,'sheet_backwaist.png'))
    print('ok')
