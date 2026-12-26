from comp import *
from comp import _h
from water import Cam
"""三角形の絵を自分で描く道具。1コマを少しずつずらして何度も描き、平均する(ぎざぎざ消しと動きぶれを兼ねる)"""
@njit(parallel=True,fastmath=True,cache=True)
def _xf(V,R,p):
    n=len(V); o=np.empty((n,3),np.float64)
    for i in prange(n):
        x=V[i,0]-p[0];y=V[i,1]-p[1];z=V[i,2]-p[2]; o[i,0]=R[0,0]*x+R[1,0]*y+R[2,0]*z;o[i,1]=R[0,1]*x+R[1,1]*y+R[2,1]*z;o[i,2]=-(R[0,2]*x+R[1,2]*y+R[2,2]*z)
    return o
@njit(parallel=True,fastmath=True,cache=True)
def _bb(Q,T,F,w,h,f,cx,cy,near):
    m=len(T); o=np.empty((m,4),np.int16)
    for i in prange(m):
        a,b,c=T[i,0],T[i,1],T[i,2]; za,zb,zc=Q[a,2],Q[b,2],Q[c,2]; o[i,0]=-1
        if za<near and zb<near and zc<near: continue
        if not F[i]&1:
            # 裏向きは描かない
            nx=(Q[b,1]-Q[a,1])*(zc-za)-(zb-za)*(Q[c,1]-Q[a,1]);ny=(zb-za)*(Q[c,0]-Q[a,0])-(Q[b,0]-Q[a,0])*(zc-za);nz=(Q[b,0]-Q[a,0])*(Q[c,1]-Q[a,1])-(Q[b,1]-Q[a,1])*(Q[c,0]-Q[a,0])
            if nx*Q[a,0]+ny*Q[a,1]+nz*za<=0: continue
        if za<near or zb<near or zc<near: o[i,0]=0;o[i,1]=w-1;o[i,2]=0;o[i,3]=h-1; continue
        xa=Q[a,0]/za*f+cx;xb=Q[b,0]/zb*f+cx;xc=Q[c,0]/zc*f+cx;ya=-Q[a,1]/za*f+cy;yb=-Q[b,1]/zb*f+cy;yc=-Q[c,1]/zc*f+cy
        x0=min(xa,xb,xc);x1=max(xa,xb,xc);y0=min(ya,yb,yc);y1=max(ya,yb,yc)
        if x1<0 or y1<0 or x0>w or y0>h: continue
        i0=max(int(math.ceil(x0-.5)),0);i1=min(int(math.floor(x1-.5)),w-1);j0=max(int(math.ceil(y0-.5)),0);j1=min(int(math.floor(y1-.5)),h-1)
        if i0>i1 or j0>j1: continue
        o[i,0]=i0;o[i,1]=i1;o[i,2]=j0;o[i,3]=j1
    return o
