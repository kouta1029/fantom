from comp import *
from scipy import fft as sf
"""海面。波の重ね合わせ(FFT)を毎コマ計算し、1画素ずつ光をたどる"""
@njit(parallel=True,fastmath=True,cache=True)
def _warp(h,dx,dy,L,lam):
    """横ずれを入れて、波の頭をとがらせた高さに直す。泡のもと(縮み)も返す"""
    N=h.shape[0]; o=np.empty((N,N),np.float32); J=np.empty((N,N),np.float32); s=N/L*lam
    for y in prange(N):
        for x in range(N):
            u=float(x);v=float(y)
            for _ in range(5):
                i=int(math.floor(u));j=int(math.floor(v));a=u-i;b=v-j;i0=i%N;j0=j%N;i1=(i+1)%N;j1=(j+1)%N
                X=(dx[j0,i0]*(1-a)+dx[j0,i1]*a)*(1-b)+(dx[j1,i0]*(1-a)+dx[j1,i1]*a)*b; Y=(dy[j0,i0]*(1-a)+dy[j0,i1]*a)*(1-b)+(dy[j1,i0]*(1-a)+dy[j1,i1]*a)*b
                u=x-X*s; v=y-Y*s
            i=int(math.floor(u));j=int(math.floor(v));a=u-i;b=v-j;i0=i%N;j0=j%N;i1=(i+1)%N;j1=(j+1)%N
            o[y,x]=(h[j0,i0]*(1-a)+h[j0,i1]*a)*(1-b)+(h[j1,i0]*(1-a)+h[j1,i1]*a)*b
            xx=(dx[j0,(i0+1)%N]-dx[j0,(i0-1)%N])*.5*s; yy=(dy[(j0+1)%N,i0]-dy[(j0-1)%N,i0])*.5*s; xy=(dx[(j0+1)%N,i0]-dx[(j0-1)%N,i0])*.5*s; J[y,x]=(1+xx)*(1+yy)-xy*xy
    return o,J
@njit(parallel=True,fastmath=True,cache=True)
def _slope(h,L):
    N=h.shape[0]; o=np.empty((N,N,4),np.float32); q=N/L*.5
    for y in prange(N):
        for x in range(N):
            a=(h[y,(x+1)%N]-h[y,(x-1)%N])*q; b=(h[(y+1)%N,x]-h[(y-1)%N,x])*q; o[y,x,0]=a;o[y,x,1]=b;o[y,x,2]=a*a;o[y,x,3]=b*b
    return o
def _mip(a):
    o=[a]
    while a.shape[0]>1: a=(a[0::2,0::2]+a[1::2,0::2]+a[0::2,1::2]+a[1::2,1::2])*.25; o.append(a)
    return o
class Tile:
    def __init__(s,L,k0,k1,wind,ang,amp=1.,seed=1,N=512,spread=6.,fetch=1.5e5,swell=0.):
        r=np.random.default_rng(seed); s.L=L;s.N=N; k=np.fft.fftfreq(N,1/N)*2*math.pi/L; KX,KY=np.meshgrid(k,k); K=np.hypot(KX,KY); K[0,0]=1; g=9.81; w=np.sqrt(g*K*(1+(K/370)**2)); wp=22*(g*g/(wind*fetch))**(1/3); al=.076*(wind*wind/(fetch*g))**.22; sg=np.where(w<=wp,.07,.09); S=al*g*g/w**5*np.exp(-1.25*(wp/w)**4)*3.3**np.exp(-(w-wp)**2/(2*sg*sg*wp*wp)); dw=.5*np.sqrt(g/K); th=np.arctan2(KY,KX)-ang; D=np.abs(np.cos(th/2))**(2*spread); th_=np.linspace(-math.pi,math.pi,361); D/=np.trapezoid(np.abs(np.cos(th_/2))**(2*spread),th_)
        P=S*D*dw/K*(2*math.pi/L)**2; 
        if swell: P=P+swell*np.exp(-((K-2*math.pi/110)/(2*math.pi/900))**2)*np.maximum(np.cos(th-.5),0)**14*(2*math.pi/L)**2
        f=1/(1+np.exp(-(K-k0)/(k0*.08+1e-9))) if k0>0 else 1.; f2=1/(1+np.exp((K-k1)/(k1*.08))); P=P*f*f2; P[0,0]=0; s.h0=(np.sqrt(P)*amp*(r.normal(0,1,(N,N))+1j*r.normal(0,1,(N,N)))*N*N).astype(np.complex64); s.w=w.astype(np.float32); ix=(-np.arange(N))%N; s.hc=np.conj(s.h0[np.ix_(ix,ix)]); s.kx=(KX/K).astype(np.float32);s.ky=(KY/K).astype(np.float32); s.f=None
    def at(s,t,lam=1.):
        e=np.exp(1j*(s.w*t)).astype(np.complex64); h=(s.h0*e+s.hc*np.conj(e))*.5; a=sf.ifft2(h*1.0+1j*(1j*s.kx*h)*-1.0,workers=4); b=sf.ifft2(1j*s.ky*h*-1.0,workers=4); hh=a.real.astype(np.float32); dx=-a.imag.astype(np.float32)*1.0; dy=-b.real.astype(np.float32)
        # 尖らせる向き: 波の頭へ寄る
        s.h,s.J=_warp(hh,-dx,-dy,s.L,lam); s.m=_mip(_slope(s.h,s.L)); 
        n=[m.shape[0] for m in s.m]; s.off=np.cumsum([0]+[q*q for q in n])[:-1].astype(np.int64); s.buf=np.concatenate([m.reshape(-1,4) for m in s.m],0); return s
