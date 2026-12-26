from cmesh import *
import spiral as sp
from c_spiral import glow,haze,upglow,snow,SG,tube_mesh,merge,place
"""線だけの街、泡、雨など"""
SC=H/1080.
_L,_Q=ico(6); _E=edges(_Q)
def rib_lines(z=CZ,cut=6):
    A=_L[_E[:,0]]*250;B=_L[_E[:,1]]*250; u=np.linspace(0,1,cut+1); P=np.stack([A+(B-A)*k for k in u],1); P=P/np.linalg.norm(P,axis=2,keepdims=True)*250; return np.concatenate([P[:,:-1].reshape(-1,3),P[:,1:].reshape(-1,3)],1).reshape(-1,2,3)+np.array([0,0,z])
def circ(r,z,n=90,c=(0,0)):
    a=np.linspace(0,2*math.pi,n+1); P=np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),0*a+z],-1); return np.stack([P[:-1],P[1:]],1)
def city_lines(z=CZ):
    """床の輪と塔の線"""
    o=[]
    for h_,r0,r1 in((-95,46,214),(-20,150,214),(62,130,192),(130,60,128)): o+=[circ(r1,z+h_),circ(r0,z+h_)]
    for r,h0,h1 in((43,-225,216),): 
        a=np.arange(12)/12*2*math.pi; o.append(np.stack([np.stack([r*np.cos(a),r*np.sin(a),0*a+z+h0],-1),np.stack([r*.75*np.cos(a),r*.75*np.sin(a),0*a+z+h1],-1)],1)); o+=[circ(43-10*max(0,(k+0)/216),z+k,40) for k in range(-220,217,36)]
    r=np.random.default_rng(6)
    for h_,r0,r1 in((-95,56,205),(-20,155,208),(62,135,186),(130,66,122)):
        for _ in range(46):
            a=r.uniform(0,6.283);R=math.sqrt(r.uniform(r0*r0,r1*r1));w=r.uniform(6,12);d=r.uniform(6,12);hh=r.uniform(12,42); q=np.array([(-w,-d),(w,-d),(w,d),(-w,d)]); ca,sa=math.cos(a),math.sin(a); q=np.stack([R*ca+q[:,0]*ca-q[:,1]*sa,R*sa+q[:,0]*sa+q[:,1]*ca],-1); b=np.c_[q,np.full(4,z+h_)];t=np.c_[q,np.full(4,z+h_+hh)]; j=[1,2,3,0]; o+=[np.stack([b,b[j]],1),np.stack([t,t[j]],1),np.stack([b,t],1)]
    return np.concatenate(o)
def helix_lines(n=60,z0=0.):
    ph=np.linspace(0,sp.TURN*2*math.pi,int(sp.TURN*n)+1); c,o,u,t=sp.hx(ph); q=[]
    for a in(0,math.pi/2,math.pi,1.5*math.pi): P=c+(o*math.cos(a)+u*math.sin(a))*sp.TR; q.append(np.stack([P[:-1],P[1:]],1))
    for k in range(0,len(ph),3):
        a=np.linspace(0,2*math.pi,15); P=c[k]+(o[k]*np.cos(a)[:,None]+u[k]*np.sin(a)[:,None])*sp.TR; q.append(np.stack([P[:-1],P[1:]],1))
    return np.concatenate(q)+np.array([0,0,z0])
