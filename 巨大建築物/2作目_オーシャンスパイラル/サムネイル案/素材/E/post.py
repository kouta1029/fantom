import OpenEXR,numpy as np,sys
from scipy.ndimage import gaussian_filter as G, gaussian_filter1d as G1
from PIL import Image
src,out=sys.argv[1:3]; f={k:v for p in OpenEXR.File(src,separate_channels=True).parts for k,v in p.channels.items()}; print(list(f))
k=[x for x in f if 'Combined' in x]; g=lambda s:f[[x for x in f if x.endswith(s)][0]].pixels.astype(np.float32)
C=np.stack([g('Combined.R'),g('Combined.G'),g('Combined.B')],-1); Z=g([x for x in f if 'Depth' in x][0]); H,W=Z.shape; u=W/1920
C=np.nan_to_num(C).clip(0,60)
yy,xx=np.mgrid[0:H,0:W]; x=xx/W; y=yy/H
# 水の霞: 遠いほど青く
fog=1-np.exp(-np.clip(Z-330,0,500)/float(__import__('os').environ.get('FOG',900))); fog[Z>5000]=0; wc=np.stack([.006+0*y,.10-.06*y,.23-.12*y],-1); C=C*(1-fog[...,None])+wc*fog[...,None]
# 上からの光の筋
rng=np.random.default_rng(3); an=np.arctan2(x-.60,y+.55); n=G1(rng.normal(size=4000),14)+.6*G1(rng.normal(size=4000),45); n=(n-n.min())/np.ptp(n); r=np.interp(an,np.linspace(-1.2,1.2,4000),n)**2.6*np.exp(-y*2.6); C+=r[...,None]*np.array([.02,.17,.29])
# にじみ
B=np.clip(C-.9,0,8); C=C+.16*G(B,(5*u,5*u,0))+.13*G(B,(22*u,22*u,0))+.10*G(B,(80*u,80*u,0))
# 浮遊物
P=np.zeros((H,W),np.float32); N=260; P[rng.integers(0,H,N),rng.integers(0,W,N)]=rng.random(N)**4*26; C+=G(P,1.3*u)[...,None]*np.array([.4,.75,1])*u*u
C*=1.18; a,b,c_,d,e=2.51,.03,2.43,.59,.14; X=C*.72; X=np.clip((X*(a*X+b))/(X*(c_*X+d)+e),0,1); X=X**(1/2.2)
l=X.mean(-1,keepdims=True); X=np.clip(l+(X-l)*1.22,0,1); X*=(1-.35*np.clip(((x-.5)**2*1.5+(y-.55)**2*1.2)*1.4,0,1))[...,None]; X+=rng.normal(0,.006,(H,W,1)); Image.fromarray((np.clip(X,0,1)*255).astype(np.uint8)).save(out)
