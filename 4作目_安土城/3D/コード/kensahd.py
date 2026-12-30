# 全編のコマを縮めて読み、黒、急なちらつき、止まりを探す
import sys,cv2,numpy as np,glob
from concurrent.futures import ThreadPoolExecutor as T
L=sorted(glob.glob(sys.argv[1]));g=lambda p:cv2.resize(cv2.imread(p,cv2.IMREAD_REDUCED_GRAYSCALE_8),(80,45),interpolation=3)
with T(4) as ex: A=np.stack(list(ex.map(g,L))).astype(np.float32)
m=A.mean((1,2));d=np.abs(np.diff(A,axis=0)).mean((1,2));t=lambda i:f'{int(i//24//60)}:{i/24%60:05.2f}'
print('コマ',len(L));print('暗い',[t(i) for i in np.where((m<3.5))[0]][::12][:20],int((m<3.5).sum()))
# 1〜4コマだけ前後と違う = ちらつき
o=[]
for w in(1,2,3,4):
    for i in range(1,len(A)-w):
        if d[i-1]>5 and d[i+w-1]>5 and np.abs(A[i-1]-A[i+w]).mean()<.4*min(d[i-1],d[i+w-1]): o.append((t(i),w,round(float(d[i-1]),1)))
print('ちらつき',o[:30])
s=0;z=[]
for i in range(len(d)):
    if d[i]<.03: s+=1
    else:
        if s>=14: z.append((t(i-s),s))
        s=0
print('止まり',z[:30])
