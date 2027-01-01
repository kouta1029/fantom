from fx import *
from c_sea import ocean,skyP
from mud import cones
"""5-2a 網の中を回る魚の群れ / 4-3a 管の中で列車とすれ違う"""
def fishbody(nr=12):
    """ブリに近い形。鼻が x=0、尾の先が x=1.07(体長=1)。点、三角、向き、色の番号(0背 1脇 2腹 3ひれ)"""
    x=np.array([0,.022,.06,.12,.20,.30,.41,.52,.63,.74,.83,.885]); hu=np.array([.002,.024,.046,.070,.092,.104,.106,.098,.078,.050,.026,.017]); hl=np.array([.002,.022,.044,.070,.095,.108,.110,.098,.074,.045,.023,.017]); w=np.array([.002,.017,.033,.050,.064,.071,.070,.061,.046,.028,.013,.008]); a=np.arange(nr)/nr*2*math.pi; V=[];N=[]
    for i in range(len(x)):
        z=np.where(np.sin(a)>0,hu[i],hl[i])*np.sin(a); y=w[i]*np.cos(a)*(1-.10*np.sin(a)**2); V.append(np.stack([np.full(nr,x[i]),y,z],-1)); dx=np.gradient((hu+hl)/2,x)[i]; n=np.stack([np.full(nr,-dx),np.cos(a)/max(w[i],.004)*max(hu[i],.004),np.sin(a)],-1); N.append(n/np.linalg.norm(n,axis=1,keepdims=True))
    m=len(x); T=[]
    for i in range(m-1):
        for j in range(nr): k=(j+1)%nr; p,q,r,s=i*nr+j,i*nr+k,(i+1)*nr+k,(i+1)*nr+j; T+=[(p,q,r),(p,r,s)]
    V=list(np.concatenate(V));N=list(np.concatenate(N)); nb_=len(V)
    def fin(P,F,n=(0,1,0)):
        o=len(V); V.extend(np.array(P,float)); N.extend([np.array(n,float)]*len(P)); T.extend([(o+a_,o+b_,o+c_) for a_,b_,c_ in F])
    fin([(.875,0,.016),(1.075,0,.150),(1.00,0,.050),(.965,0,0),(1.00,0,-.050),(1.075,0,-.150),(.875,0,-.016)],[(0,1,2),(0,2,3),(0,3,6),(3,4,6),(4,5,6)])
    fin([(.36,0,.103),(.43,0,.150),(.60,0,.110),(.80,0,.032),(.36,0,.09)],[(0,1,2),(0,2,3)]); fin([(.52,0,-.098),(.57,0,-.140),(.68,0,-.090),(.82,0,-.024)],[(0,1,2),(0,2,3)])
    for q in(-1,1): fin([(.225,q*.058,-.030),(.345,q*.115,-.075),(.27,q*.062,-.052)],[(0,1,2)],(0,.4*q,-.9)); fin([(.235,q*.03,-.095),(.33,q*.05,-.145),(.29,q*.028,-.100)],[(0,1,2)],(0,q,0))
    nf=len(V)
    for rad,yo in((.0165,.0358),(.0100,.0366)):
        for q in(-1,1): e=np.linspace(0,2*math.pi,8,endpoint=False); fin([(.082,q*yo,.018)]+[(.082+rad*math.cos(g),q*(yo-.0018),.018+rad*math.sin(g)) for g in e],[(0,1+j,1+(j+1)%8) for j in range(8)],(0,q,0))
    V=np.array(V);N=np.array(N); z=V[:,2]/np.maximum(np.interp(V[:,0],x,(hu+hl)/2),.01); kind=np.where(np.arange(len(V))>=nb_,3,0); kind[nf:nf+18]=4; kind[nf+18:]=5; return V,np.array(T,np.int32),N,np.clip(z,-1,1),kind,nb_