@njit(fastmath=True,cache=True)
def _bh(h,N,L,x,y):
    u=x/L*N;v=y/L*N;i=math.floor(u);j=math.floor(v);a=u-i;b=v-j;i0=int(i)%N;j0=int(j)%N;i1=(i0+1)%N;j1=(j0+1)%N; return (h[j0,i0]*(1-a)+h[j0,i1]*a)*(1-b)+(h[j1,i0]*(1-a)+h[j1,i1]*a)*b
@njit(fastmath=True,cache=True)
def _ml(buf,off,N,L,x,y,lod):
    lv=len(off)-1; lod=min(max(lod,0.),lv-.001); l0=int(lod); f=lod-l0; r0=r1=r2=r3=0.
    for q in range(2):
        l=l0+q; n=N>>l; u=x/L*n-.5*(1-1/(1<<l))*0;v=y/L*n; 
        if l>0: u-=.5*(1-1/(1<<l));v-=.5*(1-1/(1<<l))
        i=math.floor(u);j=math.floor(v);a=u-i;b=v-j;i0=int(i)%n;j0=int(j)%n;i1=(i0+1)%n;j1=(j0+1)%n;w=(1-f) if q==0 else f; o=off[l]
        A=buf[o+j0*n+i0];B=buf[o+j0*n+i1];C=buf[o+j1*n+i0];D=buf[o+j1*n+i1]
        wa=(1-a)*(1-b)*w;wb=a*(1-b)*w;wc=(1-a)*b*w;wd=a*b*w
        r0+=A[0]*wa+B[0]*wb+C[0]*wc+D[0]*wd;r1+=A[1]*wa+B[1]*wb+C[1]*wc+D[1]*wd;r2+=A[2]*wa+B[2]*wb+C[2]*wc+D[2]*wd;r3+=A[3]*wa+B[3]*wb+C[3]*wc+D[3]*wd
    return r0,r1,r2,r3
