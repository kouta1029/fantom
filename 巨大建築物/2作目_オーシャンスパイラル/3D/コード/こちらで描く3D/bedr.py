from fx import *
from sea import _bh,_ml,_mip,_slope
"""海底の泥。高さの模様を2枚重ね、灯りと影、にごった水の光の筋を計算する"""
def pnoise(N,L,l0,beta,seed,lmin=0.):
    """くり返してもつなぎ目の出ない模様。l0より長い波は弱める"""
    r=np.random.default_rng(seed); k=np.fft.fftfreq(N,L/N)*1.; KX,KY=np.meshgrid(k,k); K=np.hypot(KX,KY); K[0,0]=1; A=(K**2+(1/l0)**2)**(-beta/2); A[0,0]=0
    if lmin: A*=np.exp(-(K*lmin)**2)
    a=np.fft.ifft2(A*np.exp(2j*math.pi*r.random((N,N)))).real; return (a/a.std()).astype(np.float32)
class Bed:
    def __init__(s,seed=2,LA=44.,LB=4.6,N=2048,nod=900,amp=1.):
        r=np.random.default_rng(seed); s.LA,s.LB=LA,LB; a=pnoise(N,LA,14,2.3,seed)*.060*amp+pnoise(N,LA,1.6,2.0,seed+1)*.0075; px=N/LA; Y,X=np.mgrid[0:N,0:N].astype(np.float32); dark=np.zeros((N,N),np.float32)
        def stamp(x,y,R,f):
            w=int(R*px)+2; i=np.arange(int(x*px)-w,int(x*px)+w+1);j=np.arange(int(y*px)-w,int(y*px)+w+1); d=np.hypot((i[None]-x*px),(j[:,None]-y*px))/(R*px); return np.ix_(j%N,i%N),np.clip(d,0,1),f
        # 巣穴の盛り土と、くぼみ
        for _ in range(150):
            x,y=r.uniform(0,LA,2); R=r.uniform(.12,.50); h=R*r.uniform(.22,.42); q,d,_f=stamp(x,y,R*2,0); a[q]+=h*np.exp(-(d*2)**2*2.2)-h*.75*np.exp(-(d*2/.22)**2)*(r.random()<.6)
        for _ in range(320): x,y=r.uniform(0,LA,2); R=r.uniform(.03,.10); q,d,_f=stamp(x,y,R*2,0); a[q]-=R*.55*np.exp(-(d*2)**2*2); a[q]+=R*.14*np.exp(-((d*2-1.25)/.3)**2); dark[q]=np.maximum(dark[q],.5*np.exp(-(d*2)**2*2.5))
        # はい跡
        t_=np.zeros((N,N),np.float32)
        for _ in range(16):
            x,y=r.uniform(0,LA,2); an=r.uniform(0,6.28); P=[]; k=r.uniform(.4,1.6); w=r.uniform(.03,.07)
            for i in range(int(r.uniform(160,420))): an+=.10*math.sin(i*.07*k)+r.normal(0,.05); x+=.05*math.cos(an);y+=.05*math.sin(an); P.append((x*px,y*px))
            P=np.array(P)
            for ox in(-N,0,N):
                for oy in(-N,0,N): 
                    q=P+[ox,oy]
                    if q.max(0).min()>0 and q.min(0).max()<N: cv2.polylines(t_,[np.round(q*16).astype(np.int32)],False,1.,max(1,int(w*px*2)),cv2.LINE_AA,4)
        g=cv2.GaussianBlur(t_,(0,0),1.3); a-=.016*g; a+=.010*np.clip(cv2.GaussianBlur(t_,(0,0),4.)-g*.8,0,1)
        # 黒い団塊(マンガン)
        nd=np.zeros((N,N),np.float32)
        for _ in range(nod): x,y=r.uniform(0,LA,2); R=np.exp(r.uniform(math.log(.018),math.log(.060))); q,d,_f=stamp(x,y,R*1.3,0); m=np.sqrt(np.clip(1-(d*1.3)**2,0,1)); nd[q]=np.maximum(nd[q],m*R*.75); dark[q]=np.maximum(dark[q],(m>.05)*.80)
        a=a+nd; b=pnoise(N,LB,.10,2.1,seed+5)*.0016+pnoise(N,LB,.9,2.2,seed+6)*.0022; s.a,s.b=a.astype(np.float32),b.astype(np.float32); s.al=np.clip(1-dark+pnoise(N,LA,3.,1.6,seed+7)*.07,.10,1.25).astype(np.float32)
        def pk(h,L): m=_mip(_slope(h,L)); n=[q.shape[0] for q in m]; return np.concatenate([q.reshape(-1,4) for q in m],0),np.cumsum([0]+[q*q for q in n])[:-1].astype(np.int64)
        s.ba,s.oa=pk(s.a,LA); s.bb,s.ob=pk(s.b,LB); m=_mip(np.repeat(s.al[...,None],4,2)); s.bc=np.concatenate([q.reshape(-1,4) for q in m],0); s.hm=float(a.max()+b.max())
    def height(s,x,y): return _hb(s.a,s.LA,s.b,s.LB,np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(y,float)))
    def draw(s,cam,LG,sig,amb=(0,0,0),fog=(0,0,0),tint=(.36,.33,.28),z0=0.,ss=1,w=W,h=H,far=260.,dent=(0,0,0,0),occ=(0,0,0,0)):
        """LG: [(位置,色と強さ,向き,内側の角,外側の角,やわらかさ)]"""
        P,C=pack(LG); return _bed(w,h,ss,cam.R,cam.f,cam.shift[0],cam.shift[1],cam.p[0],cam.p[1],cam.p[2]-z0,s.a,s.LA,s.ba,s.oa,s.b,s.LB,s.bb,s.ob,s.bc,P-np.array([0,0,z0]+[0]*6),C,np.asarray(sig,float),np.asarray(amb,float),np.asarray(fog,float),np.asarray(tint,float),s.hm,far,np.asarray(dent,float),np.asarray(occ,float))
