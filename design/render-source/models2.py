import math
from eng import V
from wings import pip, segpts
def plate(v,g,th=1,y0=0):
    for (u,z),(c,e) in g.items():
        for dy in range(th+1): v.put(u,y0+dy,z,c,e)
def crown():
    v=V(); R=12
    for a in range(0,360,3):
        t=math.radians(a); x=14+R*math.cos(t); y=14+R*math.sin(t)
        for z in range(0,6):
            c='#d6a640' if z in (0,5) else ('#2a2333' if z%2 else '#352c40')
            v.put(x,y,z,c)
    # spikes: front (y large -> front? in front view, -y is front) so front = angle 270
    for a in range(0,360,30):
        t=math.radians(a); x=14+R*math.cos(t); y=14+R*math.sin(t)
        front = math.sin(t)<-0.5
        h=14 if a==270 else (10 if front else 8)
        for z in range(6,6+h):
            k=(z-6)/h; w=1 if k<0.6 else 0
            for dx in range(-w,w+1): v.put(x+dx,y,z,'#1c1726' if k<0.85 else '#5a4a70')
        v.put(x,y,6+h,'#d6a640')
    for a in (240,300,210,330):
        t=math.radians(a); v.box(int(14+R*math.cos(t)),int(14+R*math.sin(t))-1,2,int(14+R*math.cos(t)),int(14+R*math.sin(t))-1,3,'#ff7a2e',True)
    t=math.radians(270); v.box(13,1,1,15,1,4,'#ff5a1a',True)
    for (x,y,z) in [(4,10,26),(22,8,28),(9,4,31),(19,16,24),(14,6,34)]:
        v.box(x,y,z,x,y,z+2,'#e8b84a'); v.put(x,y,z+3,'#fff0b0')
    for (x,y,z) in [(7,2,22),(21,3,20),(12,0,27)]: v.put(x,y,z,'#ff9a3c',True)
    return v
def halo():
    g={}; cx,cz=22,22
    for u in range(0,45):
        for z in range(0,45):
            r=math.hypot(u-cx,z-cz); a=math.degrees(math.atan2(z-cz,u-cx))%360
            if 15<=r<=21:
                c='#0e3438' if r<17 else ('#14474c' if r<20 else '#082226')
                if r>=20.2 and int(a)%30<5: c='#3ef0e0'
                g[(u,z)]=(c, c=='#3ef0e0')
            elif r<14.5:
                # eclipse: dark disk with crescent rim light
                off=math.hypot(u-(cx-3),z-(cz+2))
                if r>13.2 and off>13.5: g[(u,z)]=('#c9fff5',True)
                else: g[(u,z)]=('#120c1e',False) if r>12 else None
    g={k:v for k,v in g.items() if v}
    v=V(); plate(v,{k:x for k,x in g.items() if x[0]!='#120c1e'},th=2)
    for k,x in g.items():
        if x[0]=='#120c1e': v.put(k[0],3,k[1],x[0])
    # sculk tendrils
    for a in (35,145,215,325):
        t=math.radians(a); 
        for i in range(6): v.put(cx+(22+i)*math.cos(t),1,cz+(22+i)*math.sin(t)+(i%2),'#0b2b30')
        v.put(cx+28*math.cos(t),1,cz+28*math.sin(t),'#3ef0e0',True)
    return v
def catears():
    g={}
    for side in (-1,1):
        bx=20+side*11
        tri=[(bx-8,0),(bx+8,0),(bx+side*2,20)]
        inner=[(bx-4,2),(bx+4,2),(bx+side*1.5,14)]
        for u in range(0,42):
            for z in range(0,22):
                if pip(tri,u+.5,z+.5):
                    c='#f6ecdd'
                    if pip(inner,u+.5,z+.5): c='#f7b6c8'
                    elif z>15: c='#e9d6f0'
                    g[(u,z)]=(c,False)
        # fluffy tufts
        for (du,dz) in [(-1,3),(0,4),(1,3)]: g[(bx+du,dz)]=('#ffffff',False)
    v=V(); plate(v,g,th=3)
    # band
    for u in range(4,37): v.box(u,0,-2,u,4,-1,'#c9b8e8')
    # crescent clip
    for (u,z) in [(30,4),(31,5),(32,6),(32,7),(31,8),(30,9)]: v.put(u,-1,z,'#ffe28a',True)
    v.put(29,-1,6,'#fff6c8',True)
    return v
def scythe():
    g={}
    for (u,z) in segpts((20,0),(26,40)):
        for w in (0,1): g[(u+w,z)]=('#2b2433',False)
    for z in (8,18,28): 
        for w in (-1,0,1,2): g[(round(20+z*6/40)+w,z)]=('#d6a640',False)
    outer=lambda u: 40+9*math.sin(math.pi*(u+2)/36)
    for u in range(-6,27):
        f=(26-u)/32
        o=outer(u); inn=o-max(1,14*math.sin(math.pi*min(1,f*1.1))**0.9)
        if u<0: o-=(0-u)*1.6; inn=o-1
        for z in range(int(inn),int(o)+1):
            c='#7b56c8'
            if z<=inn+1: c='#e2d0ff'
            elif z>=o-1: c='#3a2462'
            elif (u+z)%9==0: c='#5c3c9c'
            g[(u+6,z)]=(c, z<=inn+1 and u%3==0)
    v=V(); plate(v,g,th=2)
    v.box(30,-1,38,33,3,41,'#c070ff',True); v.put(31,-1,40,'#ffffff',True)
    for (u,z) in [(8,52),(14,54),(3,47)]: v.put(u,-1,z,'#b98aff',True)
    return v