# 空: P=[地平(3),中(3),天頂(3),太陽の色(3),光の輪の強さ,太陽の向き(3),雲の量,雲の影の色(3),雲の光の色(3),時刻,暗い側(3)]
@njit(fastmath=True,cache=True)
def _sky(dx,dy,dz,P,disc,cl):
    z=max(dz,0.); k=1-math.exp(-z*5.5); q=min(1.,z*1.25); q=q*q*(3-2*q); s=dx*P[13]+dy*P[14]+dz*P[15]; hx=dx*P[13]+dy*P[14]; n=math.sqrt(dx*dx+dy*dy)*math.sqrt(P[13]**2+P[14]**2)+1e-6; az=.5+.5*hx/n; az=az*az
    r=(P[24]*(1-az)+P[0]*az)*(1-k)+P[3]*k; g=(P[25]*(1-az)+P[1]*az)*(1-k)+P[4]*k; b=(P[26]*(1-az)+P[2]*az)*(1-k)+P[5]*k
    r=r*(1-q)+P[6]*q;g=g*(1-q)+P[7]*q;b=b*(1-q)+P[8]*q
    s=max(s,0.); gl=P[12]*(.55*s**6*.25+.6*s**48+1.6*s**700); r+=P[9]*gl;g+=P[10]*gl;b+=P[11]*gl
    if cl and P[16]>0 and dz>.004:
        w=1/(dz+.045); x=dx*w*1.15+P[23]*.010;y=dy*w*1.15; d=fbm(x*.9,y*.9,31,6); e=fbm(x*2.7+4,y*2.7,41,4); d=d*.78+e*.22; c=(d-(1-P[16]))/.20; c=0. if c<0 else (1. if c>1 else c); c=c*c*(3-2*c); d2=fbm((x+P[13]*.22)*.9,(y+P[14]*.22)*.9,31,4); li=min(1.,max(0.,.62+(d-d2)*4.5)); li=li*(.35+.65*s**3)+s**10*.55*(1-c*.6); fa=min(1.,dz*9)*.94
        cr=P[17]+(P[20]-P[17])*li;cg=P[18]+(P[21]-P[18])*li;cb=P[19]+(P[22]-P[19])*li; c*=fa; r=r*(1-c)+cr*c;g=g*(1-c)+cg*c;b=b*(1-c)+cb*c
    if disc: u=s; e=(u-.99997)/.000022; e=0. if e<0 else (1. if e>1 else e); r+=P[9]*e*disc;g+=P[10]*e*disc;b+=P[11]*e*disc
    return r,g,b
