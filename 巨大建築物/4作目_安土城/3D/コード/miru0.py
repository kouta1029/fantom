"""試し描き(r_x)を並べて見る。 miru0.py 場面_コマ,.. [明るさ]"""
import sys,cv2,numpy as np
from sheet import rdm
V=[]
for n in sys.argv[1].split(','):
    a=rdm(f'r_x/{n}.exr')[0][...,:3].astype(np.float32);I=(1-np.exp(-np.clip(a,0,60)*float(sys.argv[2] if len(sys.argv)>2 else 1.4)))**(1/2.2);V.append(cv2.resize((I*255).astype(np.uint8)[...,::-1],(960,540)))
if len(V)%2: V.append(V[-1]*0)
cv2.imwrite('o/t.jpg',np.vstack([np.hstack(V[i:i+2]) for i in range(0,len(V),2)]))
