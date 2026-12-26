from mud import *
from c_spiral import gondola_mesh
"""海底のカット"""
_B={}
def bed(k='a',**a):
    if k not in _B: _B[k]=Bed(**a)
    return _B[k]
SGB=(1/11.,1/26.,1/29.); FG=srgb('#010508'); WL=srgb('#EAF4FF')
@shot('6-1',12.5)
def s61():
    """灯りが海の底に届き、泥が舞う"""
    B=bed(); TL=3.0; D=Dust(2600,((-7,7),(-7,7),(-7,7)),3,v=(.03,.02,.015),size=(.0012,.0060)); S=[(-.8,2.6,TL-.10,.46,.52,3.2,.15,2.9,.15),(1.4,3.0,TL-.02,.38,.42,2.8,.15,2.5,.17),(.2,1.5,TL+.05,.50,.32,2.2,.10,2.0,.20)]
    def zc(t): u=min(t,TL); return 1.72+13.5*(1-u/TL)**1.75-.045*math.exp(-max(0,t-TL)*3.2)*math.sin(max(0,t-TL)*11)*(t>TL)
    def cam(t): k=ss(.2,TL+.8,t); z=zc(t); return lookcam((0,0,z),(.25*math.sin(t*.35),9.*k+2.4*(1-k),z-(9.6*(1-k)+2.35*k)),21,.012*math.sin(t*.5))
    def lamps(t,c):
        z=c.p[2]; sw=.05*math.sin(t*.4); return [((1.5,.35,z+1.05),WL*17,(-.10+sw,.80,-.46),16,58,.12),((-1.6,.35,z+1.0),WL*14,(.13+sw,.80,-.40),14,54,.12),((0,.5,z+1.4),WL*5,(0,.42,-.90),22,86,.2)]
    def f(t,i):
        c=cam(t); LG=lamps(t,c); im,z=B.draw(c,LG,SGB,fog=FG,ss=2,amb=(0,0,0)); im=im+vol(c,z,LG,SGB,.0016,far=26,t=t,nk=1.)*srgb('#9FD8DE'); im=mud(im,c,z,LG,S,SGB,t)
        ld=litdust(LG,SGB); sn=0
        for q in range(3): cc=cam(t+q/3*.5/24); sn=sn+D.draw(cc,t,lit=lambda p:np.clip(ld(p)*.16,0,3),near=.45)[...,None]*srgb('#CFE9EE')/3*.8
        return film(haze(im+sn,.16),i,exp=.75,bloom=.22,con=1.12,sat=1.05)
    return f
