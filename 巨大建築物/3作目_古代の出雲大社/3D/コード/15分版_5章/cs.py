import cv2,numpy as np,edl,sys,os
r=[]
for l in edl.L:
    if len(sys.argv)>1 and l['id'] not in sys.argv[1:]: continue
    for q in(.12,.45,.72,.95):
        n=l['f0']+int(l['n']*q); p=f'f/{n:04d}.jpg'
        if not os.path.exists(p): continue
        i=cv2.resize(cv2.imread(p),(400,225),interpolation=cv2.INTER_AREA); cv2.putText(i,f"{l['id']} {n}",(100,14),0,.42,(0,255,255),1); r.append(i)
while len(r)%8: r.append(r[0]*0)
cv2.imwrite('o/cs.jpg',np.vstack([np.hstack(r[i:i+8]) for i in range(0,len(r),8)]))
