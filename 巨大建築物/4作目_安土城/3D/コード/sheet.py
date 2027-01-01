import sys,cv2,numpy as np,OpenEXR
def rdm(p):
    q=OpenEXR.File(p).parts;C_=None;Z=None
    for pt in q:
        for n,c in pt.channels.items():
            if n.endswith('Combined') or n in('RGBA','RGB'): C_=c.pixels[...,:3]
            elif 'Depth' in n or n.endswith('.Z') or n=='Z': Z=c.pixels if c.pixels.ndim==2 else c.pixels[...,0]
    return C_.astype(np.float32),None if Z is None else Z.astype(np.float32)
if __name__=='__main__':
    I=[]
    for p in sys.argv[2:]: a,_=rdm(p);b=(np.clip(1-np.exp(-a*1.3),0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1].copy();cv2.putText(b,p[2:-4],(8,22),0,.6,(0,255,0),2);I.append(b)
    while len(I)%3: I.append(I[0]*0)
    cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+3]) for i in range(0,len(I),3)]))
