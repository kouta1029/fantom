import sys,json;sys.path.insert(0,'/root/w/code')
from see import *
from flame import color
F=np.float32
W,H=1920,1080;Y,X=np.mgrid[0:H,0:W].astype(F)
def bl(f,s):
    q=max(1,int(s//6));return cv2.GaussianBlur(f,(0,0),s) if q==1 else cv2.resize(cv2.GaussianBlur(cv2.resize(f,(W//q,H//q),interpolation=cv2.INTER_AREA),(0,0),s/q),(W,H))
def up(a): return cv2.resize(a,(W,H),interpolation=cv2.INTER_CUBIC if a.shape[1]<W else cv2.INTER_AREA)
def fbm(seed,sx,sy):
    q=np.random.default_rng(seed);o=0
    for i in range(6): o=o+cv2.resize(q.random((max(3,int(sy*2**i)),max(3,int(sx*2**i)))).astype(F),(W,H),interpolation=cv2.INTER_CUBIC)*.55**i
    return (o-o.min())/(o.max()-o.min())
def L(dr,k,n): return up(rd(f'{dr}/{k}_{n}.exr')[...,:3].copy())
def sharp(T,s=1.2,a=.9): return np.clip(T+a*(T-cv2.GaussianBlur(T,(0,0),s*3)),0,1.35)
def night(dr,k,fw=(1,1,1,1,1),gain=1.25,moon=.6,seed=3,embers=260,glow=1.,hillk=1.):
    sil=up(rd(f'{dr}/{k}_sil.exr')[...,3])[...,None];sil=sil*(X>W*.31)[...,None] if k=='b' else sil;Z=np.load(f'{dr}/{k}_fire.npz');J=json.load(open(f'{dr}/{k}_pts.json'))
    T1,S1,T2,S2=[up(Z[q]) for q in('T1','S1','T2','S2')];T1=sharp(T1);T2=sharp(T2)
    cl=fbm(4,3,4);sky=np.dstack([.006+.018*cl**2,.009+.024*cl**2,.026+.055*cl**2]).astype(F)
    cx,cy=J['cx']*W,(J['top']*.6+J['base']*.4)*H;R=J['h']*H;d=np.sqrt(((X-cx)/1.25)**2+(Y-cy)**2)/R;g=np.exp(-d*1.05)[...,None]*(.55+.9*cl[...,None]);sky=sky+g*np.array([.42,.085,.018],F)*glow
    I=(L(dr,k,'moon')*moon*hillk+sum(L(dr,k,f'f{i}')*fw[i] for i in range(5))*gain+L(dr,k,'win')*.4)*sil+sky*(1-sil)
    gl=0
    for T,S,m,kk in((T2,S2,1-sil,1.6),(T1,S1,1.,.3)):
        C=color(T)*np.array([.80,.62,.45],F);G=bl(C,24)+.8*bl(C,90);gl=gl+G;sm=(1-np.exp(-np.clip(S-.05,0,None)*kk))[...,None]
        lum=np.array([.07,.030,.018],F)+bl(C,60)*np.array([.20,.13,.10],F);a=np.clip(T*1.7,0,1)[...,None]*.8;K=(I*(1-.7*sm)+lum*sm*.7)*(1-a)+C*.95;I=I*(1-m)+K*m
    I=I+gl*.035
    r=np.random.default_rng(seed);e=np.zeros((H,W,3),F)
    for _ in range(embers):
        a=r.normal(0,.55);b=r.random()**.8;x=cx+a*R*(1+b);y=J['base']*H-R*.3-b*R*1.9;v=r.random()**2.2;l=r.uniform(3,16)*(.5+v)*min(1,R/480);an=r.normal(-1.2,.5);v*=.8;cv2.line(e,(int(x*8),int(y*8)),(int((x+l*np.cos(an))*8),int((y+l*np.sin(an))*8)),(5*v+.4,2*v+.1,.3*v),1+int(v>.45)+int(v>.8),cv2.LINE_AA,3)
    return I+e+bl(e,3)*1.1,sil
def tone(I,exp=1.1,sat=1.12,seed=1):
    I=np.clip(I,0,None);I=I+bl(np.clip(I-.9,0,None),16)*.35;x=1-np.exp(-I*exp);x=np.clip(x,0,1)**(1/2.2);x=x+(x-.5)*.14*(1-(2*x-1)**2);l=x.mean(-1,keepdims=True);x=l+(x-l)*sat
    return np.clip(x+np.random.default_rng(seed).normal(0,.007,(H,W,1)),0,1)
def save(n,x): cv2.imwrite(n,(x[...,::-1]*255+.5).astype(np.uint8))
if __name__=='__main__':
    k,dr=sys.argv[1],sys.argv[2]
    I,s=night(dr,k);save(f'/root/w/out/{k}_night.png',tone(I))
