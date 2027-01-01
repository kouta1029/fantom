import sys,cv2,numpy as np,comp2
from plan import *
r=[cv2.resize(comp2.frame(int(a)),(960,540),interpolation=cv2.INTER_AREA) for a in sys.argv[1:]]
if len(r)%2: r.append(r[0]*0)
cv2.imwrite('o/t.jpg',np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)])[...,::-1],[1,88])