def pack(LG):
    P=[];C=[]
    for p,c,d,a,b,*k in LG: d=np.asarray(d,float); d=d/(np.linalg.norm(d)+1e-9); P.append([*p,*d,math.cos(math.radians(a/2)),math.cos(math.radians(b/2)),k[0] if k else .3]); C.append(c)
    return np.array(P,float).reshape(-1,9),np.array(C,float).reshape(-1,3)
@njit(parallel=True,fastmath=True,cache=True)
def _hb(a,LA,b,LB,x,y):
    o=np.empty(len(x))
    for i in prange(len(x)): o[i]=_bh(a,a.shape[0],LA,x[i],y[i])+_bh(b,b.shape[0],LB,x[i],y[i])
    return o
@njit(fastmath=True,cache=True)
def _bedp(dx,dy,dz,px,cx,cy,cz,ha,LA,ba,oa,hb,LB,bb,ob,bc,LP,LC,sig,amb,fog,tint,hm,far,occ):
    N=ha.shape[0]; nl=len(LP)
    if dz>-1e-4: return fog[0],fog[1],fog[2],1e6
    t=max(0.,(cz-hm)/(-dz)); hit=False; lt=t; g=1.
    if t<far:
        for k in range(70):
            g=cz+dz*t-_bh(ha,N,LA,cx+dx*t,cy+dy*t)
            if g<.0008*t+.0004: hit=True;break
            lt=t; t=t+max(g/(.55-dz),.0025*t+.002)
            if t>far: break
        if hit and g<0:
            lo=lt;hi=t
            for k in range(5):
                mm=(lo+hi)*.5
                if cz+dz*mm-_bh(ha,N,LA,cx+dx*mm,cy+dy*mm)>0: lo=mm
                else: hi=mm
            t=(lo+hi)*.5
    if not hit: t=cz/(-dz)
    if t>far*8: return fog[0],fog[1],fog[2],t
    X=cx+dx*t;Y=cy+dy*t;Z=cz+dz*t; fa=t*px/max(-dz,.03)**.6; lA=math.log2(max(fa/(LA/N),1e-3)); lB=math.log2(max(fa/(LB/N),1e-3))
    s1=_ml(ba,oa,N,LA,X,Y,lA);s2=_ml(bb,ob,N,LB,X,Y,lB); al=_ml(bc,oa,N,LA,X,Y,lA)[0]; nx=-(s1[0]+s2[0]);ny=-(s1[1]+s2[1]); mm=1/math.sqrt(nx*nx+ny*ny+1);nx=nx*mm;ny=ny*mm;nz=mm
    ao=min(1.2,max(.45,1+(_bh(ha,N,LA,X,Y)-.25*(_bh(ha,N,LA,X+.12,Y)+_bh(ha,N,LA,X-.12,Y)+_bh(ha,N,LA,X,Y+.12)+_bh(ha,N,LA,X,Y-.12)))*18)); e0=amb[0]*ao;e1=amb[1]*ao;e2=amb[2]*ao
    for j in range(nl):
        lx=LP[j,0]-X;ly=LP[j,1]-Y;lz=LP[j,2]-Z; d2=lx*lx+ly*ly+lz*lz;d=math.sqrt(d2);lx=lx/d;ly=ly/d;lz=lz/d; sp_=-(lx*LP[j,3]+ly*LP[j,4]+lz*LP[j,5]); sp_=min(1.,max(0.,(sp_-LP[j,7])/(LP[j,6]-LP[j,7]+1e-6)))
        if sp_<=0: continue
        sp_=sp_*sp_*(3-2*sp_); co=max(0.,nx*lx+ny*ly+nz*lz)
        if co<=0: continue
        sh=1.; u=.02
        for k in range(16):
            gg=Z+lz*u+.004-_bh(ha,N,LA,X+lx*u,Y+ly*u); sh=min(sh,max(0.,.5+gg/(u*.10+.004)*.5)); u=u*1.42
            if sh<=0 or lz*u>.6: break
        if occ[3]>0:
            qx=occ[0]-X;qy=occ[1]-Y;qz=occ[2]-Z; vv=qx*lx+qy*ly+qz*lz
            if 0<vv<d: r2=math.sqrt(max(0.,qx*qx+qy*qy+qz*qz-vv*vv)); sh=sh*min(1.,max(0.,(r2-occ[3]*.80)/(occ[3]*.45)))
        kk=sp_*co*sh/(d2+LP[j,8]**2); e0+=LC[j,0]*kk*math.exp(-d*sig[0]);e1+=LC[j,1]*kk*math.exp(-d*sig[1]);e2+=LC[j,2]*kk*math.exp(-d*sig[2])
    t0=math.exp(-t*sig[0]);t1=math.exp(-t*sig[1]);t2=math.exp(-t*sig[2]); return e0*al*tint[0]*t0+fog[0]*(1-t0),e1*al*tint[1]*t1+fog[1]*(1-t1),e2*al*tint[2]*t2+fog[2]*(1-t2),t
