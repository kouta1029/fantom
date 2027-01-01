from ras import *
from water import *
from c_gond import lookcam,_pts
import spiral as sp
"""らせんのカット"""
_M={}
def tube_mesh(key='full',**k):
    if key not in _M: _M[key]=sp.build(**k)
    return _M[key]
def beads(n=1000,th=182,dr=2.2):
    """らせんに沿う灯り n 個"""
    ph=(np.arange(n)+.5)/n*sp.TURN*2*math.pi; c,o,u,t=sp.hx(ph); q=math.radians(th); d=o*math.cos(q)+u*math.sin(q); return c+d*(sp.TR+dr),d,ph
def glow(cam,P,D,C,size,ext,gain=1.,front=None,near=3.,w=W,h=H,halo=0.):
    """灯りの点。halo>0で、水ににじむ光も描く"""
    q,z=cam.proj(P,w,h); f=((cam.p-P)*D).sum(-1)/np.maximum(np.linalg.norm(cam.p-P,axis=1),1); f=np.clip(.22+.95*f,.05,1) if front is None else front; im=np.zeros((h,w,3),np.float32); r=size*cam.f*w/np.maximum(z,1)*.5; _pts(im,q[:,0],q[:,1],z,f.astype(np.float64),np.asarray(C,np.float64),r,ext,gain,near)
    if halo: s=np.zeros((h//4,w//4,3),np.float32); _pts(s,q[:,0]/4,q[:,1]/4,z,f.astype(np.float64),np.asarray(C,np.float64),np.clip(r*1.1,1.6,26),ext*.8,gain*halo*.10,near); im+=cv2.resize(cv2.GaussianBlur(s,(0,0),2),(w,h),interpolation=cv2.INTER_LINEAR)
    return im
def haze(im,k=.35,s=(14,46)):
    """灯りが水ににじむ"""
    q=cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA); q=np.minimum(q,6); b=cv2.GaussianBlur(q,(0,0),s[0])*.6+cv2.GaussianBlur(q,(0,0),s[1])*.4; return im+cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)*k
SG=(1/430,1/470,1/480)
def snow(D,cam,t,k=1.,**a): return D.draw(cam,t,**a)[...,None]*srgb('#CFEAF5')*k
@shot('1-6a',4.92)
def s16():
    M=tube_mesh('near',b0=-20,b1=170)
    def cam(t):
        k=t/4.92; a=.02+.10*k; c,o,u,_=sp.hx(a); p=c-o*(58-6*k)+np.array([0,0,1])*(30-10*k); q,o2,_,_=sp.hx(1.32+.10*k); g=q-o2*105+np.array([0,0,-85-25*k]); return lookcam(p,g,21,-.05+.03*k)
    D=Dust(1600,((-40,40),(-40,40),(-40,40)),3,v=(.1,.1,.2),size=(.01,.035))
    def f(t,i):
        c=cam(t); bg=water(c,t,bot='#00040A',low='#020E1E',mid='#0A3A66',top='#1C6FA0',ray=0,turb=.05); im,z=draw(M,lambda u:cam(t+u*.02),8,g0=srgb('#1F6CA6')*.42,g1=1.6,sig=SG,wat=bg*.6,near=1.); im=im[...,:3]+bg*(1-im[...,3:4])
        C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=c.p-cam(2.4).p; return film(haze(im,.40)+snow(D,C2,t,.10),i,exp=.45,bloom=.2)
    return f
I0=167
def pull(t):
    """1つの灯りから、らせん全体へ引く"""
    k=ss(0,7.4,t); k=k*.9+.1*min(1,t/7.92); d=math.exp(math.log(52)+k*math.log(3000/52)); P,D_,ph=PB; a=ph[I0]+.10*k; dv=np.array([math.cos(a),math.sin(a),0]); s=P[I0]; u=ss(.35,1,k); p=s-dv*d+np.array([0,0,1])*(d*.03+u*150); q=s*(1-u)+u*np.array([0,0,-1830.]); q=q+np.array([0,0,(1-u)*1.5]); return lookcam(p,q,28+4*u,0)
