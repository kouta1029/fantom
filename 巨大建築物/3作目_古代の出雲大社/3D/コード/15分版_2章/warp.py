"""4コマごとの絵と奥行きから、間のコマを作る。静止した場面なので、奥行きで正確にずらせる"""
import json,sys,numpy as np,cv2,OpenEXR
from keys_list import CUTS,keys
W,H=1280,720
def load(f):
    e=OpenEXR.File(f'k/{f:04d}.exr'); d={n:q.pixels for p in e.parts for n,q in p.channels.items()}
    I=d['ViewLayer.Combined'][...,:3].astype(np.float32); m=cv2.medianBlur(I,5); l=I.max(-1); I=np.where((l>1.9*m.max(-1)+.05)[...,None],m,I)   # 孤立した光の点を消す
    return I,np.minimum(d['ViewLayer.Depth.Z'],1e5).astype(np.float32)
A=json.load(open('k/all.json'))
gx,gy=np.meshgrid(np.arange(W,dtype=np.float32)+.5,np.arange(H,dtype=np.float32)+.5)
def rel(a,b):
    """aのカメラ座標からbのカメラ座標へ"""
    Ma,Mb=np.array(A[str(a)][0]),np.array(A[str(b)][0]); return (np.linalg.inv(Mb)@Ma).astype(np.float32)
def proj(z,a,b):
    fa,fb=W*A[str(a)][1]/36,W*A[str(b)][1]/36; x=(gx-W/2)/fa*z; y=-(gy-H/2)/fa*z; T=rel(a,b)
    X=T[0,0]*x+T[0,1]*y-T[0,2]*z+T[0,3]; Y=T[1,0]*x+T[1,1]*y-T[1,2]*z+T[1,3]; Z=-(T[2,0]*x+T[2,1]*y-T[2,2]*z+T[2,3])
    zz=np.maximum(Z,.02); return X/zz*fb+W/2,-Y/zz*fb+H/2,Z
def splat(z,a,b):
    u,v,Z=proj(z,a,b); o=np.full(H*W,1e6,np.float32); ok=Z>.05; u0=np.floor(u[ok]-.5).astype(np.int32); v0=np.floor(v[ok]-.5).astype(np.int32); q=Z[ok]
    for du in(0,1):
        for dv in(0,1):
            i,j=u0+du,v0+dv; m=(i>=0)&(i<W)&(j>=0)&(j<H); np.minimum.at(o,j[m]*W+i[m],q[m])
    return o.reshape(H,W)
def between(n,a,b,Ia,Za,Ib,Zb):
    z=np.minimum(splat(Za,a,n),splat(Zb,b,n)); h=z>5e5
    for _ in range(6):
        if not h.any(): break
        y=np.where(h,0,z); y=cv2.dilate(y,np.ones((5,5),np.uint8)); z=np.where(h,y,z); h=z<=0; z=np.where(h,1e6,z)
    z=np.minimum(z,1e5); k=(n-a)/(b-a); num=0; den=0; good=np.zeros((H,W),bool)
    for I,Z,s,w in((Ia,Za,a,1-k),(Ib,Zb,b,k)):
        u,v,q=proj(z,n,s); u=(u-.5).astype(np.float32); v=(v-.5).astype(np.float32)
        c=cv2.remap(I,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); d=cv2.remap(Z,u,v,cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
        ins=(u>-1)&(u<W)&(v>-1)&(v<H); ok=(np.abs(d-q)<.03*q+.02)&ins; bk=(d>q*.97-.02)&ins; good|=ok|bk; g=(w*np.where(ok,1.,np.where(bk,.02,.00002)))[...,None].astype(np.float32); num=num+c*g; den=den+g
    o=np.maximum(num/den,0); bad=~good
    if bad.any():      # どちらのコマにも写っていない所は、まわりの奥のほうの色で埋める
        gd=(good&(z>=cv2.dilate(z,np.ones((25,25),np.uint8))*.12)).astype(np.float32)[...,None]; f=0; wt=1e-6
        for sg in(2,6,16): b_=cv2.GaussianBlur(o*gd,(0,0),sg); c_=cv2.GaussianBlur(gd,(0,0),sg)[...,None]; e=10.**(-sg/2.); f=f+b_*e; wt=wt+c_*e
        o=np.where(bad[...,None],f/wt,o).astype(np.float32)
    return o
def frames(s,e):
    """[s,e) のコマを順に"""
    K=keys(); C={}
    def L(f):
        if f not in C:
            for g in [g for g in C if g<f-5]: del C[g]
            C[f]=load(f)
        return C[f]
    for n in range(s,e):
        a=max(k for k in K if k<=n)
        if a==n: yield n,L(n)[0]; continue
        b=min(k for k in K if k>n); yield n,between(n,a,b,*L(a),*L(b))
