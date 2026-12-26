from c_sea import *
from fx import *
import port as pt
from port import above
from c_sea import headup
"""海面のカット(続き)"""
def undersea(cam,g1=1.,sig=(1/20,1/42,1/52),up=UP,g0=0.,n=4):
    """上から見下ろした水の中の街。水の中を通る長さだけ弱める"""
    M=head(1); im,z=draw(M,cam,n,g0=srgb('#7FB8D0')*g0,g1=g1,near=2.); X=((np.arange(W)+.5-W/2)/(cam.f*W))[None];Y=(-(np.arange(H)+.5-H/2)/(cam.f*W))[:,None]; n_=1/np.sqrt(X*X+Y*Y+1); R=cam.R; dx=(R[0,0]*X+R[0,1]*Y-R[0,2])*n_;dy=(R[1,0]*X+R[1,1]*Y-R[1,2])*n_;dz=(R[2,0]*X+R[2,1]*Y-R[2,2])*n_; t0=np.where(dz<-1e-4,cam.p[2]/np.maximum(-dz,1e-4),0); ox,oy,oz=cam.p[0],cam.p[1],cam.p[2]-(CZ+up); B=ox*dx+oy*dy+oz*dz; D=B*B-(ox*ox+oy*oy+oz*oz-250.**2); t1=np.where(D>0,-B-np.sqrt(np.maximum(D,0)),1e5); d=np.clip(t1-t0,0,None); k=np.exp(-d[...,None]*np.asarray(sig,np.float32)); return (im[...,:3]*k*(t1<9e4)[...,None]*(dz<-.002)[...,None]).astype(np.float32)
@shot('1-2',7.42)
def s12():
    S=ocean('p',wind=4.5,ang=1.0,amp=.8,seed=11); P=dusk(hor='#E0733C',mid='#6E5168',zen='#101A30',opp='#3A3850',k=.42,glow=.9,cov=.48,el=-2.2,az=9,cg=1.1); Wt=watP('#041420','#0C3038',.35,.5,5e-5); PM=pt.sunny(pt.build(),4,9); PU=pt.above(PM); HU=pt.above(head(1)); ga=np.radians(np.arange(180)*2+1); od=np.abs((ga-math.radians(-90)+math.pi)%(2*math.pi)-math.pi)/math.pi; r=np.random.default_rng(3); jt=r.uniform(0,.35,180); N=1
    def cam(t):
        k=ss(.9,8.3,t)**1.15; z=ZE+246*k; y=-356-330*k+2.2*min(t,2.); x=-9+58*k; g=np.array([4.,-150.,ZE+2.0])*(1-k)+np.array([10,-40,-8.])*k; return lookcam((x,y,z),g,20+3*k,0)
    def f(t,i):
        c=cam(t); S.at(t+3); on=np.clip((t-(.5+4.3*od+jt))/.35,0,1); w=on*on*(3-2*on)*(1+.5*np.exp(-((t-(.7+4.3*od+jt))/.25)**2)); 
        g0=srgb('#8A86A8')*.30+srgb('#FF9A60')*.05
        # 街の組(0..600)と港の組(1..180, 400..)は番号が重なるので、別々に描いて重ねる
        a,z=draw(HM,lambda u:cam(t+u*.02),8,g0=g0,g1=1.5,near=2.); g_,gz=draw(ghead(),c,4,g0=g0*.35,near=2.); a=a.copy(); a[...,:3]=a[...,:3]*(1-.06*g_[...,3:4])+g_[...,:3]
        gp=np.ones(int(PM.G.max())+1,np.float32); gp[1:181]=w; gp[0]=1; b,zb=draw(PM,lambda u:cam(t+u*.02),8,g0=g0,g1=1.,gain=gp,near=.4); v=cv2.blur((zb<z).astype(np.float32),(3,3))[...,None]*b[...,3:4]; o=a*(1-v)+np.concatenate([b[...,:3]/np.maximum(b[...,3:4],1e-3),np.ones_like(v)],-1)*v; z=np.where(v[...,0]>.4,zb,z)
        m1,_=draw(HU,c,3,g0=g0,g1=1.5,near=2.,mirror=True); m2,_=draw(PU,c,4,g0=g0,g1=1.,gain=gp,near=.4,mirror=True); mi=m1*(1-m2[...,3:4])+m2
        ud=undersea(c,1.9*ss(0,3,t)+.2); im,_=comp_sea(S,c,P,Wt,o,z,mi,und=ud,ss=2,ring=(0,0,RW,4.,.30)); return film(haze(im,.22),i,exp=.55,bloom=.24,con=1.08,sat=1.15)
    HM=head(1); return f
