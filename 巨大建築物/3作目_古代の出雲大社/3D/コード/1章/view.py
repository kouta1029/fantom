import sys,numpy as np,cv2,OpenEXR
from film import film
def rd(p): 
    f=OpenEXR.File(p); c=f.channels(); k=[x for x in c][0]; 
    if 'RGBA' in c: return c['RGBA'].pixels[...,:3].astype(np.float32)
    if 'RGB' in c: return c['RGB'].pixels.astype(np.float32)
    return np.stack([c[x].pixels for x in 'RGB'],-1).astype(np.float32)
if __name__=='__main__':
    for p in sys.argv[1:]: cv2.imwrite(p[:-3]+'jpg',film(rd(p),0)[...,::-1])
