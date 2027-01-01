import cv2,numpy as np
R=[]
def bd(i,s): 
    h,w=i.shape[:2];a,b=int(44*s),int(20*s);cv2.rectangle(i,(w-a-int(6*s),h-b-int(6*s)),(w-int(6*s),h-int(6*s)),(20,20,20),-1);cv2.putText(i,'16:22',(w-a-int(3*s),h-int(11*s)),0,.42*s,(255,255,255),1,cv2.LINE_AA);return i
I=[cv2.imread(f'/root/w/out/T_{k}.jpg') for k in 'abc']
f=lambda w,s:np.hstack([cv2.copyMakeBorder(bd(cv2.resize(i,(w,w*9//16),interpolation=3),s),8,8,8,8,0,value=(255,255,255)) for i in I])
a=f(480,1.3);b=f(168,.8);b=cv2.copyMakeBorder(b,0,0,0,a.shape[1]-b.shape[1],0,value=(255,255,255));cv2.imwrite('/root/w/out/small.png',np.vstack([a,b]))
