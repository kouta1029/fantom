import sys,numpy as np,cv2,OpenEXR
from film import film
r=[]
for n in sys.argv[1:]:
    e=OpenEXR.File(f'o/{n}.exr'); d={k:q.pixels for p in e.parts for k,q in p.channels.items()}; I=[v for k,v in d.items() if v.ndim==3][0][...,:3].astype(np.float32); r.append(cv2.resize(film(I),(960,540)))
if len(r)%2 and len(r)>1: r.append(r[0]*0)
a=np.vstack([np.hstack(r[i:i+2]) for i in range(0,len(r),2)]) if len(r)>1 else r[0]
cv2.imwrite('o/s.jpg',a[...,::-1],[1,88])
