from water import *
from c_mix import stk,flick,shake
"""ゴンドラの窓、らせんの灯り、管の中、曇ったガラス、皿の魚、渡されるコップ、網の魚、窓の縁、引き上げた球"""
PIT=400.;RAD=300.;TR=16.
def helix_pts(seed=3,step=7.):
    """らせんの管につく灯り。位置、外向き、色、大きさ"""
    r=np.random.default_rng(seed); L=2*math.pi*RAD; k=math.hypot(L,PIT); n=int(7.5*k/step); s=np.arange(n)*step; ph=s/k*2*math.pi; P=[];N=[];C=[];Z=[]
    c=np.stack([RAD*np.cos(ph),RAD*np.sin(ph),-PIT*ph/(2*math.pi)],-1); ou=np.stack([np.cos(ph),np.sin(ph),0*ph],-1); up=np.array([0,0,1.])
    for th in(150,166,182,198,214): 
        q=math.radians(th); d=ou*math.cos(q)+up*math.sin(q); m=r.random(n)<.62; P.append((c+d*TR)[m]);N.append(d[m]);C.append(np.tile(srgb('#FFC27A')[None],(m.sum(),1))*r.uniform(.35,1,(m.sum(),1)));Z.append(np.full(m.sum(),.9))
    st=np.arange(0,n,9)
    for th in range(0,360,18): q=math.radians(th); d=ou*math.cos(q)+up*math.sin(q); P.append((c+d*(TR+.6))[st]);N.append(d[st]);C.append(np.tile(srgb('#8FE0FF')[None],(len(st),1))*.55);Z.append(np.full(len(st),.7))
    return tuple(np.concatenate(a).astype(np.float64) for a in(P,N,C,Z))
@njit(fastmath=True,cache=True)
def _pts(im,x,y,z,fac,C,rad,ext,gain,near):
    h,w,_=im.shape
    for i in range(len(x)):
        if z[i]<near or fac[i]<=0: continue
        R=max(.62,rad[i]); e=gain*math.exp(-z[i]/ext)*min(1.,fac[i]*2.5)*min(1.,(rad[i]/.62)**2) if rad[i]<.62 else gain*math.exp(-z[i]/ext)*min(1.,fac[i]*2.5)
        if e<1e-4: continue
        x0=max(int(x[i]-2.6*R),0);x1=min(int(x[i]+2.6*R)+2,w);y0=max(int(y[i]-2.6*R),0);y1=min(int(y[i]+2.6*R)+2,h)
        for yy in range(y0,y1):
            for xx in range(x0,x1):
                d=((xx+.5-x[i])**2+(yy+.5-y[i])**2)/(R*R)
                if d<6: g=e*math.exp(-d); im[yy,xx,0]+=g*C[i,0];im[yy,xx,1]+=g*C[i,1];im[yy,xx,2]+=g*C[i,2]
HP=None
def helix_img(cam,w=W,h=H,crop=1.,gain=1.,ext=420.,near=6.,on=None):
    global HP
    if HP is None: HP=helix_pts()
    P,N,C,Z=HP; q,z=cam.proj(P,w,h,crop); f=((cam.p-P)*N).sum(-1)/np.maximum(np.linalg.norm(cam.p-P,axis=1),1); im=np.zeros((h,w,3),np.float32); _pts(im,q[:,0],q[:,1],z,f if on is None else f*on,C,Z*cam.f*w*crop/np.maximum(z,1)*.5,ext,gain,near); return im
def lookcam(p,t,lens=27,roll=0.):
    p=np.array(p,float);t=np.array(t,float); z=p-t; z/=np.linalg.norm(z); x=np.cross([0,0,1.],z); x/=np.linalg.norm(x); y=np.cross(z,x); c,s=math.cos(roll),math.sin(roll); M=np.eye(4); M[:3,0]=x*c+y*s;M[:3,1]=-x*s+y*c;M[:3,2]=z;M[:3,3]=p; return Cam(m=M,lens=lens)
def gondola(tag,refl=True):
    a=rd(tag+'_strip');b=rd(tag+'_sea'); return stk(a[...,:3],b[...,:3],a[...,3:4],rd(tag+'_refl')[...,:3] if refl else np.zeros_like(a[...,:3]))
