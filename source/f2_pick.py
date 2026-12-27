import sys,cv2,numpy as np,f2_edit as E
from concurrent.futures import ThreadPoolExecutor
E.DRAFT=True
with ThreadPoolExecutor(6) as ex: o=[cv2.resize(x,(1000,419),interpolation=cv2.INTER_AREA) for x in ex.map(E.frame,[int(a) for a in sys.argv[1:]])]
if len(o)%2: o.append(o[0]*0)
cv2.imwrite('sheet.jpg',np.vstack([np.hstack(o[i:i+2]) for i in range(0,len(o),2)]),[1,92])