def lines(cam,S,lw=1.5,sph=None,back=.35,w=W,h=H,near=2.,alpha=None):
    """線を描いて、濃さ(0..1)で返す。sph=(中心,半径)なら裏側の線を薄くする"""
    im=np.zeros((h,w),np.uint8);im2=im.copy(); q,z=cam.proj(S.reshape(-1,3),w,h); q=q.reshape(-1,2,2);z=z.reshape(-1,2); ok=(z.min(1)>near)&(q[...,0].max(1)>-60)&(q[...,0].min(1)<w+60)&(q[...,1].max(1)>-60)&(q[...,1].min(1)<h+60)&(np.abs(q).max((1,2))<2e4); f=np.ones(len(S),bool)
    if sph is not None: m=S.mean(1); c=np.asarray(sph[0],float); f=((m-c)*(cam.p-m)).sum(1)>-1
    th=max(1,int(round(lw*SC))); g=min(1.,lw*SC)
    for a,sel in((im,ok&f),(im2,ok&~f)):
        p=np.round(q[sel]*16).astype(np.int32)
        if len(p): cv2.polylines(a,list(p),False,255,th,cv2.LINE_AA,4)
    return np.maximum(im.astype(np.float32),im2.astype(np.float32)*back)/255*g
@njit(fastmath=True,cache=True)
def _bubs(im,x,y,r,a,top,bot):
    """泡。ふちが明るく、中は透ける。上側に空の明るさ、下側に街の灯り"""
    h,w,_=im.shape
    for i in range(len(x)):
        R=max(r[i],.55); k=a[i]*min(1.,(r[i]/.55)**2)
        for v in range(max(0,int(y[i]-R-1)),min(h,int(y[i]+R+2))):
            for u in range(max(0,int(x[i]-R-1)),min(w,int(x[i]+R+2))):
                dx=(u+.5-x[i])/R;dy=(v+.5-y[i])/R;d=math.sqrt(dx*dx+dy*dy); e=min(1.,max(0.,(1-d)*R+.5))
                if e<=0: continue
                d=min(d,1.); rim=d**5 if R>2 else .8; hl=math.exp(-((dx+.32)**2+(dy+.42)**2)*22)*1.8 if R>2 else .5; t=min(1.,max(0.,.5-.5*dy)); b=min(1.,max(0.,.5+.5*dy))
                for c in range(3): 
                    s=(top[c]*t**1.5+bot[c]*b**2)*(.10+.85*rim)+top[c]*hl; o=e*k*(.10+.55*rim); im[v,u,c]=im[v,u,c]*(1-o)+s*k*e
def bubbles(im,cam,P,r,a,top,bot,near=.3,fog=None,crop=1.,vel=None,sub=4):
    """vel: 1コマの露光中に(カメラから見て)動く量。筋を引かせる"""
    if vel is not None:
        v=np.asarray(vel,float); P=np.asarray(P,float); r=np.broadcast_to(np.asarray(r,float),(len(P),)); a=np.broadcast_to(np.asarray(a,float),(len(P),)); q0,z0=cam.proj(P-v*.5,W,H,crop); q1,_=cam.proj(P+v*.5,W,H,crop); L=np.hypot(*(q1-q0).T); R=np.maximum(r*cam.f*W*crop/np.maximum(z0,.05),.6); N=np.clip(L/np.maximum(R*.22,.8),1,96); lo=0
        for n in sorted({sub,16,32,64,96}):
            m=(N>lo)&(N<=n)&(z0>near*.5); lo=n
            if m.any():
                for k in range(n): bubbles(im,cam,P[m]+v*((k+.5)/n-.5),r[m],a[m]*np.minimum(1.5/n,1),top,bot,near,fog,crop)
        return im
    q,z=cam.proj(P,W,H,crop); ok=(z>near)&(q[:,0]>-200)&(q[:,0]<W+200)&(q[:,1]>-200)&(q[:,1]<H+200); o=np.argsort(-z[ok]); q=q[ok][o];z=z[ok][o]; R=np.asarray(r)[ok][o]*cam.f*W*crop/z; A=np.broadcast_to(np.asarray(a,np.float64),(len(P),))[ok][o]*(1 if fog is None else np.exp(-z/fog)); m=R<160*SC; _bubs(im,q[m,0],q[m,1],R[m],A[m],np.asarray(top,np.float64),np.asarray(bot,np.float64)); return im