SN=dict(v=(.06,.02,.42))
@shot('4-1',10.62)
def s41():
    st=stk(gondola('gA3'),rd('gA3_key')[...,:3]);cam=Cam('gA3'); D=Dust(1500,((-5,5),(.6,9),(-3,6)),4,v=(.05,.02,.62),size=(.0012,.0045))
    def f(t,i):
        k=ss(.2,8.2,t); lv=(1-k)**2.1; z=1.02+.06*ease(t/10.62); x=zoom(st,z,.5,.5); al=x[...,6:7]; c=srgb('#2A95C8')*(1-k)+srgb('#0A3C78')*k; g=np.linspace(1.55,.45,H)[:,None,None]; bg=(c*g*(lv*1.05+.0004)).astype(np.float32)*np.ones((H,W,1),np.float32)
        wb=water(cam,t,crop=z,bot='#02192E',low='#07466F',mid='#1280B4',top='#4FC0E6',ray=.35*(1-k)**2,rs=8); bg=bg*.35+wb*lv*.75
        bg=bg+D.draw(cam,t,crop=z,near=.5,foc=2.2,ap=.006,maxr=9)[...,None]*srgb('#BFE9F6')*(.10+.55*lv)
        rf=(x[...,7:10]*.09+x[...,10:13]*.42*ss(4.5,8.8,t))*(1-lv*.75); im=x[...,:3]*(.62+.38*k)*flick(t,0,.012)+x[...,3:6]*lv*1.15+(bg+rf)*(1-al)
        return film(im,i,exp=.42+.10*k,bloom=.15)
    return f
@shot('4-2b',2.75)
def s42():
    """窓の外で、らせんの曲がりがゆっくり流れる"""
    from c_spiral import sp,draw,tube_mesh,haze,snow
    st=gondola('gB');cam=Cam('gB'); M=tube_mesh('g42',b0=60,b1=150,seg=8,ar=48); D=Dust(900,((-30,30),(-30,30),(-30,30)),3,v=(.1,.1,.5),size=(.01,.03)); SG_=(1/380,1/430,1/445)
    def out(t): a=80*2*math.pi/sp.NB+.028*t; c,o,u,_=sp.hx(a); p=c+(o*math.cos(2.45)+u*math.sin(2.45))*(sp.TR+27); g,o2,_,_=sp.hx(a+.74); return lookcam(p,g-o2*WN[0]+np.array([0,0,WN[1]]),23,.03)
    def f(t,i):
        z=1.02+.015*t/2.75; x=zoom(st,z,.5,.5); al=x[...,6:7]; q=out(t); bg=water(q,t,bot='#00040A',low='#020E1E',mid='#062A48',top='#0A3A5C',ray=0,turb=.05)*.6; im,_=draw(M,lambda u:out(t+u*.5/24),8,g0=srgb('#1F6CA6')*.30,g1=2.1,sig=SG_,wat=bg*.6,near=1.); bg=haze(im[...,:3]+bg*(1-im[...,3:4]),.27)*1.06; C2=Cam(m=q.M.copy(),lens=q.lens); C2.p=q.p-out(1.4).p; bg=bg+snow(D,C2,t,.10)
        im=x[...,:3]*flick(t,1,.012)+x[...,3:6]*.035+(bg+x[...,7:10]*.05)*(1-al); return film(im,i,exp=.4,bloom=.2)
    return f
WN=(-62.,-16.)
@shot('5-1a',4.33)
def s51():
    st=gondola('gA');cam=Cam('gA'); D=Dust(5200,((-9,9),(.45,15),(-6,9)),14,v=(.10,.03,.55),size=(.0016,.0075))
    def f(t,i):
        z=1.02+.05*ease(t/4.33); x=zoom(st,z,.52,.5); al=x[...,6:7]; P=D.b[:,0]; lit=lambda P:np.exp(-np.maximum(P[:,1]-.4,0)/3.2)*1.25; bg=D.draw(cam,t,crop=z,near=.5,foc=4.6,ap=.012,maxr=13,lit=lit)[...,None]*srgb('#DDF3FA')*1.5+srgb('#020A14')*.35
        im=x[...,:3]*.95*flick(t,2,.012)+x[...,3:6]*.012+(bg+x[...,7:10]*.045)*(1-al); return film(im,i,exp=.42,bloom=.15)
    return f
