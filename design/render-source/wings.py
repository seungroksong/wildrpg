import math
from eng import V
def lerp(a,b,t): return a+(b-a)*t
def emit(v,grid,cx=48,sweep=0.22,th=1,mirror=True):
    for (u,z),(c,e) in grid.items():
        for s in ((-1,1) if mirror else (1,)):
            x=cx+s*u; y=int(u*sweep)
            for dy in range(th+1): v.put(x,y+dy,z,c,e)
def pip(pts,x,y):
    c=False;n=len(pts)
    for i in range(n):
        (x1,y1),(x2,y2)=pts[i],pts[(i+1)%n]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def segpts(p,q):
    n=int(max(abs(q[0]-p[0]),abs(q[1]-p[1])))*2+1
    return [(round(lerp(p[0],q[0],i/n)),round(lerp(p[1],q[1],i/n))) for i in range(n+1)]
def dragonwings():
    g={}
    sh=(2,18); el=(12,34); wr=(24,46)
    tips=[(58,48),(54,26),(44,8),(30,-2),(15,2)]
    poly=[sh,el,wr]+tips+[(3,6)]
    for u in range(0,60):
        for z in range(-4,50):
            if not pip(poly,u+.5,z+.5): continue
            cut=False
            seq=tips+[(3,6)]
            for i in range(len(seq)-1):
                a,b=seq[i],seq[i+1]; m=((a[0]+b[0])/2,(a[1]+b[1])/2)
                L=math.hypot(b[0]-a[0],b[1]-a[1]); nx,nz=m[0]-wr[0],m[1]-wr[1]; nl=math.hypot(nx,nz)
                c=(m[0]+nx/nl*L*0.32,m[1]+nz/nl*L*0.32)
                if math.hypot(u-c[0],z-c[1])<L*0.52: cut=True
            if cut: continue
            d=math.hypot(u-wr[0],z-wr[1])/44
            col='#3a0e14' if d<0.2 else '#521218' if d<0.45 else '#6e1a1a' if d<0.75 else '#8e2a1e'
            g[(u,z)]=(col,False)
    # veins (emissive lava) between fingers
    for i in range(len(tips)-1):
        a,b=tips[i],tips[i+1]; m=((a[0]*.5+b[0]*.5),(a[1]*.5+b[1]*.5))
        for (u,z) in segpts(wr,(lerp(wr[0],m[0],.75),lerp(wr[1],m[1],.75))):
            if (u,z) in g and (u+z)%3: g[(u,z)]=('#ff6a14',True)
    bone='#24181c'
    for p,q in [(sh,el),(el,wr)]:
        for (u,z) in segpts(p,q): g[(u,z)]=(bone,False); g[(u,z+1)]=(bone,False)
    for t in tips:
        for (u,z) in segpts(wr,t): g[(u,z)]=(bone,False)
        g[t]=('#e8dcc4',False)
    for (u,z) in [(wr[0],wr[1]+1),(wr[0]+1,wr[1]+2),(wr[0]+2,wr[1]+2)]: g[(u,z)]=('#e8dcc4',False)
    v=V(); emit(v,g,sweep=0)
    v.box(45,-2,12,51,0,22,'#24181c'); v.box(47,-3,15,49,-3,19,'#ff7a2a',True)
    return v
def butterfly():
    g={}
    # forewing: pointed outward-up; hindwing: rounded lobe with tail
    fore=[(1,18),(10,34),(26,44),(38,42),(40,34),(30,22),(14,16),(2,12)]
    hind=[(1,12),(16,14),(26,8),(28,-2),(20,-12),(14,-16),(10,-24),(7,-16),(2,-6)]
    def edge(poly,u,z):
        return any(not pip(poly,u+dx+.5,z+dz+.5) for dx,dz in ((2,0),(-2,0),(0,2),(0,-2)))
    for poly,top in ((fore,True),(hind,False)):
        for u in range(0,42):
            for z in range(-26,46):
                if not pip(poly,u+.5,z+.5): continue
                if edge(poly,u,z):
                    c='#2e2440'
                    if (u*7+z*3)%9==0: c='#fff4e6'
                else:
                    if top:
                        t=(u+z)/80; c='#ffb3d1' if t<0.35 else '#ffd0e4' if t<0.6 else '#ffe9c8'
                        if (u%9==4 and z>18) or abs((z-16)-(u*0.6))<0.6: c='#5a4478'
                    else:
                        c='#bfe6f5' if z>0 else '#c9d6ff'
                        if u%8==3: c='#5a4478'
                        if (u-14)**2+(z-2)**2<9: c='#ff9ec8'
                g[(u,z)]=(c,False)
    g[(30,36)]=('#fff7b0',True); g[(12,-4)]=('#fff7b0',True)
    v=V(); emit(v,g,sweep=0)
    v.box(46,-1,-12,49,1,26,'#3a2c45'); v.box(46,-1,27,49,1,30,'#3a2c45')
    for s in (-1,1):
        v.line((47.5+s*1.5,0,31),(47.5+s*8,2,42),'#3a2c45'); v.put(47.5+s*8,2,43,'#ffd6f0',True)
    return v
def angelwings():
    g={}
    top=lambda u: 22+34*math.sin(math.pi*u/76)
    def feather(u0,z0,ln,ang,wid,cA,cB,cE):
        for j in range(int(ln)):
            for w in range(wid):
                if j>=ln-2 and (w==0 or w==wid-1): continue
                u=round(u0+w+ang*j); z=round(z0-j)
                c=cA if j<ln*0.55 else cB
                if w==wid-1: c=cE
                g[(u,z)]=(c,False)
    # secondaries (inner)
    for i in range(9):
        u=2+i*2.6; feather(u,top(u)-3,18+i*1.3+(i%2)*2,0.04,3,'#ffffff','#e6eeff','#b9c9ea')
    # primaries (outer, long, fanned)
    for k in range(6):
        u=24+k*3.6; feather(u,top(u)-3,32+k*1.5-(k>3)*(k-3)*5,0.12+k*0.07,3,'#ffffff','#dde8ff','#9fb4e0')
    # coverts
    for row,(col,dep,edge) in enumerate([('#ffeef5',8,'#efc3d6'),('#fff7fa',5,'#f3d2e0')]):
        for i in range(15):
            u0=1+i*2.7; zt=top(u0)-row*5
            for j in range(dep+(i%2)):
                if j>=dep+(i%2)-1 and i%2: pass
                for w in (0,1,2):
                    if j==dep+(i%2)-1 and w==2: continue
                    g[(round(u0+w),round(zt-j))]=(col if w<2 else edge,False)
    for u in range(0,44):
        for dz in (0,1,2): g[(u,round(top(u))+dz)]=('#ffffff' if dz else '#fde6ef',False)
    v=V(); emit(v,g,sweep=0,th=2)
    v.box(45,-1,18,51,1,28,'#ffd6e6'); v.box(47,-2,22,49,-2,24,'#ffe9a8',True)
    return v
