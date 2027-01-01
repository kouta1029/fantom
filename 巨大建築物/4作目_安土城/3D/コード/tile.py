import sys,cv2,numpy as np
from sheet import rdm
J=[];d=sys.argv[1]
for k in sys.argv[2].split(','):
    try: x=cv2.resize(rdm(f'{d}/{k}_000.exr')[0],(640,360))
    except Exception as e: print(k,e);x=np.zeros((360,640,3),np.float32)
    im=(np.clip(1-np.exp(-x*1.1),0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1].copy();cv2.putText(im,k,(8,24),0,.7,(0,255,255),2);J.append(im)
while len(J)%3: J.append(J[0]*0)
cv2.imwrite('o/T.png',np.vstack([np.hstack(J[i:i+3]) for i in range(0,len(J),3)]))
