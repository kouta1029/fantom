import sys,cv2,numpy as np,OpenEXR
from film import film
v=[]
for f in sys.argv[1:]:
    e=OpenEXR.File(f'o/k{int(f):04d}.exr'); d={n:q.pixels for p in e.parts for n,q in p.channels.items()}; v.append(film(d['ViewLayer.Combined'][...,:3].astype(np.float32),0,exp=.48,bloom=.22,con=1.18,sat=1.15,vig=.30)[...,::-1])
v+=[v[0]*0]*(len(v)%2); cv2.imwrite('o/s.jpg',np.vstack([np.hstack(v[i:i+2]) for i in range(0,len(v),2)]))
