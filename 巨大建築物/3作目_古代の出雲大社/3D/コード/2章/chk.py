import cv2,numpy as np
from plan import *
D={};p=None;m=[]
for n in range(END):
    im=cv2.imread(f'f/{n:04d}.jpg',0); assert im is not None and im.shape==(720,1280),n
    m.append(im.mean()); im=cv2.resize(im,(160,90),interpolation=cv2.INTER_AREA).astype(float)
    if p is not None: D[n]=np.abs(im-p).mean()
    p=im
C={a for a,b in CUT.values()}
for n in D:
    w=[D[q] for q in range(n-4,n+5) if q!=n and q in D and q not in C]
    if n not in C and D[n]>3*np.median(w)+.5: print('飛び',n,round(D[n],2),round(float(np.median(w)),2))
m=np.array(m)
for k,(a,b) in CUT.items(): x=m[a:b]; s=np.convolve(x,np.ones(9)/9,'valid'); print(k,'明るさ',round(x.mean(),1),'ちらつき',round(float(np.abs(x[4:-4]-s).max()),2))
fs=[60,150,210,270,330,349,420,500,600,660,790,825,1625,1650,1690,1750]
r=[cv2.resize(cv2.imread(f'f/{f:04d}.jpg'),(640,360),interpolation=cv2.INTER_AREA) for f in fs]; cv2.imwrite('o/c.jpg',np.vstack([np.hstack(r[i:i+3]) for i in range(0,15,3)]),[1,88])
