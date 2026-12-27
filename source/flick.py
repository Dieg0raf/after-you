# temporal check: frame-to-frame mean change and local shimmer, flags bad/missing frames
import cv2,numpy as np,sys,os
for s in sys.argv[1:]:
    fs=sorted(os.listdir(f'frames/{s}')); p=None; m=[];d=[];bad=[]
    for f in fs:
        i=cv2.imread(f'frames/{s}/{f}',-1)
        if i is None or i.shape!=(604,1440,3): bad.append(f); continue
        i=cv2.resize(i,(360,151),interpolation=cv2.INTER_AREA).astype(np.float32)/65535; m.append(i.mean()); 
        if p is not None: d.append(np.abs(i-p).mean())
        p=i
    m=np.array(m); print(s,len(fs),'bad',bad,'mean',m.min().round(4),m.max().round(4),'diff med',np.median(d).round(5),'max',max(d).round(4),'at',int(np.argmax(d))+2)
