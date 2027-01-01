"""3章で足す3D。 K:柱の上に横の木がのる / L:切り口と人 / U:下から見上げる横の木。 keys8.py 秒数の上限 スレッド数 場面...|f=場面:秒"""
import sys,os
src=open('/root/iz3/keys3.py').read(); i=src.index("def setc(k,u):"); j=src.index("def setup(w,h,th)"); exec(src[:i])
from actors import person
LEN={'K':144,'L':92,'U':60}; LAND=1.95
def keyf(k):
    n=LEN[k]
    if k=='K': m=int(LAND*24)+2; return sorted(set(range(4,m+1))|{0}|set(range(m,n,8))|{n-1})
    return sorted(set(range(0,n,6))|{n-1})
def beam(L_=24.2,w=.9,h=1.3,mats=FR):
    """横の木。長さは自分のz方向"""
    n,ns=160,140; t=np.arange(n)/n*4; b=.035; hw,hh=w/2,h/2; P=[]
    for q in t:
        k=int(q); f=q-k; c=[(-hw,-hh),(hw,-hh),(hw,hh),(-hw,hh)]; a,d=c[k],c[(k+1)%4]; x,y=a[0]+(d[0]-a[0])*f,a[1]+(d[1]-a[1])*f; e=min(abs(abs(x)-hw)+abs(abs(y)-hh),b*2)/(b*2); s=1-.022*(1-e)**2; P.append((x*s,y*s))
    P=np.array(P); v=[];f=[]; r=np.random.default_rng(4); wob=lambda z:1+.006*np.sin(z*1.7+P[:,0]*9)+.004*np.sin(z*5.1+P[:,1]*13); zs=np.linspace(-L_/2,L_/2,ns)
    for z in zs: v+=[(x,y,z) for x,y in P*wob(z)[:,None]]
    i=np.arange(n); q=(i+1)%n; F=np.concatenate([np.c_[j*n+i,j*n+q,(j+1)*n+q,(j+1)*n+i] for j in range(ns-1)]); o=mesh('横の木',np.array(v),F,mats[1],smooth=False)
    for sgn in(-1,1):
        R=np.linspace(0,1,26)[1:]; vv=[(0,0,sgn*L_/2)]; W_=P*wob(sgn*L_/2)[:,None]
        for s in R: vv+=[(x*s,y*s,sgn*(L_/2+.0015+(.004*math.sin(x*60+y*31)*(s<.96)))) for x,y in W_]
        G=np.concatenate([np.c_[1+j*n+i,1+j*n+q,1+(j+1)*n+q,1+(j+1)*n+i] for j in range(len(R)-1)]+[np.c_[0*i,1+i,1+q,1+q]]); me=bpy.data.meshes.new('口'); me.from_pydata([tuple(map(float,p)) for p in vv],[],[tuple(dict.fromkeys(map(int,g))) for g in (G if sgn>0 else G[:,::-1])]); me.materials.append(mats[0]); c=bpy.data.objects.new('口',me); S.collection.objects.link(c); c.parent=o
    return o
TOP=30.
if set(CS)&{'K','U'}: PC=[mklog(b,k,TOP,FR) for b in range(9) for k in range(3)]; BE=beam(); BE.rotation_euler=(math.pi/2,0,math.pi/2)
if 'L' in CS:
    GL=(oldwood('口の頭',False,True),FR[1]); BL=beam(24.2,mats=GL); BL.rotation_euler=(math.pi/2,0,0); BL.location=(0,12.1,.28+.65); bx=B('枕木',flat('枕木','#4A3524',.8,0,20,.3,'#2E2118'))
    for y in(.8,5.,9.5): bx.box((0,y,.13),(2.2,.32,.27),bev=.015)
    bx.done(); A1=person('stand'); A1.location=(-1.15,-.05,0); A1.rotation_euler=(0,0,.18); A2=person('stand'); A2.location=(1.22,.25,0); A2.rotation_euler=(0,0,-.35)
    area('主',(-4.4,-6.,5.4),(0,0,1.),620,1.8,'#FFC98C'); area('ふち',(4.6,4.2,4.2),(0,1,1.2),520,1.4,'#9FC2EA'); area('前',(2.6,-6.5,1.6),(0,0,1.),110,2.4,'#FFD9B0')
def setc(k,u):
    T=LEN[k]/24; fg=dict(den=0.,base=.01,glow=0.)
    if k in 'KU':
        world(.60,'#B7C6D6'); sun(-52,24,3.6,'#FFD9A6',2.); q=min(1,max(0,(u-.05)/(LAND-.05))) if k=='K' else 1; q=1-(1-q)**2 if q<1 else 1; BE.location=(0,0,TOP+.63+8.5*(1-q))
        if k=='K': e=ss(-1.,T+.8,u); aim(lp((-19.,-13.5,35.4),(-15.6,-16.,33.6),e),lp((-1.6,.5,29.6),(-.8,.5,29.9),e),29)
        else: e=ss(-.4,T+.4,u); aim(lp((-13.2,-8.4,15.),(-12.4,-8.8,16.4),e),lp((-3.5,1.5,29.),(-3.2,1.2,29.6),e),22,lp((-.05,),(.02,),e)[0])
    if k=='L':
        world(.05,'#8FA6C4'); sun(150,50,.0,'#FFFFFF'); e=ss(-.3,T+.3,u); aim(lp((1.6,-5.9,1.5),(.8,-4.9,1.35),e),(0,.0,.98),33)
    setfog(co.location,**fg)
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=co.location[i]
if set(CS)&{'K','U'}: GND.hide_render=True
exec(src[j:])
