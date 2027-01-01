from mud import *
from c_mix import stk,flick,shake
from comp import _h
"""2-2 お風呂のボール。1単位=5cm(波の計算を人の大きさに合わせるため)"""
KU=20.; BOX=np.array([-.40,.40,-1.05,.66,-.60])*KU; TIL=.049*KU
@njit(fastmath=True,cache=True)
def caus(x,y,t):
    """水面のゆれが作る、光のあみ目"""
    w1=vn3(x*.55,y*.55,t*.55,11)*1.6;w2=vn3(x*.55+9,y*.55,t*.55,23)*1.6; a=1-abs(2*vn3(x*.62+w1,y*.62+w2,t*.75,31)-1);b=1-abs(2*vn3(x*.98-w2+4,y*.98+w1,t*.95+5,47)-1); m=min(a,b); return 2.6*m**7+1.1*(a*b)**5
@njit(parallel=True,fastmath=True,cache=True)
def _tub(w,h,R,f,sx,sy,px,py,pz,B,tl,t,sg,mirz):
    out=np.zeros((h,w,3),np.float32);dep=np.zeros((h,w),np.float32); q=1/(f*w)
    for y in prange(h):
        for x in range(w):
            a=(x+.5-w/2+sx*w)/(f*w); b=-(y+.5-h/2-sy*w)/(f*w); n=1/math.sqrt(a*a+b*b+1); dx=(R[0,0]*a+R[0,1]*b-R[0,2])*n;dy=(R[1,0]*a+R[1,1]*b-R[1,2])*n;dz=(R[2,0]*a+R[2,1]*b-R[2,2])*n; cz=pz
            if mirz: dz=-dz;cz=-pz
            T=1e9;ax=0
            for i,(o,d,l0,l1) in enumerate(((px,dx,B[0],B[1]),(py,dy,B[2],B[3]))):
                v=(l1-o)/d if d>1e-6 else ((l0-o)/d if d<-1e-6 else 1e9)
                if v<T: T=v;ax=i
            if dz<-1e-6:
                v=(B[4]-cz)/dz
                if v<T: T=v;ax=2
            X=px+dx*T;Y=py+dy*T;Z=cz+dz*T; fp=T*q
            if ax==0: u=Y;v=Z;co=abs(dx);lt=.52
            elif ax==1: u=X;v=Z;co=abs(dy);lt=.62
            else: u=X;v=Y;co=abs(dz);lt=1.
            I=math.floor(u/tl);J=math.floor(v/tl);a_=u/tl-I;b_=v/tl-J; e=min(min(a_,1-a_),min(b_,1-b_))*tl; fp2=fp/max(co,.15); g=min(1.,max(0.,(e-.030-fp2*.2)/(.028+fp2))); h1=_h(int(I),int(J),int(ax)*7+3); k=.90+.16*h1
            r0,r1,r2=.70*k,.84*k,.82*k
            if ax<2 and -3.2<J*tl<-1.6 : r0,r1,r2=.10*k,.34*k,.42*k
            r=.50*(1-g)+r0*g;gg=.55*(1-g)+r1*g;bb=.53*(1-g)+r2*g
            c=caus(X*.42+Z*.12,Y*.42,t) if ax==2 else caus((X if ax==1 else Y)*.40,Z*.17,t); amb=lt*(.30+.16*max(0.,1+Z/12.)); ao=min(1.,.45+.55*min(min(X-B[0],B[1]-X),min(min(B[3]-Y,9.),Z-B[4]) if ax!=2 else min(B[3]-Y,9.))/5. if ax!=9 else 1.); L=amb*ao+c*.34*lt
            sp_=(1-co)**4*.25*g; L2=L; r=r*L2+sp_*.5;gg=gg*L2+sp_*.6;bb=bb*L2+sp_*.6
            f0=math.exp(-T*sg[0]);f1=math.exp(-T*sg[1]);f2=math.exp(-T*sg[2]); out[y,x,0]=r*f0+.12*(1-f0);out[y,x,1]=gg*f1+.34*(1-f1);out[y,x,2]=bb*f2+.38*(1-f2);dep[y,x]=T
    return out,dep
