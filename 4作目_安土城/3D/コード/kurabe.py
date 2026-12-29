"""1080pで組んだコマを、720p版と比べる。 kurabe.py 1-14 2-3 ..  -> 平均の差と、並べた絵 o/k.jpg"""
import os,sys,glob,cv2,numpy as np,importlib
R=[]
for k in sys.argv[1:]:
    c=k.split('-')[0];m=importlib.import_module('ch'+c);p=[p for p in m.P if p['id']==k][0]
    for i in range(p['n']):
        a=f"f_h{c}/{p['f0']+i:05d}.jpg"
        if not os.path.exists(a): continue
        A=cv2.imread(a)
        B=cv2.imread(f"f{c}/{p['f0']+i:05d}.jpg");q=lambda x:cv2.resize(x,(320,180),interpolation=3).astype(float);d=np.abs(q(A)-q(B)).mean();R.append((d,k,i,A,B))
R.sort(key=lambda r:-r[0]);print(' '.join(f'{k}@{i}:{d:.1f}' for d,k,i,_,_ in R))
V=[np.hstack([cv2.resize(A,(480,270),interpolation=3),cv2.resize(B,(480,270),interpolation=3)]) for d,k,i,A,B in R[:12]]
for v,r in zip(V,R): cv2.putText(v,f'{r[1]} {r[0]:.1f}',(8,24),0,.7,(0,255,0),2)
while len(V)%2: V.append(V[0]*0)
cv2.imwrite('o/k.jpg',np.vstack([np.hstack(V[i:i+2]) for i in range(0,len(V),2)]))