@njit(parallel=True,fastmath=True,cache=True)
def _sea(w,h,ss,R,f,sx,sy,cx,cy,cz,h1,L1,b1,o1,J1,h2,L2,b2,o2,J2,b3,o3,L3,P,W_,hm,far,jit,mir,mx,my,und,ring):
    """W_=[深い水の色3, 透ける緑3, 泡の量, 太陽のきらめき, かすみ(1/m), 粗さ, 泡の色]"""
    N=h1.shape[0]; out=np.zeros((h,w,3),np.float32); dep=np.empty((h,w),np.float32); nrm=np.empty((h,w,2),np.float32)
    px=1/(f*w)
    for y in prange(h):
        for x in range(w):
            a0=a1=a2=0.; dd=0.; n0=n1=0.
            for s in range(ss):
                ox=((s*.754877666+jit)%1.) if ss>1 else .5; oy=((s*.569840296+jit*.7)%1.) if ss>1 else .5
                a=(x+ox-w/2+sx*w)/(f*w); b=-(y+oy-h/2-sy*w)/(f*w); n=1/math.sqrt(a*a+b*b+1); dx=(R[0,0]*a+R[0,1]*b-R[0,2])*n;dy=(R[1,0]*a+R[1,1]*b-R[1,2])*n;dz=(R[2,0]*a+R[2,1]*b-R[2,2])*n
                t=-1.; 
                if dz<.12:
                    t=0. if cz<=hm else ((cz-hm)/(-dz) if dz<-1e-6 else 1e9); 
                    if t<far:
                        lt=t;hit=False; sl=.42
                        for k in range(90):
                            X=cx+dx*t;Y=cy+dy*t;Z=cz+dz*t; gap=Z-_bh(h1,N,L1,X,Y)-_bh(h2,N,L2,X,Y)
                            if gap<.0006*t+.0005: hit=True;break
                            if Z>hm and dz>=0: break
                            lt=t; t+=max(gap/(sl-dz),.0035*t+.004)
                            if t>far: break
                        if hit and gap<0:
                            lo=lt;hi=t
                            for k in range(6):
                                m=(lo+hi)*.5; 
                                if cz+dz*m-_bh(h1,N,L1,cx+dx*m,cy+dy*m)-_bh(h2,N,L2,cx+dx*m,cy+dy*m)>0: lo=m
                                else: hi=m
                            t=(lo+hi)*.5
                        if not hit: t=-1. if dz>-1e-5 else cz/(-dz)
                    else: t=cz/(-dz) if dz<-1e-5 else -1.
                if t<0 or t>6e4: 
                    r,g,b_=_sky(dx,dy,dz,P,60.,1); a0+=r;a1+=g;a2+=b_;dd+=1e5; continue
                X=cx+dx*t;Y=cy+dy*t; ft=t*px; gr=max(-dz,.02); fa=ft/gr**.72
                s1=_ml(b1,o1,N,L1,X,Y,math.log2(max(fa/(L1/N),1e-3))); s2=_ml(b2,o2,N,L2,X,Y,math.log2(max(fa/(L2/N),1e-3))); s3=_ml(b3,o3,N,L3,X,Y,math.log2(max(fa/(L3/N),1e-3)))
                nx=s1[0]+s2[0]+s3[0];ny=s1[1]+s2[1]+s3[1]; vx=max(0.,s1[2]-s1[0]**2)+max(0.,s2[2]-s2[0]**2)+max(0.,s3[2]-s3[0]**2)+W_[9]; vy=max(0.,s1[3]-s1[1]**2)+max(0.,s2[3]-s2[1]**2)+max(0.,s3[3]-s3[1]**2)+W_[9]
                q=1/math.sqrt(nx*nx+ny*ny+1); Nx,Ny,Nz=-nx*q,-ny*q,q; co=-(dx*Nx+dy*Ny+dz*Nz); 
                if co<.02: 
                    # 裏向きの面は起こす
                    k=(.02-co); Nx-=dx*k;Ny-=dy*k;Nz-=dz*k; q=1/math.sqrt(Nx*Nx+Ny*Ny+Nz*Nz);Nx*=q;Ny*=q;Nz*=q;co=max(.02,-(dx*Nx+dy*Ny+dz*Nz))
                sv=math.sqrt(vx*(dx*dx)+vy*(dy*dy)); F=.02+.98*(1-co)**(5*math.exp(-2.69*sv))/(1+22.7*sv**1.5); F=min(F,1.)
                rx=dx+2*co*Nx;ry=dy+2*co*Ny;rz=dz+2*co*Nz; lift=0.; 
                if rz<.015: lift=min(1.,(.015-rz)*6); rz=.015+abs(rz)*.35
                rz+=sv*.28; q=1/math.sqrt(rx*rx+ry*ry+rz*rz); r,g,b_=_sky(rx*q,ry*q,rz*q,P,0.,1 if t<9000 else 0)
                r*=1-.55*lift;g*=1-.55*lift;b_*=1-.55*lift
                # 水の中から戻る色。波の薄いところは光が透ける
                H=_bh(h1,N,L1,X,Y)+_bh(h2,N,L2,X,Y); bs=max(0.,-(dx*P[13]+dy*P[14])*-1.); hf=max(0.,(H/hm+.25)); tr=hf*hf*(.35+.65*bs**3)*min(1.,.25+3*abs(co-.1))*max(0.,1-ft*2.); amb=.35+.65*Nz
                u0=W_[0]*amb+W_[3]*tr;u1=W_[1]*amb+W_[4]*tr;u2=W_[2]*amb+W_[5]*tr
                F0=F;rs0=r;rs1=g;rs2=b_;H_=H; r=r*F+u0*(1-F);g=g*F+u1*(1-F);b_=b_*F+u2*(1-F)
                if mir.shape[0]>1:
                    # 物の映りこみ。波の傾きで、上下に伸びてゆれる
                    D=max(5.,math.hypot(mx-X,my-Y)*.92); a_=0.;m0=m1=m2=0.; q=1/math.sqrt(rx*rx+ry*ry+rz*rz)
                    for k in range(3):
                        e=(k-1)*1.1*sv; ux=rx*q;uy=ry*q;uz=max(.004,rz*q+e*2); QX=X+ux*D-cx;QY=Y+uy*D-cy;QZ=-(H_+uz*D)-cz; a1_=R[0,0]*QX+R[1,0]*QY+R[2,0]*QZ;b1_=R[0,1]*QX+R[1,1]*QY+R[2,1]*QZ;c1_=-(R[0,2]*QX+R[1,2]*QY+R[2,2]*QZ)
                        if c1_>1:
                            uu=a1_/c1_*f*w+w/2-sx*w;vv=-b1_/c1_*f*w+h/2+sy*w; i=int(uu);j=int(vv)
                            if 0<=i<w and 0<=j<h: a_+=mir[j,i,3]/3;m0+=mir[j,i,0]/3;m1+=mir[j,i,1]/3;m2+=mir[j,i,2]/3
                    k=F0; r+=(m0-a_*rs0)*k;g+=(m1-a_*rs1)*k;b_+=(m2-a_*rs2)*k; ab=1-.85*a_
                else: ab=1.
                if und.shape[0]>1:
                    # 水の中の物が、ゆれて透けて見える
                    k=f*w*.10*min(1.,60/t); i=int(x+(nx*R[0,0]+ny*R[1,0])*k);j=int(y-(nx*R[0,1]+ny*R[1,1])*k); i=min(max(i,0),w-1);j=min(max(j,0),h-1); k=(1-F0)*.92; r+=und[j,i,0]*k;g+=und[j,i,1]*k;b_+=und[j,i,2]*k
                # 太陽のきらめき
                hx=P[13]-dx;hy=P[14]-dy;hz=P[15]-dz; q=1/math.sqrt(hx*hx+hy*hy+hz*hz);hx*=q;hy*=q;hz*=q
                if hz>.05 and P[15]>-.05:
                    zx=-hx/hz-nx;zy=-hy/hz-ny; vx2=vx+.00045;vy2=vy+.00045; e=.5*(zx*zx/vx2+zy*zy/vy2)
                    if e<14: p=math.exp(-e)/(6.2831853*math.sqrt(vx2*vy2)); Fs=.02+.98*(1-max(0.,hx*P[13]+hy*P[14]+hz*P[15]))**5; gl=ab*min(W_[7]*p*Fs/(4*hz**4*max(co,.06)),90.); r+=P[9]*gl;g+=P[10]*gl;b_+=P[11]*gl
                # 泡
                if W_[6]>0:
                    J=min(_bh(J1,N,L1,X,Y),1.)+min(_bh(J2,N,L2,X,Y),1.)-1; fo=(W_[6]-J)*2.2
                    if ring[4]>0: d_=math.hypot(X-ring[0],Y-ring[1])-ring[2]; fo=max(fo,ring[4]*math.exp(-max(d_,0.)/ring[3])*(.65+.7*fbm(X*.05,Y*.05,97,3))) if d_>-ring[3]*2 else fo
                    
                    if fo>0:
                        tx=fbm(X*1.9,Y*1.9,61,5); tx2=fbm(X*.35,Y*.35,67,3); fo=min(1.,fo)*min(1.,max(0.,(tx*.6+tx2*.55-.40+min(fo,1.)*.32)*4.)); fo*=math.exp(-t/2600); fw=W_[10]*(.55+.45*max(0.,Nx*P[13]+Ny*P[14]+Nz*P[15])); sr,sg,sb=P[3],P[4],P[5]; r=r*(1-fo)+fo*fw*(sr*.8+P[9]*.30);g=g*(1-fo)+fo*fw*(sg*.8+P[10]*.30);b_=b_*(1-fo)+fo*fw*(sb*.8+P[11]*.30)
                hz_=1-math.exp(-t*W_[8]); q=1/math.sqrt(dx*dx+dy*dy+.0009); k0,k1,k2=_sky(dx*q,dy*q,.03*q,P,0.,0); a0+=r*(1-hz_)+k0*hz_;a1+=g*(1-hz_)+k1*hz_;a2+=b_*(1-hz_)+k2*hz_; dd+=t; n0+=nx;n1+=ny
            out[y,x,0]=a0/ss;out[y,x,1]=a1/ss;out[y,x,2]=a2/ss;dep[y,x]=dd/ss;nrm[y,x,0]=n0/ss;nrm[y,x,1]=n1/ss
    return out,dep,nrm