@njit(fastmath=True,cache=True)
def _bin(B,nb_,bh):
    c=np.zeros(nb_+1,np.int64)
    for i in range(len(B)):
        if B[i,0]<0: continue
        for k in range(B[i,2]//bh,B[i,3]//bh+1): c[k+1]+=1
    for k in range(nb_): c[k+1]+=c[k]
    o=np.empty(c[nb_],np.int32); q=c[:-1].copy()
    for i in range(len(B)):
        if B[i,0]<0: continue
        for k in range(B[i,2]//bh,B[i,3]//bh+1): o[q[k]]=i;q[k]+=1
    return c,o
@njit(parallel=True,fastmath=True,cache=True)
def _vis(Q,T,B,c,o,w,h,f,cx,cy,near,bh,sph):
    """画素ごとに、いちばん手前の三角形の番号と1/奥行き"""
    ID=np.full((h,w),-1,np.int32); Z=np.zeros((h,w),np.float32); nb_=len(c)-1; inv=1/near
    for k in prange(nb_):
        y0=k*bh;y1=min(h,y0+bh)-1
        for q in range(c[k],c[k+1]):
            i=o[q]; a,b,d=T[i,0],T[i,1],T[i,2]; ax,ay,az=Q[a,0],Q[a,1],Q[a,2];bx,by,bz=Q[b,0],Q[b,1],Q[b,2];qx,qy,qz=Q[d,0],Q[d,1],Q[d,2]
            # 画面の向き d=(dx,dy,1)(奥行き正)
            n0x=by*qz-bz*qy;n0y=bz*qx-bx*qz;n0z=bx*qy-by*qx; n1x=qy*az-qz*ay;n1y=qz*ax-qx*az;n1z=qx*ay-qy*ax; n2x=ay*bz-az*by;n2y=az*bx-ax*bz;n2z=ax*by-ay*bx
            det=ax*n0x+ay*n0y+az*n0z
            if det==0: continue
            s=1/det; n0x*=s;n0y*=s;n0z*=s;n1x*=s;n1y*=s;n1z*=s;n2x*=s;n2y*=s;n2z*=s
            g0=n0x/f;g1=n1x/f;g2=n2x/f;gz=g0+g1+g2; dx=(B[i,0]+.5-cx)/f; m=B[i,1]-B[i,0]; c0=n0x*dx+n0z;c1=n1x*dx+n1z;c2=n2x*dx+n2z; xb=B[i,0]
            for y in range(max(y0,B[i,2]),min(y1,B[i,3])+1):
                # 三角形の辺から、この行で塗る左右の端を直接求める
                dy=-(y+.5-cy)/f; e0=c0+n0y*dy;e1=c1+n1y*dy;e2=c2+n2y*dy; lo=0.;hi=float(m)
                if g0>0: lo=max(lo,-e0/g0)
                elif g0<0: hi=min(hi,-e0/g0)
                elif e0<0: continue
                if g1>0: lo=max(lo,-e1/g1)
                elif g1<0: hi=min(hi,-e1/g1)
                elif e1<0: continue
                if g2>0: lo=max(lo,-e2/g2)
                elif g2<0: hi=min(hi,-e2/g2)
                elif e2<0: continue
                if hi<lo: continue
                k0=int(math.ceil(lo));k1=int(math.floor(hi)); z=e0+e1+e2+gz*k0
                for x in range(xb+k0,xb+k1+1):
                    if z>Z[y,x] and z<inv: Z[y,x]=z;ID[y,x]=i
                    z+=gz
    return ID,Z
@njit(fastmath=True,cache=True)
def _win(u,v,cw,ch,seed,frac,fp,gain):
    """窓の灯り。u,vはm。fpは1画素の幅(m)"""
    I=int(math.floor(u/cw));J=int(math.floor(v/ch));a=u/cw-I;b=v/ch-J; k=min(1.,max(0.,fp/min(cw,ch)*1.6-.35)); gl_=(1-k)*.78 if (.12<a<.88 and .20<b<.86) else 0.; gl_+=k*.30; fl=_h(J,seed,5); fr=frac*(.45+1.1*fl)
    def_=.60*.62*frac*.80; r=g=q=0.
    if k<1 and .12<a<.88 and .20<b<.86:
        h1=_h(I,J,seed)
        if h1<fr:
            h2=_h(I,J,seed+17);h3=_h(I,J,seed+29); e=.26+3.4*h2**2.6; e*=.72+.45*b
            if h3>.72 and b<.2+.66*(h3-.72)/.28*1.1: e*=.35
            # 中の家具や人の影
            hs=_h(int(a*7)+I*7,J,seed+41); 
            if b<.2+.30*hs: e*=.45
            if h3<.10: c0,c1,c2=.62,.80,1.
            else: q_=h2**2.6; c0,c1,c2=1.,.43+.30*q_,.135+.29*q_
            r=c0*e;g=c1*e;q=c2*e
    r=(r*(1-k)+1.*def_*k)*gain;g=(g*(1-k)+.56*def_*k)*gain;q=(q*(1-k)+.27*def_*k)*gain
    return r,g,q,gl_
@njit(parallel=True,fastmath=True,cache=True)
def _shade(ID,Z,Q,T,F,C0,C1,U,P4,G,gn,g0,g1,w,h,f,cx,cy,R,p,sig,wat,sph,acc,dac,wt,fog,N,A,LP,LC):
    """色を付けて足し込む。acc=(色3,覆い)。sph=(中心3,半径): 半径>0なら、球の外の水だけがかすみを作る。負なら逆
       F: 1=両面 2=窓の壁 4=自分で光る 8=つや"""
    for y in prange(h):
        dy=-(y+.5-cy)/f
        for x in range(w):
            i=ID[y,x]
            if i<0: continue
            dx=(x+.5-cx)/f; a,b,d=T[i,0],T[i,1],T[i,2]; ax,ay,az=Q[a,0],Q[a,1],Q[a,2];bx,by,bz=Q[b,0],Q[b,1],Q[b,2];qx,qy,qz=Q[d,0],Q[d,1],Q[d,2]
            e0=dx*(by*qz-bz*qy)+dy*(bz*qx-bx*qz)+bx*qy-by*qx;e1=dx*(qy*az-qz*ay)+dy*(qz*ax-qx*az)+qx*ay-qy*ax;e2=dx*(ay*bz-az*by)+dy*(az*bx-ax*bz)+ax*by-ay*bx; s=1/(e0+e1+e2);e0*=s;e1*=s;e2*=s
            z=1/Z[y,x]; L=z*math.sqrt(dx*dx+dy*dy+1); gi=gn[G[i]]
            r=(C0[i,0,0]*e0+C0[i,1,0]*e1+C0[i,2,0]*e2)*g0[0];g=(C0[i,0,1]*e0+C0[i,1,1]*e1+C0[i,2,1]*e2)*g0[1];q=(C0[i,0,2]*e0+C0[i,1,2]*e1+C0[i,2,2]*e2)*g0[2]
            k=g1*gi if F[i]&4 else g1; r+=(C1[i,0,0]*e0+C1[i,1,0]*e1+C1[i,2,0]*e2)*k;g+=(C1[i,0,1]*e0+C1[i,1,1]*e1+C1[i,2,1]*e2)*k;q+=(C1[i,0,2]*e0+C1[i,1,2]*e1+C1[i,2,2]*e2)*k
            if F[i]&2:
                u=U[i,0,0]*e0+U[i,1,0]*e1+U[i,2,0]*e2;v=U[i,0,1]*e0+U[i,1,1]*e1+U[i,2,1]*e2
                nx=(by-ay)*(qz-az)-(bz-az)*(qy-ay);ny=(bz-az)*(qx-ax)-(bx-ax)*(qz-az);nz=(bx-ax)*(qy-ay)-(by-ay)*(qx-ax); co=abs(nx*dx+ny*dy+nz)/(math.sqrt(nx*nx+ny*ny+nz*nz)*math.sqrt(dx*dx+dy*dy+1)+1e-9)
                a0,a1,a2,a3=_win(u,v,P4[i,0],P4[i,1],int(G[i])*7+13,P4[i,2],z/f/max(co,.12),P4[i,3]*g1*gi); r=r*(1-a3)+a0;g=g*(1-a3)+a1;q=q*(1-a3)+a2
            nl=len(LP)
            if F[i]&128:
                # 木の葉: 枝のかたまりと葉のつぶで明暗をつける
                wx=p[0]+(R[0,0]*dx+R[0,1]*dy-R[0,2])*z;wy=p[1]+(R[1,0]*dx+R[1,1]*dy-R[1,2])*z;wz=p[2]+(R[2,0]*dx+R[2,1]*dy-R[2,2])*z; fp=z/f; k=1/(1+fp*.9);k2=1/(1+fp*5.)
                m1=fbm(wx*.55+wz*.31,wy*.55-wz*.42,91,3);m2=fbm(wx*3.1+wz*2.3,wy*3.1-wz*2.7,95,3); m1=min(1.,max(0.,(m1-.30)*2.5));m2=min(1.,max(0.,(m2-.28)*2.3)); tx=(1-k*.62+k*1.05*m1)*(1-k2*.70+k2*1.25*m2); r*=tx*(1+.25*k*(m1-.5));g*=tx;q*=tx*(1-.2*k*(m1-.5))
            if F[i]&96:
                wx=p[0]+(R[0,0]*dx+R[0,1]*dy-R[0,2])*z;wy=p[1]+(R[1,0]*dx+R[1,1]*dy-R[1,2])*z;wz=p[2]+(R[2,0]*dx+R[2,1]*dy-R[2,2])*z; fp=z/f
                if F[i]&32:
                    k=1/(1+fp*1.2); m1=fbm(wx*.09+wz*.05,wy*.09-wz*.07,81,4); m2=fbm(wx*.9+wz*.5,wy*.9+wz*.8,83,3) if fp<.6 else .5; g_=min(1.,max(0.,(m1-.46)*7))*k; r_=min(1.,max(0.,(m2-.50)*6))*k; r*=1-.72*g_;g*=1-.55*g_;q*=1-.82*g_; r*=1-.25*r_;g*=1-.52*r_;q*=1-.70*r_
                else:
                    nx=N[i,0,0];ny=N[i,0,1];nz=N[i,0,2]; n=1/math.sqrt((wx-p[0])**2+(wy-p[1])**2+(wz-p[2])**2); vx=(wx-p[0])*n;vy=(wy-p[1])*n;vz=(wz-p[2])*n; fc=max(0.,1-abs(vx*nx+vy*ny+vz*nz)); rn=C0[i,0,0]; up=abs(nz)*.5+.5; st=fc**2.6*(.35+rn*.9)*up; hv=abs(nx*.09+ny*.42+nz*.90)**14*.45*rn; fl=min(1.,max(0.,(fbm(wx*.07+wz*.03,wy*.07-wz*.05,87,3)-.45)*3.7)); a_=((st+hv)*.60+.03+fl*.16+rn*.03); r=.30*a_*g0[0];g=.72*a_*g0[1];q=.95*a_*g0[2]
            if nl or F[i]&16:
                nx=N[i,0,0]*e0+N[i,1,0]*e1+N[i,2,0]*e2;ny=N[i,0,1]*e0+N[i,1,1]*e1+N[i,2,1]*e2;nz=N[i,0,2]*e0+N[i,1,2]*e1+N[i,2,2]*e2; tx=1.
                if F[i]&16:
                    # コンクリートのむらと継ぎ目
                    u=U[i,0,0]*e0+U[i,1,0]*e1+U[i,2,0]*e2;v=U[i,0,1]*e0+U[i,1,1]*e1+U[i,2,1]*e2; fp=z/f; k=1/(1+fp*2.5); tx=1+k*((fbm(u*.23,v*.9,71,4)-.5)*.75+(fbm(u*1.7,v*2.3,73,3)-.5)*.35); a_=u/6.-math.floor(u/6.);b_=v/4.2-math.floor(v/4.2); 
                    if min(a_,1-a_)*6.<.05+fp*.5 or min(b_,1-b_)*4.2<.04+fp*.5: tx*=1-.38*k
                    r*=tx;g*=tx;q*=tx
                if nl:
                    wx=p[0]+(R[0,0]*dx+R[0,1]*dy-R[0,2])*z;wy=p[1]+(R[1,0]*dx+R[1,1]*dy-R[1,2])*z;wz=p[2]+(R[2,0]*dx+R[2,1]*dy-R[2,2])*z; n=1/(math.sqrt(nx*nx+ny*ny+nz*nz)+1e-9);nx*=n;ny*=n;nz*=n
                    # 裏表は、なめらかにした法線ではなく三角形そのものの向きで決める(輪郭に白い点が出るのを防ぐ)
                    gx=(by-ay)*(qz-az)-(bz-az)*(qy-ay);gy=(bz-az)*(qx-ax)-(bx-ax)*(qz-az);gz=(bx-ax)*(qy-ay)-(by-ay)*(qx-ax); sg=-1. if gx*dx+gy*dy+gz>0 else 1.
                    if ((R[0,0]*gx+R[0,1]*gy-R[0,2]*gz)*nx+(R[1,0]*gx+R[1,1]*gy-R[1,2]*gz)*ny+(R[2,0]*gx+R[2,1]*gy-R[2,2]*gz)*nz)*sg<0: nx=-nx;ny=-ny;nz=-nz
                    for j in range(nl):
                        lx=LP[j,0]-wx;ly=LP[j,1]-wy;lz=LP[j,2]-wz; d2=lx*lx+ly*ly+lz*lz; 
                        if d2>LP[j,3]*LP[j,3]: continue
                        d1=math.sqrt(d2); c_=(nx*lx+ny*ly+nz*lz)/d1; c_=max(0.,c_*.92+.08); e=c_/(d2+LP[j,4])*tx*(1-d2/(LP[j,3]*LP[j,3]))**2
                        if LP[j,8]>-1: s_=-(lx*LP[j,5]+ly*LP[j,6]+lz*LP[j,7])/d1; s_=min(1.,max(0.,(s_-LP[j,8])/(LP[j,9]-LP[j,8]))); e*=s_*s_*(3-2*s_)
                        r+=A[i,0]*LC[j,0]*e*math.exp(-d1*sig[0]);g+=A[i,1]*LC[j,1]*e*math.exp(-d1*sig[1]);q+=A[i,2]*LC[j,2]*e*math.exp(-d1*sig[2])
            # 水のかすみ
            dw=L
            if sph[3]!=0:
                n=1/math.sqrt(dx*dx+dy*dy+1); X=(R[0,0]*dx+R[0,1]*dy-R[0,2])*n;Y=(R[1,0]*dx+R[1,1]*dy-R[1,2])*n;ZZ=(R[2,0]*dx+R[2,1]*dy-R[2,2])*n; ox=p[0]-sph[0];oy=p[1]-sph[1];oz=p[2]-sph[2]; B_=ox*X+oy*Y+oz*ZZ; D=B_*B_-(ox*ox+oy*oy+oz*oz-sph[3]*sph[3])
                if D>0: sq=math.sqrt(D);t0=max(-B_-sq,0.);t1=max(-B_+sq,0.); dw=min(L,t0)+max(0.,L-t1) if t1>0 else L
            if fog>0:
                t0=math.exp(-dw*sig[0]);t1=math.exp(-dw*sig[1]);t2=math.exp(-dw*sig[2]); r=r*t0+wat[y,x,0]*(1-t0);g=g*t1+wat[y,x,1]*(1-t1);q=q*t2+wat[y,x,2]*(1-t2)
            acc[y,x,0]+=r*wt;acc[y,x,1]+=g*wt;acc[y,x,2]+=q*wt;acc[y,x,3]+=wt;dac[y,x]+=wt*Z[y,x]
class Mesh:
    """三角形の集まり。V点 T三角 F種類 C0外の光での色 C1灯りでの色 U壁の座標 P4窓の設定 G組"""
    def __init__(s): s.p=[];s.n=0
    def add(s,V,T,f=0,c0=(0,0,0),c1=(0,0,0),uv=None,p4=(3.2,3.6,.6,1.),g=0,n=None,a=(.3,.3,.3)):
        V=np.asarray(V,np.float64);T=np.asarray(T,np.int32);m=len(T); ex=lambda c:np.broadcast_to(np.asarray(c,np.float32) if np.ndim(c)!=2 or len(c)!=len(V) else np.asarray(c,np.float32)[T],(m,3,3)).astype(np.float32) if np.ndim(c)<3 else np.asarray(c,np.float32)
        s.p.append((V,T+s.n,np.broadcast_to(np.asarray(f,np.uint8),m).copy(),ex(c0),ex(c1),np.zeros((m,3,2),np.float32) if uv is None else np.asarray(uv,np.float32),np.broadcast_to(np.asarray(p4,np.float32),(m,4)).copy(),np.broadcast_to(np.asarray(g,np.int32),m).copy(),(np.repeat((lambda q:q/(np.linalg.norm(q,axis=1,keepdims=True)+1e-12))(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]))[:,None],3,1) if n is None else np.asarray(n)[T] if np.ndim(n)==2 else np.asarray(n)).astype(np.float32),np.broadcast_to(np.asarray(a,np.float32),(m,3)).copy())); s.n+=len(V); return s
    def done(s): s.V,s.T,s.F,s.C0,s.C1,s.U,s.P4,s.G,s.N,s.A=[np.concatenate([q[i] for q in s.p]) for i in range(10)]; s.p=None; return s
    def save(s,f): np.savez(f,**{k:getattr(s,k) for k in('V','T','F','C0','C1','U','P4','G','N','A')})
    @staticmethod
    def load(f): o=Mesh(); d=np.load(f); [setattr(o,k,d[k]) for k in d.files]; return o
