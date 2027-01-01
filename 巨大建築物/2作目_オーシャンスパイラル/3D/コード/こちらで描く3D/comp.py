import numpy as np, cv2, numba as nb, subprocess, sys, os, json, time, math
from numba import njit, prange
cv2.setNumThreads(2); nb.set_num_threads(int(os.environ.get('NT','4')))
_r=int(os.environ.get('RES','1080')); W,H,FPS=_r*16//9,_r,24; B=os.environ.get('BL_ROOT','/home/claude/bl/'); QL=float(os.environ.get('QL','1')); CD='clip' if _r==1080 else f'clip{_r}'; os.makedirs(B+CD,exist_ok=True)
def srgb(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in(0,2,4)]; return np.array([((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in c],np.float32)
def rd(name,ch='Combined'):
    """重ね書き出しのEXRから1枚を読む。ch: Combined/Depth/Position/Normal/Diffuse Color"""
    import OpenEXR
    f=OpenEXR.File(f'{B}lay/{name}.exr',separate_channels=True); c={}
    for p in f.parts:
        for k,v in p.channels.items():
            if ('.'+ch+'.') in k: c[k.split('.')[-1]]=v
    if not c: raise KeyError(f'{ch}: '+str([list(p.channels) for p in f.parts]))
    d={k:np.asarray(v.pixels,np.float32) for k,v in c.items()}
    for o in('RGBA','RGB','XYZ'):
        if set(o)<=set(d): return np.nan_to_num(np.stack([d[k] for k in o],-1))
    return d[list(d)[0]]
@njit(parallel=True,fastmath=True,cache=True)
def _tone(a,grain,vig,con,sat,teal,lift,gs):
    h,w,_=a.shape; out=np.empty((h,w,3),np.uint8); lo=-12.47393; rng=16.5
    gh,gw=grain.shape
    for y in prange(h):
        vy=(y-h/2)/(h/2)*.75
        for x in range(w):
            r=a[y,x,0];g=a[y,x,1];b=a[y,x,2]
            R=.856*r+.0951*g+.0483*b; G=.1373*r+.7612*g+.1014*b; B_=.1112*r+.0768*g+.8113*b
            v=(R,G,B_); q0=q1=q2=0.
            for i in range(3):
                z=max(v[i],1e-10); z=(min(max(math.log2(z),lo),4.026069)-lo)/rng; z2=z*z; z4=z2*z2
                f=15.5*z4*z2-40.14*z4*z+31.96*z4-6.868*z2*z+.4298*z2+.1191*z-.00232
                if i==0:q0=f
                elif i==1:q1=f
                else:q2=f
            R=1.19687901*q0-.14247464*q1-.05287867*q2; G=-.20890817*q0+1.36029544*q1-.15650305*q2; B_=-.14427265*q0-.10924215*q1+1.25461*q2
            R=min(max(R,0.),1.);G=min(max(G,0.),1.);B_=min(max(B_,0.),1.)
            l=.2126*R+.7152*G+.0722*B_; R=l+(R-l)*sat;G=l+(G-l)*sat;B_=l+(B_-l)*sat
            R=min(max((R-.5)*con+.5,0.),1.);G=min(max((G-.5)*con+.5,0.),1.);B_=min(max((B_-.5)*con+.5,0.),1.)
            k=teal*(1-l)*(1-(2*l-1)**2); R=R-k*.5;G=G+k*.25;B_=B_+k
            vx=(x-w/2)/(w/2); rr=math.sqrt(vx*vx+vy*vy)-.35; rr=0. if rr<0 else (1. if rr>1 else rr); m=1-vig*rr**1.6
            gr=grain[(y+gs[0])%gh,(x+gs[1])%gw]*(1-.55*l)
            R=(R*(1-lift)+lift)*m+gr;G=(G*(1-lift)+lift)*m+gr;B_=(B_*(1-lift)+lift)*m+gr
            out[y,x,0]=int(min(max(R,0.),1.)*255+.5);out[y,x,1]=int(min(max(G,0.),1.)*255+.5);out[y,x,2]=int(min(max(B_,0.),1.)*255+.5)
    return out
_g=None
def film(a,frame=0,exp=0.,bloom=.12,hal=.05,grain=.016,vig=.28,con=1.08,sat=1.18,teal=.02,lift=0.,thr=.8):
    global _g
    if _g is None:
        r=np.random.default_rng(5).normal(0,1,(1400,2300)).astype(np.float32); r=cv2.GaussianBlur(r,(0,0),.75); _g=r/r.std()
    a=np.ascontiguousarray(a[...,:3],np.float32)
    if not np.isfinite(a.sum(dtype=np.float64)): a=np.nan_to_num(a,nan=0.,posinf=0.,neginf=0.)
    if exp: a=a*2**exp
    q=cv2.resize(a,(a.shape[1]//4,a.shape[0]//4),interpolation=cv2.INTER_AREA); br=np.minimum(np.maximum(q-thr,0),12); k=a.shape[1]/1920/4
    b1=cv2.GaussianBlur(br,(0,0),10*k); b2=cv2.GaussianBlur(br,(0,0),38*k); q2=cv2.resize(br,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); b3=cv2.resize(cv2.GaussianBlur(q2,(0,0),110*k/4),(br.shape[1],br.shape[0]),interpolation=cv2.INTER_CUBIC)
    g=bloom*1.6*(b1*.5+b2*.32+b3*.18)+cv2.GaussianBlur(br,(0,0),22*k)*np.array([hal,hal*.28,hal*.1],np.float32)
    a=a+cv2.resize(g,(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
    rs=np.random.default_rng(frame*7+3).integers(0,2000,2); return _tone(a,_g*grain*(.76 if a.shape[0]>=1000 else .38),vig,con,sat,teal,lift,(int(rs[0]),int(rs[1])))   # 粒の強さは、承認済みの冒頭にそろえる(720pは縮めた時の弱さ)
def zoomM(src,z=1.,cx=.5,cy=.5,dx=0.,dy=0.,out=(W,H)):
    """srcの中心(cx,cy)をz倍で見る。z=1で画面いっぱい"""
    h,w=src[:2]; s=out[0]/w*z; return np.array([[s,0,out[0]/2-s*w*cx+dx],[0,s,out[1]/2-s*h*cy+dy]],np.float64)
@njit(parallel=True,fastmath=True,cache=True)
def _rs(src,sc,ox,oy,oh,ow):
    h,w,c=src.shape; o=np.empty((oh,ow,c),np.float32)
    for y in prange(oh):
        qy=min(max((y+.5)*sc+oy-.5,1.),h-3.001); iy=int(qy); ay=qy-iy; wy=(-.5*ay+ay*ay-.5*ay**3,1-2.5*ay*ay+1.5*ay**3,.5*ay+2*ay*ay-1.5*ay**3,-.5*ay*ay+.5*ay**3)
        for x in range(ow):
            qx=min(max((x+.5)*sc+ox-.5,1.),w-3.001); ix=int(qx); ax=qx-ix; wx=(-.5*ax+ax*ax-.5*ax**3,1-2.5*ax*ax+1.5*ax**3,.5*ax+2*ax*ax-1.5*ax**3,-.5*ax*ax+.5*ax**3)
            for k in range(c):
                s=0.;mn=1e9;mx=-1e9
                for j in range(4):
                    for i in range(4):
                        v=src[iy-1+j,ix-1+i,k]; s+=v*wx[i]*wy[j]
                        if 0<i<3 and 0<j<3: mn=min(mn,v);mx=max(mx,v)
                o[y,x,k]=min(max(s,mn),mx)
    return o
def zoom(a,z=1.,cx=.5,cy=.5,dx=0.,dy=0.,out=(W,H)):
    """(cx,cy)を中心にz倍で見る。z=1で画面いっぱい。dx,dyは画面上のずれ"""
    a=a if a.ndim==3 else a[...,None]; h,w=a.shape[:2]; sc=w/out[0]/z; return _rs(np.ascontiguousarray(a,np.float32),sc,w*cx-(out[0]/2+dx)*sc,h*cy-(out[1]/2+dy)*sc,out[1],out[0])
def fit(a,w=W,h=H):
    """書き出しの大きさに合わせる。引き伸ばすときは、明るい灯りのまわりに黒い縁が出ないように、となりの画素の範囲に収める"""
    if a.shape[1]>w: return cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA)
    r=cv2.resize(a,(w,h),interpolation=cv2.INTER_CUBIC)
    if a.shape[1]==w: return r
    k=np.ones((3,3),np.uint8); lo,hi=(cv2.resize(m(a,k),(w,h),interpolation=cv2.INTER_LINEAR) for m in (cv2.erode,cv2.dilate)); return np.clip(r,lo,hi)
@njit(parallel=True,fastmath=True,cache=True)
def _dolly(src,dep,f,cx,cy,d,out_h,out_w,sc,yaw,pitch):
    h,w,c=src.shape; o=np.empty((out_h,out_w,c),np.float32); fo=f/sc; cxo=out_w/2+(cx-w/2)/sc; cyo=out_h/2+(cy-h/2)/sc
    ca,sa=math.cos(yaw),math.sin(yaw); cb,sb=math.cos(pitch),math.sin(pitch)
    for y in prange(out_h):
        for x in range(out_w):
            ux=(x+.5-cxo)/fo; uy=(y+.5-cyo)/fo; uz=1.
            # 向きの変化(yaw,pitch)
            vx=ca*ux+sa*uz; vz=-sa*ux+ca*uz; vy=cb*uy-sb*vz; vz=sb*uy+cb*vz; ux=vx/vz; uy=vy/vz
            qx=ux*f+cx; qy=uy*f+cy
            for _ in range(7):
                ix=min(max(int(qx),0),w-1); iy=min(max(int(qy),0),h-1); z=dep[iy,ix]
                # 新しいカメラ位置dから見た方向(ux,uy)の先、奥行きzの点を元のカメラへ
                zz=z-d[2]; X=ux*zz+d[0]; Y=uy*zz+d[1]; nx=X/z*f+cx; ny=Y/z*f+cy
                if abs(nx-qx)+abs(ny-qy)<.02: qx=nx;qy=ny;break
                qx=nx;qy=ny
            fx=min(max(qx-.5,0.),w-1.001); fy=min(max(qy-.5,0.),h-1.001); ix=int(fx);iy=int(fy);ax=fx-ix;ay=fy-iy
            # 少し締めた双三次(Catmull-Rom)
            if ix<1 or iy<1 or ix>w-3 or iy>h-3:
                for k in range(c): o[y,x,k]=(src[iy,ix,k]*(1-ax)+src[iy,min(ix+1,w-1),k]*ax)*(1-ay)+(src[min(iy+1,h-1),ix,k]*(1-ax)+src[min(iy+1,h-1),min(ix+1,w-1),k]*ax)*ay
            else:
                wx=(-.5*ax+ax*ax-.5*ax**3,1-2.5*ax*ax+1.5*ax**3,.5*ax+2*ax*ax-1.5*ax**3,-.5*ax*ax+.5*ax**3); wy=(-.5*ay+ay*ay-.5*ay**3,1-2.5*ay*ay+1.5*ay**3,.5*ay+2*ay*ay-1.5*ay**3,-.5*ay*ay+.5*ay**3)
                for k in range(c):
                    s=0.; mn=1e9; mx=-1e9
                    for j in range(4):
                        for i in range(4):
                            v=src[iy-1+j,ix-1+i,k]; s+=v*wx[i]*wy[j]
                            if 0<i<3 and 0<j<3: mn=min(mn,v); mx=max(mx,v)
                    o[y,x,k]=min(max(s,mn),mx)
    return o
# ---- 奥行きを使った視点の移動(作り直し)。元の画素を1つずつ新しい位置へ置き、手前を優先する。細い手すりや輪郭がちぎれない ----
@njit(parallel=True,fastmath=True,cache=True)
def _proj(dep,f,cx,cy,d,M,fo,cxo,cyo,X,Y,Z):
    h,w=dep.shape
    for v in prange(h):
        for u in range(w):
            z=dep[v,u]; px=(u+.5-cx)/f*z-d[0]; py=(v+.5-cy)/f*z-d[1]; pz=z-d[2]; tz=M[0,2]*px+M[1,2]*py+M[2,2]*pz
            if tz<1e-3: Z[v,u]=-1; continue
            X[v,u]=(M[0,0]*px+M[1,0]*py+M[2,0]*pz)/tz*fo+cxo; Y[v,u]=(M[0,1]*px+M[1,1]*py+M[2,1]*pz)/tz*fo+cyo; Z[v,u]=tz
@njit(parallel=True,fastmath=True,cache=True)
def _splat(dep,X,Y,Z,r,S,ZB,IB,nb):
    h,w=dep.shape; oh,ow=ZB.shape
    for b in prange(nb):
        y0=b*oh//nb; y1=(b+1)*oh//nb
        for v in range(h):
            for u in range(w):
                z=Z[v,u]
                if z<=0: continue
                yc=Y[v,u]*S
                if yc<y0-14 or yc>y1+14: continue
                xc=X[v,u]*S
                if xc<-14 or xc>ow+14: continue
                q=dep[v,u]; ex=.5*r*q/z; ey=ex; t=q*.02
                if u+1<w and abs(dep[v,u+1]-q)<t: ex=max(ex,.5*abs(X[v,u+1]-X[v,u]))
                if u>0 and abs(dep[v,u-1]-q)<t: ex=max(ex,.5*abs(X[v,u-1]-X[v,u]))
                if v+1<h and abs(dep[v+1,u]-q)<t: ey=max(ey,.5*abs(Y[v+1,u]-Y[v,u]))
                if v>0 and abs(dep[v-1,u]-q)<t: ey=max(ey,.5*abs(Y[v-1,u]-Y[v,u]))
                ex=min(ex*S+.12,12.); ey=min(ey*S+.12,12.)
                for yy in range(max(y0,int(math.ceil(yc-ey-.5))),min(y1-1,int(math.floor(yc+ey-.5)))+1):
                    for xx in range(max(0,int(math.ceil(xc-ex-.5))),min(ow-1,int(math.floor(xc+ex-.5)))+1):
                        if z<ZB[yy,xx]: ZB[yy,xx]=z; IB[yy,xx]=v*w+u
@njit(fastmath=True,cache=True)
def _hole(ZB,x,y,R):
    """あいた所は、上下左右でいちばん奥にある面から埋める。返り値: 埋める元の位置"""
    h,w=ZB.shape; bz=-1.; bx=-1; by=-1; bd=1e9
    for k in range(4):
        dx=(1,-1,0,0)[k]; dy=(0,0,1,-1)[k]
        for q in range(1,R):
            xx=x+dx*q; yy=y+dy*q
            if xx<0 or yy<0 or xx>=w or yy>=h: break
            z=ZB[yy,xx]
            if z<1e8:
                if z>bz*1.05 or (z>bz*.95 and q<bd): bz=z;bx=xx;by=yy;bd=q
                break
    return bx,by
@njit(parallel=True,fastmath=True,cache=True)
def _res(src,dep,X,Y,Z,r,S,ZB,IB,oh,ow):
    h,w,c=src.shape; o=np.zeros((oh,ow,c),np.float32); n=S*S; R=S*ow//8
    for y in prange(oh):
        su=np.empty(n);sv=np.empty(n);sz=np.empty(n)
        for x in range(ow):
            m=0; same=True
            for j in range(S):
                for i in range(S):
                    xx=x*S+i; yy=y*S+j; k=IB[yy,xx]; mi=1.; ax=(xx+.5)/S; ay=(yy+.5)/S
                    if k<0:
                        bx,by=_hole(ZB,xx,yy,R); same=False
                        if bx<0: continue
                        k=IB[by,bx]; mi=-1.
                    v=k//w; u=k-v*w; z=Z[v,u]; q=dep[v,u]; sc=r*q/z; gx=ax-X[v,u]; gy=ay-Y[v,u]
                    if mi<0: du=-gx/sc; dv=-gy/sc
                    else:
                        # 斜めに見た面でも縞が出ないよう、隣の画素との並び方から元の位置を求める
                        t=q*.02; a1=sc;b1=0.;a2=0.;b2=sc; ua=u-1 if u>0 and abs(dep[v,u-1]-q)<t else u; ub=u+1 if u+1<w and abs(dep[v,u+1]-q)<t else u; va=v-1 if v>0 and abs(dep[v-1,u]-q)<t else v; vb=v+1 if v+1<h and abs(dep[v+1,u]-q)<t else v
                        if ub>ua: a1=(X[v,ub]-X[v,ua])/(ub-ua); a2=(Y[v,ub]-Y[v,ua])/(ub-ua)
                        if vb>va: b1=(X[vb,u]-X[va,u])/(vb-va); b2=(Y[vb,u]-Y[va,u])/(vb-va)
                        D=a1*b2-a2*b1
                        if D>.05*sc*sc: du=(gx*b2-gy*b1)/D; dv=(gy*a1-gx*a2)/D
                        else: du=gx/sc; dv=gy/sc
                        du=min(max(du,-1.2),1.2); dv=min(max(dv,-1.2),1.2)
                    su[m]=u+.5+du; sv[m]=v+.5+dv; sz[m]=z; m+=1
            if m==0: continue
            if same:
                for i in range(1,m):
                    if abs(sz[i]-sz[0])>sz[0]*.02: same=False
            if same:
                a=0.;b=0.
                for i in range(m): a+=su[i];b+=sv[i]
                fx=min(max(a/m-.5,0.),w-1.001); fy=min(max(b/m-.5,0.),h-1.001); ix=int(fx);iy=int(fy);ax=fx-ix;ay=fy-iy
                if ix>=1 and iy>=1 and ix<=w-3 and iy<=h-3:
                    wx=(-.5*ax+ax*ax-.5*ax**3,1-2.5*ax*ax+1.5*ax**3,.5*ax+2*ax*ax-1.5*ax**3,-.5*ax*ax+.5*ax**3); wy=(-.5*ay+ay*ay-.5*ay**3,1-2.5*ay*ay+1.5*ay**3,.5*ay+2*ay*ay-1.5*ay**3,-.5*ay*ay+.5*ay**3)
                    for k in range(c):
                        s=0.; mn=1e9; mx=-1e9
                        for j in range(4):
                            for i in range(4):
                                v_=src[iy-1+j,ix-1+i,k]; s+=v_*wx[i]*wy[j]
                                if 0<i<3 and 0<j<3: mn=min(mn,v_); mx=max(mx,v_)
                        o[y,x,k]=min(max(s,mn),mx)
                    continue
            for i in range(m):
                fx=min(max(su[i]-.5,0.),w-1.001); fy=min(max(sv[i]-.5,0.),h-1.001); ix=int(fx);iy=int(fy);ax=fx-ix;ay=fy-iy; jx=min(ix+1,w-1);jy=min(iy+1,h-1)
                for k in range(c): o[y,x,k]+=((src[iy,ix,k]*(1-ax)+src[iy,jx,k]*ax)*(1-ay)+(src[jy,ix,k]*(1-ax)+src[jy,jx,k]*ax)*ay)/m
    return o
def dolly(src,dep,lens,d=(0,0,0),yaw=0.,pitch=0.,crop=1.,shift=(0,0),sw=36.,out=(W,H),S=2):
    """奥行きを使ってカメラを実際に動かす。d=(右,下,前)m。crop>1で少し寄る"""
    s=np.ascontiguousarray(src if src.ndim==3 else src[...,None],np.float32); dep=np.ascontiguousarray(dep,np.float32); h,w=dep.shape; f=lens/sw*w; cx=w/2-shift[0]*w; cy=h/2+shift[1]*w; sc=w/out[0]/crop; fo=f/sc; ow,oh=out
    ca,sa,cb,sb=math.cos(yaw),math.sin(yaw),math.cos(pitch),math.sin(pitch); Ry=np.array([[ca,0,sa],[0,1,0],[-sa,0,ca]]); Rx=np.array([[1,0,0],[0,cb,-sb],[0,sb,cb]]); M=Rx@Ry   # 新しいカメラの向き→元のカメラの向き
    X=np.empty((h,w),np.float32);Y=np.empty((h,w),np.float32);Z=np.empty((h,w),np.float32); _proj(dep,f,cx,cy,np.array(d,np.float64),M,fo,ow/2+(cx-w/2)/sc,oh/2+(cy-h/2)/sc,X,Y,Z)
    ZB=np.full((oh*S,ow*S),1e9,np.float32); IB=np.full((oh*S,ow*S),-1,np.int32); _splat(dep,X,Y,Z,fo/f,S,ZB,IB,max(1,nb.get_num_threads())); return _res(s,dep,X,Y,Z,fo/f,S,ZB,IB,oh,ow)
def dolly_old(src,dep,lens,d=(0,0,0),yaw=0.,pitch=0.,crop=1.,shift=(0,0),sw=36.,out=(W,H)):
    """奥行きを使ってカメラを実際に動かす(前の版)。d=(右,下,前)m。crop>1で少し寄る"""
    h,w=src.shape[:2]; f=lens/sw*w; cx=w/2-shift[0]*w; cy=h/2+shift[1]*w; sc=w/out[0]/crop
    s=src if src.ndim==3 else src[...,None]; return _dolly(np.ascontiguousarray(s,np.float32),np.ascontiguousarray(dep,np.float32),f,cx,cy,np.array(d,np.float64),out[1],out[0],sc,yaw,pitch)
def openz(z,al,cam,p0,n,near=1):
    """窓の開いた所へ、窓の面の奥行きを入れる。手前の物の縁は少し太らせる"""
    h,w=z.shape; f=cam.f*w; x=(np.arange(w)+.5-w/2+cam.shift[0]*w)/f; y=-(np.arange(h)+.5-h/2-cam.shift[1]*w)/f; X,Y=np.meshgrid(x,y); D=np.stack([X,Y,-np.ones_like(X)],-1)@cam.R.T; n=np.asarray(n,np.float64); d=((np.asarray(p0)-cam.p)@n)/np.where(np.abs(D@n)<1e-6,1e-6,D@n); zz=np.where((al<.5)|(z>1e5),np.where(d>0,d,400),z); zz=np.minimum(zz,400).astype(np.float32)
    return cv2.erode(zz,np.ones((2*near+1,2*near+1),np.uint8)) if near else zz
def over(fg,bg): return fg[...,:3]+bg*(1-fg[...,3:4])
def ease(x): x=min(max(x,0),1); return x*x*(3-2*x)
def ss(a,b,x): return ease((x-a)/(b-a))
def lerp(a,b,x): return a+(b-a)*x
@njit(fastmath=True,cache=True)
def _h(i,j,s):
    n=(i*374761393+j*668265263+s*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffffff)/16777215.
@njit(fastmath=True,cache=True)
def vn(x,y,s):
    i=math.floor(x);j=math.floor(y);u=x-i;v=y-j;u=u*u*u*(u*(u*6-15)+10);v=v*v*v*(v*(v*6-15)+10);i=int(i);j=int(j)
    return (_h(i,j,s)*(1-u)+_h(i+1,j,s)*u)*(1-v)+(_h(i,j+1,s)*(1-u)+_h(i+1,j+1,s)*u)*v
@njit(fastmath=True,cache=True)
def fbm(x,y,s,o):
    a=.5;r=0.;n=0.
    for k in range(o): r+=a*vn(x,y,s+k);n+=a;x*=2.03;y*=2.03;a*=.5
    return r/n
class Enc:
    def __init__(s,path,w=W,h=H,crf=16,preset='medium'):
        s.p=subprocess.Popen([os.environ.get('FFMPEG','ffmpeg'),'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(FPS),'-i','-','-c:v','libx264','-preset',preset,'-crf',str(crf),'-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-movflags','+faststart',path],stdin=subprocess.PIPE)
    def add(s,f): s.p.stdin.write(np.ascontiguousarray(f).tobytes())
    def close(s): s.p.stdin.close(); s.p.wait()
SH={}
def shot(name,dur):
    def d(f): SH[name]=(f,dur); return f
    return d
def main():
    m=sys.argv[1]; from PIL import Image
    if m=='still':
        for q in sys.argv[2:]:
            n,ts=q.split(':'); f,dur=SH[n]; f=f()
            for t in ts.split(','):
                t0=time.time(); im=f(float(t),int(float(t)*24)); Image.fromarray(im).save(f'{B}still/{n}_{t}.jpg',quality=93); print('STILL',n,t,round(time.time()-t0,2),'s',flush=True)
    elif m=='clip':
        for n in sys.argv[2:]:
            f,dur=SH[n]; f=f(); N=round(dur*FPS); t0=time.time(); e=Enc(f'{B}{CD}/{n}.mp4')
            for i in range(N): e.add(f(i/FPS,i))
            e.close(); print('CLIP',n,N,'frames',round(time.time()-t0,1),'s',flush=True)