RING=dict(R=735.,z=-3512.)
def ringm():
    """海底の輪(冒頭と同じ形)"""
    d=np.load(B_+'lay/ring_raw.npz'); M=Mesh(); L=d['L']; a=np.arctan2(L[:,1],L[:,0]); rl=np.hypot(L[:,0],L[:,1]); z0=RING['z']-50
    def lit(V,N,k=1.):
        o=np.zeros(len(V))
        for p in L: w=p-V; d2=(w*w).sum(1); n=np.clip((w*N).sum(1)/np.sqrt(d2),0,1); o+=n/(d2+300)*np.exp(-np.sqrt(d2)/140)
        return o*k
    for n,al,k in(('輪の管',(.34,.34,.32),1.),('輪の骨と管',(.30,.30,.29),1.),('輪',(.34,.34,.32),1.)):
        V,T=d['V:'+n].astype(float),d['T:'+n]; N=np.zeros_like(V); fn=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); [np.add.at(N,T[:,j],fn) for j in range(3)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; c=np.arctan2(V[:,1],V[:,0]); cen=np.stack([735*np.cos(c),735*np.sin(c),0*c+RING['z']],-1); s=np.sign((N*(V-cen)).sum(1,keepdims=True)+1e-9); N=N*s if n!='輪の骨と管' else N; e=lit(V,N)*430; al=np.asarray(al,np.float32); uv=None; f=1
        if n=='輪の管':
            th=np.arctan2(V[:,2]-RING['z'],np.hypot(V[:,0],V[:,1])-735.); uv=np.stack([c*735,th*36],-1)[T]; q=np.abs(uv[...,0].max(1)-uv[...,0].min(1))>2000; uv[q,:,0]=np.where(uv[q,:,0]<0,uv[q,:,0]+2*math.pi*735,uv[q,:,0]); tm=th[T].mean(1); w=(np.abs(np.abs(np.abs(tm)-math.pi/2)-math.pi/2)<.62); M.add(V,T[w],1|2,al[None]*.6*(.5+.5*N[:,2:3]),al[None]*srgb('#BFE6EA')*e[:,None]*.6+al*.006,uv=uv[w],p4=(5.2,3.6,.34,1.6),n=N,a=al); T=T[~w]; uv=uv[~w]
        M.add(V,T,1|(16 if uv is not None else 0),al[None]*.6*(.5+.5*N[:,2:3]),al[None]*srgb('#BFE6EA')*e[:,None]*.6+al*.004,uv=uv,n=N,a=al)
    V,T=d['V:青い灯'].astype(float),d['T:青い灯']; M.add(V,T,5,(0,0,0),srgb('#CFF2FF')*5.); p=L; P,_=boxes(p+[0,0,.6],np.tile([[1.5,5.2,.7]],(len(p),1)),a); v,t=quads(P.reshape(-1,4,3)); M.add(v,t,5,(0,0,0),srgb('#F2F6E6')*2.6); return M,L
def lightmap(L,N=2048,S=2600.):
    """輪の灯りが海底に落とす明るさの地図"""
    x=(np.arange(N)+.5)/N*S-S/2; o=np.zeros((N,N),np.float32); 
    for p in L:
        i0=int((p[0]+S/2)/S*N);j0=int((p[1]+S/2)/S*N);w=180; ii=np.arange(max(0,i0-w),min(N,i0+w));jj=np.arange(max(0,j0-w),min(N,j0+w)); d2=(x[ii][None]-p[0])**2+(x[jj][:,None]-p[1])**2; h=46.; o[jj[0]:jj[-1]+1,ii[0]:ii[-1]+1]+=(h/np.sqrt(d2+h*h)/(d2+h*h)*np.exp(-np.sqrt(d2+h*h)/110)*np.clip(1.5-np.sqrt(d2)/110,0,1)*1.)
    return o,S
def far_bed(c,zb,LM,S_,k,d):
    """輪の灯りに照らされた、遠くまで平らな海底"""
    X=((np.arange(W)+.5-W/2)/(c.f*W))[None];Y=(-(np.arange(H)+.5-H/2)/(c.f*W))[:,None]; R=c.R; n=1/np.sqrt(X*X+Y*Y+1); dx=(R[0,0]*X+R[0,1]*Y-R[0,2])*n;dy=(R[1,0]*X+R[1,1]*Y-R[1,2])*n;dz=(R[2,0]*X+R[2,1]*Y-R[2,2])*n
    q=np.where(dz<-1e-5,(zb-c.p[2])/np.minimum(dz,-1e-5),1e7); wx=c.p[0]+dx*q;wy=c.p[1]+dy*q; u=((wx+S_/2)/S_*LM.shape[1]-.5).astype(np.float32);v=((wy+S_/2)/S_*LM.shape[0]-.5).astype(np.float32); e=cv2.remap(LM,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); g=grain2(wx,wy,q/(c.f*W)*1.6); on=q<9e6
    e=e*on*(.55+.75*g)*np.exp(-q/(520+d*2.2)); hz=np.exp(-q/(900+d*1.7))*on; im=np.zeros((H,W,3),np.float32)+FG*(.8+.6*np.clip(-dz*0+.10-np.abs(dz),0,.1)[...,None]*10*k); return im+(e*150*(1+2.2*k))[...,None]*srgb('#7FC4C6')*.34+(hz*(.60+.62*g))[...,None]*srgb('#0C3A42')*(.03+.24*k),np.where(on,q,1e6).astype(np.float32)
@shot('6-2',9.58)
def s62():
    """灯りの輪の外へ引く。どこまでも平らな闇"""
    M,L=ringm(); LM,S_=lightmap(L); zb=RING['z']-50.; S3=sp.build(b0=60,b1=300,seg=4,ar=28); M=merge(M.done(),S3); D=Dust(900,((-60,60),(-60,60),(-60,60)),3,v=(.3,.2,.1),size=(.012,.05)); a=np.arctan2(L[:,1],L[:,0]); rl=np.hypot(L[:,0],L[:,1]); out=np.where(rl>735,1.,-1.)[:,None]; DL=np.stack([np.cos(a),np.sin(a),0*a],-1)*out*.62+np.array([0,0,-.78]); DL/=np.linalg.norm(DL,axis=1,keepdims=True); PL=L+np.array([0,0,-1.5]); WC=srgb('#BFE8EA')
    a0=math.radians(-34); p0=np.array([735*math.cos(a0),735*math.sin(a0),zb+34.]); T0=-.8;T1=10.4; K=lambda t:(ss(T0,T1,t)-ss(T0,T1,0))/(ss(T0,T1,9.58)-ss(T0,T1,0))
    def cam(t):
        k=K(t); d=math.exp(math.log(190)+k*math.log(4300/190)); el=math.radians(9.5+13.5*ss(.05,.9,k)); an=math.radians(-176+44*k); q=np.array([math.cos(an)*math.cos(el),math.sin(an)*math.cos(el),math.sin(el)])*d; b=ss(.18,.85,k); g=p0*(1-b)+np.array([0,0,zb+20.])*b; tl=np.array([-math.sin(a0),math.cos(a0),0])*70*(1-k)**2; return lookcam(g+q,g+tl+np.array([0,0,d*(.02+.13*k)]),27,0)
    def f(t,i):
        c=cam(t); k=K(t); d=float(np.linalg.norm(c.p-np.array([0,0,zb]))); ex=1+d/900; sg=(.0019/ex,.00125/ex,.00115/ex); im,zg=far_bed(c,zb,LM,S_,ss(.1,.85,k),d)
        ob,zo=draw(M,lambda u:cam(t+u*.5/24),9,g0=srgb('#0E3A50')*.06,g1=1.,sig=sg,wat=im*.4+FG*.6,near=1.); al=ob[...,3:4]; im=ob[...,:3]+im*(1-al); fr=1/np.sqrt(((np.arange(W)+.5-W/2)[None]/(c.f*W))**2+((np.arange(H)+.5-H/2)[:,None]/(c.f*W))**2+1); dep=np.where(al[...,0]>.4,zo,zg*fr); im=im+cones(c,dep,PL,DL,np.tile(WC,(len(L),1))*.62*(1-.3*k),L=58,a0=1.8,sp_=.36,n=15,ex=30)
        im=im+glow(c,PL,np.tile([[0,0,-1.]],(len(L),1)),np.tile(srgb('#E6FBFA'),(len(L),1)),3.4,2600+2*d,1.0+.5*ss(.2,.6,k),front=np.ones(len(L)),near=20,halo=.45)
        near=1-ss(.25,.6,k); im=im+D.draw(c,t,lit=lambda p:np.full(len(p),.05),near=3.)[...,None]*srgb('#9FD3D8')*.6*near if near>.02 else im
        return film(haze(im,.3),i,exp=.55,bloom=.22,con=1.12,sat=1.08)
    return f
from c_mix import stk,flick,shake
def zcam(c,z=1.,cx=.5,cy=.5,dx=0.,dy=0.):
    """zoom()と同じ見え方になるカメラ"""
    return Cam(m=c.M.copy(),lens=c.lens*z,shift=(c.shift[0]*z-((.5-cx)*z+dx/W),c.shift[1]*z+((.5-cy)*z*H+dy)/W))
def subset(K):
    c=Cam('sub'+K); a=rd(f'sub{K}_own');b=rd(f'sub{K}_rim')[...,:3];f=rd(f'sub{K}_fill')[...,:3];z=rd(f'sub{K}_own','Depth'); z=np.where(a[...,3]>.02,z,60.); z=np.minimum(cv2.erode(z,np.ones((3,3),np.uint8)),60.).astype(np.float32); LP=json.load(open(B_+'lay/sub_lamps.json')); return c,a,b,f,z,LP
B_=B; SGW=(1/14.,1/30.,1/33.); TEAL=srgb('#8FD6DC')
@shot('6-8',10.62)
def s68():
    """有人潜水船が闇を下り、試験の装置を底まで運ぶ"""
    c,a,b,f_,z,LP=subset('A'); st=stk(a[...,:3]*1.0+b*.34+f_*.30,a[...,3:4]); LG=[(tuple(p),WL*(3.4*k),tuple(d),14,46,.10) for p,d,k in LP]; TA=6.33
    c2,a2,b2,f2,z2,_=subset('B'); z2=cv2.GaussianBlur(cv2.erode(np.minimum(z2,7.),np.ones((7,7),np.uint8)),(0,0),2.2); s2=stk(a2[...,:3]*1.35+b2*.45+f2*.75,a2[...,3:4]); L2=[(tuple(p),WL*(1.0*k),tuple(d),30,80,.10) for p,d,k in LP]+[((-.9,-6.4,.4),WL*9,(.35,.9,-1.05),40,90,.2)]
    D1=Dust(1500,((-7,7),(-14.5,-5.5),(-5,5)),3,v=(.05,.06,1.05),size=(.0022,.0085)); D2=Dust(1700,((-10,10),(-3,9),(-6,6)),5,v=(.05,.04,1.05),size=(.004,.013)); D3=Dust(420,((-1.6,1.2),(-6.15,-3.9),(-1.9,.2)),7,v=(.015,.01,.10),size=(.0006,.0022)); D4=Dust(420,((-1.6,1.2),(-6.15,-3.9),(-1.9,.2)),7,v=(.015,.01,.02),size=(.0006,.0022))
    P=np.array([p for p,_,_ in LP]); Dn=np.array([d for _,d,_ in LP]); kk=np.array([k for *_,k in LP]); TD=8.45
    def flare(cam,al,k=1.):
        q,zz=cam.proj(P); fr=np.clip(((cam.p-P)*Dn).sum(1)/np.linalg.norm(cam.p-P,axis=1),0,1)**2.2; o=np.zeros((H//4,W//4,3),np.float32); yy,xx=np.mgrid[0:H//4,0:W//4].astype(np.float32); s=cam.f*W/12./4*.02
        for (x,y),e in zip(q,fr*kk):
            d=(xx-x/4)**2+(yy-y/4)**2; o+=((np.exp(-d/(2*(2.2+s*9)**2))*.42+np.exp(-d/(2*(8+s*42)**2))*.050+np.exp(-d/(2*(30+s*150)**2))*.010)*e*k)[...,None]*srgb('#CFF3F6')
        return cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)
    def f(t,i):
        if t<TA:
            k=1-(1-min(1,(t+.9)/(TA+2.6)))**2.1; k0=1-(1-.9/(TA+2.6))**2.1; k1=1-(1-(TA+.9)/(TA+2.6))**2.1; k=(k-k0)/(k1-k0); sx,sy=shake(t*.5,1.,2); ar=dict(z=lerp(.62,1.13,k),cx=.5,cy=.47,dx=lerp(.20,.015,k)*W+sx*4*SC,dy=lerp(-.40,.045,k)*H+sy*5*SC); cam=zcam(c,**ar); q=zoom(np.concatenate([st,z[...,None]],-1),**ar)
            m=np.ones((H,W,1),np.float32); x0=W/2+ar['dx']-.5*W*ar['z']+2;x1=W/2+ar['dx']+.5*W*ar['z']-2;y0=H/2+ar['dy']-.47*H*ar['z']+2;y1=H/2+ar['dy']+.53*H*ar['z']-2; m[:,:max(0,int(x0))]=0;m[:,max(0,int(x1)):]=0;m[:max(0,int(y0))]=0;m[max(0,int(y1)):]=0; al=q[...,3:4]*m; dep=np.where(al[...,0]>.5,q[...,4],60.).astype(np.float32)
            bg=np.zeros((H,W,3),np.float32)+FG*1.6; ld=litdust(LG,SGW); bg=bg+D2.draw(cam,t,lit=lambda p:.012+np.clip(ld(p)*.7,0,2.5),near=1.)[...,None]*srgb('#CDEBEF')*.9; im=bg*(1-al)+q[...,:3]*m*flick(t,2,.02); im=im+vol(cam,dep,LG,SGW,.0014,far=30,t=t*.6,nk=1.5)*TEAL; im=im+D1.draw(cam,t,lit=lambda p:.010+np.clip(ld(p)*.7,0,2.5),near=1.)[...,None]*srgb('#DDF2F4')*.9+flare(cam,al)
            return film(haze(im,.10),i,exp=.45,bloom=.16,con=1.12,sat=1.08)
        u=t-TA; e=ease(min(1,u/5.2)); hit=max(0,t-TD); sx,sy=shake(t*.7,1.,4); jl=math.exp(-hit*5)*math.sin(hit*38)*(hit>0); d=(.012*e+sx*.0012,sy*.0012+jl*.004-.012*(1-ss(TA,TD,t)),.085*e); q=dolly(np.concatenate([s2,z2[...,None]],-1),z2,c2.lens,d,shift=c2.shift); al=np.clip(q[...,3:4],0,1); cam=c2.move(d); im=0; dep=np.where(al[...,0]>.5,q[...,4],60.).astype(np.float32); bg=np.zeros((H,W,3),np.float32)+FG*1.6; im=bg*(1-al)+q[...,:3]*flick(t,3,.03); im=im+vol(cam,dep,L2,SGW,.0016,far=8,t=t*.6,nk=1.2)*TEAL
        if hit>0: im=mud(im,cam,dep,L2,[(-.1,-4.7,TD,.60,.40,3.2,.45,1.15,.06),(.1,-5.6,TD+.05,.6,.34,2.6,.55,1.2,.07)],SGW,t,far=5.,z0=-1.62)
        ld=litdust(L2,SGW); w=ss(TD-.6,TD,t); im=im+(D3.draw(cam,t,lit=lambda p:.02+np.clip(ld(p)*.10,0,2),foc=1.2,ap=.011,near=.25)*(1-w)+D4.draw(cam,t,lit=lambda p:.02+np.clip(ld(p)*.10,0,2),foc=1.2,ap=.011,near=.25)*w)[...,None]*srgb('#DDF2F4')*.8
        return film(im,i,exp=.55,bloom=.16,con=1.12,sat=1.08)
    return f
@shot('6-9b',8.79)
def s69b():
    """棒が下りて押し、下からひびが走る"""
    c=Cam('rig'); g=lambda n:rd(f'rig_{n}_key')*np.array([1,1,1,1],np.float32)+rd(f'rig_{n}_low')*np.array([.20,.22,.22,0],np.float32); bg=g('bg');rg=g('rig');be=g('beam');ro=g('rod'); r=np.random.default_rng(6); T1=1.05;T2=1.9;T3=4.88
    # ひびの道筋(cm)。下の縁から上へ
    n=26; zz=np.linspace(-2.02,1.35,n); xx=.30+np.cumsum(r.normal(0,.085,n))-.10*np.linspace(0,1,n); xx=xx+(.30-xx[0]); PT=np.stack([xx,np.full(n,-2.06),zz],-1); q,_=c.proj(PT); br=[(9,.55),(15,-.5)]
    BR=[np.stack([xx[k]+np.linspace(0,d,7)+np.cumsum(r.normal(0,.03,7))*np.linspace(0,1,7),np.full(7,-2.06),zz[k]+np.linspace(0,.55,7)],-1) for k,d in br]
    D=Dust(520,((-22,22),(-24,16),(-14,16)),4,v=(.35,.1,.22),size=(.012,.05)); hy=c.proj(np.array([[0,-1.55,8.75]]))[0][0,1]; m=np.clip((np.arange(H)+.5-hy)/2+.5,0,1)[:,None,None].astype(np.float32); pn=170; r2=np.random.default_rng(12); pz=r2.power(.45,pn); pd=np.minimum(r2.exponential(.42,pn),2.4); px=r2.normal(0,.055,pn); pv=r2.normal(0,.20,pn); pw=.22+.95*pz+r2.uniform(0,.18,pn); LG=[((-26,-34,30),WL*900,(26,38,-31),24,46,3.)]
    up=c.proj(np.array([[0,-2.,0.],[0,-2.,1.]]))[0]; cm=up[0,1]-up[1,1]
    def crack(k,wd):
        S=3; o=np.zeros((H*2,W*2),np.uint8); L=k*(n-1)
        for j in range(n-1):
            if j>=L: break
            e=min(1,L-j); a=q[j];b=q[j]+(q[j+1]-q[j])*e; w=max(1,int(round(2*wd*SC*(1-j/(n-1))**.8*4.4*(.7+.6*r_[j])))); cv2.line(o,tuple(np.round(a*2*16).astype(int)),tuple(np.round(b*2*16).astype(int)),255,w,cv2.LINE_AA,4)
        for (kk,_),P in zip(br,BR):
            if L>kk+2: u,_z=c.proj(P); m_=max(2,int(7*min(1,(L-kk-2)/6))); cv2.polylines(o,[np.round(u[:m_]*2*16).astype(np.int32)],False,190,max(1,int(1.6*SC*wd)),cv2.LINE_AA,4)
        return cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    r_=r.random(n)
    def f(t,i):
        y=.62*(1-ss(.25,T1,t))+.14*(1-ss(T2,T3-.05,t)); hit=max(0,t-T3); k=ss(0,.42,hit)*.86+.14*ss(.5,2.6,hit); z=1.02+.10*ease(t/8.79); sx,sy=shake(t*.6,1.,7); jl=math.exp(-hit*9)*math.sin(hit*70)*(hit>0)*2.4*SC; ar=dict(z=z,cx=.5,cy=.515,dx=sx*1.4*SC,dy=sy*1.2*SC+jl)
        im=np.zeros((H,W,3),np.float32)+FG*2.; im=over(fit(bg),im)*np.array([.62,.80,.80],np.float32)*.72; im=im+vol(c,np.full((H,W),70.,np.float32),LG,(.004,.0016,.0015),.0016,far=70,t=t*.3,nk=1.2)*TEAL; im=over(fit(rg),im); x=fit(be)
        if hit>0:
            ck=crack(k,.55+.45*ss(.3,2.5,hit))[...,None]; x=np.concatenate([x[...,:3]*(1-ck*.94)+np.roll(ck,(1,2),(0,1))*(1-ck)*x[...,:3]*.35,x[...,3:4]],-1)
        im=over(x,im); d=np.array([[1,0,0],[0,1,-y*cm]],np.float32); rr=cv2.warpAffine(fit(ro),d,(W,H),flags=cv2.INTER_CUBIC)*m; im=over(np.maximum(rr,0),im)
        if hit>0:
            # ひびからこぼれる粉
            # 粒ごとに、こぼれ始めの時刻、落ちる速さ、横への流れを変える(まとまって四角く見えないように)
            u=np.clip(hit-pd,0,None); sw=.05*np.sin(u*2.1+pd*37); P=np.stack([PT[0,0]+px+pv*u*(1.-.18*np.minimum(u,3.))+sw*np.minimum(u,1.),-2.2-.12*np.abs(pv)*u,-2.00-pw*(u-.35*(1-np.exp(-u/.35)))],-1); qq,_=c.proj(P); s=np.zeros((H,W),np.uint8); a_=(u>0)*np.minimum(1,u*9)*np.exp(-u*.55)*(70+150*pz)
            for (x_,y_),e,rz in zip(qq,a_,pz):
                if e>2 and 4<x_<W-5 and 4<y_<H-5: cv2.circle(s,(int(x_*8),int(y_*8)),max(4,int((3.5+13*rz*rz)*SC)),int(min(255,e)),-1,cv2.LINE_AA,3)
            s=s.astype(np.float32)/255; m2=np.zeros((H//4,W//4),np.float32)
            for k in range(16):      # 細かい粉の、ぼんやりした煙
                v=max(0,hit-pd[k]*.5); 
                if v<=0: continue
                w_,_=c.proj(np.array([[PT[0,0]+px[k]*1.6+pv[k]*v*.8,-2.2,-2.03-.30*pw[k]*v]])); cv2.circle(m2,(int(w_[0,0]/4),int(w_[0,1]/4)),max(1,int((3+17*v**.6)*SC/1.5)),float(.055*math.exp(-v*.75)),-1,cv2.LINE_AA)
            m2=cv2.resize(cv2.GaussianBlur(m2,(0,0),7*SC),(W,H),interpolation=cv2.INTER_LINEAR); im=im+cv2.GaussianBlur(s,(0,0),.75*SC)[...,None]*srgb('#D9D2C2')*.62+m2[...,None]*srgb('#AEB9B2')*.8
        im=im+D.draw(c,t,lit=lambda p:np.full(len(p),.20),foc=28.6,ap=.16,near=6.)[...,None]*srgb('#D3EEF1')*.55
        return film(zoom(im,**ar),i,exp=.20,bloom=.16,con=1.12,sat=1.05)
    return f
@njit(parallel=True,fastmath=True,cache=True)
def _g2(x,y,fp,o):
    for j in prange(x.shape[0]):
        for i in range(x.shape[1]):
            p=fp[j,i]; a=fbm(x[j,i]*.006,y[j,i]*.006,61,4); b=fbm(x[j,i]*.05,y[j,i]*.05,67,4) if p<8 else .5; o[j,i]=min(1.,max(0.,(a*.6+b*.4-.30)*2.4))
def grain2(x,y,fp): o=np.zeros(x.shape,np.float32); _g2(np.clip(x,-1e6,1e6),np.clip(y,-1e6,1e6),np.asarray(fp),o); return o
if __name__=='__main__': main()
