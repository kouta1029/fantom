import comp1,cv2,numpy as np
import cams
o=cams.cam
def fr(n,u=None):
    if u is not None: comp1.cams.cam=lambda f:(*o(f)[:5],u) if f==n else o(f)
    x=comp1.frame(n)[...,::-1]; comp1.cams.cam=o; return x
v=[fr(800,2.0),fr(800,2.8),fr(800,3.8),fr(1247,4.2)]
cv2.imwrite('o/s.jpg',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