def lavasword():
    g={}
    for z in range(0,10):
        for u in range(9,13): g[(u,z)]=('#3a2a22' if z%3 else '#5a4232',False)
    for u in range(10,12): g[(u,-1)]=('#d6a640',False); g[(u,-2)]=('#d6a640',False)
    for u in range(2,21):
        for z in (10,11,12): g[(u,z)]=('#1c1820' if 3<u<19 else '#d6a640',False)
    for u in (2,3,18,19): g[(u,13)]=('#1c1820',False); g[(u,14)]=('#1c1820',False)
    g[(10,11)]=('#ff5a1a',True); g[(11,11)]=('#ffb03a',True)
    for z in range(13,50):
        w=4 if z<42 else max(0,4-(z-42)//2)
        for u in range(11-w,11+w):
            c='#2a2530'
            if u==11-w: c='#6b6470'
            if u==11+w-1: c='#1a161e'
            g[(u,z)]=(c,False)
    x=10
    for z in range(15,42):
        x+= 1 if z%5==0 else (-1 if z%4==0 else 0); x=max(8,min(13,x))
        g[(x,z)]=('#ff6a14',True)
        if z%3==0: g[(x+1,z)]=('#ffb03a',True)
        if z%7==2: g[(x-1,z)]=('#ff6a14',True); g[(x-2,z+1)]=('#ff6a14',True)
    v=V(); plate(v,g,th=2)
    for (u,z) in [(5,30),(17,36),(15,22)]: v.put(u,-1,z,'#ffa040',True)
    return v
def candy():
    g={}
    for z in range(0,10):
        for u in range(9,13): g[(u,z)]=('#f3e6cc' if z%2 else '#e8d6b4',False)
    for u in range(5,17):
        for z in (10,11): g[(u,z)]=('#ff9ab8',False)
    for z in range(12,44):
        for u in range(6,16):
            c='#e8b878'
            sp=((u-6)+(z%10))%10
            if sp<3: c='#fff6ec'
            if u in (6,15): c='#d99a5a'
            g[(u,z)]=(c,False)
    for u in range(5,17):
        for z in (44,45,46): g[(u,z)]=('#fffaf2',False)
    for (u,z) in [(6,47),(9,47),(12,47),(15,47),(8,48),(13,48)]: g[(u,z)]=('#fffaf2',False)
    v=V(); plate(v,g,th=3)
    for (u,z) in [(7,48),(11,49),(14,48)]:
        v.box(u,0,z,u+1,2,z+1,'#ff4060'); v.put(u,1,z+2,'#4caf50'); v.put(u+1,1,z+2,'#4caf50')
    for (u,z) in [(8,20),(13,30),(9,38)]: v.box(u,-1,z,u+1,-1,z+1,'#ff4060')
    return v
def foxtail():
    g={}
    for i in range(60):
        t=i/59; cu=6+18*math.sin(t*math.pi*0.9)+t*8; cz=2+t*44
        r=2+5.5*math.sin(t*math.pi*0.92)
        for du in range(-8,9):
            for dz in range(-8,9):
                if du*du+dz*dz<=r*r:
                    c='#f6ead6' if t<0.5 else ('#ffb060' if t<0.72 else '#ff7a2a')
                    if t>0.88: c='#fff2dc'
                    if du<-r*0.5 and t<0.85: c='#e6d4b8' if t<0.5 else '#e8803a'
                    g[(round(cu+du),round(cz+dz))]=(c,False)
    v=V(); plate(v,g,th=4)
    for (u,z) in [(24,48),(28,44),(20,52)]: v.put(u,-1,z,'#ffc070',True)
    return v
def monocle():
    g={}; cx,cz=14,20
    for u in range(0,30):
        for z in range(4,36):
            r=math.hypot(u-cx,z-cz)
            if 10<=r<12: g[(u,z)]=('#e0b04a' if r<11 else '#a87a22',False)
    v=V(); plate(v,g,th=1)
    for u in range(0,30):
        for z in range(4,36):
            r=math.hypot(u-cx,z-cz)
            if r<10:
                c='#d8ecf8' if (u-z)%9 else '#ffffff'
                v.put(u,1,z,c)
    for (u,z) in segpts((25,14),(30,4))+segpts((30,4),(31,-10)): v.put(u,0,z,'#c99a3a')
    for (u,z) in [(6,27),(5,26),(7,26),(6,25),(6,28)]: v.put(u,0,z,'#fff2a8',True)
    return v
def thunder():
    v=V()
    for a in range(0,360,2):
        t=math.radians(a)
        for r in (13,14): v.put(14+r*math.cos(t),14+r*math.sin(t),0,'#c07a3e')
        v.put(14+9*math.cos(t),14+9*math.sin(t),0,'#8a5228')
    for k in range(6):
        t=math.radians(k*60); t2=math.radians(k*60+120)
        v.line((14+13*math.cos(t),14+13*math.sin(t),0),(14+13*math.cos(t2),14+13*math.sin(t2),0),'#d99a5a')
    for k in range(12):
        t=math.radians(k*30); v.put(14+11*math.cos(t),14+11*math.sin(t),1,'#7fe0ff',True)
    import random; r=random.Random(5)
    for (sx,sy,h) in [(3,14,16),(22,4,20),(20,24,13),(8,4,10)]:
        x,y=sx,sy
        for z in range(2,2+h):
            if r.random()<0.35: x+=r.choice((-1,1))
            v.put(x,y,z,'#e8fbff',True)
            if z%5==0: v.put(x+1,y,z,'#9fe8ff',True)
    for (x,y,z) in [(14,14,24),(6,20,20),(24,12,26)]: v.put(x,y,z,'#ffffff',True)
    return v
def sakura():
    v=V()
    import random; r=random.Random(4)
    def flower(x,y,z,c):
        for (dx,dz) in [(0,1),(1,0),(0,-1),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)]:
            pass
        for (dx,dz) in [(0,2),(2,0),(0,-2),(-2,0)]:
            v.box(x+dx-(dx>0),y,z+dz-(dz>0),x+dx+(dx<0)*0,y,z+dz,c)
        for (dx,dz) in [(0,1),(1,0),(0,-1),(-1,0)]: v.put(x+dx,y,z+dz,c)
        v.put(x,y,z,'#ffe28a')
    for k in range(9):
        a=k*40+r.randint(-10,10); t=math.radians(a); rad=12+r.randint(-1,2)
        x=14+rad*math.cos(t); y=14+rad*math.sin(t); z=3+k*3
        flower(round(x),round(y),round(z),['#ffc3d6','#ffd9e6','#ffaecb'][k%3])
    for k in range(10):
        t=math.radians(k*36+15); v.put(14+10*math.cos(t),14+10*math.sin(t),r.randint(2,30),'#ffd0de')
    for a in range(0,360,6):
        t=math.radians(a); v.put(14+14*math.cos(t),14+14*math.sin(t),0,'#ffc8da')
    return v
