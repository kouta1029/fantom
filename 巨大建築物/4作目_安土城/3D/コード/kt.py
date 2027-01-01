import cv2,glob,numpy as np,edl,os
o=[]
for s in edl.S:
    for k,f0,n in s['sh']:
        p=f'f_h0/{f0+20:05d}.jpg'
        if not os.path.exists(p): print('ない',k);continue
        a=cv2.resize(cv2.imread(p),(1280,720),interpolation=cv2.INTER_AREA);b=cv2.imread(f'f/{f0+20:05d}.jpg')
        d=np.abs(cv2.GaussianBlur(a,(0,0),2).astype(float)-cv2.GaussianBlur(b,(0,0),2)).mean();v=np.hstack([cv2.resize(b,(480,270)),cv2.resize(a,(480,270))]);cv2.putText(v,f'{k} {d:.1f}',(8,24),0,.7,(0,255,0),2);o.append((d,k,v))
o.sort(key=lambda q:-q[0]);print(' '.join(f'{k}:{d:.1f}' for d,k,_ in o));L=[v for *_,v in o[:14]];cv2.imwrite('o/kt.jpg',np.vstack([np.hstack(L[i:i+2]) for i in range(0,len(L)//2*2,2)]))