def tub(c,t,mir=False,w=W,h=H): return _tub(w,h,c.R,c.f,c.shift[0],c.shift[1],*c.p,BOX,TIL,t,np.array([.030,.008,.009]),mir)
@njit(parallel=True,fastmath=True,cache=True)
def _cl(P,N,A,t):
    h,w,_=P.shape; o=np.ones((h,w),np.float32)
    for y in prange(h):
        for x in range(w):
            if A[y,x]>.02: X,Y,Z=P[y,x,0]*20,P[y,x,1]*20,P[y,x,2]*20; o[y,x]=1+(caus(X*.62+Z*.10,Y*.62,t)-.42)*1.25*min(1.,max(0.,N[y,x,2]*.75+.35))
    return o
def pn(n):
    """位置と向き。輪郭の画素は位置が0のままなので、隣の画素の値で埋める(光の網が輪郭で点々に光るのを防ぐ)"""
    P=rd(n,'Position').astype(np.float32); N=rd(n,'Normal').astype(np.float32); v=(np.abs(P).sum(-1)>0).astype(np.float32); N=N/np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-3)
    for _ in range(3):
        q=cv2.blur(v,(3,3)); w=(v==0)&(q>0)
        for A in(P,N): b=cv2.blur(A*v[...,None],(3,3)); A[w]=b[w]/q[w][:,None]
        v[w]=1
    return fit(P),fit(N)
def dn(n):
    """奥行き。輪郭の画素は空の値のままなので、隣の画素の値で埋める(輪郭が点々に欠けるのを防ぐ)"""
    D=np.minimum(rd(n,'Depth'),9.).astype(np.float32); sh=D.shape; D=D.reshape(sh[0],sh[1]); v=(D<8.9).astype(np.float32)
    for _ in range(3): q=cv2.blur(v,(3,3)); w=(v==0)&(q>0); b=cv2.blur(D*v,(3,3)); D[w]=b[w]/q[w]; v[w]=1
    return fit(D)
class Bath:
    def __init__(s):
        from c_sea import ocean
        from sea import skyP
        s.S=ocean('bath',wind=3.,ang=.7,amp=.42,lam=1.,seed=5,L=(92.,23.,6.)); s.P=skyP('#B7C4BE','#DCE0D6','#F3EFE2','#FFE6BE',1.5,64,-28,0.,opp='#9FAFAB',k=.92)
        c=Cam('bath'); s.c0=c; c2=Cam(m=c.M.copy(),lens=c.lens,shift=c.shift); c2.p=c.p*KU; s.c=c2; g=lambda n:fit(rd(n)); s.hold,s.open,s.ball,s.hm,s.om=[g('bh_'+n) for n in('hold','open','ball','hold_m','open_m')]; s.D={n:dn('bh_'+n) for n in('hold','open')}; s.PN={n:pn('bh_'+n) for n in('hold','open','ball')}
        s.fr=1/np.sqrt(((np.arange(W)+.5-W/2)[None]/(c.f*W)+c.shift[0]/c.f)**2+((np.arange(H)+.5-H/2)[:,None]/(c.f*W)-c.shift[1]/c.f)**2+1)
    def surf(s,t,rings):
        S=s.S.at(t); a=S.t[0]
        if rings:
            N=a.h.shape[0]; x=((np.arange(N)/N*a.L+a.L/2)%a.L)-a.L/2; r=np.hypot(x[None],x[:,None]-0.); 
            for t0,A,lam,cc in rings:
                u=t-t0
                if u>0: q=r-cc*u; a.h+=(A*math.exp(-u*.55)*min(1,u*6)*np.cos(2*math.pi*q/lam)*np.exp(-(q/(lam*1.5))**2)/np.sqrt(1+r*.12)*(r>.0)+A*.8*math.exp(-u*1.6)*math.cos(u*9)*np.exp(-(r/2.6)**2)).astype(np.float32)
            from sea import _mip,_slope
            a.m=_mip(_slope(a.h,a.L)); a.buf=np.concatenate([m.reshape(-1,4) for m in a.m],0); S.hmx=float(a.h.max()+S.t[1].h.max())
        return S
