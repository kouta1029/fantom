import sys; sys.path[:0]=["/root/iz10"]; sys.path.append("/root/iz3")
import sys,cv2,numpy as np,comp10,edl
# 各場面の、始め寄りと終わり寄りの2枚
r=[]
for l in edl.L:
    if len(sys.argv)>1 and l['id'] not in sys.argv[1:]: continue
    for s in l['sh']:
        if s['k']!='G': continue
        N=s['f1']-s['f0']
        for q in((.15,.35,.5,.65,.8,.97) if s["k"]=="G" else (.3,.9)):
            n=l['f0']+s['f0']+int(N*q); i=cv2.resize(comp10.frame(n),(400,225),interpolation=cv2.INTER_AREA); cv2.putText(i,f"{n} {n/24:.1f}",(150,14),0,.42,(255,255,0),1); r.append(i)
while len(r)%6: r.append(r[0]*0)
for k in range(0,len(r),48): cv2.imwrite(f'o/{sys.argv[1]}.jpg',np.vstack([np.hstack(r[i:i+6]) for i in range(k,min(k+48,len(r)),6)])[...,::-1],[1,88])
