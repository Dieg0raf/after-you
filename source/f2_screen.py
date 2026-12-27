from PIL import Image,ImageDraw,ImageFont,ImageFilter
import numpy as np,random,os
os.makedirs('seq/ask',exist_ok=True); r=random.Random(4); T="what happens to us?"; st=[20]; 
for c in T[1:]: st.append(st[-1]+r.choice((3,3,4,5))+(5 if c==' ' else 0))
f=ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',74)
for i in range(1,157):
    k=sum(i>=s for s in st); im=Image.new('L',(1200,860),0); d=ImageDraw.Draw(im); d.text((90,360),'> '+T[:k],font=f,fill=255); w=d.textlength('> '+T[:k],font=f)
    if (i//11)%2==0 or k<len(T) and i>=20: d.rectangle((90+w+8,366,90+w+48,446),fill=255)
    a=np.asarray(im,np.float32)/255; g=np.asarray(im.filter(ImageFilter.GaussianBlur(9)),np.float32)/255; y=(np.arange(860)%4<2)[:,None]*.16+.84; v=(a*.9+g*.45)*y
    c=np.stack([v*1.0+.020,v*.80+.026,v*.52+.036],-1); Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8)).save(f'seq/ask/f_{i:04d}.png',compress_level=1)
print('typed until',st[-1],[s for s in st])