class Rise:
    """上がっていく泡の群れ。boxの中をくり返す"""
    def __init__(s,n,box,seed=1,r=(.004,.03),v=(.6,1.3),wob=.12):
        g=np.random.default_rng(seed); s.b=np.array(box,float); s.q=g.random((n,3)); s.r=np.exp(g.uniform(math.log(r[0]),math.log(r[1]),n)); s.v=g.uniform(*v,n); s.ph=g.uniform(0,6.28,(n,2)); s.f=g.uniform(1.5,4,n); s.w=wob
    def at(s,t,base=(0,0,0)):
        L=s.b[:,1]-s.b[:,0]; p=s.b[:,0]+s.q*L; p[:,2]=s.b[2,0]+(p[:,2]-s.b[2,0]+s.v*t)%L[2]; e=np.minimum((p[:,2]-s.b[2,0])/L[2],1-(p[:,2]-s.b[2,0])/L[2])*8; p[:,0]+=s.w*np.sin(s.f*t+s.ph[:,0]);p[:,1]+=s.w*np.cos(s.f*.9*t+s.ph[:,1]); return p+np.asarray(base,float),s.r,np.clip(e,0,1)
def meniscus(L,w=.012):
    """水ぎわの帯。Lは水面までの距離(m)。返り値 (暗い線, 明るい線)"""
    return np.exp(-(L/w)**2)[...,None],np.exp(-((L-w*1.6)/(w*.6))**2)[...,None]
