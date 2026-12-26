# 波。カメラの足元ほど細かい同心円の網を、多数の波の足し合わせで揺らす
import numpy as np,math
NR,NA=470,840
_r=np.concatenate([[0],.35*(14000/.35)**(np.arange(NR-1)/(NR-2))]).astype(np.float32);_a=(np.arange(NA)*2*math.pi/NA).astype(np.float32)
GX=(_r[:,None]*np.cos(_a)).ravel();GY=(_r[:,None]*np.sin(_a)).ravel();SP=np.repeat(np.maximum(_r*2*math.pi/NA,_r*.0227),NA)
def faces():
    i=np.arange(NR-1)[:,None]*NA;j=np.arange(NA);k=(j+1)%NA;return np.stack([i+j,i+NA+j,i+NA+k,i+k],-1).reshape(-1,4)
def waves(n=78,seed=11,wind=2.7,hs=2.3):          # 長いうねりと風波を別々に足す。向きもばらす
    r=np.random.default_rng(seed);m=12;q=n-m
    lam=np.concatenate([np.linspace(210,95,m)*r.uniform(.93,1.07,m),70*(.8/70)**(np.arange(q)/(q-1))*r.uniform(.92,1.08,q)]);k=2*np.pi/lam
    d=np.concatenate([wind-.55+r.normal(0,.22,m),wind+r.normal(0,.50+.45*np.arange(q)/q,q)]);a=np.concatenate([np.full(m,1.)*r.uniform(.5,1.3,m),lam[m:]**1.0*np.exp(-(lam[m:]/42)**2)*r.uniform(.5,1.6,q)])
    a[:m]*=hs*.42/4/math.sqrt((a[:m]**2/2).sum());a[m:]*=hs*.90/4/math.sqrt((a[m:]**2/2).sum());return k,d,a,r.uniform(0,6.28,n)
def group(x,y,t):                                 # 波の群れ: 荒い所と凪いだ所
    e=np.zeros_like(x)
    for l,a,p in((310,.4,1.),(190,2.1,2.),(140,1.2,4.),(83,2.9,.5)):e+=np.sin((x*math.cos(a)+y*math.sin(a))*6.283/l-t*.12+p)
    return np.clip(1.+.27*e,.35,1.9)
def surface(cx,cy,t,W=None):
    k,d,a,ph=W or waves();x=GX+cx;y=GY+cy;z=np.zeros_like(x);dx=np.zeros_like(x);dy=np.zeros_like(x);J=np.zeros_like(x);E=group(x,y,t)
    for i,(K,D,A,F) in enumerate(zip(k,d,a,ph)):
        w=np.clip((2*math.pi/K)/(SP*3.2)-.6,0,1);m=w>0;q=(K*(math.cos(D)*x[m]+math.sin(D)*y[m])-math.sqrt(9.81*K)*t+F).astype(np.float32);s=np.sin(q);c=np.cos(q);u=A*w[m]*(1. if i<12 else E[m])
        z[m]+=u*c;dx[m]-=.95*u*math.cos(D)*s;dy[m]-=.95*u*math.sin(D)*s;J[m]+=u*K*c
    return np.stack([x+dx,y+dy,z],-1).astype(np.float32),J
