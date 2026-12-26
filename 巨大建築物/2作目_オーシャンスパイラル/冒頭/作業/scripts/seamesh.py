# 波。カメラの足元ほど細かい同心円の網を、多数の波の足し合わせで揺らす
import numpy as np,math
NR,NA=470,840
_r=np.concatenate([[0],.35*(14000/.35)**(np.arange(NR-1)/(NR-2))]).astype(np.float32);_a=(np.arange(NA)*2*math.pi/NA).astype(np.float32)
GX=(_r[:,None]*np.cos(_a)).ravel();GY=(_r[:,None]*np.sin(_a)).ravel();SP=np.repeat(np.maximum(_r*2*math.pi/NA,_r*.0227),NA)
def faces():
    i=np.arange(NR-1)[:,None]*NA;j=np.arange(NA);k=(j+1)%NA;return np.stack([i+j,i+NA+j,i+NA+k,i+k],-1).reshape(-1,4)
def waves(n=54,seed=4,wind=2.7,hs=1.7):
    r=np.random.default_rng(seed);lam=95*(1.0/95)**(np.arange(n)/(n-1))*r.uniform(.93,1.07,n);k=2*np.pi/lam;d=wind+r.normal(0,.42+.35*np.arange(n)/n,n);a=lam**1.02*np.exp(-(lam/48)**2)*r.uniform(.6,1.4,n);a*=hs/4/math.sqrt((a*a/2).sum());return k,d,a,r.uniform(0,6.28,n)
def surface(cx,cy,t,W=None):
    k,d,a,ph=W or waves();x=GX+cx;y=GY+cy;z=np.zeros_like(x);dx=np.zeros_like(x);dy=np.zeros_like(x);J=np.zeros_like(x)
    for K,D,A,F in zip(k,d,a,ph):
        w=np.clip((2*math.pi/K)/(SP*3.2)-.6,0,1);m=w>0;q=(K*(math.cos(D)*x[m]+math.sin(D)*y[m])-math.sqrt(9.81*K)*t+F).astype(np.float32);s=np.sin(q);c=np.cos(q);u=A*w[m]
        z[m]+=u*c;dx[m]-=.85*u*math.cos(D)*s;dy[m]-=.85*u*math.sin(D)*s;J[m]+=u*K*c
    return np.stack([x+dx,y+dy,z],-1).astype(np.float32),J
