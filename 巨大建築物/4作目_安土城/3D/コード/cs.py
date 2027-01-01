import cv2,numpy as np,edl
I=[]
for s in edl.S:
    for k,f,n in s['sh']: a=cv2.resize(cv2.imread(f'f/{f+int(n*.72):05d}.jpg'),(480,270));cv2.putText(a,k,(6,18),0,.5,(0,255,0),1);I.append(a)
I+=[I[0]*0]*(-len(I)%4);cv2.imwrite('o/A.png',np.vstack([np.hstack(I[i:i+4]) for i in range(0,len(I),4)]))