@njit(parallel=True,fastmath=True,cache=True)
def _hts(h1,L1,h2,L2,x,y):
    o=np.empty(len(x),np.float64)
    for i in prange(len(x)): o[i]=_bh(h1,h1.shape[0],L1,x[i],y[i])+_bh(h2,h2.shape[0],L2,x[i],y[i])
    return o
@njit(parallel=True,fastmath=True,cache=True)
def _lens(w,h,R,f,sx,sy,cx,cy,cz,h1,L1,h2,L2,h3,L3,dn):
    o=np.empty((h,w),np.float32); N=h1.shape[0]
    for y in prange(h):
        for x in range(w):
            a=(x+.5-w/2+sx*w)/(f*w); b=-(y+.5-h/2-sy*w)/(f*w); X=cx+(R[0,0]*a+R[0,1]*b-R[0,2])*dn;Y=cy+(R[1,0]*a+R[1,1]*b-R[1,2])*dn;Z=cz+(R[2,0]*a+R[2,1]*b-R[2,2])*dn; o[y,x]=_bh(h1,N,L1,X,Y)+_bh(h2,N,L2,X,Y)+_bh(h3,N,L3,X,Y)-Z
    return o
@njit(parallel=True,fastmath=True,cache=True)
def _under(w,h,ss,R,f,sx,sy,cx,cy,cz,h1,L1,b1,o1,h2,L2,b2,o2,b3,o3,L3,P,wat,sig,kk,deep,mir,mx,my):
    """水の中から見上げた水面。真上の丸い範囲だけ空が見え、外側は海の色を映す"""
    N=h1.shape[0]; out=np.zeros((h,w,3),np.float32); dep=np.full((h,w),1e6,np.float32); px=1/(f*w)
    for y in prange(h):
        for x in range(w):
            a0=a1=a2=0.; dd=0.
            for s in range(ss):
                ox=((s*.754877666)%1.) if ss>1 else .5; oy=((s*.569840296)%1.) if ss>1 else .5
                a=(x+ox-w/2+sx*w)/(f*w); b=-(y+oy-h/2-sy*w)/(f*w); n=1/math.sqrt(a*a+b*b+1); dx=(R[0,0]*a+R[0,1]*b-R[0,2])*n;dy=(R[1,0]*a+R[1,1]*b-R[1,2])*n;dz=(R[2,0]*a+R[2,1]*b-R[2,2])*n; w0,w1,w2=wat[y,x,0],wat[y,x,1],wat[y,x,2]
                if dz<.0015: a0+=w0;a1+=w1;a2+=w2;dd+=1e6; continue
                t=max(-cz,.02)/dz
                for k in range(3):
                    if t<900: t=max(.02,(_bh(h1,N,L1,cx+dx*t,cy+dy*t)+_bh(h2,N,L2,cx+dx*t,cy+dy*t)-cz)/dz)
                X=cx+dx*t;Y=cy+dy*t; ft=t*px/max(dz,.05)**.7
                s1=_ml(b1,o1,N,L1,X,Y,math.log2(max(ft/(L1/N),1e-3)));s2=_ml(b2,o2,N,L2,X,Y,math.log2(max(ft/(L2/N),1e-3)));s3=_ml(b3,o3,N,L3,X,Y,math.log2(max(ft/(L3/N),1e-3))); nx=s1[0]+s2[0]+s3[0];ny=s1[1]+s2[1]+s3[1]; q=1/math.sqrt(nx*nx+ny*ny+1); Nx=nx*q;Ny=ny*q;Nz=-q; co=-(dx*Nx+dy*Ny+dz*Nz); co=max(co,.01)
                e=1.333; k_=1-e*e*(1-co*co); rx=dx+2*co*Nx;ry=dy+2*co*Ny;rz=dz+2*co*Nz; dn=min(1.,max(0.,-rz)*1.3+.12); D0=deep[0]*(1.1-.8*dn)+w0*.55;D1=deep[1]*(1.1-.8*dn)+w1*.55;D2=deep[2]*(1.1-.8*dn)+w2*.55; a_=0.
                if mir.shape[0]>1:
                    D=max(5.,math.hypot(mx-X,my-Y)*.92); H_=_bh(h1,N,L1,X,Y)+_bh(h2,N,L2,X,Y); sv=math.sqrt(max(0.,s1[2]-s1[0]**2)+max(0.,s2[2]-s2[0]**2)+max(0.,s3[2]-s3[0]**2)+max(0.,s1[3]-s1[1]**2)+max(0.,s2[3]-s2[1]**2)+max(0.,s3[3]-s3[1]**2)); m0=m1=m2=0.
                    for k in range(5):
                        uz=min(-.002,rz+(k-2)*.55*sv); QX=X+rx*D-cx;QY=Y+ry*D-cy;QZ=-(H_+uz*D)-cz; a1_=R[0,0]*QX+R[1,0]*QY+R[2,0]*QZ;b1_=R[0,1]*QX+R[1,1]*QY+R[2,1]*QZ;c1_=-(R[0,2]*QX+R[1,2]*QY+R[2,2]*QZ)
                        if c1_>1:
                            uu=a1_/c1_*f*w+w/2-sx*w;vv=-b1_/c1_*f*w+h/2+sy*w; i=int(uu);j=int(vv)
                            if 0<=i<w and 0<=j<h: a_+=mir[j,i,3]/5;m0+=mir[j,i,0]/5;m1+=mir[j,i,1]/5;m2+=mir[j,i,2]/5
                    # 水の色で割り引く分は後でまとめて掛かるので、ここでは戻しておく
                    e0=math.exp(min(t*sig[0],6.));e1=math.exp(min(t*sig[1],6.));e2=math.exp(min(t*sig[2],6.)); D0=D0*(1-a_)+max(0.,m0-w0*a_*(1-1/e0))*e0/kk;D1=D1*(1-a_)+max(0.,m1-w1*a_*(1-1/e1))*e1/kk;D2=D2*(1-a_)+max(0.,m2-w2*a_*(1-1/e2))*e2/kk
                if k_<=0: r,g,b_=D0,D1,D2
                else:
                    c2=math.sqrt(k_); tx=e*dx+(e*co-c2)*Nx;ty=e*dy+(e*co-c2)*Ny;tz=e*dz+(e*co-c2)*Nz; F=.02+.98*(1-c2)**5; r,g,b_=_sky(tx,ty,max(tz,.004),P,40.,1); r=min(r,40.)*(1-F)+D0*F;g=min(g,40.)*(1-F)+D1*F;b_=min(b_,40.)*(1-F)+D2*F
                tf=min(t*(1+(.02/max(dz,.0015))**2),1e5); t0=math.exp(-tf*sig[0]);t1=math.exp(-tf*sig[1]);t2=math.exp(-tf*sig[2]); a0+=r*t0*kk+w0*(1-t0);a1+=g*t1*kk+w1*(1-t1);a2+=b_*t2*kk+w2*(1-t2); dd+=t
            out[y,x,0]=a0/ss;out[y,x,1]=a1/ss;out[y,x,2]=a2/ss;dep[y,x]=dd/ss
    return out,dep
