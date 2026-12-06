import models2, wings
from PIL import Image
out={}
for k,f in models2.FRONT.items(): out[k]=f().render_front(scale=2)
for k,f in models2.ISO.items(): out[k]=f().render(scale=2)
for k in ['dragonwings','butterfly','angelwings']: out[k]=getattr(wings,k)().render_front(scale=2)
order=['crown','halo','catears','dragonwings','butterfly','angelwings','scythe','lavasword','candy','foxtail','monocle','thunder','sakura']
cells=[]
for k in order:
    im=out[k]; big=k in('dragonwings','butterfly','angelwings')
    Wc,Hc=(640,520) if big else (360,360)
    s=min((Wc-20)/im.width,(Hc-20)/im.height,1.0)
    im2=im.resize((int(im.width*s),int(im.height*s)),Image.NEAREST) if s<1 else im
    c=Image.new('RGBA',(Wc,Hc),(0,0,0,0)); c.paste(im2,((Wc-im2.width)//2,(Hc-im2.height)//2),im2); c.save(f'v2_{k}.png'); cells.append(c)
sh=Image.new("RGBA",(1920,360*2+520),(28,30,42,255))
x=0
for c in cells[3:6]: sh.paste(c,(x,0),c); x+=640
small=[cells[i] for i in (0,1,2,6,7,8,9,10,11,12)]
for i,c in enumerate(small): sh.paste(c,((i%5)*360,520+(i//5)*360),c)
sh.save('sheet2.png')
