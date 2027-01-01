from ras import *
"""球体の頭を囲む、海に浮かぶ防波堤(客船の港を兼ねる)と客船"""
R0,R1,ZD=322.,376.,5.2; NL=180   # 内側と外側の半径、床の高さ、灯りの数
WM=srgb('#FFC27A'); WL=np.array([.62,.63,.62],np.float32)
def pol(r,a,z): return np.stack([r*np.cos(a),r*np.sin(a),np.broadcast_to(z,np.shape(r*np.cos(a)))],-1)
def grid(P):
    n,m=P.shape[:2]; i=(np.arange(n-1)[:,None]*m+np.arange(m-1)[None]).reshape(-1); q=np.stack([i,i+m,i+m+1,i+1],1); return P.reshape(-1,3),np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype(np.int32)
def gid(a): return 1+(np.floor(np.degrees(a)%360/2).astype(int)%NL)
def pool(r,a,rl,h=5.):
    """灯りの列(半径rl、NL個)が床に落とす明るさ"""
    s=2*math.pi/NL; u=(a/s-.5-np.round(a/s-.5))*s*rl; o=0
    for k in(-1,0,1): d2=(u-k*s*rl)**2+(r-rl)**2+h*h; o=o+h*h*h/d2**1.5
    return o
def port():
    M=Mesh(); al=np.array([.36,.35,.33],np.float32); A=np.linspace(0,2*math.pi,1081)
    def face(P,c0,c1,f=0,a=al): 
        V,T=grid(P); n=np.cross(V[T[0,1]]-V[T[0,0]],V[T[0,2]]-V[T[0,0]]); g=gid(np.arctan2(V[T].mean(1)[:,1],V[T].mean(1)[:,0])); M.add(V,T,f|1|4,np.broadcast_to(np.asarray(c0,np.float32),P.shape).reshape(-1,3),np.broadcast_to(np.asarray(c1,np.float32),P.shape).reshape(-1,3),uv=np.stack([np.repeat(A,P.shape[1])*350,np.tile(np.arange(P.shape[1])*4.,len(A))],-1)[T],g=g,a=a)
    r=np.linspace(R0,R1,13); a,rr=np.meshgrid(A,r,indexing='ij'); L=pool(rr,a,R0+3.5)+.8*pool(rr,a,R1-6); face(pol(rr,a,ZD),al*np.array([1.,1.,1.02]),al*WM*(L*1.35+.03)[...,None],16)
    for R_,z0,z1,k in((R0,-3,ZD,.8),(R1,-3,ZD,.7),(R1-1.2,ZD,ZD+3.4,1.),(R1,ZD,ZD+3.4,.9)): z=np.linspace(z0,z1,3); a,zz=np.meshgrid(A,z,indexing='ij'); l=pool(np.full(a.shape,R_-.5),a,R1-6 if R_>350 else R0+3.5,4)*(.55 if R_<R1 else .02); face(np.stack([R_*np.cos(a),R_*np.sin(a),zz],-1),al*k*.8,al*WM*l[...,None])
    z=ZD+3.4; a,rr=np.meshgrid(A,np.array([R1-1.2,R1]),indexing='ij'); face(pol(rr,a,z),al,al*.03)
    # 灯り
    s=(np.arange(NL)+.5)/NL*2*math.pi
    for rl,h,k in((R0+3.5,5.,1.),(R1-6,5.,.8)):
        b=pol(np.full(NL,rl),s,ZD); q=bars(b,b+[0,0,h],.09,6); v,t=quads(q.reshape(-1,4,3)); M.add(v,t,0,(.03,.03,.03),(.02,.015,.01)); P,_=boxes(b+[0,0,h],np.full((NL,3),.62),s); v,t=quads(P.reshape(-1,4,3)); M.add(v,t,5,(.3,.3,.3),WM*9*k,g=np.tile(np.repeat(gid(s),6),2))
    # 手すり(内側)
    n=1440; a=np.arange(n)/n*2*math.pi; b=pol(np.full(n,R0+.6),a,ZD); q=np.concatenate([bars(b,b+[0,0,1.1],.03,4)]+[bars(b+[0,0,h],np.roll(b,-1,0)+[0,0,h],r_,4) for h,r_ in((1.1,.045),(.7,.02),(.35,.02))]); v,t=quads(q.reshape(-1,4,3)); M.add(v,t,0,(.35,.36,.37),WM*.10)
    # 建物: 客船ターミナル(南)と、ところどころの店や木
    def arc(a0,a1,r0,r1,z0,z1,win=1,roof=True,n=60,cw=3.4,ch=4.2,fr=.86,g=1.):
        a=np.linspace(a0,a1,n); 
        for R_,o in((r0,0),(r1,1)):
            P=np.stack([pol(np.full(n,R_),a,z0),pol(np.full(n,R_),a,z1)],1); V,T=grid(P); uv=np.stack([np.repeat(a,2)*R_,np.tile([0,z1-z0],n)],-1)[T]; M.add(V,T,1|2|4,WL*.5,WL*WM*.05,uv=uv,p4=(cw,ch,fr,g),g=gid(np.arctan2(V[T].mean(1)[:,1],V[T].mean(1)[:,0])))
        for z,e in((z1,1.6),): P=np.stack([pol(np.full(n,r0-e),a,z),pol(np.full(n,r1+e),a,z)],1); V,T=grid(P); M.add(V,T,1,WL*.9,WL*.02); P=np.stack([pol(np.full(n,r0-e),a,z),pol(np.full(n,r0-e),a,z+.7)],1); V,T=grid(P); M.add(V,T,1,WL*.9,WL*WM*.22); P=np.stack([pol(np.full(n,r1+e),a,z),pol(np.full(n,r1+e),a,z+.7)],1); V,T=grid(P); M.add(V,T,1,WL*.8,WL*WM*.10)
        for q in(a[0],a[-1]): P=np.array([[pol(r0,q,z0),pol(r1,q,z0),pol(r1,q,z1),pol(r0,q,z1)]]); V,T=quads(P); M.add(V,T,1,WL*.5,WL*WM*.06)
    D=math.radians
    arc(D(-124),D(-99),346,364,ZD,ZD+9,n=90); arc(D(-121),D(-103),349,361,ZD+9.7,ZD+14.5,n=70); arc(D(-81),D(-52),346,364,ZD,ZD+9,n=90); arc(D(-78),D(-60),349,361,ZD+9.7,ZD+14.5,n=70)
    r=np.random.default_rng(4)
    for k in range(26): q=D(-40+k*8.6+r.uniform(-1,1)); w=r.uniform(.012,.03); arc(q,q+w,350,350+r.uniform(8,13),ZD,ZD+r.choice([4.2,8.4]),n=8,g=.9)
    tr=[]; 
    for k in range(420):
        q=r.uniform(0,2*math.pi); R_=r.choice([336.,341.,367.5]); h_=r.uniform(3.2,6.)
        if abs((q-1.5*math.pi+math.pi)%(2*math.pi)-math.pi)*340>26: tr.append((R_*math.cos(q),R_*math.sin(q),h_))
    L,Tt=ico(4)
    for x,y,h in tr: d=pool(np.array([math.hypot(x,y)]),np.array([math.atan2(y,x)]),R0+3.5)[0]; V=L*np.array([h*.36,h*.36,h*.42])*(1+.13*r.normal(0,1,(len(L),1))+.25*np.array([vn(a*2.1+x,b*2.1+y+c*2.3,5)-.5 for a,b,c in L])[:,None])+np.array([x,y,ZD+h*.72]); up=np.clip(L[:,2]*.5+.6,.2,1); M.add(V,Tt,0,np.array([.05,.085,.04])*up[:,None],np.array([.06,.075,.02])*(1.15-up)[:,None]*(.4+d))
    # 橋 4本。頭の縁まで
    for q in(D(-90),D(0),D(90),D(180)):
        n=48; u=np.linspace(R0+1,146,n); dx,dy=math.cos(q),math.sin(q); w=4.6; z=ZD+1.5*np.sin(np.linspace(0,math.pi,n)); s=np.arange(n)%2; 
        P=np.stack([np.stack([u*dx-dy*k,u*dy+dx*k,z],-1) for k in(-w,-w*.4,w*.4,w)],1); V,T=grid(P); c=np.broadcast_to((.55+.45*np.cos(np.arange(n)*math.pi/2.))[:,None,None],P.shape); M.add(V,T,1,al,(al*WM*.75*c).reshape(-1,3))
        for k in(-w,w):
            P=np.stack([np.stack([u*dx-dy*k,u*dy+dx*k,z-1.6],-1),np.stack([u*dx-dy*k,u*dy+dx*k,z],-1)],1); V,T=grid(P); M.add(V,T,1,al*.6,al*WM*.10); e=np.stack([u*dx-dy*k,u*dy+dx*k,z],-1); bb=np.concatenate([bars(e[:-1]+[0,0,1.1],e[1:]+[0,0,1.1],.05,4),bars(e,e+[0,0,1.1],.035,4)]); v,t=quads(bb.reshape(-1,4,3)); M.add(v,t,0,(.3,.3,.3),WM*.14); m=e[::4]; P,_=boxes(m+[0,0,1.35],np.full((len(m),3),.40)); v,t=quads(P.reshape(-1,4,3)); M.add(v,t,5,(.2,.2,.2),WM*7,g=gid(np.array([q]))[0])
        for x in u[4::6]: P,_=boxes([[x*dx,x*dy,.2]],[[7,11,2.4]],[q]); v,t=quads(P.reshape(-1,4,3)); M.add(v,t,0,al*.5,al*.03)
    return M