@njit(parallel=True,fastmath=True,cache=True)
def _bed(w,h,ss,R,f,sx,sy,cx,cy,cz,ha,LA,ba,oa,hb,LB,bb,ob,bc,LP,LC,sig,amb,fog,tint,hm,far,dent,occ):
    out=np.zeros((h,w,3),np.float32); dep=np.zeros((h,w),np.float32); px=1/(f*w)
    for y in prange(h):
        for x in range(w):
            for q in range(ss):
                ox=((q*.754877666+.5)%1.);oy=((q*.569840296+.5)%1.); a=(x+ox-w/2+sx*w)/(f*w); b=-(y+oy-h/2-sy*w)/(f*w); n=1/math.sqrt(a*a+b*b+1); dx=(R[0,0]*a+R[0,1]*b-R[0,2])*n;dy=(R[1,0]*a+R[1,1]*b-R[1,2])*n;dz=(R[2,0]*a+R[2,1]*b-R[2,2])*n
                r=_bedp(dx,dy,dz,px,cx,cy,cz,ha,LA,ba,oa,hb,LB,bb,ob,bc,LP,LC,sig,amb,fog,tint,hm,far,occ); out[y,x,0]+=r[0]/ss;out[y,x,1]+=r[1]/ss;out[y,x,2]+=r[2]/ss;dep[y,x]+=r[3]/ss
    return out,dep
