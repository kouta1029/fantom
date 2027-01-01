from comp import *
class Cam:
    def __init__(s,name=None,m=None,lens=35,sw=36.,shift=(0,0)):
        if name: j=json.load(open(f'{B}lay/{name}.json')); m=j['m'];lens=j['lens'];sw=j['sw'];shift=j['shift']
        s.M=np.array(m,np.float64); s.R=s.M[:3,:3]; s.p=s.M[:3,3].copy(); s.f=lens/sw; s.lens=lens; s.shift=shift
    def move(s,d):
        """d=(右,下,前)"""
        c=Cam(m=s.M.copy(),lens=s.lens,shift=s.shift); c.M[:3,3]=s.p+s.R@np.array([d[0],-d[1],-d[2]]); c.p=c.M[:3,3]; return c
    def proj(s,P,w=W,h=H,crop=1.):
        q=(np.asarray(P,np.float64)-s.p)@s.R; z=-q[...,2]; zz=np.where(np.abs(z)<1e-6,1e-6,z); f=s.f*w*crop; return np.stack([q[...,0]/zz*f+w/2-s.shift[0]*w*crop,-q[...,1]/zz*f+h/2+s.shift[1]*w*crop],-1),z
@njit(parallel=True,fastmath=True,cache=True)
def _wbg(w,h,R,f,crop,sx,sy,t,cb,cl,cm,ct,ray,rs,sun,turb):
    o=np.empty((h,w,3),np.float32)
    for y in prange(h):
        for x in range(w):
            a=(x+.5-w/2+sx*w*crop)/(f*w*crop); b=-(y+.5-h/2-sy*w*crop)/(f*w*crop); n=1/math.sqrt(a*a+b*b+1)
            dx=(R[0,0]*a+R[0,1]*b-R[0,2])*n; dy=(R[1,0]*a+R[1,1]*b-R[1,2])*n; dz=(R[2,0]*a+R[2,1]*b-R[2,2])*n
            az=math.atan2(dx,dy); 
            u=dz+ (fbm(az*2.2+t*.012,dz*2.2-t*.01,3,3)-.5)*turb
            # -0.4..1 の高さで色を決める
            if u<0: k=min(1,-u/.5); k=k*k*(3-2*k); c0=cl[0]+(cb[0]-cl[0])*k;c1=cl[1]+(cb[1]-cl[1])*k;c2=cl[2]+(cb[2]-cl[2])*k
            elif u<.38: k=u/.38; k=k*k*(3-2*k); c0=cl[0]+(cm[0]-cl[0])*k;c1=cl[1]+(cm[1]-cl[1])*k;c2=cl[2]+(cm[2]-cl[2])*k
            else: k=min(1,(u-.38)/.55); k=k*k*(3-2*k); c0=cm[0]+(ct[0]-cm[0])*k;c1=cm[1]+(ct[1]-cm[1])*k;c2=cm[2]+(ct[2]-cm[2])*k
            if ray>0:
                # 真上の少し手前にある明かりから広がる光の筋
                q=(az-sun[0])/max(sun[1]-dz,.12); r=0.
                n1=vn(q*rs+t*.10,t*.16,11); n2=vn(q*rs*2.7-t*.13,t*.21+9,12); n3=vn(q*rs*.45+t*.03,t*.05,13)
                r=max(0.,n1*.62+n2*.38-.40)*2.1; r=r*r*(3-2*min(r,1.)) if r<1 else 1.; e=max(0.,min(1.,(dz+.15)/.9)); g=ray*r*e*(.35+n3)
                c0+=ct[0]*g;c1+=ct[1]*g;c2+=ct[2]*g
            o[y,x,0]=c0;o[y,x,1]=c1;o[y,x,2]=c2
    return o
def water(cam,t,crop=1.,bot='#010812',low='#05305A',mid='#0E6EA6',top='#6FD2EA',ray=.6,rs=9.,sun=(.05,1.25),turb=.10,gain=1.,size=(960,540),out=(W,H)):
    a=_wbg(size[0],size[1],cam.R.astype(np.float64),cam.f,crop,cam.shift[0],cam.shift[1],float(t),srgb(bot),srgb(low),srgb(mid),srgb(top),ray,rs,np.array(sun,np.float64),turb)*gain
    return cv2.resize(a,out,interpolation=cv2.INTER_CUBIC) if out!=size else a
