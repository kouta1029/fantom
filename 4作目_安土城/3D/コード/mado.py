"""全編を5秒おきに並べて目で見る: mado.py 始まり秒 枚数"""
import sys,cv2,numpy as np
s,n=int(sys.argv[1]),int(sys.argv[2]);V=[]
for i in range(n):
    t=s+i*5;I=cv2.imread(f'fah/{min(t*24+12,23579):06d}.jpg');I=cv2.resize(I,(384,216),interpolation=3);cv2.putText(I,f'{t//60}:{t%60:02d}',(4,16),0,.5,(0,255,0),1);V.append(I)
while len(V)%5:V.append(np.zeros_like(V[0]))
cv2.imwrite(f'o/w{s}.jpg',np.vstack([np.hstack(V[i:i+5]) for i in range(0,len(V),5)]))