class Fish:
    """立体の魚の群れ"""
    def __init__(s,pos,L,ph,tb):
        s.pos,s.L,s.ph,s.tb=pos,L,ph,tb; s.V,s.T,s.N,s.z,s.kind,s.nb=fishbody(); n=len(L);m=len(s.V); M=Mesh(); M.V=np.zeros((n*m,3)); M.T=(s.T[None]+np.arange(n)[:,None,None]*m).reshape(-1,3).astype(np.int32); q=len(M.T); M.F=np.tile((s.kind[s.T[:,0]]>=3).astype(np.uint8),n); M.C0=np.zeros((q,3,3),np.float32);M.C1=np.zeros((q,3,3),np.float32);M.U=np.zeros((q,3,2),np.float32);M.P4=np.tile(np.array([[3,3,.5,1]],np.float32),(q,1));M.G=np.zeros(q,np.int32);M.N=np.zeros((q,3,3),np.float32);M.A=np.full((q,3),.3,np.float32); s.M=M; r=np.random.default_rng(3); s.tone=r.uniform(.8,1.2,n)
        z=s.z; back=np.array([.020,.060,.072]);side=np.array([.33,.40,.42]);bel=np.array([.62,.66,.64]);yel=np.array([.50,.38,.10]); k=np.clip((z-.06)/.30,0,1)[:,None]; j=np.clip((-z-.15)/.5,0,1)[:,None]; al=side*(1-k)*(1-j)+back*k+bel*j; ye=(np.exp(-((z-.16)/.10)**2)*.7)[:,None]; al=al*(1-ye)+yel*ye; al=al*(1-.45*np.exp(-((s.V[:,0]-.205)/.012)**2)*(np.abs(z)<.75))[:,None]; al[s.kind==3]=np.array([.13,.12,.05]); al[s.kind==4]=np.array([.55,.52,.40]); al[s.kind==5]=.004; s.al=al; s.sil=np.where(s.kind>=3,.03,.03+.30*np.exp(-((z+.12)/.42)**2))
    def at(s,t,cam,sun,env):
        """env(方向のz)->色。水面側が明るく、下が暗い"""
        P=s.pos(t);D=s.pos(t+.05)-s.pos(t-.05); D/=np.linalg.norm(D,axis=1,keepdims=True); S=np.cross([0,0,1.],D); S/=np.linalg.norm(S,axis=1,keepdims=True); U=np.cross(D,S); 
        # 群れの内側へ少し傾く
        rl=.22*np.sin(s.ph*3+t*.7)+.10; c,q=np.cos(rl)[:,None],np.sin(rl)[:,None]; S,U=S*c+U*q,U*c-S*q
        x=s.V[:,0]; A=.012+.085*np.clip(x-.18,0,None)**1.6; y=s.V[None,:,1]+A[None]*np.sin(2*math.pi*(x[None]*.95-s.tb[:,None]*t)+s.ph[:,None]); L=s.L[:,None,None]; W3=P[:,None]+L*((.45-x)[None,:,None]*D[:,None]+y[...,None]*S[:,None]+s.V[None,:,2,None]*U[:,None]); dy=A[None]*np.cos(2*math.pi*(x[None]*.95-s.tb[:,None]*t)+s.ph[:,None])*2*math.pi*.95
        n=s.N; N=(-n[None,:,0,None]*D[:,None]+n[None,:,1,None]*(S[:,None]+dy[...,None]*D[:,None]*.9)+n[None,:,2,None]*U[:,None]); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-9; v=W3-cam.p; v/=np.linalg.norm(v,axis=2,keepdims=True); vn_=(v*N).sum(2,keepdims=True); fl=(s.kind>=3)[None,:,None]&(vn_>0); N=np.where(fl,-N,N); vn_=np.where(fl,-vn_,vn_)
        R=v-2*vn_*N; up=N[...,2]; q=W3+sun[None,None]*(-W3[...,2:3]/sun[2]); ca=caustic(q[...,0].astype(np.float32),q[...,1].astype(np.float32),t*.6,7.,2.2); dif=np.maximum((N*sun).sum(2),0)*(.35+1.5*ca); al=s.al[None]*s.tone[:,None,None]
        E=env(up[...,None]*.9)*.42+dif[...,None]*np.array([.70,1.0,.95])*1.55; fr=(1-np.clip(-vn_,0,1))**4; sp_=s.sil[None,:,None]; col=al*E+env(R[...,2:3])*(sp_*.75+fr*.20); s.M.V=W3.reshape(-1,3); s.M.C0=(col*.50).reshape(-1,3)[s.M.T].astype(np.float32); return s.M