ZE=pt.ZD+1.75
@shot('2-8a',3.29)
def s28a():
    """夜の嵐。波をかぶる屋根"""
    S=ocean('st',wind=17,ang=1.2,amp=1.0,lam=1.25,seed=9,swell=5.); P=skyP('#1B2530','#121B26','#0A1018','#8FB0D0',.12,30,-150,.72,'#0A0F16','#3A4A5C','#141C26',.60); Pf=skyP('#8FA6BC','#7C93AB','#4A6078','#DCEBFF',1.2,40,24,.70,'#3A4654','#C6D8EC','#5A6A7C',1.); Wt=watP('#010A12','#06262E',.86,.5,3.0e-4,fc=.35); Wf=watP('#0A2430','#1C5660',.86,1.4,2.4e-4,fc=1.0); M=head(1); HU=headup(1); G=ghead(); r=np.random.default_rng(8); n=2600; sa=math.radians(-90)+r.normal(0,.62,n); st=r.uniform(-1.6,3.3,n); sv=r.uniform(6,21,n); so=r.uniform(-3,7,n); sr=np.exp(r.uniform(math.log(.25),math.log(2.6),n)); bs=np.array([fbm(a*3.1+7,b*.8,19,3) for a,b in zip(sa,st)]); al=np.clip((bs-.46)*7,0,1)
    def cam(t): return lookcam((-26+4*t,-282+3*t,3.4+1.1*math.sin(t*1.7+.6)),(4,-120,17+1.4*math.sin(t*1.3)),25,.05*math.sin(t*1.5+.4))
    def f(t,i):
        c=cam(t); S.at(t+5); fl=max(math.exp(-max(0,t-1.55)/.10)*(t>=1.55),.8*math.exp(-max(0,t-1.80)/.22)*(t>=1.80)); q=(1-fl); p_=P*q+Pf*fl; p_[12:17]=(Pf if fl>.25 else P)[12:17]; w_=Wt*q+Wf*fl; g0=srgb('#7C98B0')*(.16+1.3*fl)
        o,z=draw(M,c,8,g0=g0,g1=2.6,near=2.); g_,gz=draw(G,c,4,g0=g0*.7,near=2.); o=o.copy(); o[...,:3]=o[...,:3]*(1-.06*g_[...,3:4])+g_[...,:3]; mi,_=draw(HU,c,4,g0=g0*.6,g1=2.6,near=2.,mirror=True); im,zs=comp_sea(S,c,p_,w_,o,z,mi,ss=2,ring=(0,0,RW,14.,1.0)); im=np.nan_to_num(im,posinf=0,neginf=0)
        # 屋根に当たって上がるしぶき
        u=t-st; k=(u>0)&(u<2.6); ps=np.stack([(RW+1+so*u*.4)*np.cos(sa)+4.5*u*u*.5,(RW+1+so*u*.4)*np.sin(sa)+2.*u,1.+sv*u-4.9*u*u],-1)[k]; R=(sr*(.6+1.5*u))[k]; A=(al*np.clip(u*6,0,1)*np.clip(1.3-u*.55,0,1)*.17/(1+.35*u))[k]; mk=ps[:,2]>-1; im=puffs(im.astype(np.float32),c,ps[mk],R[mk],A[mk],srgb('#9FB4C6')*(.11+.9*fl),zs)
        im=im+rain(t,1,1600,.40,42,.035+.10*fl)*srgb('#B8CCDC'); return film(im,i,exp=1.05-.35*fl,bloom=.22,con=1.10,sat=1.10)
    return f
def puffs(im,cam,P,R,A,col,zs=None):
    """やわらかい水煙の粒"""
    q,z=cam.proj(P,W,H); o=np.argsort(-z); B=im.copy(); 
    for i in o:
        if z[i]<2: continue
        r=R[i]*cam.f*W/z[i]; x,y=q[i]
        if r<.7 or r>400 or x<-r or y<-r or x>W+r or y>H+r: continue
        x0,x1,y0,y1=max(0,int(x-r)),min(W,int(x+r)+2),max(0,int(y-r)),min(H,int(y+r)+2)
        if x1<=x0 or y1<=y0: continue
        d=((np.arange(x0,x1)+.5-x)[None]**2+(np.arange(y0,y1)+.5-y)[:,None]**2)/(r*r); a=np.clip(1-d,0,1)**1.6*A[i]
        if zs is not None: a=a*(zs[y0:y1,x0:x1]>z[i]-1)
        a=a[...,None].astype(np.float32); B[y0:y1,x0:x1]=B[y0:y1,x0:x1]*(1-a)+col*a
    return B