def liner(M,L=236.,B=16.,pos=(0,0),ang=0.,lit=1.,g0=400):
    """客船"""
    n=61; x=np.linspace(-1,1,n); hb=B*np.clip(1-np.maximum(0,(x-.35)/.65)**2.1,0,1)*np.clip(1-np.maximum(0,(-x-.86)/.14)**2*.35,0,1); H_=np.array([-2.,1.,2.,9.,13.5]); fl=np.array([.80,.92,.94,1.,1.]); rk=np.array([-.06,-.035,-.03,0,.012])
    ca,sa=math.cos(ang),math.sin(ang); tr=lambda P:np.stack([P[...,0]*ca-P[...,1]*sa+pos[0],P[...,0]*sa+P[...,1]*ca+pos[1],P[...,2]],-1); wh=np.array([.74,.75,.74],np.float32); nv=np.array([.035,.055,.10],np.float32)
    for sd in(-1,1):
        P=np.stack([np.stack([x*L/2*(1+rk[k]*(x>0)*x),sd*hb*(fl[k]*(1-.35*np.maximum(0,(x-.5)/.5)*(1-k/4))),0*x+H_[k]+2.2*np.maximum(0,(x-.55)/.45)**2*(k/4)],-1) for k in range(5)],1); V,T=grid(tr(P)); z=V[:,2]; c=np.where((z<8.)[:,None],nv,wh); M.add(V,T,1,c*(.55+.3*(z>8))[:,None],c*WM*.05)
        # 船腹の丸窓の列
        for zz in(7.2,10.6): u=np.linspace(-.90,.62,96); P=np.stack([u*L/2,sd*(np.interp(u,x,hb)*np.interp(zz,H_,fl)+.12),0*u+zz],-1); P=np.stack([P+[-.5,0,-.5],P+[.5,0,-.5],P+[.5,0,.5],P+[-.5,0,.5]],1); v,t=quads(tr(P)); r=np.random.default_rng(int(zz*10)); e=(r.random(96)<.7)*r.uniform(.4,1.3,96); M.add(v,t,5,(.02,.02,.02),np.tile(np.repeat((WM[None]*e[:,None]*2.2)[:,None],3,1),(2,1,1)),g=g0)
    P=np.stack([np.stack([x*L/2,-hb,0*x+13.4],-1),np.stack([x*L/2,hb,0*x+13.4],-1)],1); V,T=grid(tr(P)); M.add(V,T,1,wh*.6,wh*WM*.12)
    z=13.4; lv=[(-.90,.56,.99,3.1),(-.88,.55,1.,3.1),(-.86,.54,.98,3.1),(-.84,.53,.96,3.1),(-.80,.51,.94,3.1),(-.74,.48,.86,3.1),(-.52,.44,.72,3.3)]
    for k,(a,b,w,h) in enumerate(lv):
        cx,lx,wy=(a+b)/2*L/2,(b-a)*L/2,2*B*w; P,uv=boxes([[cx,0,z+h/2]],[[lx,wy,h]]); v,t=quads(tr(P[:,2:].reshape(-1,4,3))); M.add(v,t,1|2|4,wh*.75,wh*WM*.10,uv=uv[:,2:].reshape(-1,2)[t],p4=(2.7,h,.80,1.25*lit),g=g0+k); P2,_=boxes([[cx,0,z+h]],[[lx+2.2,wy+2.4,.35]]); v,t=quads(tr(P2.reshape(-1,4,3))); M.add(v,t,1,wh*.8,wh*WM*.22); z+=h
    P,_=boxes([[-.30*L/2,0,z+4.5]],[[15,8.5,9.]]); q=tr(P.reshape(-1,4,3)); v,t=quads(q); M.add(v,t,1,nv*4,nv*WM*3); P,_=boxes([[.36*L/2,0,z+5.]],[[1.2,1.2,10.]]); v,t=quads(tr(P.reshape(-1,4,3))); M.add(v,t,1,wh*.7,wh*.05)
    for sd in(-1,1): e=np.linspace(-.70,.36,11); P,_=boxes(np.stack([e*L/2,0*e+sd*(B+1.2),0*e+17.6],-1),np.tile([[7.2,2.4,2.3]],(11,1))); v,t=quads(tr(P.reshape(-1,4,3))); M.add(v,t,1,(.62,.24,.07),np.array([.62,.24,.07])*WM*.25)
    e=np.linspace(-.82,.50,70); P,_=boxes(np.stack([e*L/2,0*e,0*e+z+.5+6*np.exp(-((e+.1)/.4)**2)],-1),np.full((70,3),.42)); v,t=quads(tr(P.reshape(-1,4,3))); M.add(v,t,5,(.2,.2,.2),WM*4,g=g0+9); return M
