"""古い章のコマ: 1080p(左を縮小)と720pを並べる"""
import sys,cv2,numpy as np,glob,os
d=sys.argv[1]; ns=sorted(int(f[:4]) for f in os.listdir(f'{d}/f') if len(f)==8); o=set(os.listdir(f'/root/{d}/f')); ext=os.path.splitext(next(iter(o)))[1]
a_,b_=int(sys.argv[2]),int(sys.argv[3]); ns=[n for n in ns if a_<=n<=b_]; ns=ns[::max(1,len(ns)//int(sys.argv[4]))]; R=[]
for n in ns:
    p=[q for q in o if q.startswith(f'{n:04d}') or q.startswith(f'{n:05d}')]
    if not p: continue
    a=cv2.resize(cv2.imread(f'{d}/f/{n:04d}.jpg'),(1280,720),interpolation=cv2.INTER_AREA); b=cv2.imread(f'/root/{d}/f/{p[0]}'); x=cv2.absdiff(cv2.GaussianBlur(a,(0,0),3),cv2.GaussianBlur(b,(0,0),3)); print(n,'平均',round(float(x.mean()),2),'最大',int(x.max())); R.append(cv2.resize(np.hstack([a,b]),(1200,338)))
R and cv2.imwrite('t.jpg',np.vstack(R[:6]))
