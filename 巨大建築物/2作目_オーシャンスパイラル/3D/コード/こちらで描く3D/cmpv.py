import sys,os,time; os.environ['RES']='720'; os.environ['QL']='.75'
sys.path.insert(0,'/tmp'); import ras,ras_old,numpy as np; import c_city; from comp import *
C=[]; o=ras._vis
def g(*a): C.append(a); return o(*a)
ras._vis=g; f=SH['3-6'][0](); f(4.,96); print(len(C))
o(*C[0]); A=B_=0; w=0
for a in C:
    t0=time.time(); i1,z1=o(*a); t1=time.time(); B_+=t1-t0
    if len(a[1])>5e4 and w<3: t0=time.time(); i0,z0=ras_old._vis(*a); A+=time.time()-t0; w+=1; print('旧',round(time.time()-t0,3),'新',round(t1-t0+0,3),'違う画素',float((i0!=i1).mean()),'三角',len(a[1]))
print('新の合計',round(B_,2))