PB=beads()
def far(t): c=pull(7.92+t*.0); return c
@shot('4-8',7.92)
def s48():
    M=tube_mesh('full'); P,D_,ph=PB; od=np.abs(np.arange(1000)-I0); r=np.random.default_rng(4); jt=r.uniform(-.06,.06,1000); C=srgb('#FFD29A')[None]*r.uniform(.7,1.15,(1000,1)); bb=np.minimum((ph/(2*math.pi)*sp.NB).astype(int),299); De=Dust(900,((-30,30),(-30,30),(-30,30)),3,v=(.1,.1,.2),size=(.01,.03))
    def f(t,i):
        n=10**(3.02*ss(1.0,6.3,t))-.6; on=np.clip((n-od*1.0)/(1+.10*n)+.5+jt*0,0,1); on[I0]=1; on=on*(1+.9*np.exp(-((n-od)/(4+.12*n))**2)*(od>2)); gb=np.zeros(300,np.float32); np.maximum.at(gb,bb,on.astype(np.float32)); c=pull(t); d=np.linalg.norm(c.p-P[I0]); e=.35+1.*ss(200,2600,d)
        bg=water(c,t,bot='#000207',low='#010812',mid='#021223',top='#041A30',ray=0,turb=.05)*(.6+.5*ss(3,7,t)); ex=430+5200*ss(150,2600,d)
        im,z=draw(M,lambda u:pull(t+u*.02),8,gain=gb*.55*(1-.35*ss(300,2600,d))*(.12+.88*ss(1.0,2.6,t)),g0=srgb('#0E3A60')*(.10+.35*ss(400,2600,d)),g1=1.,sig=(1/ex,1/ex,1/ex),wat=bg*.7,near=1.); im=im[...,:3]+bg*(1-im[...,3:4])
        g=glow(c,P,D_,C*on[:,None],1.5+4.1*ss(200,2600,d),ex,3.4+4*(1-ss(.8,3,t)),halo=.5)
        return film(haze(im+g,.35),i,exp=.35,bloom=.24)
    return f
@shot('4-10',8.96)
def s410():
    M=tube_mesh('full'); P,D_,ph=PB; r=np.random.default_rng(4); C=srgb('#FFD29A')[None]*r.uniform(.7,1.15,(1000,1)); bb=np.minimum((ph/(2*math.pi)*sp.NB).astype(int),299); c0=pull(7.92); dd=np.linalg.norm(P-c0.p,axis=1)+.0*np.abs(P[:,2]+1830); q,z=c0.proj(P); near=np.argsort(dd+np.abs(q[:,1]-560)*2.2)[0]; od=np.abs(np.arange(1000)-near); off=r.uniform(-.25,.25,1000)
    cen=P[max(0,near-5):near+5].mean(0)
    def cam(t):
        k=ss(3.2,8.96,t)*.80; p=c0.p*(1-k)+(cen+(c0.p-cen)/np.linalg.norm(c0.p-cen)*520)*k; a=np.array([0,0,-1830.])*(1-k)+cen*k; return lookcam(p,a,32,0)
    def f(t,i):
        # 遠い灯りから消え、手前の10個が残る
        fr=1.02-1.05*ss(.6,3.4,t); on=1/(1+np.exp(-((fr+off*.10)-od/840.)*60)); on=np.where((np.arange(1000)>=near-5)&(np.arange(1000)<near+5),1.,on); gb=np.zeros(300,np.float32); np.maximum.at(gb,bb,on.astype(np.float32)); c=cam(t)
        bg=water(c,t,bot='#000207',low='#010812',mid='#021223',top='#041A30',ray=0,turb=.05)*1.1; d=np.linalg.norm(c.p-cen); ex=430+5200*ss(150,2600,d)
        im,z=draw(M,c,8,gain=gb*.36,g0=srgb('#0E3A60')*.40,g1=1.,sig=(1/ex,)*3,wat=bg*.7,near=1.); im=im[...,:3]+bg*(1-im[...,3:4])
        s=ss(200,2600,d); g=glow(c,P,D_,C*on[:,None],2.0+3.6*s,ex,3.4*(1+.5*ss(2,6,t)),halo=.5); return film(haze(im+g,.35),i,exp=.35,bloom=.24)
    return f