def shafts(cam,sun,t,n=1.,w=W,h=H):
    """屈折した太陽の向きから広がる光の筋"""
    a=np.cross(sun,[0,1.,0]); a/=np.linalg.norm(a); b=np.cross(sun,a); X=(np.arange(w//4)+.5-w/8)/(cam.f*w/4);Y=-(np.arange(h//4)+.5-h/8)/(cam.f*w/4); X,Y=np.meshgrid(X,Y); d=np.stack([X,Y,-np.ones_like(X)],-1)@cam.R.T; d/=np.linalg.norm(d,axis=-1,keepdims=True); u,v=d@a,d@b; ph=np.arctan2(v,u); th=np.arccos(np.clip(d@sun,-1,1)); return cv2.resize(_shaft(ph,th,t)*n,(w,h),interpolation=cv2.INTER_CUBIC)[...,None]
@njit(parallel=True,fastmath=True)
def _shaft(ph,th,t):
    h,w=ph.shape; o=np.empty((h,w),np.float32)
    for y in prange(h):
        for x in range(w):
            c,s=math.cos(ph[y,x]),math.sin(ph[y,x]); n=0.
            for k,(f,g) in enumerate(((5.,.50),(12.,.38),(29.,.24))): n+=g*vn(c*f+t*(.13+.05*k)+7*k,s*f-t*.09+3*k,51+k)
            n=max(0.,n/1.12-.42)*2.7; q=th[y,x]; o[y,x]=n**2.4*math.exp(-q/.62)*(1-math.exp(-(q/.10)**2))*1.6+.10*math.exp(-q/.30)
    return o
@shot('5-2a',4.25)
def s52a():
    S=ocean('fi',wind=5.5,ang=.9,amp=.75,seed=23); P=skyP('#D8E8EF','#9CC4DE','#3E7DBB','#FFF3DC',1.5,57,-24,.42,'#A9B7C6','#FFFFFF','#C6DAE6',1.,1.2); r=np.random.default_rng(6); n=640; R=np.clip(r.normal(6.2,2.0,n),1.9,11.); a0=r.uniform(0,6.283,n); z0=np.clip(r.normal(-6.3,2.5,n),-12.5,-1.4); w=1.55/R*r.uniform(.86,1.14,n); ph=r.uniform(0,6.283,n)
    def pos(t): a=a0+w*t; q=R+.40*np.sin(ph+t*.6); return np.stack([q*np.cos(a),q*np.sin(a),z0+.32*np.sin(ph*2+t*.7)],-1)
    F=Fish(pos,r.uniform(.72,1.12,n),ph,r.uniform(1.5,2.3,n)); D=Dust(1500,((-9,9),(-9,9),(-9,9)),3,v=(.05,.03,.02),size=(.004,.013)); a_=math.radians(-24); sw=math.sin(math.radians(33))/1.333; sun=np.array([math.sin(a_)*sw,math.cos(a_)*sw,math.sqrt(1-sw*sw)])
    # いけすの縁: 二重の浮き輪と、つなぐ金具
    RC=12.6; C=Mesh(); 
    for rr in(RC,RC+.9): c=circ(rr,.02,120); q=bars(c[:,0],c[:,1],.25,10); v,t_=quads(q.reshape(-1,4,3)); C.add(v,t_,0,(.012,.018,.02))
    k=np.arange(48)/48*2*math.pi; q=bars(np.stack([RC*np.cos(k),RC*np.sin(k),0*k],-1),np.stack([(RC+.9)*np.cos(k),(RC+.9)*np.sin(k),0*k],-1),.12,6); v,t_=quads(q.reshape(-1,4,3)); C.add(v,t_,0,(.012,.018,.02)); C.done()
    k=np.linspace(0,2*math.pi,121); NT=[]
    for i in range(120): z=np.linspace(-.1,-15,16); NT.append(np.stack([np.stack([np.full(15,RC*math.cos(k[i])),np.full(15,RC*math.sin(k[i])),z[:-1]],-1),np.stack([np.full(15,RC*math.cos(k[i])),np.full(15,RC*math.sin(k[i])),z[1:]],-1)],1))
    for z in np.arange(-.6,-15,-.66): NT.append(circ(RC,z,120))
    NT=np.concatenate(NT)
    def cam(t): e=t/4.25; return lookcam((3.6+.5*e,-6.0+.4*e,-12.4+.35*e),(-1.5-.4*e,3.6,-1.2),18.5,.05-.02*e)
    def env(z): k=np.clip((z+.25)/1.0,0,1); k=k*k*(3-2*k); b=np.clip((z-.62)/.16,0,1); return np.array([.004,.040,.062])*(1-k)+np.array([.035,.30,.36])*k+np.array([.55,.80,.78])*b
    def f(t,i):
        c=cam(t); S.at(t+2); ex=62.; sg=(1/(ex*.30),1/(ex*.92),1/(ex*1.05)); bg=sea(c,t,bot='#000C14',low='#012230',mid='#054E66',top='#2A9AB0',ray=.06,rs=16)*.72; sf,sz=S.under(c,P,bg,sg,k=.66,ss=2,deep=srgb('#022832')); im=np.where(np.isfinite(sf),np.minimum(sf,14),bg); im=im+shafts(c,sun,t,.19)*srgb('#A8EDEA')
        dn=np.linalg.norm(NT.mean(1)-c.p,axis=1)
        for q0,q1,al in((0,9,.55),(9,14,.40),(14,20,.26),(20,40,.14)):
            m=(dn>=q0)&(dn<q1); 
            if m.any(): l=lines(c,NT[m],1.6 if q0<9 else 1.1)[...,None]*al; im=im*(1-l*.85)+l*srgb('#0B4E5E')*.35
        o,_=draw(C,c,6,g0=(1,1,1),sig=sg,wat=bg,near=.4); im=o[...,:3]+im*(1-o[...,3:4])
        o,_=draw(F.at(t,c,sun,env),lambda u:cam(t+u*.02),8,g0=(1,1,1),sig=sg,wat=bg,near=.35); im=o[...,:3]+im*(1-o[...,3:4]); im=im+shafts(c,sun,t+.2,.07)*srgb('#A8EDEA')
        C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=np.array([0,0,(c.p[2]+12)*.8]); return film(haze(im,.10)+snow(D,C2,t,.12),i,exp=.12,bloom=.34,con=1.34,sat=1.12,vig=.40)
    return f
@shot('4-3a',5.79)
def s43():
    """Cyclesで描いた管と列車に、灯りのにじみと空気を足す"""
    d=[q for q in('tun1920','tun1600','tun1280','tun960') if os.path.isdir(B+'lay/'+q) and len([p for p in os.listdir(B+'lay/'+q) if p.endswith('.exr')])>=139][0]; J=json.load(open(B+'lay/tun.json'))
    def pic(i):
        # パソコンで描いた1920の絵は、色だけが入っている。奥行きは、960で描いた分を広げて使う
        if d!='tun1920': return rd(f'{d}/{i:04d}')[...,:3]
        import OpenEXR; c=OpenEXR.File(f'{B}lay/{d}/{i:04d}.exr',separate_channels=True).parts[0].channels; return np.nan_to_num(np.stack([np.asarray(c[k].pixels,np.float32) for k in 'RGB'],-1))
    def f(t,i):
        i=min(max(i,0),139); a=fit(pic(i)); z=fit(np.minimum(rd(f"{d if d!='tun1920' else 'tun960'}/{i:04d}",'Depth'),400)); c=Cam(m=np.array(J['cam'][i]),lens=J['lens']); k=np.exp(-z/210)[...,None]; im=a*k+(1-k)*srgb('#8FA6AC')*.10; hl=[(np.array(p),np.array(v)) for p,v in J['hl'][i]]; g=0
        for p,v in hl:
            q,zz=c.proj(p[None]); 
            if zz[0]>1.2: e=1/(1+(zz[0]/26)**2); x=(np.arange(W//4)+.5)*4-q[0,0];y=(np.arange(H//4)+.5)*4-q[0,1]; r2=(x[None]**2+y[:,None]**2)/(W/1920)**2; g=g+e*(.55*np.exp(-r2/(2*70**2))+.16*np.exp(-r2/(2*260**2))+.05*np.exp(-r2/(2*620**2)))
        im=im+cones(c,z,[p for p,_ in hl],[v for _,v in hl],np.array([srgb('#FFF0D8')]*2)*.0045,L=34.,a0=.35,sp_=.34,n=26,ex=20)
        if np.ndim(g): im=im+cv2.resize(g.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*srgb('#FFEBCB')*.55
        return film(haze(im,.16),i,exp=.80,bloom=.19,hal=.06,con=1.10,sat=1.08)
    return f
if __name__=='__main__': main()
