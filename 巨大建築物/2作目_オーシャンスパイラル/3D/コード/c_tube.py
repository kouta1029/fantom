from water import *
from c_mix import stk,flick,shake
from c_gond import gondola,lookcam,helix_img,RAD
"""4-3a 管の中ですれ違う / 4-4b 曇った窓 / 5-2a 網の中の魚 / 3-2b 窓の縁"""
@njit(parallel=True,fastmath=True,cache=True)
def _tube(w,h,f,cx,cy,rx,ry,z0,R,bend,t,o,sm):
    """曲がった管の内側。z=管に沿った距離。カメラは管の中心から(rx,ry)"""
    out=np.empty((h,w,3),np.float32); dep=np.empty((h,w),np.float32)
    for y in prange(h):
        for x in range(w):
            c0=c1=c2=0.; dd=0.
            for s in range(sm):
                u=(x+.5+(s%2)*.5-.25-w/2)/f+cx; v=-(y+.5+(s//2)*.5-.25-h/2)/f+cy; zc=z0+t*0
                # 管の中心線 X(z)=bend*z^2/2 へ、くり返しで当たりを探す
                d=1.; px=rx;py=ry; 
                lo=0.;z=.2
                for k in range(26):
                    X=rx+u*z-bend*z*z*.5; Y=ry+v*z; q=math.sqrt(X*X+Y*Y); e=R-q
                    if e<.004*z or z>420: break
                    sl=math.sqrt((u-bend*z)**2+v*v)+1e-4; z+=max(.02,e/sl*.92)
                if z>418: c0+=.030;c1+=.024;c2+=.016;dd+=z; continue
                X=rx+u*z-bend*z*z*.5; Y=ry+v*z; th=math.atan2(Y,X); sz=z+zc; 
                nx=-X/R;ny=-Y/R
                # 灯りの輪: 12mごと。手前と奥の輪から照らす
                P=12.; a=sz/P; fr=(a-math.floor(a))*P; li=0.
                for k in range(-2,3):
                    dz=k*P-fr+0.; dz=dz
                    for th2 in(.9,2.24):
                        lx=math.cos(th2)*(R-.35);ly=math.sin(th2)*(R-.35); ax=lx-X;ay=ly-Y; D2=ax*ax+ay*ay+dz*dz+.05; nl=max(0.,(ax*nx+ay*ny)/math.sqrt(D2)); li+=(.12+nl)/D2*1.9
                n=fbm(th*5.,sz*.55,7,4); n2=fbm(th*22,sz*2.4,17,3); al=.30+.16*(n-.5)+.10*(n2-.5)
                rib=(sz/3.)-math.floor(sz/3.); rb=1.
                if rib<.10: al*=.55; rb=1.25
                if rib<.012 or (rib>.10 and rib<.112): al*=.25
                pn=(th/6.2831853*16)%1.; 
                if pn<.012: al*=.45
                r=al*1.0*li*1.00;g=al*.93*li;b=al*.82*li
                # 灯りそのもの
                for th2 in(.9,2.24):
                    da=abs(((th-th2+3.14159)%6.2831853)-3.14159)*R; dz=abs(fr-P*round(fr/P))
                    if da<.10 and dz<.75: r+=9.;g+=6.6;b+=3.9
                # 床側: 走行レール2本、配管、電線
                for rl in(-1.95,-1.20):
                    da=abs(((th-rl+3.14159)%6.2831853)-3.14159)*R
                    if da<.11: q=.35+.5*li; r=q*.75;g=q*.78;b=q*.80
                    elif da<.17: r*=.3;g*=.3;b*=.3
                for pi_,wd,cr,cg,cb in((3.02,.20,.55,.20,.07),(3.35,.15,.07,.28,.46),(.10,.17,.40,.42,.42),(-.18,.12,.40,.42,.42)):
                    da=(((th-pi_+3.14159)%6.2831853)-3.14159)*R
                    if abs(da)<wd: q=math.sqrt(max(0.,1-(da/wd)**2)); q=(.15+.85*q)*li*.95; r=cr*q;g=cg*q;b=cb*q
                fg=math.exp(-z/95.); c0+=r*fg+(1-fg)*.030;c1+=g*fg+(1-fg)*.024;c2+=b*fg+(1-fg)*.016; dd+=z
            out[y,x,0]=c0/sm;out[y,x,1]=c1/sm;out[y,x,2]=c2/sm; dep[y,x]=dd/sm
    return out,dep
@shot('4-3a',5.79)
def s43():
    # すれ違う貨物のゴンドラ: 先頭の面と、側面。管の中を手前へ来る
    R=4.6; f_=22/36*W
    def car(im,z,bend,rx,ry,t,f):
        """zの位置に貨物の先頭。左側のレール"""
        L=13.; ox,oy=-1.72,-.35; w2,h2=1.30,1.85; 
        def pr(X,Y,Z): q=max(Z,.35); return ((X-rx+bend*q*q*.5)/q*f+W/2-0,H/2-(Y-ry)/q*f)
        z1=z+L; qs=[]
        if z1<.6: return im
        F=[(ox-w2,oy-h2),(ox+w2,oy-h2),(ox+w2,oy+h2),(ox-w2,oy+h2)]; z0=max(z,.45); S=4
        sd=[(ox+w2,oy-h2,z0),(ox+w2,oy+h2,z0),(ox+w2,oy+h2,z1),(ox+w2,oy-h2,z1)]
        lay=np.zeros((H,W,3),np.float32); m=np.zeros((H,W),np.uint8)
        # 側面: 区切りごとに塗る
        N=26
        for k in range(N,0,-1):
            a=z0+(z1-z0)*(k-1)/N;b=z0+(z1-z0)*k/N; p=[pr(ox+w2,oy-h2,a),pr(ox+w2,oy+h2,a),pr(ox+w2,oy+h2,b),pr(ox+w2,oy-h2,b)]; q=np.round(np.clip(np.array(p),-20000,20000)*16).astype(np.int32); s_=(a-z)/L; fr=(s_*13/12.+t*0)%1; li=.42*math.exp(-a/70)*(.55+.45*math.cos((a+t*9)*.52)); col=np.array([.62,.50,.20])*li if int(s_*4)%2==0 else np.array([.30,.34,.36])*li; edge=min(abs(s_*4-round(s_*4))*4,1); col=col*(.35+.65*min(1,edge*3)); cv2.fillPoly(lay,[q],col.tolist(),cv2.LINE_AA,4); cv2.fillPoly(m,[q],255,cv2.LINE_AA,4)
        for yy in(-.55,.35,1.1):
            p=[pr(ox+w2,oy+yy,z0),pr(ox+w2,oy+yy+.07,z0),pr(ox+w2,oy+yy+.07,z1),pr(ox+w2,oy+yy,z1)]; cv2.fillPoly(lay,[np.round(np.clip(np.array(p),-20000,20000)*16).astype(np.int32)],(.035,.035,.035),cv2.LINE_AA,4)
        if z>.5:
            p=np.array([pr(x,y,z) for x,y in F]); q=np.round(np.clip(p,-20000,20000)*16).astype(np.int32); li=math.exp(-z/80); cv2.fillPoly(lay,[q],(.085*li,.095*li,.10*li),cv2.LINE_AA,4); cv2.fillPoly(m,[q],255,cv2.LINE_AA,4)
            for (bx,by,bw,bh,cl) in((-.8,-.25,.7,.9,(.16,.17,.17)),(.1,-.25,.7,.9,(.16,.17,.17)),(-.95,.9,1.9,.12,(.02,.02,.02)),(-1.05,-1.55,2.1,.42,(.42*.7,.32*.7,.10*.7))): p=np.array([pr(ox+bx,oy+by,z),pr(ox+bx+bw,oy+by,z),pr(ox+bx+bw,oy+by+bh,z),pr(ox+bx,oy+by+bh,z)]); cv2.fillPoly(lay,[np.round(np.clip(p,-20000,20000)*16).astype(np.int32)],tuple(c_*li for c_ in cl),cv2.LINE_AA,4)
            for lx in(-.92,.92):
                X,Y=pr(ox+lx,oy+1.42,z); r=.13/z*f; disc(lay,X,Y,max(r,1.2),np.array([15.,14.,12.],np.float32)*min(1,1.),1.2); cv2.circle(m,(int(X*16),int(Y*16)),int(max(r,1.2)*16),255,-1,cv2.LINE_AA,4)
        a=m.astype(np.float32)[...,None]/255; return im*(1-a)+lay*np.minimum(1,a*1.0+.0)
    def f(t,i):
        acc=0; n=4; bend=1/300.
        for s in range(n):
            tt=t+s/n*.5/24; sx,sy=shake(tt*2.2,.010,1); v=17.; im,dep=_tube(W//2 if False else W,H,f_,.055+sx*.4,.012+sy*.4,1.45,.25,v*tt,R,bend,tt,0,1); z=74-(tt)*21.5; im=car(im,z,bend,1.45,.25,tt,f_); acc=acc+im/n
        return film(acc,i,exp=.55,bloom=.20,hal=.07)
    return f
@shot('4-4b',3.88)
def s44():
    from skimage.filters import gaussian
    import hand,human
    J,kn=hand.flat(1.); P=[]
    for a,b,r1,r2 in J['palm'][:6]: P.append((0,*a,*b,r1,r2,0))
    for fg,r in zip(J['f'],J['r']):
        for k in range(3): P.append((0,*fg[k],*fg[k+1],r[k],r[k+1],0))
    P=np.array(P,np.float64); S=.27/1080  # 画面の縦 27cm
    w2,h2=W//2,H//2; X,Z=np.meshgrid((np.arange(w2)+.5-w2/2)*S*2-.012,-(np.arange(h2)+.5-h2/2)*S*2+.055); G=lambda y:np.stack([X,np.full_like(X,y),Z],-1).reshape(-1,3); sd=human._sdf(G(-.0072),P,.006).reshape(h2,w2); full=np.min([human._sdf(G(y),P,.010).reshape(h2,w2) for y in(-.008,-.014,-.022)],0); arm=human._sdf(G(-.030),np.array([(0,*a,*b,r1,r2,0) for a,b,r1,r2 in J['palm']],np.float64),.010).reshape(h2,w2); full=np.minimum(full,arm)
    up=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); sd=up(sd);full=up(full)
    @njit(parallel=True,fastmath=True)
    def tex(h,w,sc,sd_,o):
        r=np.empty((h,w),np.float32)
        for y in prange(h):
            for x in range(w): r[y,x]=fbm(x/sc,y/sc,sd_,o)
        return r
    n1=tex(H,W,46.,3,5);n2=tex(H,W,7.,9,3);n3=tex(H,W,260.,5,3); pr=1-np.clip((sd/S+ (n2-.5)*9)/5+.5,0,1)  # 手の跡(1=ふき取られた)
    rng=np.random.default_rng(6); # しずくの筋
    dr=np.zeros((H,W),np.float32); DR=[]
    ys,xs=np.nonzero(pr>.6)
    for _ in range(15):
        k=rng.integers(len(ys)); x0=xs[k]; col=pr[:,x0]; y0=np.nonzero(col>.6)[0].max(); DR.append((x0,y0,rng.uniform(.5,2.6),rng.uniform(40,230),rng.uniform(2.,4.2),rng.uniform(0,6)))
    q=rng.random((9000,4)); dots=np.zeros((H,W),np.float32)
    for a,b,c,d in q: cv2.circle(dots,(int(a*W*8),int(b*H*8)),int((.7+2.1*c**5)*8),float(.35+.65*d),-1,cv2.LINE_AA,3)
    L=[(rng.uniform(-.2,1.2)*W,rng.uniform(-1.3,1.1)*H,rng.uniform(46,150),rng.uniform(.3,1)) for _ in range(16)]
    def f(t,i):
        # 奥: 下から上へ流れるらせんの灯り(大きくぼける)
        bg=np.zeros((H//4,W//4,3),np.float32)+srgb('#03111F')*.5
        for j,(lx,ly,r,b) in enumerate(L): y=((ly-t*150*(60/r+.4))%(2.4*H))-.7*H; c=srgb('#FFBE78') if j%4 else srgb('#8FDCFF'); x0=lx+30*math.sin(j); yy,xx=np.ogrid[0:H//4,0:W//4]; d=np.hypot(xx-x0/4,yy-y/4)-r/4*.42; bg+=np.clip(1-d/2.5,0,1)[...,None]*c*b*.55
        sharp=cv2.resize(cv2.GaussianBlur(bg,(0,0),1.6),(W,H),interpolation=cv2.INTER_CUBIC); soft=cv2.resize(cv2.GaussianBlur(bg,(0,0),17),(W,H),interpolation=cv2.INTER_CUBIC)
        g=ss(.72,1.5,t); re=np.clip(pr*(1-.22*ss(1.2,3.9,t)*np.clip(n1*1.6-.2,0,1)),0,1); d2=np.zeros((H,W),np.float32)
        for x0,y0,st,ln,wd,ph in DR:
            l=max(0,(t-st*.75))*ln*.55
            if l>2: pts=[(x0+3*math.sin(k*.09+ph)+2*math.sin(k*.23),y0-6+k) for k in range(0,int(l),4)]; 
            if l>8: cv2.polylines(d2,[np.round(np.array(pts)*16).astype(np.int32)],False,1.,int(wd+1),cv2.LINE_AA,4); cv2.circle(d2,(int(pts[-1][0]*16),int(pts[-1][1]*16)),int((wd*.9+1.2)*16),1.,-1,cv2.LINE_AA,4)
        clr=np.clip(re+cv2.GaussianBlur(d2,(0,0),.9),0,1); fog=(1-clr)*(.80+.35*(n1-.5)+.25*(n3-.5))*(.93+.14*dots*(n2>.42)); fog=np.clip(fog,0,1)[...,None]
        lit=soft*1.35+srgb('#6E9DB0')*.028*(1+1.2*np.linspace(1,0,H)[:,None,None]); im=sharp*(1-fog)*1.05+(lit*(.72+.5*n2[...,None]*dots[...,None]+.25*n1[...,None]))*fog
        ed=np.clip(cv2.GaussianBlur(clr,(0,0),1.4)-cv2.GaussianBlur(clr,(0,0),4.5),0,1)[...,None]; im=im+ed*soft*.9+ed*srgb('#CDEBF5')*.02
        # 手: 触れて、離れる。離れるほど大きく、ぼける
        k=g*g; s=1+.85*k; bl=2.5+46*k; ox,oy=W*.36*k,H*.62*k; M=np.array([[s,0,W/2*(1-s)+ox],[0,s,H/2*(1-s)+oy]],np.float64); hm=(full<0).astype(np.float32); hm=cv2.warpAffine(hm,M,(W,H),flags=cv2.INTER_LINEAR); hm=cv2.GaussianBlur(hm,(0,0),bl)[...,None]*(1-ss(1.35,1.9,t)*0)
        rim=np.clip(cv2.GaussianBlur(hm[...,0],(0,0),6+bl*.3)[...,None],0,1); im=im*(1-hm*.97)+hm*(srgb('#B27F5E')*.014+srgb('#8FC8E0')*.012*(1-rim)*3)
        return film(im,i,exp=.95,bloom=.18,vig=.4)
    return f
@njit(parallel=True,fastmath=True,cache=True)
def _snell(w,h,R,f,t,dz,cx,cy,sun):
    o=np.empty((h,w,3),np.float32)
    for y in prange(h):
        for x in range(w):
            a=(x+.5-w/2)/(f*w); b=-(y+.5-h/2)/(f*w); n=1/math.sqrt(a*a+b*b+1); dx=(R[0,0]*a+R[0,1]*b-R[0,2])*n;dy=(R[1,0]*a+R[1,1]*b-R[1,2])*n;d3=(R[2,0]*a+R[2,1]*b-R[2,2])*n
            up=max(0.,min(1.,d3*.5+.5)); c0,c1,c2=.004+.03*up**3,.05+.20*up**3,.09+.27*up**3
            if d3>.05:
                L=dz/d3; X=cx+dx*L;Y=cy+dy*L; e=.35; hx=0.;hy=0.
                for k in range(3): s=.22*2.1**k; am=.42/1.7**k; hx+=am*(vn(X*s+t*.55*(1+.3*k),Y*s-t*.35,5+k)-vn(X*s+t*.55*(1+.3*k)+e,Y*s-t*.35,5+k)); hy+=am*(vn(X*s+t*.55*(1+.3*k),Y*s-t*.35,5+k)-vn(X*s+t*.55*(1+.3*k),Y*s-t*.35+e,5+k))
                nx,ny=hx*1.15,hy*1.15; ci=max(.02,d3+nx*dx+ny*dy); s2=1.777*(1-min(1.,ci*ci)); att=math.exp(-L*.045)
                if s2<1: 
                    ct=math.sqrt(1-s2); k=ct**.35; sx=dx*1.333+nx*.9;sy=dy*1.333+ny*.9; sd=(sx-sun[0])**2+(sy-sun[1])**2; g=.75*k+9.*math.exp(-sd*42)+1.6*math.exp(-sd*5); c0=c0*(1-att)+att*g*.80;c1=c1*(1-att)+att*g*.97;c2=c2*(1-att)+att*g*1.0
                else: c0=c0*(1-att)+att*.012;c1=c1*(1-att)+att*.085;c2=c2*(1-att)+att*.13
            o[y,x,0]=c0;o[y,x,1]=c1;o[y,x,2]=c2
    return o
class Mill(School):
    """網の中を回る群れ"""
    def __init__(s,n,seed=1): 
        super().__init__(n,lambda t:np.zeros(3),(1,1,1),(.55,.95),seed); r=np.random.default_rng(seed+5); s.r=np.clip(r.normal(7.2,1.9,n),2.4,11); s.a=r.uniform(0,6.283,n); s.z=r.normal(4.4,2.1,n).clip(.5,8.6); s.w=(.34+.05*r.normal(0,1,n))*np.sqrt(7/s.r)*.62
    def pos(s,t): a=s.a+s.w*t; r=s.r+.45*np.sin(s.ph[:,1]+t*.5); return np.stack([r*np.cos(a),r*np.sin(a),s.z+.35*np.sin(s.ph[:,2]+t*.6)],-1)
@shot('5-2a',4.25)
def s52a():
    A=Mill(520,3); sun=np.array([.28,.30]); D=Dust(900,((-12,12),(-12,12),(-6,9)),3,size=(.006,.02))
    nt=[]; R0=12.
    for k in range(64): a=k/64*2*math.pi; nt.append((np.array([(R0*math.cos(a),R0*math.sin(a),z) for z in np.linspace(-8,10,14)]),1))
    for z in np.linspace(-8,10,20): nt.append((np.array([(R0*math.cos(a),R0*math.sin(a),z) for a in np.linspace(0,2*math.pi,73)]),1))
    nt.append((np.array([(R0*math.cos(a),R0*math.sin(a),10.) for a in np.linspace(0,2*math.pi,97)]),7))
    def f(t,i):
        a=.6+.05*t; c=lookcam((4.6*math.cos(a+2.6),4.6*math.sin(a+2.6),-6.2),(2.6*math.cos(a),2.6*math.sin(a),6.8),19,.04*math.sin(t*.4)); bg=cv2.resize(_snell(960,540,c.R,c.f,t+3,16.2,c.p[0],c.p[1],sun),(W,H),interpolation=cv2.INTER_CUBIC); ln=np.zeros((H,W),np.uint8)
        for P,w in nt:
            q,z=c.proj(P); 
            for j in range(len(P)-1):
                if z[j]>.4 and z[j+1]>.4 and max(abs(q[j]).max(),abs(q[j+1]).max())<9000: v=int(255*min(1,.75*math.exp(-min(z[j],z[j+1])/26))); cv2.line(ln,tuple(np.round(q[j]*16).astype(int).tolist()),tuple(np.round(q[j+1]*16).astype(int).tolist()),v,w,cv2.LINE_AA,4)
        l=ln.astype(np.float32)[...,None]/255; im=bg*(1-l*.62)+l*srgb('#0A3A52')*.25; sh=draw_school(c,A,t)[...,None]; im=im*(1-sh*.93)+sh*srgb('#06304A')*.5+D.draw(c,t,gain=.12)[...,None]*srgb('#D5F3FA')
        return film(im,i,exp=.35,bloom=.17)
    return f
@njit(parallel=True,fastmath=True,cache=True)
def _edge(w,h,f,X0,t,sm,T):
    """厚さTのアクリル板の縁を、斜めから見る。手前の面 y=0。枠はz<0。水は奥"""
    o=np.empty((h,w,3),np.float32); al=np.empty((h,w,3),np.float32); cy_,sy_=math.cos(.62),math.sin(.62); cp,sp_=math.cos(-.30),math.sin(-.30)
    for y in prange(h):
        for x in range(w):
            r0=r1=r2=0.; k0=k1=k2=0.
            for s in range(sm):
                a=(x+.25+.5*(s%2)-w/2)/f; b=-(y+.25+.5*(s//2)-h/2)/f; dx,dy,dz=a,1.,b; dy,dz=cp*dy-sp_*dz,sp_*dy+cp*dz; dx,dy=cy_*dx+sy_*dy,-sy_*dx+cy_*dy; n=1/math.sqrt(dx*dx+dy*dy+dz*dz);dx*=n;dy*=n;dz*=n; ox,oy,oz=X0,-1.25,.86; c0=c1=c2=0.; tr0=tr1=tr2=1.
                # 手前の面 y=0 か、手前の枠の天面 z=0 (y<0)
                tf=-oy/dy if dy>1e-5 else 1e9; tz=-oz/dz if dz<-1e-5 else 1e9
                if tz<tf:
                    X=ox+dx*tz;Y=oy+dy*tz; n_=fbm(X*2.2,Y*2.2,3,5); m=.16+.10*(n_-.5); br=.28+.72*math.exp(-abs(Y)*1.9); c0,c1,c2=m*.55*br,m*.95*br,m*1.18*br
                    bx=X/.9-math.floor(X/.9); bd=math.sqrt(((bx-.5)*.9)**2+(Y+.32)**2)
                    if bd<.048: q=.6+.6*max(0.,1-bd/.048); c0*=q*1.5;c1*=q*1.5;c2*=q*1.5
                    elif bd<.066: c0*=.35;c1*=.35;c2*=.35
                    if Y>-.05: c0*=.25;c1*=.25;c2*=.25
                else:
                    X=ox+dx*tf;Z=oz+dz*tf; e=1/1.49; ci=dy; k=1-e*e*(1-ci*ci); ct=math.sqrt(k); ix,iy,iz=dx*e,ct,dz*e; F=.04+.96*(1-ci)**5
                    # 板の中を進む。底(z=0)で全反射、奥の面 y=T
                    px,py,pz=X,0.,Z; path=0.; hit=0
                    for b_ in range(3):
                        ty=(T-py)/iy; tb=-pz/iz if iz<-1e-6 else 1e9
                        if tb<ty: px+=ix*tb;py+=iy*tb;pz=0.;path+=tb;hit=1; iz=-iz; n_=fbm(px*3,py*3,9,4); 
                        else: px+=ix*ty;py=T;pz+=iz*ty;path+=ty;break
                    # 奥の面から海へ
                    ux,uz=ix*1.49/1.34,iz*1.49/1.34; uu=max(.02,1-ux*ux-uz*uz); uy=math.sqrt(uu); el=uz; q=(el+.35)/1.1; q=0. if q<0 else (1. if q>1 else q); q=q*q*(3-2*q); w0,w1,w2=.004+.10*q*q,.045+.52*q,.13+.80*q
                    rz=ux/max(1.15-uz,.2)*7; g=max(0.,vn(rz*2+t*.1,t*.15,4)*.6+vn(rz*5-t*.12,t*.2,5)*.4-.42)*2.0*max(0.,min(1.,(el+.2)/.8)); w0+=g*.18;w1+=g*.42;w2+=g*.48
                    ab=path; w0*=math.exp(-ab*.34);w1*=math.exp(-ab*.055);w2*=math.exp(-ab*.075)
                    if hit: w0*=.62;w1*=.70;w2*=.72
                    # 奥の縁の線、磨いた角の光
                    ed=0.
                    if pz<.05 and not hit: ed=.35
                    c0=w0*(1-F)+F*.05;c1=w1*(1-F)+F*.06;c2=w2*(1-F)+F*.07
                    if py>=T-1e-6 and pz<.10: c0*=.30;c1*=.42;c2*=.50
                    if Z<.030: g=1.-Z/.030; c0+=.35*g;c1+=.75*g;c2+=.80*g
                r0+=c0;r1+=c1;r2+=c2
            o[y,x,0]=r0/sm;o[y,x,1]=r1/sm;o[y,x,2]=r2/sm
    return o
@shot('3-2b',3.83)
def s32():
    def f(t,i):
        im=_edge(W,H,30/36*W,-2.2+2.3*ease(.06+.9*t/3.83),t,4,3.); return film(im,i,exp=.55,bloom=.16)
    return f
if __name__=='__main__': main()