_J=None
def jit(n):
    """1画素の中で、ずらす位置(少し広めの円)"""
    r=[]; 
    for i in range(n): a=((i+.5)*.754877666)%1;b=((i+.5)*.569840296)%1; r.append((a,b))
    r=np.array(r); g=lambda u:np.where(u<.5,np.sqrt(2*u)-1,1-np.sqrt(2-2*u)); return np.stack([g(r[:,0]),g(r[:,1])],-1)*.85
def draw(mesh,cams,n=8,w=W,h=H,crop=1.,gain=None,g0=(1,1,1),g1=1.,sig=(0,0,0),wat=None,sph=(0,0,0,0),near=.5,mirror=False,lights=None,j0=0,back=False):
    """cams: カメラ1つ、または時刻u(0..1)→カメラの関数。返り値 (色と覆い, 奥行き)"""
    n=max(2,round(n*QL)); acc=np.zeros((h,w,4),np.float32);dac=np.zeros((h,w),np.float32); J=jit(n); LP,LC=(np.zeros((0,10)),np.zeros((0,3))) if not lights else (np.array([[*l[0],l[2],l[3] if len(l)>3 else 1.,*(l[4] if len(l)>4 else (0,0,1)),*((math.cos(math.radians(l[5]/2)),math.cos(math.radians(l[6]/2))) if len(l)>5 else (-2,0))] for l in lights],np.float64),np.array([l[1] for l in lights],np.float64)); gn=np.ones(int(mesh.G.max())+1,np.float32) if gain is None else np.asarray(gain,np.float32); fog=0 if wat is None else 1; wat=np.zeros((1,1,3),np.float32) if wat is None else np.ascontiguousarray(wat,np.float32)
    for k in range(n):
        c=cams((k+.5)/n) if callable(cams) else cams; f=c.f*w*crop; cx=w/2-c.shift[0]*w*crop+J[k,0];cy=h/2+c.shift[1]*w*crop+J[k,1]; R=np.ascontiguousarray(c.R);p=np.ascontiguousarray(c.p)
        Q=_xf(mesh.V if not mirror else mesh.V*np.array([1,1,-1.]),R,p); B=_bb(Q,mesh.T[:,::-1].copy() if back or mirror else mesh.T,mesh.F,w,h,f,cx,cy,near); bh=18; nb_=(h+bh-1)//bh; cc,oo=_bin(B,nb_,bh); ID,Z=_vis(Q,mesh.T,B,cc,oo,w,h,f,cx,cy,near,bh,0)
        _shade(ID,Z,Q,mesh.T,mesh.F,mesh.C0,mesh.C1,mesh.U,mesh.P4,mesh.G,gn,np.asarray(g0,np.float64),float(g1),w,h,f,cx,cy,R,p,np.asarray(sig,np.float64),wat,np.asarray(sph,np.float64),acc,dac,1/n,fog,mesh.N,mesh.A,LP,LC)
    al=acc[...,3]; return acc,np.where(al>0,al/np.maximum(dac,1e-9),1e6).astype(np.float32)