_PP=None
def folk(M,L):
    """人。L=[(種類,x,y,z,向き),…]"""
    global _PP
    if _PP is None: _PP=np.load(B+'lay/people.npz')
    for i,x,y,z,f in L:
        V,T,C,N=[_PP[f'{k}{i}'] for k in 'VTCN']; ca,sa=math.cos(f),math.sin(f); R=np.array([[ca,sa,0],[-sa,ca,0],[0,0,1.]]); v=V@R+np.array([x,y,z]); n=(N@R).astype(np.float32); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9; l=pool(np.array([math.hypot(x,y)]),np.array([math.atan2(y,x)]),R0+3.5)[0]; g=gid(np.array([math.atan2(y,x)]))[0]
        C=np.maximum(C,.012); M.add(v,T,4,C[:,None]*(.42+.58*n[T][...,2:3]*.8),C[:,None]*WM*np.clip(n[T][...,2:3]*.7+.35-n[T][...,1:2]*-.25,.05,1)*(l*1.2+.1),g=g,n=n,a=(.3,.3,.3))
def sunny(M,el,az,k=1.3,base=.62,warm=(1.,.62,.36)):
    """太陽の向きに合わせて、面の明るさと色を変える"""
    e,a=math.radians(el),math.radians(az); d=np.array([math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)]); n=M.N@d.astype(np.float32); n=np.where((M.F&1)[:,None]>0,np.abs(n)*0+np.maximum(n,0)*.0+np.maximum(n,0),np.maximum(n,0)); m=(M.F&4)==0; m|=(M.C1.max((1,2))<1.); M.C0[m]=M.C0[m]*(base+k*n[m][...,None]*np.asarray(warm,np.float32)); return M
