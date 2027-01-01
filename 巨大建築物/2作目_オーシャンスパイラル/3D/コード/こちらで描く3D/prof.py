import sys,os,time; os.environ.setdefault('RES','720'); os.environ.setdefault('QL','.75')
import ras,importlib
from comp import *
m=importlib.import_module(sys.argv[1]); n,t=sys.argv[2].split(':'); t=float(t); T={}
def wrap(o,k):
    f=getattr(o,k)
    def g(*a,**b): t0=time.time(); r=f(*a,**b); T[k]=T.get(k,0)+time.time()-t0; T[k+'#']=T.get(k+'#',0)+1; return r
    setattr(o,k,g)
for k in('_xf','_bb','_bin','_vis','_shade'): wrap(ras,k)
for k in('film','haze','glow','water','lines'):
    if hasattr(m,k): wrap(m,k)
f=SH[n][0](); f(t,int(t*24)); T.clear(); t0=time.time(); f(t+1/24,int(t*24)+1); print(n,'合計',round(time.time()-t0,2),{k:(round(v,2) if '#' not in k else v) for k,v in T.items()})