class School:
    """魚の群れ。中心の道筋 path(t)->(3,) のまわりを、ずれながら泳ぐ"""
    def __init__(s,n,path,sp,l=(.35,.6),seed=1,wig=1.,spd=1.):
        r=np.random.default_rng(seed); q=r.normal(0,1,(n,3)); q/=np.linalg.norm(q,axis=1,keepdims=True); q*=r.random((n,1))**(1/2.2); s.o=q*np.array(sp); s.l=r.uniform(*l,n); s.ph=r.uniform(0,6.28,(n,3)); s.fr=r.uniform(.12,.33,(n,3)); s.lag=r.uniform(-1.2,1.2,n); s.path=path; s.n=n; s.wig=wig; s.tb=r.uniform(2.2,3.6,n)*spd
    def pos(s,t):
        c=np.array([s.path(t+a) for a in s.lag]); return c+s.o+np.sin(6.283*s.fr*t+s.ph)*np.array([.5,.5,.35])*s.wig
    def polys(s,t):
        a=s.pos(t-.06);b=s.pos(t+.06); d=b-a; d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9; return s.pos(t),d
BODY=np.array([(-.50,.0),(-.46,.028),(-.34,.085),(-.12,.125),(.08,.105),(.26,.045),(.36,.018),(.50,.115),(.445,.0),(.50,-.115),(.36,-.018),(.26,-.05),(.08,-.115),(-.12,-.135),(-.34,-.09),(-.46,-.03)])
BODY[:,0]*=-1
def draw_school(cam,sch,t,crop=1.,w=W,h=H,sub=2,shut=.5,hgt=1.):
    """魚を黒い影の濃さ(0..1)で返す。奥行きも返す"""
    al=np.zeros((h,w),np.float32)
    for k in range(sub):
        tt=t+(k/sub)*shut/FPS; P,D=sch.polys(tt); im=np.zeros((h,w),np.uint8); up=np.array([0,0,1.])
        ph=np.sin(6.283*sch.tb*tt+sch.ph[:,0]); side=np.cross(D,up); side/=np.linalg.norm(side,axis=1,keepdims=True)+1e-9
        x=BODY[:,0]; z=BODY[:,1]*hgt; L=sch.l[:,None,None]
        bend=(np.maximum(0,.15-x)**2*.9)[None,:,None]*ph[:,None,None]
        pts=P[:,None,:]+L*(D[:,None,:]*x[None,:,None]+up*z[None,:,None]+side[:,None,:]*bend); q,zz=cam.proj(pts,w,h,crop); ok=(zz.min(1)>.5)&(q[...,0].max(1)>-50)&(q[...,0].min(1)<w+50)&(q[...,1].max(1)>-50)&(q[...,1].min(1)<h+50)
        for i in np.nonzero(ok)[0]: cv2.fillPoly(im,[np.round((q[i]-.5)*16).astype(np.int32)],255,cv2.LINE_AA,4)
        al+=im.astype(np.float32)/255/sub
    return al
class Dust:
    """水中の粒"""
    def __init__(s,n,box,seed=0,v=(0.02,0.01,-.05),size=(.004,.016)):
        r=np.random.default_rng(seed); s.b=np.array(box,np.float64); s.p=r.random((n,3)); s.v=np.array(v); s.s=r.uniform(*size,n); s.ph=r.uniform(0,6.28,(n,2)); s.br=r.uniform(.3,1,n)**2
    def draw(s,cam,t,crop=1.,w=W,h=H,gain=1.,lit=None,foc=None,ap=0.,near=.3,maxr=14):
        L=s.b[:,1]-s.b[:,0]; P=s.b[:,0]+np.mod(s.p*L+s.v*t+np.stack([np.sin(t*.4+s.ph[:,0]),np.cos(t*.33+s.ph[:,1]),0*s.br],-1)*.03,L); q,z=cam.proj(P,w,h,crop); f=cam.f*w*crop; im=np.zeros((h,w),np.float32)
        br=s.br*(1 if lit is None else lit(P)); _splat(im,q[:,0],q[:,1],z,s.s*f/np.maximum(z,.01),br*gain,near,0. if foc is None else ap*f*np.abs(1/np.maximum(z,.01)-1/foc),maxr) if foc is not None else _splat(im,q[:,0],q[:,1],z,s.s*f/np.maximum(z,.01),br*gain,near,np.zeros(len(z)),maxr); return im