def above(M,z0=-1.):
    """水面より上にある面だけにする(水への映りこみ用)"""
    k=M.V[:,2][M.T].max(1)>z0; o=Mesh(); o.V=M.V; [setattr(o,n,getattr(M,n)[k]) for n in('T','F','C0','C1','U','P4','G','N','A')]; return o
def build():
    M=port(); q=math.radians(-90+26); R_=R1+22; liner(M,236,16,(R_*math.cos(q),R_*math.sin(q)),q+math.pi/2,g0=400); q=math.radians(-90-37); liner(M,172,12.5,((R1+18)*math.cos(q),(R1+18)*math.sin(q)),q+math.pi/2,g0=420); folk(M,[(1,-11.6,-347.,ZD,.15),(0,-10.7,-346.7,ZD,-.1),(3,-2.6,-343.,ZD,.0),(2,-1.6,-341.5,ZD,.05),(4,7.5,-346.,ZD,-.5),(1,8.4,-345.5,ZD,-.2),(2,3.0,-326.5,ZD,.0),(3,-.8,-318.,ZD+.2,.0),(0,1.0,-300,ZD+.5,.0),(1,1.7,-300.3,ZD+.5,.0),(2,-1.6,-280.,ZD+.9,.0),(4,-15.5,-324.,ZD,-.3),(3,-16.4,-324.2,ZD,.2),(0,16.,-324.2,ZD,.3)]); return M.done()