def cranes(n=6,R=262.,h=58.,t=0.,sw=.5,z=4.):
    """回るクレーン"""
    M=Mesh(); A=[];B=[];r=[]
    for k in range(n):
        a=k/n*2*math.pi+.35; b=np.array([R*math.cos(a),R*math.sin(a),z]); th=a+math.pi+sw*math.sin(t*.55+k*1.9); d=np.array([math.cos(th),math.sin(th),0]); s=np.array([-d[1],d[0],0]); top=b+[0,0,h]
        for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): A.append(b+[x*1.5,y*1.5,0]);B.append(top+[x*1.5,y*1.5,0])
        for j in range(int(h/4)): u=j*4; g=[(-1.5,-1.5),(1.5,-1.5),(1.5,1.5),(-1.5,1.5)]; 
        for j in range(int(h/4)):
            for e in range(4): p,q=g[e],g[(e+1)%4]; A.append(b+[p[0],p[1],j*4]);B.append(b+[q[0],q[1],j*4+4])
        J=62.; ap=top+[0,0,9]
        for o in(-1.2,1.2): A.append(top+s*o-d*18);B.append(top+s*o+d*J)
        A.append(top+[0,0,2.2]);B.append(top+d*J+[0,0,1.2])
        for j in range(16): p=top+d*(j*J/16); A+=[p+s*1.2,p-s*1.2];B+=[p+d*J/32+[0,0,2.1],p+d*J/32+[0,0,2.1]]; A+=[p+d*J/32+[0,0,2.1]]*2;B+=[p+d*J/16+s*1.2,p+d*J/16-s*1.2]
        A+=[ap,ap,top,top];B+=[top+d*J*.72+[0,0,2],top-d*17,ap,ap]
        hk=top+d*(26+14*math.sin(t*.4+k)); A.append(hk);B.append(hk-[0,0,24+9*math.sin(t*.7+k*2)])
        P,_=boxes([top-d*16-[0,0,1.8],top+[0,0,1.6]],[[5,5,4.],[3.6,3.6,3.2]],[th,th]); v,q_=quads(P.reshape(-1,4,3)); M.add(v,q_,1,(.12,.12,.12),a=(.3,.3,.3))
        P,_=boxes([hk-[0,0,24+9*math.sin(t*.7+k*2)]],[[9,1.2,6]],[th+.6]); v,q_=quads(P.reshape(-1,4,3)); M.add(v,q_,1,(.10,.10,.10))
    q=bars(np.array(A),np.array(B),.17,4); v,q_=quads(q.reshape(-1,4,3)); M.add(v,q_,0,np.array([.40,.26,.05])*.55,a=(.4,.3,.1)); return M
def pontoon(R,w=22.,z0=-3.5,z1=4.):
    M=Mesh(); A=np.linspace(0,2*math.pi,361)
    for a_,b_,up in(((R,z1),(R+w,z1),1),((R+w,z1),(R+w,z0),.5),((R,z0),(R,z1),.4),((R+w,z0),(R,z0),.15)): Pp=np.stack([np.stack([r*np.cos(A),r*np.sin(A),0*A+z],-1) for r,z in(a_,b_)],1); V,T=pt.grid(Pp); M.add(V,T,1,np.array([.30,.29,.27])*up,uv=np.stack([np.repeat(A*R,2),np.tile([0,w],361)],-1)[T],a=(.35,.34,.32))
    r=np.random.default_rng(3); n=150; a=r.uniform(0,6.283,n); s=np.stack([r.uniform(3,13,n),r.uniform(2.5,5,n),r.uniform(2,6,n)],-1); P,_=boxes(np.stack([(R+w*.55)*np.cos(a),(R+w*.55)*np.sin(a),z1+s[:,2]/2],-1),s,a+1.57); v,t=quads(P.reshape(-1,4,3)); c=np.array([(.30,.09,.04),(.05,.12,.20),(.32,.30,.27),(.35,.24,.04)])[r.integers(0,4,n)]*.55; M.add(v,t,1,np.tile(np.repeat(c,6,0),(2,1))[:,None]*np.ones((1,3,1))); return M