@shot('5-4',7.33)
def s54():
    a=rd('s54_key')[...,:3];b=rd('s54_fill')[...,:3];cam=Cam('s54');z=cv2.erode(np.minimum(rd('s54_key','Depth'),9),np.ones((3,3),np.uint8)); st=stk(a,b); ga=rd('s54_gkey');gb=rd('s54_gfill')[...,:3]; gz=np.full(z.shape,2.35,np.float32); gs=stk(ga[...,:3],gb,ga[...,3:4]); g=gondola('gC'); D=Dust(500,((-3,3),(.3,3.4),(0,3)),4,v=(.03,.01,.05),size=(.0010,.003)); gc=Cam('gC')
    from PIL import Image
    def pos(t): u=min(1,t/3.5); return 3.4*(1-u)**3
    def f(t,i):
        acc=0; v=abs(pos(t)-pos(t+.021)); n=1 if v<.004 else 5
        for s in range(n):
            tt=t+s/n*.021; p=pos(tt); vib=.0016*math.sin(tt*31)*(1-ss(2.5,3.6,tt)); acc=acc+dolly(st,z,cam.lens,(-p,vib,.12*ease(t/7.33)),shift=cam.shift,crop=2.0)/n
        im=acc[...,:3]*1.15*flick(t,1,.015)+acc[...,3:6]*.9; ac=0
        for s in range(n): tt=t+s/n*.021; ac=ac+dolly(gs,gz,cam.lens,(-pos(tt),.0016*math.sin(tt*31)*(1-ss(2.5,3.6,tt)),.12*ease(t/7.33)),shift=cam.shift,crop=2.0)/n
        im=ac[...,:3]*1.15*flick(t,1,.015)+ac[...,3:6]*.9+im*(1-ac[...,6:7])
        # 針: 251気圧。水圧で細かく震える
        if n<=5:
            C=Cam(m=cam.M.copy(),lens=cam.lens,shift=cam.shift); C.f=cam.f*2; C=C.move((0,0,0)); C.f=cam.f*2; d=(-pos(t),0,.12*ease(t/7.33)); C.p=cam.p+cam.R@np.array([d[0],-d[1],-d[2]]); val=251+1.6*math.sin(t*23)+1.1*math.sin(t*37+1)+6*math.exp(-max(0,t-1.5)*1.2)*math.sin(t*9); ang=math.radians(-135+270*val/400); g0=np.array([0,-.458,2.02]); R=.27; s_,c_=math.sin(ang),math.cos(ang); nn=np.array([c_,0,-s_]); u=np.array([s_,0,c_]); tri=np.array([g0-u*R*.2+nn*R*.032,g0+u*R*.78,g0-u*R*.2-nn*R*.032]); q,zz=C.proj(tri,W,H,1.); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(q*16).astype(np.int32)],255,cv2.LINE_AA,4); cc,_=C.proj(g0[None],W,H,1.); cv2.circle(m,(int(cc[0,0]*16),int(cc[0,1]*16)),int(R*.065*C.f*W/2.35*16),255,-1,cv2.LINE_AA,4); m=m.astype(np.float32)[...,None]/255; sh=cv2.GaussianBlur(np.roll(np.roll(m,5,0),4,1),(0,0),3); sh=sh[...,None] if sh.ndim==2 else sh; im=im*(1-.45*sh)*(1-m)+m*np.array([.012,.012,.014],np.float32)
        x=zoom(g,1.10,.5,.5); al=x[...,6:7]; im=x[...,:3]*.8+x[...,3:6]*.05+(im+x[...,7:10]*.02+D.draw(gc,t,near=.4)[...,None]*.02)*(1-al)
        return film(im,i,exp=.45,bloom=.16)
    return f
@shot('5-7',7.21)
def s57():
    a=rd('s57t_fg')[...,:3];b=rd('s57t_bg')[...,:3];al=rd('s57t_al')[...,3:4]; al=cv2.GaussianBlur(al,(0,0),.8)[...,None]; st=stk(a,al); pad=.30
    def f(t,i):
        e=1-(1-min(1,max(0,(t-1.35)/1.9)))**3; sx,sy=shake(t,1.,3); z=1.05+.03*ease(t/7.21); dx=(1-e)*W*.86+sx*1.6; dy=(1-e)*90+sy*2.2-2.5*math.sin(t*1.4); bg=zoom(b,z,.5,.5); x=zoom(np.pad(st,((0,0),(0,0),(0,0))),z,.5,.5,dx,dy); m=np.ones((H,W,1),np.float32); 
        if dx>0: m[:,:int(dx)+2]=0
        al_=x[...,3:4]*m; bl=(1-e)*7
        im=bg*(1-al_)+x[...,:3]*al_; im=im*flick(t,2,.014); return film(im,i,exp=.95,bloom=.17)
    return f
@shot('5-2b',4.58)
def s52b():
    a=rd('s52b_lamp')[...,:3];b=rd('s52b_sea')[...,:3]; st=stk(a,b); q=np.random.default_rng(3).random((8,)); 
    @njit(parallel=True,fastmath=True)
    def steam(t,h,w):
        o=np.empty((h,w),np.float32)
        for y in prange(h):
            for x in range(w): u=x/w*3.2;v=y/h*1.8; n=fbm(u*1.6+.35*math.sin(v*3+t*.7),v*1.2+t*.55,5,4); m=math.exp(-((u-1.35)/.75)**2)*max(0.,min(1.,(1.15-v)*1.4)); o[y,x]=max(0.,n-.50)*m*2.
        return o
    def f(t,i):
        z=1.03+.05*ease(t/4.58); x=zoom(st,z,.47,.5); im=x[...,:3]*1.05*flick(t,4,.02)+x[...,3:6]*1.2; s=cv2.resize(steam(t,135,240),(W,H),interpolation=cv2.INTER_CUBIC); im=im+cv2.GaussianBlur(s,(0,0),7)[...,None]*srgb('#FFE0BA')*.16; return film(im,i,exp=.55,bloom=.17,vig=.42)
    return f
