import sys,os
from PIL import Image
src,out,scale=sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 8
fs=sorted(f for f in os.listdir(src) if f.endswith('.png') and not f.startswith('_'))
cols=4;pad=12
bgc=[(48,52,60),(140,140,140)]
cw=32*scale
rows=(len(fs)+cols-1)//cols
sh=Image.new('RGBA',(cols*(cw+pad)+pad,rows*(cw+pad)+pad),(30,32,38,255))
for i,f in enumerate(fs):
  im=Image.open(os.path.join(src,f)).convert('RGBA').resize((cw,cw),0)
  x=pad+(i%cols)*(cw+pad);y=pad+(i//cols)*(cw+pad)
  bg=Image.new('RGBA',(cw,cw),(139,139,139,255)) if (i//cols+i)%2 else Image.new('RGBA',(cw,cw),(198,198,198,255))
  bg.alpha_composite(im);sh.paste(bg,(x,y))
sh.save(out)
