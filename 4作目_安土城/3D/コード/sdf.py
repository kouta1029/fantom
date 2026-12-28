"""なめらかにつながる立体（人、手）。2作目のコードをもとにした"""
import math,bpy,numpy as np
try: from numba import njit
except Exception:   # PCに無くても、残した形のファイルがあれば描ける
    def njit(*a,**k): return a[0] if a and callable(a[0]) else (lambda f:f)
try: from skimage import measure
except Exception: measure=None
from mathutils import Vector as V
@njit(fastmath=True,cache=True)
def _sdf(G,prim,k):
    """prim: 種類,ax,ay,az,bx,by,bz,r1,r2,r3  0=カプセル 1=楕円体 2=楕円錐台"""
    n=G.shape[0]; o=np.empty(n,np.float32)
    for i in range(n):
        x,y,z=G[i]; d=1e3
        for j in range(prim.shape[0]):
            t,ax,ay,az,bx,by,bz,r1,r2,r3=prim[j]
            if t==0:
                ux,uy,uz=bx-ax,by-ay,bz-az; L=ux*ux+uy*uy+uz*uz+1e-9; h=((x-ax)*ux+(y-ay)*uy+(z-az)*uz)/L; h=0. if h<0 else (1. if h>1 else h); q=math.sqrt((x-ax-ux*h)**2+(y-ay-uy*h)**2+(z-az-uz*h)**2)-(r1+(r2-r1)*h)
            elif t==1:
                px,py,pz=x-ax,y-ay,z-az; k0=math.sqrt((px/r1)**2+(py/r2)**2+(pz/r3)**2); k1=math.sqrt((px/r1**2)**2+(py/r2**2)**2+(pz/r3**2)**2)+1e-9; q=k0*(k0-1)/k1
            elif t==3:
                q=math.sqrt((x-ax)**2+(y-ay)**2+(z-az)**2)-r1; h=max(r2-abs(d+q),0.)/r2; d=max(d,-q)+h*h*r2*.25; continue
            else:
                h=(z-az)/(bz-az); hc=0. if h<0 else (1. if h>1 else h); cx=ax+(bx-ax)*hc; cy=ay+(by-ay)*hc; s=r1+(r2-r1)*hc; e=math.sqrt((x-cx)**2+((y-cy)/r3)**2)-s; q=max(e*.9,abs(z-(az+bz)/2)-abs(bz-az)/2)
            # なめらかにつなぐ
            h=max(k-abs(d-q),0.)/k; d=min(d,q)-h*h*k*.25
        o[i]=d
    return o

# 形の計算は重いので、同じ形は一度だけ作ってファイルに残す。scikit-image のないPCでも、残したファイルがあれば描ける
import hashlib,os as _os
_MEM={};_DIR=_os.path.join(_os.path.dirname(_os.path.abspath(__file__)),'katachi')
def _key(*a): return hashlib.md5(repr([np.round(x,7).tolist() if isinstance(x,np.ndarray) else round(float(x),7) for x in a]).encode()).hexdigest()[:20]
def _load(k):
    if k in _MEM: return _MEM[k]
    p=f'{_DIR}/{k}.npz'
    if _os.path.exists(p):
        z=np.load(p);_MEM[k]=(z['v'],z['f']);return _MEM[k]
def _save(k,h):
    _MEM[k]=h;_os.makedirs(_DIR,exist_ok=True);t=f'{_DIR}/{k}.{_os.getpid()}.npz';np.savez_compressed(t,v=h[0],f=h[1]);_os.replace(t,f'{_DIR}/{k}.npz')
def solid(name,prims,k,res,m,noise=0,ns=18,seed=0,loc=(0,0,0),rot=(0,0,0),scale=1.):
    P=np.array(prims,np.float64); K_=_key(P,k,res,noise,ns,seed); hit=_load(K_)
    if hit is None: hit=_carve(P,k,res,noise,ns,seed); _save(K_,hit)
    v,f=hit; v=v*scale
    me=bpy.data.meshes.new(name); me.from_pydata(v.tolist(),[],f.tolist()); me.update(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(name,me); o.location=loc; o.rotation_euler=rot if hasattr(rot,'__len__') else (0,0,rot); bpy.context.collection.objects.link(o); return o
def _carve(P,k,res,noise,ns,seed):
    lo=np.minimum(P[:,1:4],np.where(P[:,:1]==1,P[:,1:4],P[:,4:7]))-P[:,7:].max(1,keepdims=True)-.03; hi=np.maximum(P[:,1:4],np.where(P[:,:1]==1,P[:,1:4],P[:,4:7]))+P[:,7:].max(1,keepdims=True)+.03
    lo=lo.min(0);hi=hi.max(0); n=np.ceil((hi-lo)/res).astype(int)+1; g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*res for i in range(3)],indexing='ij'),-1).reshape(-1,3); d=_sdf(g,P,k)
    if noise:
        r=np.random.default_rng(seed); a=0
        for q in range(5): f=r.normal(0,1,3)*ns*(1+q*.6); f[2]*=.35; a=a+np.sin(g@f+r.uniform(0,6.28)+1.3*np.sin(g@(f[[1,2,0]]*.6)))/(1+q*.6)
        d=d+a.astype(np.float32)*noise
    v,f,_,_=measure.marching_cubes(d.reshape(n),0); v=v*res+lo
    return (v.astype(np.float32),f[:,::-1].astype(np.int32))
def flat(spread=1.,lift=0.):
    """手のひらを+y向き(窓側)に当てた右手。指が上(+z)。窓の面 y=0、手は y<0"""
    d=-.0115; f=[];r=[]
    base=[(-.031,.092),(-.0105,.098),(.0105,.095),(.0295,.086)]; L=[(.043,.026,.021),(.047,.030,.022),(.044,.028,.022),(.034,.021,.019)]; ang=[-.17,-.045,.075,.24]
    # x: 左が人差し指になるよう、甲側(-y)から見て右手
    for i,((x,z),l,a) in enumerate(zip(base,L,ang)):
        a*=spread; p=[V((x,d-.006,z))]; 
        for j,q in enumerate(l): b=(.05,-.02,.03)[j]; p.append(p[-1]+V((math.sin(a)*q,(-.0035,.0035,.0025)[j],math.cos(a)*q)))
        f.append([tuple(v) for v in p]); w=(.0098,.0102,.0096,.0084)[i]; r.append([w*1.08,w*1.0,w*.93,w*.80])
    t=[V((-.030,d-.010,.030)),V((-.052,d-.008,.055)),V((-.071,d-.004,.080)),V((-.082,d-.001,.103))]; f.append([tuple(v) for v in t]); r.append([.0165,.0135,.0118,.0092])
    palm=[((-.026,d-.008,.028),(-.030,d-.007,.088),.0165,.0125),((-.008,d-.009,.022),(-.010,d-.008,.092),.0170,.0130),((.012,d-.009,.022),(.010,d-.008,.090),.0165,.0125),((.027,d-.007,.026),(.0285,d-.007,.080),.0150,.0115),((-.012,d-.013,.012),(-.006,d-.020,-.060),.0195,.0205),((.014,d-.013,.012),(.012,d-.020,-.060),.0185,.0200),((-.006,d-.020,-.060),(-.004,d-.045,-.26),.0225,.031),((.012,d-.020,-.060),(.012,d-.045,-.26),.0215,.031)]
    kn=[(1,x,d-.018,z-.002,0,0,0,.0095,.0070,.0100) for x,z in base]
    return dict(palm=palm,f=f,r=r),kn
