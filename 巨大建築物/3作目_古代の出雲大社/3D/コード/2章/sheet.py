import sys,cv2,numpy as np
from plan import *; import comp2
r=[]
for a in sys.argv[1:]: k,u=a.split(':'); r.append(cv2.resize(comp2.frame(min(CUT[k][0]+round(float(u)*24),CUT[k][1]-1)),(960,540),interpolation=cv2.INTER_AREA))
if len(r)%2: r.append(r[0]*0)
cv2.imwrite('o/t.jpg',np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)])[...,::-1],[1,88])
