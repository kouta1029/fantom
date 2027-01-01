import warp,cv2,numpy as np
from film import film
v=[]
for n,y,x in ((314,150,0),(458,200,300),(454,200,300),(346,250,0)):
    a=[k for k in warp.keys() if k<=n][-1]; b=[k for k in warp.keys() if k>n][0]; v.append(film(warp.between(n,a,b,*warp.load(a),*warp.load(b)),n)[y:y+400,x:x+640,::-1])
cv2.imwrite('o/z.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