def rain(t,seed=0,n=900,ang=.16,ln=60,a=.10):
    """風に流れる雨"""
    r=np.random.default_rng(int(t*24)*31+seed); m=np.zeros((H//2,W//2),np.uint8); x=r.uniform(-60,W/2+60,n);y=r.uniform(-40,H/2+40,n);k=r.uniform(.4,1.3,n); L=k*ln*SC*.5; p=np.stack([np.stack([x,y],-1),np.stack([x+L*ang,y+L],-1)],1)
    for i in range(3): s=(r.integers(0,3,n)==i); c=int(255*(.35+.3*i)); cv2.polylines(m,list(np.round(p[s]*16).astype(np.int32)),False,c,1,cv2.LINE_AA,4)
    return cv2.resize(cv2.GaussianBlur(m,(0,0),.6*max(SC,.5)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]/255*a
def _sn(x,y,seed):
    """なめらかな1段だけのノイズ(0〜1)"""
    x=np.asarray(x,np.float64);y=np.asarray(y,np.float64); i=np.floor(x).astype(np.int64);j=np.floor(y).astype(np.int64); u=x-i;v=y-j; u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10)
    def h(a,b): k=(a*374761393+b*668265263+seed*1442695041)&0xffffffff; k=((k^(k>>13))*1274126177)&0xffffffff; return ((k^(k>>16))&0xffff)/65535.
    return (h(i,j)*(1-u)+h(i+1,j)*u)*(1-v)+(h(i,j+1)*(1-u)+h(i+1,j+1)*u)*v
def wetlens(im,t,seed=3,k=1.):
    """水から出た直後のレンズ。水の膜が上から下へ引いていき、そのあとに残った水滴が落ちる。t=水から出てからの秒"""
    if t<0 or t>3.4: return im
    im=im.astype(np.float32); q=4; hh,ww=H//q,W//q; Y,X=np.mgrid[0:hh,0:ww].astype(np.float64); Y=(Y+.5)/hh;X=(X+.5)/hh; x1=X[0]
    # 膜の上の端。指のように垂れながら下がる
    e=-.30+1.95*(t/1.05)**1.2; ye=e+(_sn(x1*2.1,x1*0+t*.5,seed)-.5)*.62+(_sn(x1*7.3,x1*0+t*.9,seed+1)-.5)*.20; am=math.exp(-t/.50)*k; fl=1.9*(1-math.exp(-t/.7))
    if e<1.5:
        s=np.clip((Y-ye[None])/.07,0,1); s=(s*s*(3-2*s)).astype(np.float32)
        n=_sn(X*2.6+.6*_sn(X*1.1,Y*1.3-fl,seed+5),Y*1.25-fl*1.3,seed+2)*.72+_sn(X*6.1,Y*2.3-fl*2.4,seed+3)*.28; n=cv2.GaussianBlur(n.astype(np.float32),(0,0),hh*.016); gy,gx=np.gradient(n,1/hh); c=.050*(.25+am); dx=gx*c*s;dy=gy*c*s*.8
        rm=np.exp(-((Y-ye[None]-.016)/.024)**2).astype(np.float32)*min(1,.35+am); dy=dy-rm*.028
        up=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); mx=np.arange(W,dtype=np.float32)[None]+up(dx)*H; my=np.arange(H,dtype=np.float32)[:,None]+up(dy)*H; o=cv2.remap(im,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        sm=cv2.resize(o,(ww,hh),interpolation=cv2.INTER_AREA); sg=max(.4,hh*.030*am); b=up(cv2.GaussianBlur(sm,(0,0),sg)); a=np.clip(up(s*min(1.,am*1.5+.12)),0,1)[...,None]; o=o*(1-a)+b*a; im=o*(1-.10*up(np.clip(rm,0,1))[...,None])+up(np.exp(-((Y-ye[None]-.034)/.012)**2).astype(np.float32)*min(1,.3+am))[...,None]*.045
    # 残った水滴。ピントは遠くにあるので、ふちはやわらかい
    g=np.random.default_rng(seed+11); m=34; px=g.uniform(0,W/H,m);py=g.uniform(.0,.94,m);r0=np.exp(g.uniform(math.log(.007),math.log(.030),m)); v=g.uniform(.02,.12,m)+(r0/.03)**2*.40; t0=np.clip(1.05*((py+.35)/1.95).clip(0)**(1/1.2),0,2)+g.uniform(.02,.12,m); lf=g.uniform(.9,2.0,m)
    big=cv2.GaussianBlur(cv2.resize(im,(ww,hh),interpolation=cv2.INTER_AREA),(0,0),hh*.006)
    for i in range(m):
        u=t-t0[i]
        if u<=0 or u>lf[i]: continue
        st=u*.5+.12*math.sin(u*5+i) if u>.1 else u*.5; cx=px[i]*H;cy=(py[i]+v[i]*max(st,0)*1.6)*H; r=r0[i]*H*min(1,u/.10)*(1-(max(0,u/lf[i]-.55)/.45)**2*.8); f=min(1,u/.12)*(1-max(0,u/lf[i]-.6)/.4)
        if r<1.2 or f<=0: continue
        R=int(r*1.7)+2; x0,x1_,y0,y1_=int(cx)-R,int(cx)+R,int(cy)-R,int(cy)+R; X0,X1,Y0,Y1=max(x0,0),min(x1_,W),max(y0,0),min(y1_,H)
        if X1<=X0 or Y1<=Y0: continue
        yy,xx=np.mgrid[Y0:Y1,X0:X1].astype(np.float32); ax=(xx+.5-cx)/r;ay=(yy+.5-cy)/(r*1.12); ay=np.where(ay<0,ay*.86,ay); d=np.sqrt(ax*ax+ay*ay); c=np.clip((1.12-d)/.40,0,1); c=c*c*(3-2*c)*f; w=np.clip(d,0,1); z=1/np.sqrt(np.maximum(1-(w*.93)**2,.05)); sx=np.clip((cx-ax*r*3.2*z)/q,0,ww-1).astype(np.float32);sy=np.clip((cy-ay*r*3.6*z)/q,0,hh-1).astype(np.float32); p=cv2.remap(big,sx,sy,cv2.INTER_LINEAR); sh=1-.42*np.clip((w-.55)/.45,0,1)**2*np.clip(.6-ay*.6,0,1); p=p*sh[...,None]+(.10*np.exp(-((ax+.28)**2+(ay+.42)**2)/.035))[...,None]; im[Y0:Y1,X0:X1]=im[Y0:Y1,X0:X1]*(1-c[...,None])+p*c[...,None]
    return im
