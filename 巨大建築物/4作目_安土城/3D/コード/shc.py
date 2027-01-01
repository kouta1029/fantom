import cv2,sys,glob,numpy as np
d,a,b,n,o=sys.argv[1],*map(int,sys.argv[2:5]),sys.argv[5]
import os
I=[]
for i in np.linspace(a,b,n).astype(int):
    p=f'{d}/{i:05d}.jpg';im=cv2.resize(cv2.imread(p),(400,225)) if os.path.exists(p) else np.zeros((225,400,3),np.uint8);cv2.putText(im,str(i),(6,218),0,.5,(255,255,255),1);I.append(im)
while len(I)%5: I.append(I[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(I[i:i+5]) for i in range(0,len(I),5)]))