# ---- 形を作る ----
def quads(P):
    """P(m,4,3) 四角の列 → 点と三角"""
    m=len(P); V=P.reshape(-1,3); i=np.arange(m)[:,None]*4; return V,np.concatenate([i+[0,1,2],i+[0,2,3]],0)
def boxes(c,s,ang=None):
    """中心c(n,3) 大きさs(n,3) 向きang → 面ごとの四角(n,6,4,3) と 壁の座標uv(n,6,4,2)"""
    c=np.asarray(c,float);s=np.asarray(s,float);n=len(c); q=np.array([[[-1,-1,-1],[-1,1,-1],[1,1,-1],[1,-1,-1]],[[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],[[-1,-1,-1],[1,-1,-1],[1,-1,1],[-1,-1,1]],[[1,-1,-1],[1,1,-1],[1,1,1],[1,-1,1]],[[1,1,-1],[-1,1,-1],[-1,1,1],[1,1,1]],[[-1,1,-1],[-1,-1,-1],[-1,-1,1],[-1,1,1]]],float)*.5
    P=q[None]*s[:,None,None,:]
    if ang is not None: a=np.asarray(ang)[:,None,None]; x=P[...,0]*np.cos(a)-P[...,1]*np.sin(a);y=P[...,0]*np.sin(a)+P[...,1]*np.cos(a); P=np.stack([x,y,P[...,2]],-1)
    P=P+c[:,None,None,:]; wd=np.stack([s[:,0],s[:,0],s[:,0],s[:,1],s[:,0],s[:,1]],1); uv=np.zeros((n,6,4,2)); uv[:,:,1,0]=uv[:,:,2,0]=wd; uv[:,:,2,1]=uv[:,:,3,1]=s[:,2:3]; return P,uv
def bars(A,B,r,sides=4,up=(0,0,1.)):
    """線分の列を、多角形の棒にする。r=太さの半分(数か(幅,高さ))"""
    A=np.asarray(A,float);B=np.asarray(B,float);d=B-A;d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12; u=np.broadcast_to(np.asarray(up,float),d.shape); s=np.cross(d,u); l=np.linalg.norm(s,axis=1,keepdims=True); s=np.where(l<1e-5,np.cross(d,[1.,0,0]),s); s/=np.linalg.norm(s,axis=1,keepdims=True)+1e-12; t=np.cross(s,d); r=(r,r) if np.ndim(r)==0 else r; an=np.arange(sides)*2*math.pi/sides+math.pi/sides; k=1/math.cos(math.pi/sides); o=[]
    ring=lambda C:np.stack([C+s*math.cos(a)*r[0]*k+t*math.sin(a)*r[1]*k for a in an],1); a_=ring(A);b_=ring(B); 
    for i in range(sides): j=(i+1)%sides; o.append(np.stack([a_[:,i],a_[:,j],b_[:,j],b_[:,i]],1))
    return np.stack(o,1)   # (n,sides,4,3)
def ico(n):
    """正二十面体を n 分割した球(半径1)の点と三角"""
    g=(1+5**.5)/2; v=np.array([(-1,g,0),(1,g,0),(-1,-g,0),(1,-g,0),(0,-1,g),(0,1,g),(0,-1,-g),(0,1,-g),(g,0,-1),(g,0,1),(-g,0,-1),(-g,0,1)],float); v/=np.linalg.norm(v[0]); f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; P={};L=[];T=[]
    def pt(p): p=p/np.linalg.norm(p); k=tuple(np.round(p,6)); return P.setdefault(k,(L.append(p),len(L)-1)[1])
    for a,b,c in f:
        q={}
        for i in range(n+1):
            for j in range(n+1-i): q[i,j]=pt((v[a]*(n-i-j)+v[b]*i+v[c]*j)/n)
        for i in range(n):
            for j in range(n-i):
                T.append((q[i,j],q[i+1,j],q[i,j+1])); 
                if i+j<n-1: T.append((q[i+1,j],q[i+1,j+1],q[i,j+1]))
    return np.array(L),np.array(T,np.int32)
def edges(T): e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); return np.unique(e,axis=0)
if __name__=='__main__':
    from c_gond import lookcam
    from PIL import Image
    V,T=ico(8); V=V*250; E=edges(T); M=Mesh(); q=bars(V[E[:,0]],V[E[:,1]],1.3,4,up=(0,0,1.)); v,t=quads(q.reshape(-1,4,3)); M.add(v,t,0,(.05,.08,.10))
    r=np.random.default_rng(1); n=4000; a=r.uniform(0,6.283,n);rr=np.sqrt(r.uniform(.05,1,n))*200;hh=r.uniform(12,60,n); fl=r.choice([-120,-40,40],n); c=np.stack([rr*np.cos(a),rr*np.sin(a),fl+hh/2],-1); P,uv=boxes(c,np.stack([r.uniform(12,26,n),r.uniform(12,26,n),hh],-1),r.uniform(0,3,n)); k=[2,3,4,5]; v,t=quads(P[:,k].reshape(-1,4,3)); u=uv[:,k].reshape(-1,2)[t]; g=np.repeat(np.arange(n),4); M.add(v,t,2,(.02,.02,.025),(.02,.015,.01),uv=u,p4=(3.2,3.6,.5,2.),g=np.concatenate([g,g])); v,t=quads(P[:,1:2].reshape(-1,4,3)); M.add(v,t,0,(.03,.03,.035),(.01,.008,.006)); M.done(); print('三角',len(M.T))
    cam=lookcam((0,-820,40),(0,0,-10),35)
    for i in range(3): t0=time.time(); im,z=draw(M,cam,8); print('描画',round(time.time()-t0,2))
    wt=np.ones((H,W,3),np.float32)*srgb('#0A3C66'); im,z=draw(M,cam,8,sig=(.004,.0016,.0011),wat=wt,sph=(0,0,0,250)); im=im[...,:3]+wt*(1-im[...,3:4]); Image.fromarray(film(im,0,exp=.5,bloom=.16)).save('still/ras.jpg',quality=93)
