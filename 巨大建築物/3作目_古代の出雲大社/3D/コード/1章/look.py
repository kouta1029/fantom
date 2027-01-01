import OpenEXR,numpy as np,cv2,sys
from film import film
o=[]
for f in sys.argv[1:]:
    e=OpenEXR.File(f'o/k{int(f):04d}.exr'); c={k:v for p in e.parts for k,v in p.channels.items()}; a=c['ViewLayer.Combined'].pixels[...,:3]
    im=cv2.resize(np.ascontiguousarray(a).astype(np.float32),(1280,720)); o.append(film(im,int(f),exp=.48,bloom=.22,con=1.18,sat=1.15,vig=.30))
cv2.imwrite('o/s.jpg',np.vstack(o)[...,::-1])
