import sys,cv2,numpy as np,comp10 as C,edl
r=[]
for a in sys.argv[2:]:
    i,m=a.split(':'); l=next(l for l in edl.L if l['id']==i); r.append(cv2.resize(C.frame(l['f0']+int(m)),(640,360),interpolation=cv2.INTER_AREA))
while len(r)%3: r.append(r[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+3]) for i in range(0,len(r),3)])[...,::-1],[1,88])