def skyP(hor,mid,zen,sun,glow,el,az,cov=0.,cs='#6A7484',cl='#FFFFFF',opp=None,k=1.,cg=1.):
    e,a=math.radians(el),math.radians(az); d=(math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e)); return np.array([*(srgb(hor)*k),*(srgb(mid)*k),*(srgb(zen)*k),*srgb(sun),glow,*d,cov,*(srgb(cs)*k),*(srgb(cl)*k*cg),0.,*(srgb(opp or hor)*k)],np.float64)
def watP(deep,sss,foam=.0,glit=1.,haze=6e-5,rough=.0006,fc=1.,k=1.): return np.array([*(srgb(deep)*k),*(srgb(sss)*k),foam,glit,haze,rough,fc],np.float64)
class Sea:
    def __init__(s,wind=8.,ang=.6,amp=1.,lam=1.1,seed=3,L=(460.,83.,13.),swell=0.,N=512,hm=None):
        k=lambda l:2*math.pi/l; s.t=[Tile(L[0],0,k(L[1]/5.),wind,ang,amp,seed,N,swell=swell),Tile(L[1],k(L[1]/5.),k(L[2]/5.),wind,ang+.12,amp,seed+1,N,4.),Tile(L[2],k(L[2]/5.),k(.045),wind,ang-.1,amp*.95,seed+2,N,2.6)]; s.lam=lam; s.hm=hm
    def at(s,t):
        for a,l in zip(s.t,(s.lam,s.lam,s.lam*.6)): a.at(t,l)
        s.hmx=float(s.t[0].h.max()+s.t[1].h.max()); return s
    def draw(s,cam,P,W_,w=W,h=H,ss=1,far=2600.,jit=0.,crop=1.,mir=None,mc=(0,0),und=None,ring=(0,0,0,1,0)):
        a,b,c=s.t; return _sea(w,h,ss,cam.R,cam.f*crop,cam.shift[0],cam.shift[1],*cam.p,a.h,a.L,a.buf,a.off,a.J,b.h,b.L,b.buf,b.off,b.J,c.buf,c.off,c.L,P,W_,s.hmx,far,jit,np.zeros((1,1,4),np.float32) if mir is None else np.ascontiguousarray(mir,np.float32),float(mc[0]),float(mc[1]),np.zeros((1,1,3),np.float32) if und is None else np.ascontiguousarray(und,np.float32),np.asarray(ring,np.float64))
    def height(s,x,y): x=np.atleast_1d(np.asarray(x,np.float64));y=np.atleast_1d(np.asarray(y,np.float64)); return _hts(s.t[0].h,s.t[0].L,s.t[1].h,s.t[1].L,x,y)
    def under(s,cam,P,wat,sig,w=W,h=H,ss=1,k=1.,deep=None,mir=None,mc=(0,0)):
        a,b,c=s.t; return _under(w,h,ss,cam.R,cam.f,cam.shift[0],cam.shift[1],*cam.p,a.h,a.L,a.buf,a.off,b.h,b.L,b.buf,b.off,c.buf,c.off,c.L,P,np.ascontiguousarray(wat,np.float32),np.asarray(sig,np.float64),float(k),np.asarray(srgb('#02131F') if deep is None else deep,np.float64),np.zeros((1,1,4),np.float32) if mir is None else np.ascontiguousarray(mir,np.float32),float(mc[0]),float(mc[1]))
    def lens(s,cam,dn=.28,w=W,h=H):
        """レンズの前の水面。画素ごとに、水の中(正)か外(負)かの距離(m)"""
        a,b,c=s.t; return _lens(w,h,cam.R,cam.f,cam.shift[0],cam.shift[1],*cam.p,a.h,a.L,b.h,b.L,c.h,c.L,dn)
