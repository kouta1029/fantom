from bedr import *
from comp import _h
"""舞い上がる泥。雲の濃さを3次元の模様で作り、灯りと自分の影を計算する"""
@njit(fastmath=True,cache=True)
def vn3(x,y,z,s):
    i=math.floor(x);j=math.floor(y);k=math.floor(z);u=x-i;v=y-j;w=z-k;u=u*u*(3-2*u);v=v*v*(3-2*v);w=w*w*(3-2*w);i=int(i);j=int(j);k=int(k)*57+s
    a=(_h(i,j,k)*(1-u)+_h(i+1,j,k)*u)*(1-v)+(_h(i,j+1,k)*(1-u)+_h(i+1,j+1,k)*u)*v; k=k+57
    b=(_h(i,j,k)*(1-u)+_h(i+1,j,k)*u)*(1-v)+(_h(i,j+1,k)*(1-u)+_h(i+1,j+1,k)*u)*v
    return a*(1-w)+b*w
@njit(fastmath=True,cache=True)
def _rho(x,y,z,S,t,o):
    """S=(中心x,y,着地からの秒,速さ,高さ,濃さ,半径の始め)"""
    q=0.
    for m in range(len(S)):
        u=t-S[m,2]
        if u<=0 or z<-.1: continue
        g=1-math.exp(-u*S[m,3]); R=S[m,6]+S[m,7]*g+.05*u; H_=S[m,4]*(.18+.82*g)*(1+.03*u)
        if z>H_*2.2: continue
        dx=x-S[m,0];dy=y-S[m,1]; r=math.sqrt(dx*dx+dy*dy)+1e-6
        if r>R*1.45: continue
        # 外へ巻きながら広がる: 広がりに合わせて模様も引きのばす
        k=1/(.42+.36*g); ro=r-R; an=(z/H_-.35)*1.5; a=dx/r;b=dy/r; ux=a*(ro*k+.0)+x*.25*k;uy=b*(ro*k)+y*.25*k;uz=z*k-u*.10-an*.2; n=0.;w=.5;f=1.35; q1=vn3(ux*.8+3.1*m,uy*.8,z*1.6-u*.08,201)-.5;q2=vn3(ux*.8,uy*.8+5.7*m,z*1.6-u*.08,307)-.5; ux+=q1*1.05;uy+=q2*1.05;uz=uz*1.75+(q1+q2)*.9
        for j in range(o): n+=w*vn3(ux*f+7.3*m,uy*f,uz*f+u*.10,5+j*31);w*=.5;f*=2.07
        n=min(1.,max(0.,(n/(1-.5**o)-.27)*2.15)); prof=math.exp(-((r-R*.78)/(R*.40+.12))**2)+.60*math.exp(-(r/(R*.70+.1))**2); h=max(0.,1-z/(H_*(.35+1.9*n*n))); d=min(1.,prof)*(.35+.65*h)-(1-n)*.98
        if d>0 and h>0: q+=min(1.,d*2.6)*min(1.,h*3.)*S[m,5]*math.exp(-u*S[m,8])
    return q
@njit(fastmath=True,cache=True)
def _mudp(px_,py_,dx,dy,dz,cx,cy,cz,T,LP,LC,S,sig,t,n,al,far,top,o):
    """1本の光線。返り値=色3,透け具合"""
    r=g=b=0.;tr=1.; t0=0.;t1=min(T,far)
    if dz<-1e-5: t1=min(t1,(cz+.05)/-dz)
    if cz>top:
        if dz>=0: return 0.,0.,0.,1.
        t0=(cz-top)/-dz
    elif dz>1e-5: t1=min(t1,(top-cz)/dz)
    a0=1e9;a1=-1e9; hh=dx*dx+dy*dy+1e-9
    for m in range(len(S)):
        u=t-S[m,2]
        if u<=0: continue
        R=(S[m,6]+S[m,7]*(1-math.exp(-u*S[m,3]))+.05*u)*1.45; ox=cx-S[m,0];oy=cy-S[m,1]; B_=(ox*dx+oy*dy)/hh; D=B_*B_-(ox*ox+oy*oy-R*R)/hh
        if D<=0: continue
        D=math.sqrt(D); a0=min(a0,-B_-D);a1=max(a1,-B_+D)
    t0=max(t0,a0);t1=min(t1,a1)
    if t1<=t0: return 0.,0.,0.,1.
    j=(52.9829189*((.06711056*px_+.00583715*py_)%1.))%1.; st=(t1-t0)/n; nl=len(LP)
    for k in range(n):
        u=t0+(k+j)*st; X=cx+dx*u;Y=cy+dy*u;Z=cz+dz*u; q=_rho(X,Y,Z,S,t,o)
        if q<=.002: continue
        e0=e1=e2=.0
        for m in range(nl):
            lx=LP[m,0]-X;ly=LP[m,1]-Y;lz=LP[m,2]-Z; d2=lx*lx+ly*ly+lz*lz;d=math.sqrt(d2)+1e-6;lx/=d;ly/=d;lz/=d; sp_=-(lx*LP[m,3]+ly*LP[m,4]+lz*LP[m,5]); sp_=min(1.,max(0.,(sp_-LP[m,7])/(LP[m,6]-LP[m,7]+1e-6)))
            if sp_<=0: continue
            sp_=sp_*sp_*(3-2*sp_); dn=0.
            for w in (.07,.20,.45,.9): dn+=_rho(X+lx*w,Y+ly*w,Z+lz*w,S,t,2)*w*.8
            mu=-(lx*dx+ly*dy+lz*dz); ph=.75+.8*max(0.,mu)**4+.25*max(0.,-mu); sh=.86*math.exp(-dn*1.5)+.14*math.exp(-dn*.3); v=sp_*sh*ph/(d2+LP[m,8]**2); e0+=LC[m,0]*v*math.exp(-d*sig[0]);e1+=LC[m,1]*v*math.exp(-d*sig[1]);e2+=LC[m,2]*v*math.exp(-d*sig[2])
        a=1-math.exp(-q*st); r+=tr*a*e0*al[0]*math.exp(-u*sig[0]);g+=tr*a*e1*al[1]*math.exp(-u*sig[1]);b+=tr*a*e2*al[2]*math.exp(-u*sig[2]); tr*=1-a
        if tr<.015: break
    return r,g,b,tr