@njit(fastmath=True,cache=True)
def _volp(dx,dy,dz,cx,cy,cz,T,LP,LC,sig,den,n,t_,nk):
    r=g=q=0.; nl=len(LP)
    for k in range(n):
        u0=(k/n)**1.7*T;u1=((k+1)/n)**1.7*T;u=(u0+u1)*.5;X=cx+dx*u;Y=cy+dy*u;Z=cz+dz*u; e0=e1=e2=0.
        for j in range(nl):
            lx=X-LP[j,0];ly=Y-LP[j,1];lz=Z-LP[j,2]; d2=lx*lx+ly*ly+lz*lz;d=math.sqrt(d2)+1e-6; sp_=(lx*LP[j,3]+ly*LP[j,4]+lz*LP[j,5])/d; sp_=min(1.,max(0.,(sp_-LP[j,7])/(LP[j,6]-LP[j,7]+1e-6)))
            if sp_<=0: continue
            sp_=sp_*sp_*(3-2*sp_); mu=(lx*dx+ly*dy+lz*dz)/d; ph=.45+.9*max(0.,-mu)**3+.5*max(0.,mu)**6; v=sp_*ph/(d2+LP[j,8]**2+.02); e0+=LC[j,0]*v*math.exp(-d*sig[0]);e1+=LC[j,1]*v*math.exp(-d*sig[1]);e2+=LC[j,2]*v*math.exp(-d*sig[2])
        if e0+e1+e2>1e-7: vv=max(0.,den*(u1-u0)*(1+nk*(fbm(X*.55+t_*.10,Y*.55+Z*.8,71,3)-.5)*2.6)); r+=e0*vv*math.exp(-u*sig[0]);g+=e1*vv*math.exp(-u*sig[1]);q+=e2*vv*math.exp(-u*sig[2])
    return r,g,q
@njit(parallel=True,fastmath=True,cache=True)
def _vol(w,h,R,f,sx,sy,cx,cy,cz,dep,LP,LC,sig,den,far,n,t_,nk):
    """にごりに浮かぶ光の筋(小さい画面で計算)"""
    out=np.zeros((h,w,3),np.float32)
    for y in prange(h):
        for x in range(w):
            a=(x+.5-w/2+sx*w)/(f*w); b=-(y+.5-h/2-sy*w)/(f*w); m=1/math.sqrt(a*a+b*b+1); dx=(R[0,0]*a+R[0,1]*b-R[0,2])*m;dy=(R[1,0]*a+R[1,1]*b-R[1,2])*m;dz=(R[2,0]*a+R[2,1]*b-R[2,2])*m
            r=_volp(dx,dy,dz,cx,cy,cz,min(dep[y,x],far),LP,LC,sig,den,n,t_,nk); out[y,x,0]=r[0];out[y,x,1]=r[1];out[y,x,2]=r[2]
    return out
def vol(cam,dep,LG,sig,den=.02,far=80.,n=36,t=0.,nk=1.,k=4,z0=0.):
    P,C=pack(LG); w,h=W//k,H//k; d=cv2.resize(np.minimum(dep,1e5),(w,h),interpolation=cv2.INTER_NEAREST); o=_vol(w,h,cam.R,cam.f,cam.shift[0],cam.shift[1],*cam.p,d,P,C,np.asarray(sig,float),den,far,n,t,nk); return cv2.resize(cv2.GaussianBlur(o,(0,0),1.2),(W,H),interpolation=cv2.INTER_CUBIC)
def litdust(LG,sig):
    """粒の明るさ。灯りの中だけ光る。DustのlitにわたすP→明るさ"""
    P,C=pack(LG); C=C.mean(1); s=float(np.mean(sig))
    def f(p):
        o=0
        for q,c in zip(P,C): l=p-q[:3]; d=np.linalg.norm(l,axis=1)+1e-6; a=(l*q[3:6]).sum(1)/d; a=np.clip((a-q[7])/(q[6]-q[7]+1e-6),0,1); o=o+c*a*a*(3-2*a)/(d*d+q[8]**2+.02)*np.exp(-d*s)
        return o
    return f
if __name__=='__main__':
    from PIL import Image
    t0=time.time(); B=Bed(); print('準備',round(time.time()-t0,1),B.a.min(),B.a.max(),B.hm); sg=(1/9.,1/22.,1/24.); WL=srgb('#EAF4FF')
    for n,(c,LG) in dict(a=(lookcam((0,-7,1.6),(0,3,.2),24),[((1.6,-6.5,3.2),WL*120,(-.1,.8,-.42),30,62),((-2.,-6.5,3.),WL*70,(.05,.8,-.5),26,56)]),b=(lookcam((0,-3,.7),(0,0,.1),35),[((2.2,-1.,1.6),WL*30,(-1.6,1.4,-1.3),40,80)])).items():
        t0=time.time(); im,z=B.draw(c,LG,sg,fog=srgb('#01060A'),ss=2); t1=time.time(); v=vol(c,z,LG,sg,.030); im=im+v; print(n,round(t1-t0,2),round(time.time()-t1,2)); Image.fromarray(film(im,0,exp=0,bloom=.2)).save(f'still/bed_{n}.jpg',quality=93)
