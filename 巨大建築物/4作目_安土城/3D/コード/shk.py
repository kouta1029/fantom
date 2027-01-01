"""カット名で一覧: python3 shk.py o/z.jpg 5-12 6-21 ..."""
import sys;A=sys.argv[1:];sys.argv=['x']
import cv2,numpy as np,importlib,os
I=[]
for c in '1234567':
    ks=[k for k in A[1:] if k[0]==c]
    if not ks: continue
    for p in importlib.import_module(f'ch{c}').P:
        if p['id'] in ks:
            for q in(.03,.3,.55,.78,.97):
                g=f"f{c}/{p['f0']+int(q*p['n']):05d}.jpg";im=cv2.resize(cv2.imread(g),(400,225)) if os.path.exists(g) else np.zeros((225,400,3),np.uint8);cv2.putText(im,p['id'],(6,218),0,.5,(255,255,255),1);I.append(im)
cv2.imwrite(A[0],np.vstack([np.hstack(I[i:i+5]) for i in range(0,len(I),5)]))