@shot('2-10',9.0)
def s210():
    """海面で造りながら、少しずつ沈める(早回し)"""
    S=ocean('k',wind=3.4,ang=1.1,amp=float(os.environ.get('AMP','.06')),seed=21); M0=city(0); zc=M0.V[:,2][M0.T].max(1)-(CZ-250); od=np.argsort(zc,kind='stable'); zs_=zc[od]; f_=['T','F','C0','C1','U','P4','G','N','A']; M0s=Mesh(); M0s.V=M0.V; [setattr(M0s,k,getattr(M0,k)[od]) for k in f_]; C0d=M0s.C0+M0s.A[:,None]*.22   # 水上に出た部分は、骨組みの裏側にも空と海の照り返しを足す
    def part(h,dz,day=0):
        k=np.searchsorted(zs_,h); o=Mesh(); o.V=M0s.V+np.array([0,0,dz]); [setattr(o,n,getattr(M0s,n)[:k]) for n in f_]; o.C0=C0d[:k] if day else o.C0; return o
    def cam(t,h=None):
        a=-1.62+.16*ease(t/9.); d=545-25*t/9.; x,y=d*math.cos(a),d*math.sin(a)
        if h is None: h=cam.h
        return lookcam((x,y,h+.012+.022*math.sin(t*.9)),(0,0,-46),19,.008*math.sin(t*.8))
    Wt=watP('#04324E','#1E8C94',.56,4.,6e-5,fc=1.0)
    def f(t,i):
        k=t/9.; h=118+235*ss(-.3,9.6,t); top=30+4*math.sin(t*.9); dz=top-(CZ-250+h); T_=t*5; S.at(t*1.6+5); a_=-1.62+.16*ease(t/9.); d_=545-25*t/9.-.3; cam.h=max(.026,.55*float(S.height(d_*math.cos(a_),d_*math.sin(a_))[0]));   # 平均の海面より下がらない(下がると、水上の部分が透けて見えてしまう)
        c=cam(t); P=skyP('#D6E4EA','#93B8D2','#3E74AC','#FFF2DC',.9,26+10*k,-52+10*k,.55,'#8C9BAA','#FFFFFF','#B9CEDC',.95,1.15); P[23]=t*26
        rr=math.sqrt(max(1,250**2-(h-250)**2)); K=cranes(6,rr+18,54,T_*.35,.5).done() if False else merge(pontoon(rr+5).done(),cranes(6,rr+17,54,T_*.35).done()); B=part(h,dz); L=S.lens(c,.30); un=np.clip(L/.004*.5+.5,0,1)[...,None]; g0=srgb('#E4EEF4')*1.15; out=None; sun=(np.array([-2600.,-1500,2100]),srgb('#FFF0D8')*7.5e6*1.,9000.,1.)
        if un.min()<1:
            BK=merge(part(h,dz,1),K); o,z=draw(BK,c,8,g0=g0,g1=.25,near=2.,lights=[sun]); mi,_=draw(above(BK),c,4,g0=g0,g1=.25,near=2.,mirror=True); out,_=comp_sea(S,c,P,Wt,o,z,mi,ss=2,ring=(0,0,rr+26,7.,.55)); out=np.nan_to_num(out,posinf=0,neginf=0)
        if un.max()>0:
            ex=420; sg=(1/(ex*.55),1/(ex*1.05),1/(ex*1.15)); bg=sea(c,t*2,bot='#012A44',low='#0A5A7E',mid='#2C96B4',top='#8FDCE4',ray=.16,rs=34)*1.0; im,z=draw(merge(B,K),lambda u:cam(t+u*.02),8,g0=srgb('#C4ECF4')*1.7,g1=.6,sig=sg,wat=bg,near=1.); a=im[...,3:4]; im=im[...,:3]+bg*(1-a); mi,_=draw(B,c,4,g0=srgb('#C4ECF4')*1.2,g1=.5,sig=sg,wat=bg*.7,near=1.,mirror=True); sf,sz=S.under(c,P,bg,(1/(ex*.4),1/(ex*.7),1/(ex*.75)),k=1.0,ss=2,mir=mi,mc=(0,0),deep=srgb('#0A4660')); sf=np.where(np.isfinite(sf),sf,bg); fr=1/np.sqrt(((np.arange(W)+.5-W/2)[None]/(c.f*W))**2+((np.arange(H)+.5-H/2)[:,None]/(c.f*W))**2+1); v=cv2.blur((z<sz*fr).astype(np.float32),(3,3))[...,None]*(a>.02); im=im*v+sf*(1-v)
            if out is None: out=im
            else: d,b=meniscus(L,.0055); out=out*(1-un)+im*un; out=out*(1-.60*d)+b*un*srgb('#E8F6FA')*.24
        return film(out,i,exp=-.05,bloom=.18,con=1.08,sat=1.12)
    return f