@shot('5-9',9.83)
def s59():
    M=tube_mesh('full'); r=np.random.default_rng(12); lit=(r.random(300)<.34).astype(np.float32)*r.uniform(.6,1.2,300); 
    for k in(18,19,57,58,59,96,133,134,171,172,209,210,247,284,285): lit[k]=1.3
    P,D_,ph=beads(300); bb=np.minimum((ph/(2*math.pi)*sp.NB).astype(int),299); C=srgb('#FFC98C')[None]*np.ones((300,1))
    def f(t,i):
        k=t/9.83; a=.55+.20*k; d=3250-420*ease(k); c=lookcam((d*math.cos(a),d*math.sin(a),-1500+280*ease(k)),(0,0,-1960+60*k),33,0); z0=np.linspace(-500,-3500,300); fr=-300-3500*ss(-1.5,4.2,t); vis=1/(1+np.exp((fr-z0)/90)); gb=(lit*vis).astype(np.float32); bg=water(c,t,bot='#000206',low='#010A16',mid='#052440',top='#0B4A74',ray=0,turb=.05)*np.linspace(1.5,.5,H)[:,None,None].astype(np.float32); ex=5200
        im,z=draw(M,c,8,gain=gb,g0=srgb('#1A5C90')*(.30+.35*k),g1=.95,sig=(1/ex,)*3,wat=bg*.8,near=1.); im=im[...,:3]+bg*(1-im[...,3:4]); g=glow(c,P,D_,C*(gb[bb])[:,None],5.,ex,1.1,halo=.5); return film(haze(im+g,.4),i,exp=.45,bloom=.24)
    return f
def zup(t):
    """3500mから500mまで昇る"""
    k=min(1,max(0,t/12.96)); s=ss(-.02,1.02,k)*.75+.25*k; return -3440+(3440-560)*s
def gondola_mesh():
    """らせんの外側を下るゴンドラ。長さ10m、太さ5.4m。原点が中心、+xが進む向き"""
    M=Mesh(); n=40; x=np.array([-5,-4.85,-4.4,-3.6,-2.6,2.6,3.6,4.4,4.85,5.]); r=np.array([.05,1.1,1.95,2.5,2.7,2.7,2.5,1.95,1.1,.05]); th=np.linspace(0,2*math.pi,n+1); X,T_=np.meshgrid(x,th,indexing='ij'); Rr=np.broadcast_to(r[:,None],X.shape); V=np.stack([X,Rr*np.cos(T_),Rr*np.sin(T_)],-1); dn=np.gradient(r,x); N_=np.stack([-np.broadcast_to(dn[:,None],X.shape),np.cos(T_),np.sin(T_)],-1); N_/=np.linalg.norm(N_,axis=-1,keepdims=True); m=n+1; i=np.arange(len(x)-1)[:,None]*m+np.arange(n)[None]; q=np.stack([i,i+m,i+m+1,i+1],-1).reshape(-1,4); T=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); v=V.reshape(-1,3); s=(np.cross(v[T[100,1]]-v[T[100,0]],v[T[100,2]]-v[T[100,0]])*N_.reshape(-1,3)[T[100,0]]).sum(); T=T if s>0 else T[:,::-1]; M.add(v,T,0,(.03,.03,.032),(.02,.017,.013),n=N_.reshape(-1,3),a=(.55,.55,.53))
    def patch(x0,x1,a0,a1,rr,c,f=4,k=10,uv=None,p4=(3.2,3.6,.6,1.)):
        a=np.radians(np.linspace(a0,a1,k+1)); P=[]
        for j in range(k): P.append([[x0,rr*math.cos(a[j]),rr*math.sin(a[j])],[x1,rr*math.cos(a[j]),rr*math.sin(a[j])],[x1,rr*math.cos(a[j+1]),rr*math.sin(a[j+1])],[x0,rr*math.cos(a[j+1]),rr*math.sin(a[j+1])]])
        V,T=quads(np.array(P)); M.add(V,T,f|1,(0,0,0),c)
    for s_ in(0,180):
        for w in(-1.72,0,1.72): 
            patch(w-.72,w+.72,s_-24,s_+30,2.74,srgb('#FFC98C')*1.1); patch(w-.80,w+.80,s_-28,s_+34,2.72,(.01,.01,.01),0)
            patch(w-.72,w+.72,s_+17,s_+21,2.76,srgb('#FFE9C8')*2.4,k=2); 
            r=np.random.default_rng(int(w*10)+s_+100); hx_=w+r.uniform(-.4,.4); patch(hx_-.16,hx_+.16,s_-24,s_+2,2.77,srgb('#7A4A22')*.35,k=4); patch(hx_-.09,hx_+.09,s_+2,s_+9,2.77,srgb('#7A4A22')*.35,k=2)
    for x_ in(-2.62,-.86,.86,2.62): patch(x_-.07,x_+.07,0,360,2.80,(.012,.012,.012),0,k=40)
    for y in(-1.0,1.0): P,_=boxes([[4.72,y,-.9]],[[.45,.45,.45]]); v,T=quads(P.reshape(-1,4,3)); M.add(v,T,5,(0,0,0),srgb('#EAF6FF')*9)
    P,_=boxes([[0,0,3.25],[-2.2,0,3.9],[2.2,0,3.9]],[[6.4,.7,.8],[.8,1.6,.9],[.8,1.6,.9]]); v,T=quads(P.reshape(-1,4,3)); M.add(v,T,0,(.02,.02,.02),(.004,.004,.004),a=(.4,.4,.4)); P,_=boxes([[-4.3,0,2.6]],[[.25,.25,.25]]); v,T=quads(P.reshape(-1,4,3)); M.add(v,T,5,(0,0,0),(5.,.3,.15)); return M.done()