if __name__=='__main__':
    from c_gond import lookcam
    from PIL import Image
    t0=time.time(); S=Sea(7.5,1.2,.9,1.1,swell=1.2); print('init',round(time.time()-t0,2)); t0=time.time(); S.at(3.); print('fft',round(time.time()-t0,2),'高さ',S.t[0].h.std()*4,S.t[1].h.std()*4,'最大',S.hmx)
    ims=[]
    for n,(P,Wt,c,ex) in dict(sunset=(skyP('#FFB25E','#C98A86','#35527E','#FFB066',1.5,5.5,4,.52,'#5B5870','#FFC08A','#8E86A6',.9,1.25),watP('#0B2A3A','#2A6A6A',.62,5.,5e-5),lookcam((0,0,7.5),(0,100,5.2),30),.0),day=(skyP('#CFE3EE','#8FBBDD','#2F6DB0','#FFF4E0',1.2,48,25,.50,'#A9B7C6','#FFFFFF','#BFD6E6',1.,1.2),watP('#04324E','#1E8C94',.66,9.,5e-5,fc=1.2),lookcam((0,0,6),(0,100,3.),28),.0),storm=(skyP('#1B2530','#121B26','#0A1018','#8FB0D0',.25,24,-30,.72,'#0A0F16','#3A4A5C','#141C26',.55),watP('#010A12','#06262E',.78,1.4,3.5e-4,fc=.35),lookcam((0,0,8),(0,100,4.),26),1.4)).items():
        if n=='storm': S=Sea(17,1.2,1.05,1.25,seed=9,swell=6.).at(5.); print('storm 最大',S.hmx)
        t0=time.time(); im,d,_=S.draw(c,P,Wt,ss=1); t1=time.time()-t0; t0=time.time(); im,d,_=S.draw(c,P,Wt,ss=2); print(n,'描画',round(t1,2),round(time.time()-t0,2)); Image.fromarray(film(im,0,exp=ex,bloom=.16)).save(f'still/sea_{n}.jpg',quality=92)
