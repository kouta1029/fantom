import sys;sys.path.insert(0,'/root/w/code')
from flame import *
o=[]
for sd in(4,11):
    W,H=360,540;f=Fire(W,H,sd,buoy=1.0,cool=.026,conf=.10);X,Y=f.X,f.Y;n=f.noise(9)
    for t in range(60):
        s=np.exp(-(((X-180)/38)**2+((Y-450)/34)**2))*np.clip(1.0+.5*np.roll(n,-t*7,0),0,1.35)
        for _ in range(2): f.step(s,.75)
    o.append(f.T)
np.savez('/root/w/o/torch.npz',*o)