def place(M,p,X,Y,Z_):
    o=Mesh(); A=np.stack([X,Y,Z_]); [setattr(o,k,getattr(M,k)) for k in('T','F','C0','C1','U','P4','G','A')]; o.V=M.V@A+p; o.N=(M.N@A.astype(np.float32)).astype(np.float32); return o
def merge(*ms):
    o=Mesh(); n=0; T=[]
    for m in ms: T.append(m.T+n);n+=len(m.V)
    o.T=np.concatenate(T).astype(np.int32); [setattr(o,k,np.concatenate([getattr(m,k) for m in ms])) for k in('V','F','C0','C1','U','P4','G','N','A')]; return o
@shot('5-3',7.88)
def s53():
    b=150; T0=sp.build(b0=b-14,b1=b+26,seg=10,ar=72); GM=gondola_mesh(); D=Dust(2600,((-45,45),(-45,45),(-45,45)),5,v=(.15,.1,.9),size=(.008,.03)); r=np.random.default_rng(8); n=90; pp=r.uniform(-1,1,(n,3))*np.array([70,70,46]); ph=r.uniform(0,6.28,n); ln=r.uniform(.6,2.2,n); gain=np.full(400,.0,np.float32)
    for k in range(b-14,b+27): gain[k]=.05 if k%4 else .22
    def gp(t):
        a=(b+1.2+.62*t-.012*t*t)*2*math.pi/sp.NB; c,o,u,tt=sp.hx(a); q=.62+1.02; d=o*math.cos(q)+u*math.sin(q); p=c+d*(sp.TR+5.4); return p,tt,np.cross(d,tt),d,o,u
    def cam(t):
        p,tt,s_,d,o,u=gp(t*.80+.55); return lookcam(p+tt*(24-3.2*t)+o*(34+1.0*t)+u*(12+.6*t),p+tt*(5.5+.5*t)+u*(-3.6),30,.05-.012*t)
    def f(t,i):
        p,tt,s_,d,o,u=gp(t); G=place(GM,p,tt,s_,d); M=merge(T0,G); c=cam(t); hd=p+tt*5.2-d*.9; L=[(hd,srgb('#DDF0FF')*300,150.,20.,tt*.93-d*.37,24,62),(p-d*2.9,srgb('#FFC98C')*6,40.,6.),(p+s_*5.2+d*1.2,srgb('#FFC98C')*9,40.,5.),(p-s_*5.2+d*1.2,srgb('#FFC98C')*9,40.,5.)]
        bg=np.ones((H,W,3),np.float32)*srgb('#00040A')*np.linspace(1.6,.5,H)[:,None,None].astype(np.float32); g=np.ones(len(gain),np.float32)*gain; im,z=draw(M,lambda u_:cam(t+u_*.5/24),8,gain=np.concatenate([g[:1]*0+1,g[1:]]),g0=srgb('#0E3A60')*.05,g1=1.,sig=(1/90,1/120,1/130),wat=bg,near=.5,lights=L); im=im[...,:3]+bg*(1-im[...,3:4])
        # 前照灯の光の筋
        be=np.zeros((H//4,W//4),np.float32)
        X,Y=np.meshgrid(np.arange(W//4)+.5,np.arange(H//4)+.5); 
        for k in np.linspace(.6,44,46): 
            q,zz=c.proj((hd+(tt*.93-d*.37)*k)[None],W//4,H//4); R=max(1.4,(.35+k*.30)*c.f*(W//4)/max(zz[0],1)); be+=np.exp(-((X-q[0,0])**2+(Y-q[0,1])**2)/(R*R)*1.6)*math.exp(-k/17)/(1+k*.30)
        im=im+cv2.resize(be,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*srgb('#9CCBE6')*.085
        # 光る生き物
        a=np.clip(np.sin(t*1.1+ph*2)*1.3-.35,0,1)*np.clip(t*.8+.2,0,1); P=c.p*0+cam(3.9).p+pp+np.stack([.8*np.sin(t*.5+ph),.8*np.cos(t*.4+ph),.5*np.sin(t*.7+ph)],-1); im=im+glow(c,P,np.tile([[0,0,1.]],(n,1)),srgb('#59D8FF')[None]*a[:,None],.16*ln,70,3.0,front=np.ones(n),halo=.6)
        C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=c.p-cam(3.9).p; lit=lambda P_:np.clip(np.exp(-np.linalg.norm(P_+cam(3.9).p-(p+tt*9),axis=1)/11)*2.2+.02,0,2); return film(haze(im,.40)+snow(D,C2,t,.5,lit=lit,near=1.),i,exp=.5,bloom=.24)
    return f
def upglow(cam,k,tint='#1E86B8',wd=.62,w=W,h=H):
    """真上にだけ、にじむ青"""
    y,x=np.mgrid[0:270,0:480].astype(np.float32); X=(x+.5-240)/(cam.f*480);Y=-(y+.5-135)/(cam.f*480); n=1/np.sqrt(X*X+Y*Y+1); dz=(cam.R[2,0]*X+cam.R[2,1]*Y-cam.R[2,2])*n; a=np.arccos(np.clip(dz,-1,1)); g=(np.exp(-(a/wd)**2)*.75+np.exp(-(a/(wd*.42))**2)*.5)*k; return cv2.resize(g,(w,h),interpolation=cv2.INTER_CUBIC)[...,None]*srgb(tint)+srgb('#000308')
@shot('7-1',12.96)
def s71():
    M=tube_mesh('full'); r=np.random.default_rng(3); lit=np.where(r.random(300)<.82,r.uniform(.5,1.1,300),.08).astype(np.float32); D=Dust(2600,((-60,60),(-60,60),(-60,60)),5,v=(.04,.02,-1.),size=(.02,.06))
    def cam(t): z=zup(t); a=.9+t*.055; return lookcam((62*math.cos(a),62*math.sin(a),z),(26*math.cos(a+2.4),26*math.sin(a+2.4),z+420),19,.06*t)
    def f(t,i):
        c=cam(t); z=c.p[2]; k=ss(-3000,-560,z); bg=upglow(c,.002+.034*k**1.5,wd=.42+.20*k); ex=360+200*k
        im,_=draw(M,lambda u:cam(t+u*.5/24),8,gain=lit,g0=srgb('#2F8CC4')*(.02+.07*k**1.5),g1=1.45,sig=(1/ex,1/(ex*1.05),1/(ex*1.1)),wat=bg*.9,near=1.); im=im[...,:3]+bg*(1-im[...,3:4])
        sn=0
        # 粒はカメラのまわりに巻き付けて流す(箱の外に出ると、遠くに四角いかたまりで見えてしまう)
        for q in range(5): u=t+q/5*.5/24; cc=cam(u); C2=Cam(m=cc.M.copy(),lens=cc.lens); C2.p=np.array([0,0,0.]); sn=sn+snow(D,C2,cc.p[2]*.10,.085+.10*k)/5
        return film(haze(im,.45)+sn,i,exp=.4,bloom=.22)
    return f
if __name__=='__main__': main()
