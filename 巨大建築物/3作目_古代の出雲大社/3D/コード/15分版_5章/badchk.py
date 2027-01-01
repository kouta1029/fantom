import comp10 as C,numpy as np,cv2,os,sys
C.PRE='N'; K=C.KL['N']=C.kl('N'); w=C.wp; i,m=int(sys.argv[1]),int(sys.argv[2]); r=[]
G=lambda p,f:w.load(f'{p}{f:04d}')[1]
for a,b in list(zip(K,K[1:]))[i::m]:
    if b-a<2: continue
    n=(a+b)//2; Za,Zb=G('N',a),G('N',b); z=np.minimum(w.splat(Za,a,n),w.splat(Zb,b,n)); z=np.where(z>5e5,0,z); h=z==0
    big=cv2.erode(h.astype(np.uint8),np.ones((9,9),np.uint8)); r.append((int(big.sum()),n))
print(sorted(r)[::-1][:25])