@shot('2-2',7.33)
def s22():
    b=Bath(); c=b.c; r=np.random.default_rng(8); T0=3.36;TB=4.16;TF=5.30; R_=.105*KU
    def zb(t):
        """ボールの高さ(1単位5cm)"""
        if t<T0: return -.285*KU-.10*math.sin(t*1.3)*.35
        if t<TB: u=(t-T0)/(TB-T0); return -.285*KU+(.285*KU+.3)*u**1.75
        if t<TF: u=(t-TB)/(TF-TB); return .3+4*7.6*u*(1-u)
        u=t-TF; return .55-3.4*math.sin(min(u*4.4,math.pi))*math.exp(-u*1.1)*(u*4.4<math.pi)+.5*math.exp(-u*1.2)*math.sin(u*5.)
    p0,z0=b.c0.proj(np.array([[0,0,-.285]])); p0=p0[0];z0=z0[0]*KU
    def sprite(im,t,mz=1):
        """ボールの絵を、高さzbの位置へ動かす"""
        zc=zb(t); q,z=c.proj(np.array([[0,0,zc*mz]])); s=z0/z[0]; a=im if mz>0 else im[::-1]; u=p0[0]/W; v=p0[1]/H if mz>0 else 1-p0[1]/H; return zoom(a,s,u,v,q[0,0]-W/2,q[0,1]-H/2)
    X=((np.arange(W)+.5-W/2+c.shift[0]*W)/(c.f*W))[None];Y=(-(np.arange(H)+.5-H/2-c.shift[1]*W)/(c.f*W))[:,None]; Q=c.R; DX=(Q[0,0]*X+Q[0,1]*Y-Q[0,2])*b.fr;DY=(Q[1,0]*X+Q[1,1]*Y-Q[1,2])*b.fr;DZ=(Q[2,0]*X+Q[2,1]*Y-Q[2,2])*b.fr
    def sphz(zc): o=c.p-np.array([0,0,zc]); B_=DX*o[0]+DY*o[1]+DZ*o[2]; D=B_*B_-(o@o-R_*R_); return np.where(D>0,-B_-np.sqrt(np.maximum(D,0)),1e6)
    # 泡: ボールのあとに残るもの、落ちてきて巻き込むもの
    n1=520; b1=T0+(TB-T0)*r.random(n1)**.8; an=r.uniform(0,6.28,n1); ra=R_*np.sqrt(r.random(n1))*.95; s1=np.exp(r.uniform(math.log(.012),math.log(.085),n1)); v1=.7+s1*16; n2=1500; b2=TF+r.uniform(-.02,.42,n2); an2=r.uniform(0,6.28,n2); ra2=R_*1.15*np.sqrt(r.random(n2)); s2=np.exp(r.uniform(math.log(.010),math.log(.12),n2)); d2=r.gamma(2.,1.05,n2); v2=.8+s2*15; ph=r.uniform(0,6.28,(n1+n2,2)); n3=900; an3=r.uniform(0,6.28,n3); ra3=R_*(.55+.75*r.random(n3)); s3=np.exp(r.uniform(math.log(.010),math.log(.075),n3)); b3=TB+r.uniform(-.10,.22,n3); d3=r.gamma(1.6,.55,n3)
    def bub(t):
        P=[];S=[]
        u=t-b1; k=u>0; z=np.array([zb(x) for x in b1])-R_*.72+v1*np.maximum(u,0); w=.18*np.sin(u*5+ph[:n1,0])*np.minimum(u,1); P.append(np.stack([ra*np.cos(an)*(1+.25*np.minimum(u,2))+w,ra*np.sin(an)*(1+.25*np.minimum(u,2)),z],-1)[k&(z<-.12)]);S.append(s1[k&(z<-.12)])
        for bb,aa,rr,ss_,dd,vv,pp in((b2,an2,ra2,s2,d2,v2,ph[n1:]),(b3,an3,ra3,s3,d3,.8+s3*15,ph[:n3])):
            u=t-bb; k=u>0; uu=np.maximum(u,0); z=-dd*(1-np.exp(-uu*7))*1.25+vv*np.maximum(uu-.22,0); w=.2*np.sin(uu*5+pp[:,0])*np.minimum(uu,1); q=rr*(1+.35*(1-np.exp(-uu*3))); k=k&(z<-.10); P.append(np.stack([q*np.cos(aa)+w,q*np.sin(aa),z],-1)[k]);S.append(ss_[k])
        return np.concatenate(P),np.concatenate(S)
    def f(t,i):
        S=b.surf(t*2.6+3,[(TB*2.6+3-.15,.34,3.4,1.55),(TF*2.6+3,.62,3.8,1.6),(TF*2.6+3+1.2,.22,3.0,1.5)]); bg,td=tub(c,t); mbg,_=tub(c,t,True); op=ss(T0-.02,T0+.20,t); mv=min(1.,max(0.,(t-T0-.10)/1.0)); sx,sy=shake(t*.8,1.,2); wob=.006*math.sin(t*2.3)
        def hnd(A,B,sg_=1):
            """左右の手を別々に動かす"""
            a=A*(1-op)+B*op if 0<op<1 else (A if op<=0 else B)
            if mv<=0: return a
            xx=np.abs(np.arange(W)-W/2)/(.05*W); a=a*np.clip(1-min(1,mv*8)*(1-np.clip(xx-.15,0,1)),0,1)[None,:,None].astype(np.float32)
            dx=int(min(.49,(mv**1.6)*.50)*W);dy=int(-(mv**1.5)*H*.30)*sg_; o=np.zeros_like(a); h2=W//2
            o[:,:h2]=np.roll(a[:,:h2],(dy,-dx),(0,1)); o[:,max(0,h2-dx):h2]=0; q=np.roll(a[:,h2:],(dy,dx),(0,1)); q[:,:dx]=0; o[:,h2:]=q
            if dy<0: o[dy:]=0
            if dy>0: o[:dy]=0
            return o
        lit=lambda n,a:np.concatenate([a[...,:3]*_cl(b.PN[n][0].astype(np.float64),b.PN[n][1].astype(np.float64),a[...,3].astype(np.float64),t)[...,None],a[...,3:]],-1).astype(np.float32)
        H0=np.concatenate([lit('hold',b.hold),b.D['hold'][...,None]*b.hold[...,3:4]],-1) if op<1 else None; O0=np.concatenate([lit('open',b.open),b.D['open'][...,None]*b.open[...,3:4]],-1) if op>0 else None; hd=hnd(H0 if H0 is not None else O0,O0 if O0 is not None else H0)
        # 水面に映る像
        mr=hnd(b.hm,b.om,-1); mi=mbg*(1-mr[...,3:4])+mr[...,:3]*3.4
        if t>T0: ms=sprite(b.ball,t,-1); mi=mi*(1-ms[...,3:4])+ms[...,:3] if zb(t)<1.5 else mi
        sf,sz=S.under(c,b.P,bg,(.004,.0015,.0015),ss=2,k=1.,deep=srgb('#6FA3A0')*.6,mir=np.concatenate([mi,np.ones((H,W,1),np.float32)],-1).astype(np.float32),mc=(0,3.)); v=cv2.blur((sz<td).astype(np.float32),(2,2))[...,None]; im=bg*(1-v)+np.minimum(np.nan_to_num(sf),14)*v
        lim=np.where(sz<td,sz,1e6)
        P,sr=bub(t); d=c.p[1]
        if t>T0:
            bs=0; ms=0
            for k in range(5):
                tt=t+(k/5-.5)*.5/24; q=sprite(b.ball,tt); m=np.clip((lim-sphz(zb(tt)))/.10+.5,0,1)[...,None]; bs=bs+q*m/5
            if len(P): far=P[:,1]>0; im=bubbles(im.astype(np.float32),c,P[far],sr[far],.8,np.array([.86,.95,.95]),np.array([.30,.50,.52]),near=2.,vel=(0,0,1.2/24),sub=3)
            cs=lit('ball',b.ball)[...,:3].mean()/max(b.ball[...,:3].mean(),1e-6); im=im*(1-bs[...,3:4])+bs[...,:3]*cs
        hz=hd[...,4]/np.maximum(hd[...,3],1e-3)*KU; m=np.clip((lim*b.fr-hz)/.25+.5,0,1); m=m*np.clip((sphz(zb(t))*b.fr-hz)/.12+.5,0,1) if op>0 else m; m=m[...,None]*(mv<1); im=im*(1-hd[...,3:4]*m)+hd[...,:3]*m
        if t>T0 and len(P): near_=~far; im=bubbles(im.astype(np.float32),c,P[near_],sr[near_],.8,np.array([.90,.97,.97]),np.array([.34,.54,.56]),near=2.,vel=(0,0,1.2/24),sub=3)
        z_=1.045+.035*ease(t/7.33); return film(zoom(im,z_,.5,.5,sx*2.2*SC,sy*2.*SC-(8*SC*math.exp(-abs(t-TB)*7))),i,exp=.62,bloom=.17,con=1.26,sat=1.36)
    return f
if __name__=='__main__': main()