def hull(M,L=58.,B=6.2,z0=-3.4,pos=(0,0),ang=0.,col=(.05,.055,.06)):
    """試験船の船底(水の中から見る)"""
    n=61; x=np.linspace(-1,1,n); hb=B*np.clip(1-np.maximum(0,(x-.2)/.8)**2.2,0,1)*np.clip(1-np.maximum(0,(-x-.8)/.2)**2*.45,0,1); ca,sa=math.cos(ang),math.sin(ang); u=np.linspace(-1,1,25); P=np.stack([np.stack([x*L/2,hb*s,z0*np.clip(1-abs(s)**3.2,0,1)*np.clip(1-np.maximum(0,(x-.55)/.45)**1.6*.75,0,1)*np.clip(1-np.maximum(0,(-x-.6)/.4)**1.5*.6,0,1)+3.*(abs(s)>.999)],-1) for s in u],1); P=np.stack([P[...,0]*ca-P[...,1]*sa+pos[0],P[...,0]*sa+P[...,1]*ca+pos[1],P[...,2]],-1); V,T=pt.grid(P); N=np.zeros_like(V); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); [np.add.at(N,T[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; N*=np.sign((N*(V-np.array([pos[0],pos[1],2.]))).sum(1,keepdims=True)+1e-9); up=np.clip(.55-.45*N[:,2]*-1,.1,1); M.add(V,T,1|32,np.asarray(col)*(.35+.9*np.clip(1+N[:,2],0,1))[:,None],0*V,n=N,a=col)
    for s in(-1,1): P_,_=boxes([[-L*.40*ca-s*1.3*-sa+pos[0],-L*.40*sa-s*1.3*ca*-1+pos[1],z0*.55]],[[2.2,.5,.5]],[ang]); v,t=quads(P_.reshape(-1,4,3)); M.add(v,t,1,(.05,.045,.03))
    return M
def testball(p,rot=0.):
    """コンクリートの球(直径1.7m)。帯の鎖と重り"""
    M=Mesh(); L_,T=ico(20); th=np.arctan2(L_[:,1],L_[:,0]); uv=np.stack([th*1.2,L_[:,2]*1.4],-1)[T]; w=(uv[:,:,0].max(1)-uv[:,:,0].min(1))>3; uv[w,:,0]=np.where(uv[w,:,0]<0,uv[w,:,0]+2*math.pi*1.2,uv[w,:,0]); up=np.clip(L_[:,2]*.5+.55,.12,1); M.add(L_*.85+p,T,16,np.array([.44,.43,.41])*up[:,None],(0,0,0),uv=uv*2.4,n=L_,a=(.42,.41,.39)); A=[];B=[]
    a=np.linspace(0,2*math.pi,49); ring=lambda r,z:np.stack([r*np.cos(a),r*np.sin(a),0*a+z],-1); 
    for r,z in((.875,0.),(.62,.62),(.62,-.62)): q=ring(r,z)+p; A.append(q[:-1]);B.append(q[1:])
    for k in range(6): b=k/6*2*math.pi+rot; z=np.linspace(-1.2,1.2,15); q=np.stack([.878*np.cos(z)*math.cos(b),.878*np.cos(z)*math.sin(b),.878*np.sin(z)],-1)+p; A.append(q[:-1]);B.append(q[1:])
    q=bars(np.concatenate(A),np.concatenate(B),.022,6); v,t=quads(q.reshape(-1,4,3)); M.add(v,t,0,(.06,.055,.05),a=(.2,.19,.18)); z=np.arange(0,2.4,.12); b=np.stack([0*z,0*z,-.85-z],-1)+p; q=bars(b[:-1],b[1:],.028,5); v,t=quads(q.reshape(-1,4,3)); M.add(v,t,0,(.05,.045,.04)); P_,_=boxes([p+np.array([0,0,-3.6])],[[.95,.95,.7]],[.4]); v,t=quads(P_.reshape(-1,4,3)); M.add(v,t,1|32,np.array([.20,.19,.18])*np.repeat([.25,1.,.55,.55,.55,.55],1)[np.tile(np.arange(6),2)][:,None,None]*np.ones((1,3,3))); return M
@shot('6-10a',5.5)
def s610():
    """1971年の再現。船から放された球が、沈んでくる"""
    S=ocean('u',wind=6.,ang=.7,amp=.8,seed=31); P=skyP('#CFE3EE','#8FBBDD','#2F6DB0','#FFF4E0',1.4,62,18,.40,'#A9B7C6','#FFFFFF','#BFD6E6',1.,1.2); H_=hull(Mesh(),L=52.,B=5.6,z0=-3.2,pos=(5.5,22.),ang=.50,col=(.022,.026,.03)).done(); B=Rise(3600,((-.55,.55),(-.55,.55),(0,9.)),3,r=(.0025,.024),v=(1.0,2.4),wob=.14); D=Dust(1300,((-9,9),(-9,9),(-9,9)),3,v=(.04,.02,.03),size=(.003,.012)); r=np.random.default_rng(5); spl=r.normal(0,1,(2600,3))*np.array([.75,.75,.55]); sr=np.exp(r.uniform(math.log(.003),math.log(.045),2600)); sv=r.uniform(.3,1.4,2600)
    T0=.55
    def zb(t): u=max(0,t-T0); return 1.6-2.35*u-.10*u*u if u>0 else 9.
    def cam(t): k=t/5.5; return lookcam((-1.2+.5*k,-1.5,-10.2-1.1*k),(-.55+.2*k,9.0,-1.6-4.2*ss(1.2,5.6,t)),18,.03*math.sin(t*.7))
    def f(t,i):
        c=cam(t); S.at(t+3); ex=26.; sg=(1/(ex*.30),1/(ex*.95),1/(ex*1.15)); bg=sea(c,t,bot='#00121F',low='#02304A',mid='#0B6A8E',top='#4FC0D2',ray=.34,rs=20)*.95; p=np.array([-1.0+.25*math.sin(t*1.1),8.6,zb(t)]); M=merge(H_,testball(p,t*.5).done()) if t>T0 else H_
        cx=.5+.5*math.sin(t*2.); im,z=draw(M,lambda u:cam(t+u*.02),8,g0=srgb('#CDEFF6')*1.15,g1=0,sig=sg,wat=bg,near=.4,lights=[(np.array([2.,6.,26.]),srgb('#D8F6FA')*520,60.,2.)]); a=im[...,3:4]; im=im[...,:3]+bg*(1-a)
        sf,sz=S.under(c,P,bg,sg,k=.80,ss=2,deep=srgb('#033048')); sf=np.where(np.isfinite(sf),np.minimum(sf,9),bg); fr=1/np.sqrt(((np.arange(W)+.5-W/2)[None]/(c.f*W))**2+((np.arange(H)+.5-H/2)[:,None]/(c.f*W))**2+1); v=cv2.blur((z<sz*fr).astype(np.float32),(3,3))[...,None]*(a>.02); im=im*v+sf*(1-v)
        if t>T0:
            u=t-T0-.6; pp,rr,e=B.at(t,(0,0,0)); wd_=1+.22*pp[:,2:3]; pp[:,:2]*=wd_; pp=pp+np.array([p[0],p[1],p[2]+.4]); e=e*np.exp(-(pp[:,2]-p[2])/5.); im=bubbles(im.astype(np.float32),c,pp,rr,e*.8*ss(-.2,.8,u),srgb('#D8F6FA')*.55,srgb('#2A8AA4')*.10,near=.5,fog=16,vel=(0,0,2*.5/24))
            if u>-.1: q=spl*(1+.6*max(u,0))+np.array([p[0],p[1],-1.1-.6*ss(0,1,u)]); q[:,2]=np.minimum(q[:,2]+sv*max(u,0)*.55,-.06); im=bubbles(im.astype(np.float32),c,q,sr,.85*ss(-.1,.15,u)*(1-ss(1.2,3.4,u)),srgb('#E8FBFF')*.8,srgb('#2A8AA4')*.10,near=.5,fog=18)
        C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=c.p*0+np.array([0,0,(c.p[2]+10)*.8]); im=im+snow(D,C2,t,.10); return film(haze(im,.18),i,exp=.10,bloom=.24,con=1.12,sat=1.05)
    return f

DAY=dict(hor='#D3E6F0',mid='#8DBADC',zen='#2C68AC',sun='#FFF4E0',glow=1.0,el=46,az=38,cov=.50,cs='#A3B4C4',cl='#FFFFFF',opp='#BFD8E8',k=1.,cg=1.2)
def day(**a): q=dict(DAY); q.update(a); return skyP(*[q[k] for k in('hor','mid','zen','sun','glow','el','az','cov','cs','cl','opp','k','cg')])
WD=lambda **a:watP(a.get('deep','#04324E'),a.get('sss','#1E8C94'),a.get('foam',.64),a.get('glit',7.),6e-5,fc=1.15)
SCL=H/720
def disc(r): n=int(math.ceil(r)); y,x=np.mgrid[-n:n+1,-n:n+1]; k=np.clip(r+.5-np.hypot(x,y),0,1).astype(np.float32); return k/k.sum()
def dofbg(im,co):
    """ピントより奥だけをぼかす。手前の物の色が、奥のぼけに混ざらないようにする"""
    m=(co>.7*SCL).astype(np.float32); o=im; pv=.7*SCL
    for r in(2.2,5.,9.5):
        r*=SCL; k=disc(r); b=cv2.filter2D(im*m[...,None],-1,k)/np.maximum(cv2.filter2D(m,-1,k),1e-3)[...,None]; a=(np.clip((co-pv)/(r-pv),0,1)*m)[...,None]; o=o*(1-a)+b*a; pv=r
    return o
@shot('7-12',8.79)
def s712():
    """久米島の取水管。昼の浜"""
    S=ocean('b',wind=5.5,ang=-1.9,amp=.7,seed=41); a=rd('pipe_sun'); b=rd('pipe_sky')[...,:3]; D=rd('pipe_sun','Depth'); L=fit(np.concatenate([a[...,:3]*np.array([1.,.96,.88],np.float32)*1.0+b*np.array([.62,.78,1.],np.float32)*.42,a[...,3:4]],-1)); D=fit(D); c=Cam('pipe'); c2=Cam(m=c.M.copy(),lens=c.lens,shift=c.shift); c2.p=c.p+np.array([0,0,.22]); P=day(cov=.44,az=60); Wt=WD(foam=.60,deep='#0A5470',sss='#2FA8A8'); r=np.random.default_rng(5)
    ZF=np.where(L[...,3]>.5,D,1e4); CO=np.clip(9.5*SCL*(1-5.4/np.maximum(ZF,.1)),0,None).astype(np.float32); GR=np.array([1.10,1.0,.90],np.float32)    # 奥の浜と海をぼかし、日なたを少し暖かく
    x0,y0,z0=-.31,.62,1.47; v0=-2.15; ns,nt=40,40; s_=np.linspace(0,1,ns); th=np.linspace(0,2*math.pi,nt); tf=.395
    n=520; dt=r.uniform(0,.62,n); an=r.uniform(0,6.28,n); sp_=r.uniform(.3,1.25,n); up=r.uniform(.5,1.9,n); ds=np.exp(r.uniform(math.log(.0018),math.log(.007),n))
    def f(t,i):
        S.at(t+3); sea_,z,_=S.draw(c2,P,Wt,ss=2); im=dofbg((L[...,:3]*GR+sea_*(1-L[...,3:4])).astype(np.float32),CO)
        # 水槽の泡と波
        Y,X=np.mgrid[0:H,0:W]; dx=(X+.5-W/2+c.shift[0]*W)/(c.f*W);dy=-(Y+.5-H/2-c.shift[1]*W)/(c.f*W); R=c.R; wz=R[2,0]*dx+R[2,1]*dy-R[2,2]; k=(.815-c.p[2])/np.where(wz<-1e-3,wz,-1e-3); wx=c.p[0]+(R[0,0]*dx+R[0,1]*dy-R[0,2])*k; wy=c.p[1]+(R[1,0]*dx+R[1,1]*dy-R[1,2])*k; ins=(np.abs(wx+1.18)<1.17)&(np.abs(wy-.55)<.67)&(k<D*1.0+.12); d=np.hypot(wx+1.16,(wy-.62)); 
        if ins.any():
            q=np.nonzero(ins); u_=wx[q];v_=wy[q];d_=d[q]; n1=_fb(u_*7-(u_+1.16)/np.maximum(d_,.05)*t*1.3*0,v_*7,t*2.2); n2=_fb(u_*19,v_*19,t*4.); fo=np.clip((n1*.6+n2*.4-.40-.62*np.clip(d_-.16,0,2))*6,0,1); rp=.5+.5*np.sin(d_*30-t*15+n1*5); sk=np.array([.50,.66,.78],np.float32); rp=.5+(rp-.5)*(.35+.4*n2)*np.exp(-d_*.9); base=im[q]*(.86+.40*(rp**3)[:,None])+sk*(.10*(rp**6)*(1-fo))[:,None]; im[q]=base*(1-fo[:,None])+np.array([.78,.86,.88],np.float32)*(.55+.45*n2)[:,None]*fo[:,None]
        # 管の口から落ちる水
        SS,TT=np.meshgrid(s_,th,indexing='ij'); tt=SS*tf; cx=x0+v0*tt; cz=z0-4.9*tt*tt; rr=.178*(1-.16*SS)*(1+.10*SS*(_fb(TT*2.2+9,SS*5-t*7,t*.5)-.5)*2.4); tx=v0;tz=-9.8*tt; m=np.sqrt(tx*tx+tz*tz); nx,nz=-tz/m,tx/m; V=np.stack([cx+rr*np.cos(TT)*nx,y0+rr*np.sin(TT),cz+rr*np.cos(TT)*nz],-1); N=np.stack([np.cos(TT)*nx,np.sin(TT),np.cos(TT)*nz],-1); st=_fb(TT*3.2+3,SS*3.2-t*6.5,t*.8); fi=_fb(TT*9,SS*5.0-t*9.5,t*1.3); su=np.array([.55,.35,.62]); lit=np.clip((N*su).sum(-1),0,1); wh=np.clip((fi*.6+st*.4-.40)*3.4+SS*.35,0,1); col=np.array([.10,.24,.29])*(.75+.6*N[...,2:3]*.5)*(1-wh[...,None])+np.array([.80,.87,.90])*(.42+.60*lit)[...,None]*wh[...,None]+np.array([1.,.97,.9])*(np.clip(st*1.5-.55,0,1)*lit**4*1.6)[...,None]
        M=Mesh(); v,T=pt.grid(V); M.add(v,T,1,col.reshape(-1,3),0*v,n=N.reshape(-1,3)); M.done(); j,jz=draw(M,c,8,near=.2); a_=np.clip(j[...,3:4],0,1)*(jz<D+.05)[...,None]*.94; im=im*(1-a_)+j[...,:3]*.94*(jz<D+.05)[...,None]
        # 跳ねるしぶき
        u=(t+dt)%.62; p=np.stack([-1.16+(.10+sp_*u)*np.cos(an),.62+(.10+sp_*u)*np.sin(an),.82+up*u-4.9*u*u],-1); kk=p[:,2]>.81; im=bubbles(im.astype(np.float32),c,p[kk],ds[kk],.8,np.array([.9,.95,1.]),np.array([.5,.6,.65]),near=.3)
        z_=1.30+.07*t/8.79; return film(zoom(im,z_,.455,.575),i,exp=.02,bloom=.20,con=1.26,sat=1.30)
    return f
@njit(parallel=True,fastmath=True)
def _f3(x,y,z,o):
    for i in prange(len(x)): 
        k=math.floor(z); u=z-k; u=u*u*(3-2*u); k=int(k); o[i]=fbm(x[i],y[i],100+k*7,3)*(1-u)+fbm(x[i],y[i],107+k*7,3)*u
def _fb(x,y,z):
    x=np.asarray(x,np.float64); y=np.broadcast_to(np.asarray(y,np.float64),x.shape); o=np.empty(x.size); _f3(x.ravel().copy(),y.ravel().copy(),float(z),o); return o.reshape(x.shape)
def fin(t,i,S,H1,HD,HU,RL):
    """最後の20秒を1つの続いた動きで。t=0〜20"""
    k1=ss(.0,5.2,t); z=-6.5+6.4*ss(-.3,1.7,t)+9.6*ss(1.3,5.2,t)+17*ss(6.5,16.5,t); d=452+30*k1+430*ss(6.3,17.5,t)+4*max(0,t-15); c=lookcam((-26+8*k1,-d,z),(0,0,(34 if t<2 else 34)*(1-ss(.2,3.8,t))+13*ss(.2,3.8,t)),24+13*ss(1.5,6.,t)-3*ss(7,16,t),.03*math.sin(t*1.3)*(1-ss(1,4,t))); S.at(t+6); P=day(); Wt=WD(); L=S.lens(c,.30) if abs(c.p[2])<3 else np.full((H,W),1. if c.p[2]<0 else -1.,np.float32); un=np.clip(L/.004*.5+.5,0,1)[...,None]; out=None; sun=(np.array([1850.,2380,3100])*3,srgb('#FFF2DC')*1.0e8*1.25,4e4,1.); g0=srgb('#CFE2EE')*1.0
    ln=ss(8.0,13.6,t); off=1-ss(15.4,18.4,t)
    if un.min()<1:
        if ln<1:
            o,zz=draw(HD,c,8,g0=g0,g1=.10,near=2.,lights=[sun]); g_,gz=draw(ghead(),c,4,g0=g0*.75,near=2.); o=o.copy(); o[...,:3]=o[...,:3]*(1-.10*g_[...,3:4])+g_[...,:3]; tn=.16*g_[...,3:4]*(1-o[...,3:4]); o[...,3:4]+=tn; zz=np.where((o[...,3]>.02)&(zz>9e5),gz,zz); mi,_=draw(HU,c,4,g0=g0*.9,g1=.1,near=2.,mirror=True)
            if ln>0: q,_=c.proj(np.array([[-RW,0,0],[RW,0,0.]])); cx=q[:,0].mean(); R_=abs(q[1,0]-q[0,0])/2; e=np.abs(np.arange(W)+.5-cx)/R_; m=np.clip((1.12-1.22*ln-e)/.10,0,1)[None,:,None].astype(np.float32); o=o*m; mi=mi*m
        else: o=np.zeros((H,W,4),np.float32); zz=np.full((H,W),1e6,np.float32); mi=None
        out,zs=comp_sea(S,c,P,Wt,o,zz,mi,ss=2,ring=(0,0,RW,6.,.55*(1-ln))); out=np.nan_to_num(out,posinf=0,neginf=0)
        if ln>0 and off>0:
            l=lines(c,RL,1.7,((0,0,CS),250.),.38); l=l*np.clip((e-(.98-1.22*ln))/.12,0,1)[None,:] if ln<1 else l; l=l*off; q,zq=c.proj(np.array([[0,-RW,0.]])); out=out*(1-.40*l[...,None])+l[...,None]*np.array([1.05,1.08,1.10],np.float32)*1.15
    if out is not None: out=wetlens(out,t-WT0,seed=3)   # 水から出た直後、レンズを流れ落ちる水
    if un.max()>0:
        ex=150.; sg=(1/(ex*.35),1/(ex*1.0),1/(ex*1.15)); bg=sea(c,t,bot='#01324E',low='#0A6284',mid='#2FA2BC',top='#A8E8EC',ray=.30,rs=26)*1.05; im,zz=draw(H1,c,6,g0=srgb('#BFEAF2')*1.2,g1=.2,sig=sg,wat=bg,near=1.); a=im[...,3:4]; im=im[...,:3]+bg*(1-a); sf,sz=S.under(c,P,bg,(1/40,1/90,1/100),k=1.,ss=2,deep=srgb('#0A5A78')); sf=np.where(np.isfinite(sf),np.minimum(sf,12),bg); fr=1/np.sqrt(((np.arange(W)+.5-W/2)[None]/(c.f*W))**2+((np.arange(H)+.5-H/2)[:,None]/(c.f*W))**2+1); v=cv2.blur((zz<sz*fr).astype(np.float32),(3,3))[...,None]*(a>.02); im=im*v+sf*(1-v)
        C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=np.array([0,0,0.]); p,r,e=BB.at(t,(0,1.6,0)); cl_=np.clip((_fb(p[:,0]*.9+p[:,2]*.4,p[:,1]*.9-p[:,2]*.5+t,1.)-.40)*5,0,1); im=bubbles(im.astype(np.float32),C2,p,r,e*cl_*.8,srgb('#E8FBFF')*.8,srgb('#5CC0D0')*.10,near=.5,vel=(0,0,-2.5*.5/24),sub=9)
        if out is None: out=im
        else: d_,b=meniscus(L,.010); out=out*(1-un)+im*un; out=out*(1-.55*d_)+b*un*srgb('#F2FBFF')*.5
    return film(out,i,exp=-.05-.38*ln*off,bloom=.20,con=1.08,sat=1.12)
BB=Rise(4200,((-2.6,2.6),(-1.6,3.4),(-2.6,1.6)),4,r=(.0014,.012),v=(.5,1.3),wob=.05); WT0=1.62
def _fin(o):
    S=ocean('f',wind=7.,ang=1.0,amp=.85,seed=51,swell=.8); H1=head(1); HD=move(H1,(0,0,0)); HD.C0=HD.C0+HD.A[:,None]*.20; HU=headup(1);   # 昼なので、骨組みの裏側にも海と空の照り返しを足す
    R=rib_lines(CS,8); R=R[(R[:,:,2]>0).all(1)]; a=np.linspace(0,2*math.pi,121); q=np.stack([RW*np.cos(a),RW*np.sin(a),0*a+.3],-1); R=np.concatenate([R,np.stack([q[:-1],q[1:]],1)]); return lambda t,i:fin(t+o,i,S,H1,HD,HU,R)
shot('7-13a',7.0)(lambda:_fin(0.)); shot('7-13b',8.0)(lambda:_fin(7.)); shot('7-13c',4.96)(lambda:_fin(15.))
if __name__=='__main__': main()