@njit(parallel=True,fastmath=True,cache=True)
def _mud(w,h,R,f,sx,sy,cx,cy,cz,dep,LP,LC,S,sig,t,n,al,far,top,o):
    out=np.zeros((h,w,4),np.float32)
    for y in prange(h):
        for x in range(w):
            a=(x+.5-w/2+sx*w)/(f*w); b=-(y+.5-h/2-sy*w)/(f*w); m=1/math.sqrt(a*a+b*b+1); dx=(R[0,0]*a+R[0,1]*b-R[0,2])*m;dy=(R[1,0]*a+R[1,1]*b-R[1,2])*m;dz=(R[2,0]*a+R[2,1]*b-R[2,2])*m
            r=_mudp(x,y,dx,dy,dz,cx,cy,cz,dep[y,x],LP,LC,S,sig,t,n,al,far,top,o); out[y,x,0]=r[0];out[y,x,1]=r[1];out[y,x,2]=r[2];out[y,x,3]=1-r[3]
    return out
def mud(im,cam,dep,LG,S,sig,t,al=(.21,.18,.145),n=54,far=11.,k=3,z0=0.,o=4):
    """imに泥けむりを重ねる。S=[(x,y,始まる秒,広がる速さ,高さ,濃さ,始めの半径,広がる幅,うすれる速さ)]"""
    S=np.array(S,float).reshape(-1,9); u=np.clip(t-S[:,2],0,None)
    if (u<=0).all(): return im
    P,C=pack(LG); P=P.copy();P[:,2]-=z0; w,h=W//k,H//k; d=cv2.resize(np.minimum(dep,1e5).astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST); q=_mud(w,h,cam.R,cam.f,cam.shift[0],cam.shift[1],cam.p[0],cam.p[1],cam.p[2]-z0,d,P,C,S,np.asarray(sig,float),t,n,np.asarray(al,float),far,float((S[:,4]*2.2*(1+.03*u)).max()),o)
    q=cv2.GaussianBlur(q,(0,0),1.15); q=cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC); return im*(1-np.clip(q[...,3:4],0,1))+np.maximum(q[...,:3],0)
@njit(parallel=True,fastmath=True,cache=True)
def _splat(o,x,y,r,c,z,dep,w,h,nb_):
    for b in prange(nb_):
        y0=b*h//nb_;y1=(b+1)*h//nb_
        for i in range(len(x)):
            R=r[i]*2.4
            if y[i]+R<y0 or y[i]-R>y1 or x[i]+R<0 or x[i]-R>w: continue
            for j in range(max(y0,int(y[i]-R)),min(y1,int(y[i]+R)+2)):
                for k in range(max(0,int(x[i]-R)),min(w,int(x[i]+R)+2)):
                    d=((k+.5-x[i])**2+(j+.5-y[i])**2)/(r[i]*r[i])
                    if d>5.76: continue
                    s=min(1.,max(0.,(dep[j,k]-z[i])/(z[i]*.02+3.)+.5)); 
                    if s<=0: continue
                    v=(math.exp(-d)-.00315)*s; o[j,k,0]+=c[i,0]*v;o[j,k,1]+=c[i,1]*v;o[j,k,2]+=c[i,2]*v
def cones(cam,dep,P,D,C,L=60.,a0=1.6,sp_=.42,n=16,ex=40.,k=2,jit_=.5):
    """灯りの下に伸びる、にごった光の筋。P(m,3) D向き C色と強さ"""
    P=np.asarray(P,float);D=np.asarray(D,float); s=((np.arange(n)+.5)/n)**1.35*L; ds=np.gradient(s); r=a0+sp_*s; I=ds/(r*r)*np.exp(-s/ex); X=(P[:,None]+D[:,None]*s[None,:,None]).reshape(-1,3); c=(np.asarray(C)[:,None]*I[None,:,None]).reshape(-1,3); R=np.tile(r,len(P)); q,z=cam.proj(X,W,H); w,h=W//k,H//k; m=z>2.; q=q[m]/k;z=z[m];c=c[m];R=R[m]; rp=R*cam.f*W/z/k; g=np.minimum(1,rp/.8)**2; rp=np.maximum(rp,.8); o=np.zeros((h,w,3),np.float32); d=cv2.resize(np.minimum(dep,1e6).astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST); _splat(o,q[:,0],q[:,1],rp,(c*g[:,None]).astype(np.float64),z,d,w,h,16); return cv2.resize(o,(W,H),interpolation=cv2.INTER_LINEAR)