FRONT={'crown':crown,'halo':halo,'catears':catears,'scythe':scythe,'lavasword':lavasword,'candy':candy,'foxtail':foxtail,'monocle':monocle}
ISO={'thunder':thunder,'sakura':sakura}
def scythe():
    g={}
    for (u,z) in segpts((30,0),(36,44)):
        for w in (0,1): g[(u+w,z)]=('#2b2433',False)
    for z in (8,18,28):
        for w in (-1,0,1,2): g[(round(30+z*6/44)+w,z)]=('#d6a640',False)
    A=(22,30,22); B=(26,25,21)
    for u in range(-4,38):
        for z in range(10,60):
            inA=math.hypot(u-A[0],z-A[1])<A[2]; inB=math.hypot(u-B[0],z-B[1])<B[2]
            if inA and not inB and u<36 and z>18:
                dB=math.hypot(u-B[0],z-B[1])-B[2]; dA=A[2]-math.hypot(u-A[0],z-A[1])
                c='#7b56c8'
                if dB<1.3: c='#e6d6ff'
                elif dA<1.3: c='#34205a'
                elif (u*3+z)%11==0: c='#5c3c9c'
                g[(u,z)]=(c, dB<1.3 and u%3==0)
    v=V(); plate(v,g,th=2)
    v.box(34,-1,42,37,3,46,'#c070ff',True); v.put(35,-1,44,'#ffffff',True)
    for (u,z) in [(2,52),(10,56),(-2,40)]: v.put(u,-1,z,'#b98aff',True)
    return v
def foxtail():
    import random; r=random.Random(7)
    g={}
    for i in range(60):
        t=i/59; cu=6+18*math.sin(t*math.pi*0.9)+t*8; cz=2+t*44
        rr=2+5.5*math.sin(t*math.pi*0.92)
        for du in range(-9,10):
            for dz in range(-9,10):
                d=math.hypot(du,dz)
                if d<=rr+ (r.random()*1.6-0.4 if d>rr-1 else 0):
                    c='#f6ead6' if t<0.5 else ('#ffb060' if t<0.72 else '#ff7a2a')
                    if t>0.88: c='#fff2dc'
                    if du<-rr*0.45 and t<0.86: c='#e2cdb0' if t<0.5 else '#e0702e'
                    if (du+dz+i)%7==0 and t<0.86: c='#fffaf0' if t<0.5 else '#ffc888'
                    g[(round(cu+du),round(cz+dz))]=(c,False)
    v=V(); plate(v,g,th=4)
    return v
FRONT.update({'scythe':scythe,'foxtail':foxtail})
