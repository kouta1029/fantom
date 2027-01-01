import sys,os
os.environ['RES']='720';os.environ['QL']='.75'
from c_city import *
import c_city
orig=c_city.film
def film2(a,i,**k):
    a=np.asarray(a); b=~np.isfinite(a).all(-1); print('film frame',i,'bad px',int(b.sum()),'max',float(np.nanmax(np.where(np.isfinite(a),a,0)))); 
    if b.any(): ys,xs=np.nonzero(b); print('  at',list(zip(xs[:6].tolist(),ys[:6].tolist())))
    return orig(a,i,**k)
c_city.film=film2
_d=c_city.draw
def draw2(M,c,*a,**k):
    im,z=_d(M,c,*a,**k); b=~np.isfinite(im); print('   draw',len(M.T),'bad',int(b.sum()),'maxv',float(np.nanmax(np.where(np.isfinite(im),im,0))),'back' if k.get('back') else '')
    return im,z
c_city.draw=draw2
f=SH['3-6'][0]()
for n in (44,60,62): f(n/24,n)