@njit(fastmath=True,cache=True)
def _splat(im,x,y,z,r,b,near,coc,maxr):
    h,w=im.shape
    for i in range(len(x)):
        if z[i]<near: continue
        R=math.sqrt(r[i]**2+coc[i]**2+.45); R=min(R,maxr); e=b[i]*min(1.,(r[i]**2+.2)/(R*R)); 
        if e<1e-4: continue
        x0=max(int(x[i]-2.2*R),0);x1=min(int(x[i]+2.2*R)+2,w);y0=max(int(y[i]-2.2*R),0);y1=min(int(y[i]+2.2*R)+2,h)
        for yy in range(y0,y1):
            for xx in range(x0,x1):
                d=((xx+.5-x[i])**2+(yy+.5-y[i])**2)/(R*R)
                if d<4.8: im[yy,xx]+=e*math.exp(-d*1.1)
@njit(parallel=True,fastmath=True,cache=True)
def _caus(X,Y,t,sc,pw):
    h,w=X.shape; o=np.empty((h,w),np.float32)
    for y in prange(h):
        for x in range(w):
            px=(X[y,x]/sc*6.2831853)%6.2831853-250.; py=(Y[y,x]/sc*6.2831853)%6.2831853-250.; ix=px;iy=py;c=1.
            for n in range(5):
                q=t*(1-3.5/(n+1)); nx=px+math.cos(q-ix)+math.sin(q+iy); ny=py+math.sin(q-iy)+math.cos(q+ix); ix=nx;iy=ny
                a=px*.005/(math.sin(ix+q)+1e-6 if abs(math.sin(ix+q))<1e-6 else math.sin(ix+q)); b=py*.005/(math.cos(iy+q)+1e-6 if abs(math.cos(iy+q))<1e-6 else math.cos(iy+q))
                a=px/(math.sin(ix+q)/.005+1e-9); b=py/(math.cos(iy+q)/.005+1e-9); c+=1/math.sqrt(a*a+b*b+1e-12)
            c=1.17-(c/5)**1.4; o[y,x]=min(abs(c)**pw,3.)
    return o
def caustic(X,Y,t,sc=9.,pw=5.): return _caus(np.ascontiguousarray(X,np.float32),np.ascontiguousarray(Y,np.float32),float(t),sc,pw)
def floorhit(P,sun):
    """光の向きsun(下向き)に沿って床z=0へ下ろした座標"""
    k=P[...,2]/sun[2]; return P[...,0]-sun[0]*k,P[...,1]-sun[1]*k
def fish_shadow(sch,t,sun,org,size=60.,n=1536,blur=.10):
    """床に落ちる魚の影。1=光、0=影。org=床の左下"""
    P,D=sch.polys(t); side=np.cross(D,[0,0,1.]); side/=np.linalg.norm(side,axis=1,keepdims=True)+1e-9; ph=np.sin(6.283*sch.tb*t+sch.ph[:,0]); x=BODY[:,0];z=BODY[:,1]; bend=(np.maximum(0,.15-x)**2*.9)[None,:,None]*ph[:,None,None]; L=sch.l[:,None,None]
    q=P[:,None,:]+L*(D[:,None,:]*x[None,:,None]+np.array([0,0,1.])*z[None,:,None]*.9+side[:,None,:]*(z[None,:,None]*.45+bend)); X,Y=floorhit(q,sun); u=(X-org[0])/size*n; v=(Y-org[1])/size*n; im=np.zeros((n,n),np.uint8)
    for i in range(sch.n):
        if u[i].max()>0 and u[i].min()<n and v[i].max()>0 and v[i].min()<n: cv2.fillPoly(im,[np.round(np.stack([u[i],v[i]],-1)*16).astype(np.int32)],255,cv2.LINE_AA,4)
    return 1-cv2.GaussianBlur(im.astype(np.float32)/255,(0,0),blur/size*n)
def texat(im,X,Y,org,size): n=im.shape[0]; return cv2.remap(im,((X-org[0])/size*n-.5).astype(np.float32),((Y-org[1])/size*n-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=1.)
def disc(im,x,y,r,col,soft=1.):
    """明かりの玉(線形)"""
    R=r+soft+1; x0=max(int(x-R),0);x1=min(int(x+R)+2,im.shape[1]);y0=max(int(y-R),0);y1=min(int(y+R)+2,im.shape[0])
    if x1<=x0 or y1<=y0: return
    yy,xx=np.mgrid[y0:y1,x0:x1]; d=np.hypot(xx+.5-x,yy+.5-y); a=np.clip((r-d)/soft+.5,0,1)[...,None]; lim=np.sqrt(np.clip(1-(d/r)**2,0,1))[...,None]; im[y0:y1,x0:x1]=im[y0:y1,x0:x1]*(1-a)+np.asarray(col,np.float32)*a*(.55+.45*lim)