@shot('6-11b',7.62)
def s611():
    a=rd('s611')[...,:3];cam=Cam('s611');z=np.minimum(rd('s611','Depth'),9); z=cv2.GaussianBlur(cv2.erode(z,np.ones((5,5),np.uint8)),(0,0),1.5)
    def f(t,i):
        e=ease(t/7.62); d=(.10*e,.05*e,.46*e); sx,sy=shake(t*.6,.004,5); x=dolly(a,z,cam.lens,d,pitch=sy,yaw=sx*.4,shift=cam.shift); L=1+.05*math.sin(t*.8)*math.sin(t*.31+1); return film(x*L,i,exp=.35,bloom=.10,teal=.01)
    return f
@shot('3-3b',5.21)
def s33():
    from c_window import NW
    a=rd('s33_in');cam=Cam('s33');z=openz(rd('s33_in','Depth'),a[...,3],cam,(0,0,-1.35),NW);m=rd('s33_man');zm=np.full(z.shape,39.,np.float32); A=School(380,lambda t:np.array([-30+t*3.2,36,17+2*math.sin(t*.3)]),(15,8,5),(.9,1.5),31); hz=1-np.exp(-np.minimum(z,95)/170)[...,None]; TL=math.radians(22); U=np.array([1,0,0]);WV=np.array([0,-math.sin(TL),math.cos(TL)]);NV=np.array([0,math.cos(TL),math.sin(TL)]); pt=lambda u,v:U*u+WV*v-NV*1.9+np.array([0,0,-1.35])
    def f(t,i):
        d=(0,0,3.2*ease(t/5.21)); c=cam.move(d); bg=water(c,t,ray=.34,rs=14,top='#4FC0E6',mid='#0B62A0',low='#042C58',bot='#010A1C'); n=draw_school(c,A,t)[...,None]*.8; bg=bg*(1-n)+n*srgb('#052C4C'); x=dolly(stk(a,hz),z,cam.lens,d,shift=cam.shift); al=x[...,3:4]; im=x[...,:3]*1.2+al*x[...,4:5]*srgb('#0E5E92')*.5+bg*(1-al); p=dolly(m,zm,cam.lens,d,shift=cam.shift); im=p[...,:3]+im*(1-p[...,3:4])
        # 三角の窓(一辺50m)と、39.6m×8.3mの枠
        ln=np.zeros((H,W),np.float32)
        def path(P,p,w=3,v=1.):
            P=np.array(P); s=np.linalg.norm(np.diff(P,axis=0),axis=1); L=s.sum()*p; u,zz=c.proj(P); o=[u[0]]
            for j in range(len(s)):
                if L<=0: break
                k=min(1,L/s[j]); o.append(u[j]+(u[j+1]-u[j])*k); L-=s[j]
            q=np.zeros((H,W),np.uint8); cv2.polylines(q,[np.round(np.array(o)*16).astype(np.int32)],False,255,w,cv2.LINE_AA,4); np.maximum(ln,q.astype(np.float32)/255*v,out=ln)
        HH=50*math.sqrt(3)/2; path([pt(-25,0),pt(25,0),pt(0,HH),pt(-25,0)],ss(.05,1.0,t),2,.42); w2=39.6/2; path([pt(-w2,0),pt(w2,0),pt(w2,8.3),pt(-w2,8.3),pt(-w2,0)],ss(.55,1.75,t),4,1.)
        k=ss(1.5,2.3,t); q=np.zeros((H,W),np.uint8); u,_=c.proj(np.array([pt(-w2,0),pt(w2,0),pt(w2,8.3),pt(-w2,8.3)])); cv2.fillPoly(q,[np.round(u*16).astype(np.int32)],255,cv2.LINE_AA,4); im=im*(1-q[...,None].astype(np.float32)/255*.30*k)+q[...,None].astype(np.float32)/255*srgb('#F8BA55')*.10*k
        im=im+ln[...,None]*(srgb('#FFE2B0')*2.4+cv2.GaussianBlur(ln,(0,0),6)[...,None]*0); return film(im,i,exp=.22,bloom=.16)
    return f
if __name__=='__main__': main()
