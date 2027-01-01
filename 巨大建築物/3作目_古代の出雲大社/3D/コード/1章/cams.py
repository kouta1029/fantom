"""1章のカメラ。向きは yaw(0で北、左が正)と pitch。blender の外でも使える"""
import math
from plan import *
def ss(a,b,t): x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b)) if isinstance(a,tuple) else a+(b-a)*k
def at(p,q): d=[b-a for a,b in zip(p,q)]; return math.degrees(math.atan2(-d[0],d[1])),math.degrees(math.atan2(d[2],math.hypot(d[0],d[1])))
P3a,P3b,Q3a,Q3b=(-28.,-50.,11.5),(-35.,-92.,16.),(0.,9.,12.),(4.,-2.,25.5)   # 本殿を実際の位置(12m北)へ移したので、墨の神殿と同じ向きのまま12m北へ
A=(0.,-43.)
def cam(f):
    k=next(k for k in CUT if CUT[k][0]<=f<CUT[k][1]); a,b=CUT[k]; u=(f-a)/FPS; T=(b-a)/FPS; w=u*1.72*math.pi; bob=.022*math.sin(w)**2; sway=.014*math.sin(w)
    if k=='1-1' and f<SPL: t=u/(SPL/FPS); p=(lerp(-8.6,-6.6,t),lerp(-344.6,-343.4,t),1.5); y,q=at(p,lerp((-1.2,-331.2,5.6),(-.2,-331.2,5.3),t)); return p,y,q,23,k,u
    if k=='1-1': v=u-SPL/FPS; p=(9.3-.13*v+sway,-112.4+1.35*v,1.55+bob); y,q=at(p,(5.6,-77.5,4.5)); return p,y,q,31,k,u
    if k=='1-2': h=ss(.7,T+.6,u); p=lerp((-17.,-46.,2.),P3a,h); y,q=at(p,lerp((-3.,6.,11.5),Q3a,h)); return p,y,q,30,k,u
    if k=='1-3': h=ss(.6,T-1.0,u); p=lerp(P3a,P3b,h); y,q=at(p,lerp(Q3a,Q3b,ss(.9,T-1.4,u))); return p,y,q,lerp(30,28,h),k,u
    if k=='1-5': h=ss(1.6,T+1.,u); p=lerp(P3b,(-31.,-80.,15.),h); y,q=at(p,lerp(Q3b,(1.,8.,20.),h)); return p,y,q,28,k,u
    if k=='1-6': h=ss(.3,2.7,u); p=(lerp(-1.0,-1.7,u/T)+sway,-51.4+.30*u,1.6+bob); y,q=at(p,lerp((.2,-31.,4.3),(1.3,-41.4,.2),h)); return p,y,q,22,k,u
    if k=='1-7': h=u/T; p=lerp((-4.6,-50.6,1.15),(-3.4,-51.0,1.3),h); y,q=at(p,(.75,-43.,.82)); return p,y,q,30,k,u
    if k=='1-8':
        h=ss(0,4.0,u); g=ss(3.0,SOIL+.35,u); c=(-.675,-43.39); p=(lerp(-3.4,c[0],h),lerp(-49.2,c[1]-.02,h),lerp(lerp(1.5,2.6,ss(0,3.2,u)),-.45,g)); y0,_=at((-3.4,-49.2,1.5),(*c,0.)); _,q0=at((p[0],p[1],max(p[2],.6)),(*c,0.)); return p,lerp(y0,0,ss(2.2,4.6,u)),q0,27,k,u
def matrix(f):
    import numpy as np
    p,y,q,lens,_,_=cam(f); y,q=math.radians(y),math.radians(q); F=np.array([-math.sin(y)*math.cos(q),math.cos(y)*math.cos(q),math.sin(q)]); R=np.array([math.cos(y),math.sin(y),0]); U=np.cross(R,F); M=np.eye(4); M[:3,0]=R; M[:3,1]=U; M[:3,2]=-F; M[:3,3]=p; return M,lens
