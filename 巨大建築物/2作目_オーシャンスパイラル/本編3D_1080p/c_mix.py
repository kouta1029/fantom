from water import *
"""静止画の層に、光・粒・揺れを足して動かすカット"""
def L_(n,*ch): return [rd(n,c) for c in ch] if ch else rd(n)
def dust_lit(c,t,D,col,gain=1.,**k): return D.draw(c,t,gain=gain,**k)[...,None]*srgb(col)
def flick(t,s=0.,a=.03): return 1+a*(math.sin(t*2.1+s)*.5+math.sin(t*5.3+s*2)*.3+math.sin(t*11.7+s*3)*.2)
def shake(t,a=1.,s=0.): return a*(math.sin(t*1.1+s)*.6+math.sin(t*2.7+s*1.7)*.3+math.sin(t*4.9+s)*.1),a*(math.cos(t*.9+s)*.6+math.sin(t*2.3+s*1.3)*.3+math.cos(t*5.3+s)*.1)
def vdep(z,mx,k=5,b=1.6):
    """霧のある場面の奥行き。霧に当たった画素は値が飛ぶので、近くの最小で埋めてならす"""
    return cv2.GaussianBlur(cv2.erode(np.minimum(z,mx),np.ones((k,k),np.uint8)),(0,0),b)
def stk(*a): return np.concatenate([x if x.ndim==3 else x[...,None] for x in a],-1)
# ---- 部屋 ----
@shot('1-5b',4.25)
def s15():
    a=rd('s15_sea');b=rd('s15_lamp');h=rd('s15_hall');cam=Cam('s15');z=openz(rd('s15_sea','Depth'),a[...,3],cam,(0,2.6,0),(0,1,0)); st=stk(a,b[...,:3],h[...,:3]); r=np.random.default_rng(4); bok=[(r.uniform(-16,16),r.uniform(26,70),r.uniform(-14,-1.5),r.uniform(.35,1)) for _ in range(150)]
    # 扉の絵: 木目と部屋番号と取っ手
    yy,xx=np.mgrid[0:1100,0:500].astype(np.float32); g=np.array([[fbm(x*.035,y*.0016,5,4) for x in range(0,500,2)] for y in range(0,1100,4)],np.float32); g=cv2.resize(g,(500,1100)); door=(.055+.10*np.clip((g-.3)*2,0,1))[...,None]*srgb('#C98A54')*3.2; door[:, :6]*=.3; door[:,-6:]*=.3
    from PIL import Image,ImageDraw,ImageFont
    im=Image.new('L',(500,1100),0); d=ImageDraw.Draw(im); 
    try: d.text((205,262),'1204',font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',38),fill=255)
    except Exception: pass
    p=np.asarray(im,np.float32)/255; door=door*(1-p[...,None])+p[...,None]*np.array([.62,.52,.36],np.float32)*1.1; cv2.rectangle(door,(432,560),(468,574),(.75,.62,.42),-1,cv2.LINE_AA); cv2.circle(door,(452,540),11,(.6,.5,.35),-1,cv2.LINE_AA); door=door.astype(np.float32)
    def f(t,i):
        e=t/4.25; q=ease(min(1,max(0,(t-.25)/1.75)))**.9; ang=math.radians(2+86*q); d=(-.12*ss(.7,4.6,t),-.01*e,1.12*ss(.75,4.9,t)); c=cam.move(d); x=dolly(st,z,cam.lens,d,shift=cam.shift); al=x[...,3:4]; bg=water(c,t,bot='#01060F',low='#04234A',mid='#0C4C80',top='#2C8EC2',ray=.12,rs=11)*1.15; bk_=np.zeros((H//2,W//2),np.float32)
        P=np.array([(a_,b_,c_+1.2) for a_,b_,c_,_ in bok]); u,zz=c.proj(P,W//2,H//2); 
        for (px,py),bb,j in zip(u,[q_[3] for q_ in bok],range(len(bok))): 
            if 0<px<W//2 and 0<py<H//2: cv2.circle(bk_,(int(px*8),int(py*8)),int(5.5*8),float(bb*(.8+.2*math.sin(t*1.3+j))),-1,cv2.LINE_AA,3)
        bg=bg+cv2.resize(cv2.GaussianBlur(bk_,(0,0),1.1),(W,H))[...,None]*srgb('#FFB766')*.55
        k=ss(.3,1.8,t); im=x[...,:3]*1.9+x[...,4:7]*1.15+x[...,7:10]*3.0*k+bg*(1-al)
        # 扉: 左の蝶番、内(奥)へ開く
        hx,y0,w=-.30,-4.12,1.30; P=lambda s,z_:(hx+w*s*math.cos(ang),y0+w*s*math.sin(ang),z_); q3=np.array([P(0,2.12),P(1,2.12),P(1,-.02),P(0,-.02)]); c2=Cam(m=cam.M.copy(),lens=cam.lens); c2=c2.move(d); u,zz=c2.proj(q3); M=cv2.getPerspectiveTransform(np.float32([[0,0],[500,0],[500,1100],[0,1100]]),np.float32(u)); im2=cv2.warpPerspective(door,M,(W,H),flags=cv2.INTER_LINEAR); ma=cv2.warpPerspective(np.ones((1100,500),np.float32),M,(W,H),flags=cv2.INTER_LINEAR)[...,None]
        lit=.72*max(.05,math.cos(ang))**.7*(1-.35*k); im2=im2*lit+ma*srgb('#1C5E8C')*.05*q; im=im2+im*(1-ma)
        # 戸口の枠(手前の暗がり)
        q4=np.array([(hx,y0,2.12),(hx+w+.02,y0,2.12),(hx+w+.02,y0,-.05),(hx,y0,-.05)]); u4,_=c2.proj(q4); mk=np.zeros((H,W),np.uint8); cv2.fillPoly(mk,[np.round(u4*16).astype(np.int32)],255,cv2.LINE_AA,4); mk=cv2.GaussianBlur(mk,(0,0),3).astype(np.float32)[...,None]/255; im=im*mk+(1-mk)*srgb('#7A6248')*.055*(1-.5*k)
        return film(im,i,exp=.55,bloom=.15)
    return f
@shot('2-11',11.38)
def s211():
    a=rd('s211_lamp');b=rd('s211_sea'); cam=Cam('s211'); al=np.maximum(a[...,3:4],b[...,3:4]); st=stk(a[...,:3],b[...,:3],al)
    def f(t,i):
        x=zoom(st,1.03+.055*ease(t/11.38),.52,.50); off=ss(8.95,9.25,t); k=(1-off)+off*.25*math.exp(-(t-8.95)*7) if t>8.95 else 1; bg=cv2.GaussianBlur(water(cam,t,bot='#01060F',low='#04234A',mid='#0C4C80',top='#2C8EC2',ray=.1,rs=6),(0,0),9)
        im=x[...,:3]*1.15*k*flick(t,0,.012)+x[...,3:6]*(1.35+.55*off)+bg*(1-x[...,6:7])*.9
        return film(im,i,exp=.45+.35*off,bloom=.15)
    return f
@shot('3-5b',4.67)
def s35b():
    """手が下から伸びてきて、窓に触れる。触れたところだけ、息でくもったようにうっすら白くなる。手は逆光でほとんど影"""
    a=rd('s35c_day');b=rd('s35c_room');cam=Cam('s35b'); al0=a[...,3:4]; st=stk(a[...,:3]*.66+b[...,:3]*.62,al0); A=School(120,lambda t:np.array([-10.5+t*3.4,10.5,1.6+.5*math.sin(t*.7)]),(5.5,2.4,1.5),(.5,.85),21); D=Dust(500,((-6,6),(3.2,14),(-3,5)),3,size=(.006,.016))
    F=fit(al0).reshape(H,W); w1=cv2.GaussianBlur(F,(0,0),7*H/720); w2=cv2.GaussianBlur(F,(0,0),26*H/720); halo=(np.clip(w1*.75+w2*.75,0,1)*np.clip((.86-(np.arange(H)[:,None]+.5)/H)/.30,0,1)).astype(np.float32)[...,None]; TC=1.02
    def f(t,i):
        z=1.0+.05*ease(t/4.67); an=lambda q:(.60+(.5-.60)/q,.45+(.5-.45)/q); k=1-ss(-.10,TC,t); k=k*k; q=z*(1+.15*k); x=zoom(st,q,*an(q),dx=.012*W*k,dy=.30*H*k)
        if k>.004: r=9*k*H/720; x=cv2.GaussianBlur(x,(0,0),r)
        al=x[...,3:4]; bg=water(cam,t,crop=z,ray=.46,rs=7,top='#6FD6F2',mid='#1682BE',low='#073B72',bot='#010D22'); sh=cv2.GaussianBlur(draw_school(cam,A,t,crop=z),(0,0),5.0*H/720)[...,None]*.85; bg=bg*(1-sh)+sh*srgb('#04304F'); bg=bg+cv2.GaussianBlur(D.draw(cam,t,crop=z,gain=1.2),(0,0),4*H/720)[...,None]*srgb('#A8E8F6')*.8
        g=.17*ss(TC-.05,TC+1.5,t); h_=zoom(halo,z,*an(z))[...,:1]; bg=bg*(1-.30*g*h_)+srgb('#BFE6F2')*(.24*g*h_)
        L=1+.09*math.sin(t*.9+1); im=x[...,:3]*L+bg*(1-al)
        return film(im,i,exp=.20,bloom=.17,con=1.10)
    return f
# ---- 海底 ----
SNOW=dict(v=(.03,.015,-.035))
@shot('6-3',6.5)
def s63():
    a=rd('s63_head');b=rd('s63_side');w=rd('s63_win');cam=Cam('s63');z=np.minimum(rd('s63_head','Depth'),260); z=cv2.erode(z,np.ones((5,5),np.uint8)); st=stk(a[...,:3],b[...,:3],w[...,:3]); D=Dust(2600,((-45,60),(-51,-6),(-1,30)),6,size=(.010,.035),**SNOW)
    def f(t,i):
        d=(1.7*t/6.5,-.35*t/6.5,.5*t/6.5); c=cam.move(d); x=dolly(st,z,cam.lens,d,shift=cam.shift); k1=ss(.2,2.0,t); k2=ss(2.0,4.2,t); im=x[...,:3]*(.12+.88*k1)*1.0+x[...,3:6]*(.10+.9*k2)*1.0+x[...,6:9]*(.35+.65*ss(3.2,4.4,t))*flick(t,1,.02)
        lum=cv2.GaussianBlur(im.mean(-1),(0,0),24); im=im+D.draw(c,t,gain=1.)[...,None]*(np.clip(lum*2.2,0,1.2)[...,None]*srgb('#CFEFFA'))*.9
        return film(im,i,exp=.1,bloom=.16)
    return f
@shot('6-6',9.25)
def s66():
    a=rd('s66_rim');b=rd('s66_key');m=rd('s66_amb');cam=Cam('s66');z=np.minimum(rd('s66_rim','Depth'),200); z=cv2.erode(z,np.ones((5,5),np.uint8)); st=stk(a[...,:3],b[...,:3],m[...,:3]); D=Dust(1800,((-30,35),(-33.5,0),(-1,20)),8,size=(.008,.026),**SNOW)
    def f(t,i):
        d=(.55*t/9.25,0,1.0*t/9.25); c=cam.move(d); x=dolly(st,z,cam.lens,d,shift=cam.shift); im=x[...,:3]*(.9+.1*math.sin(t*.5))+x[...,3:6]*.75*ss(.0,2.4,t)+x[...,6:9]*.65
        lum=cv2.GaussianBlur(im.mean(-1),(0,0),24); im=im+D.draw(c,t)[...,None]*(np.clip(lum*2.4,0,1.)[...,None]*srgb('#CFEFFA'))*.9
        return film(im,i,exp=.35,bloom=.15)
    return f
@shot('6-7',7.83)
def s67():
    S=[rd(f's67_s{i}')[...,:3] for i in range(3)];m=rd('s67_amb')[...,:3];cam=Cam('s67');z=vdep(rd('s67_s0','Depth'),160,7,2.); st=stk(*S,m); D=Dust(1500,((-14,16),(-19.5,-2),(2,24)),9,size=(.006,.020),**SNOW)
    def f(t,i):
        e=ease(t/7.83); d=(-1.2*e,.2*e,4.6*e); c=cam.move(d); sx,sy=shake(t,.0016,2); x=dolly(st,z,cam.lens,d,yaw=sx,pitch=sy,shift=cam.shift); p=2.05*ss(.2,6.2,t); w=[max(0,1-abs(p-j)) for j in range(3)]; im=sum(x[...,3*j:3*j+3]*w[j] for j in range(3))*ss(-.2,1.1,t)+x[...,9:12]*.55
        lum=cv2.GaussianBlur(im.mean(-1),(0,0),30); im=im+D.draw(c,t)[...,None]*(np.clip(lum*2.0,0,1.)[...,None]*srgb('#E0F4FB'))*.8
        return film(im,i,exp=.0,bloom=.14)
    return f
@shot('6-13a',4.21)
def s613():
    a=rd('s613_s')[...,:3];m=rd('s613_amb')[...,:3];cam=Cam('s613');z=vdep(rd('s613_s','Depth'),160,7,2.); st=stk(a,m); D=Dust(1300,((-20,24),(-10.5,-1),(0,28)),12,size=(.005,.018),**SNOW)
    def f(t,i):
        d=(1.0*t/4.21,-.5*t/4.21,.4*t/4.21); c=cam.move(d); x=dolly(st,z,cam.lens,d,shift=cam.shift); im=x[...,:3]*(.75+.25*ss(0,1.5,t))+x[...,3:6]*.55; lum=cv2.GaussianBlur(im.mean(-1),(0,0),30); im=im+D.draw(c,t)[...,None]*(np.clip(lum*2.0,0,1.)[...,None]*srgb('#E0F4FB'))*.8
        return film(im,i,exp=.1,bloom=.14)
    return f
@shot('6-12',8.67)
def s612():
    a=rd('s612_head')[...,:3];b=rd('s612_back')[...,:3];cam=Cam('s612'); st=stk(a,b); D=Dust(1500,((-.5,.6),(-.42,.9),(-.01,.5)),5,v=(.006,.004,-.004),size=(.00025,.0008))
    def f(t,i):
        z=1.10+.06*ease(t/8.67); x=zoom(st,z,.555,.52); k=ss(.1,1.6,t); im=x[...,:3]*(.04+.96*k)*3.0+x[...,3:6]*1.6; lum=cv2.GaussianBlur(im.mean(-1),(0,0),40); im=im+D.draw(cam,t,crop=z,near=.05,foc=.485,ap=.0016,maxr=16)[...,None]*(np.clip(.10+lum*1.6,0,1.)[...,None]*srgb('#DDF3FA'))*1.1*k
        return film(im,i,exp=.25,bloom=.14)
    return f
@shot('6-14a',5.21)
def s614a(): return s614(0)
@shot('6-14b',8.79)
def s614b(): return s614(5.21)
def s614(o):
    a=rd('s614_s')[...,:3];cam=Cam('s614');z=vdep(rd('s614_s','Depth'),90); D=Dust(1700,((-16,16),(-33,14),(-.5,16)),15,size=(.006,.020),**SNOW)
    def f(t,i):
        T=t+o; d=(0,-.2*T/14,1.3*T/14); c=cam.move(d); x=dolly(a,z,cam.lens,d,shift=cam.shift); off=ss(11.75,12.75,T) if T>11.75 else 0; k=ss(-.3,1.2,T)*(1-off); im=x*k*1.8; lum=cv2.GaussianBlur(im.mean(-1),(0,0),26); im=im+D.draw(c,T)[...,None]*(np.clip(lum*3.2,0,1.)[...,None]*srgb('#DDF3FA'))
        return film(im,i,exp=.35,bloom=.15)
    return f
@shot('3-9',8.0)
def s39():
    a=rd('s39_glow')[...,:3];b=rd('s39_top')[...,:3];cam=Cam('s39');z=np.minimum(rd('s39_glow','Depth'),210); z=cv2.GaussianBlur(cv2.erode(z,np.ones((5,5),np.uint8)),(0,0),2); st=stk(a,b); D=Dust(3600,((-95,95),(-87,30),(-60,60)),10,size=(.03,.09),v=(.12,.05,-.16))
    def f(t,i):
        e=t/8.; d=(-4.5*e,0,6.5*e); c=cam.move(d); x=dolly(st,z,cam.lens,d,yaw=-.028*e,shift=cam.shift); im=x[...,:3]*(1+.05*math.sin(t*.8))+x[...,3:6]; lum=cv2.GaussianBlur(im.mean(-1),(0,0),40); im=im+D.draw(c,t)[...,None]*(np.clip(.05+lum*1.8,0,.9)[...,None]*srgb('#BDEBF7'))*.9
        return film(im,i,exp=.15,bloom=.15)
    return f
@shot('3-11',6.96)
def s311():
    a=rd('s311_amb')[...,:3];b=rd('s311_la')[...,:3];q=rd('s311_lb')[...,:3];cam=Cam('s311');z=np.minimum(rd('s311_amb','Depth'),2200); z=cv2.erode(z,np.ones((5,5),np.uint8)); st=stk(a,b,q); D=Dust(2200,((-500,500),(-740,-300),(0,420)),11,size=(.25,.8),v=(.5,.2,-.9))
    def f(t,i):
        e=t/6.96; d=(16*e,0,40*e); c=cam.move(d); jolt=sum(math.exp(-(t-q_)*5)*math.sin((t-q_)*46)*(t>q_) for q_ in(1.5,3.3,5.0)); x=dolly(st,z,cam.lens,d,pitch=.0011*jolt,shift=cam.shift)
        def fl(s,t0): 
            k=1.
            for q_,dp in t0:
                if t>q_: u=t-q_; k*=1-dp*math.exp(-u*3.2)*(.5+.5*math.sin(u*70+s)) - (dp*.35 if u>0 else 0)
            return max(0,k)
        im=x[...,:3]*.8+x[...,3:6]*1.0*fl(1,((1.5,.55),(3.3,.8)))+x[...,6:9]*1.0*fl(2,((3.3,.5),(5.0,.95))); lum=cv2.GaussianBlur(im.mean(-1),(0,0),30); im=im+D.draw(c,t)[...,None]*(np.clip(.03+lum*2.,0,.9)[...,None]*srgb('#BDEBF7'))*.8
        return film(im,i,exp=.25,bloom=.16)
    return f
# ---- 発電室、駅 ----
def room46(tag,ro=None):
    return None
def anc(z,ax,ay): return ax+(.5-ax)/z,ay+(.5-ay)/z   # (ax,ay) が画面の同じ場所にとどまる寄り方
@shot('4-6',5.83)
def s46():
    """回り続ける羽根車へ寄る。部品の輪郭がちぎれないよう、視差は使わず、まっすぐ寄る"""
    a=rd('s46_in')[...,:3];k=rd('s46_key')[...,:3];u=rd('s46_sub')[...,:3]; st=stk(a,k,u); R=[rd(f's46_r{i:02d}') for i in range(12)]
    def f(t,i):
        e=ease(t/5.83); z=1.0+.46*e; c=anc(z,.515,.50); dx=-.012*W*e; x=zoom(st,z,*c,dx=dx); r=zoom(R[i%12],z,*c,dx=dx)
        # 夜と昼が何度も過ぎても、部屋の明るさは変わらない
        im=x[...,:3]*1.0+x[...,3:6]*1.05*flick(t,0,.02)+x[...,6:9]*.9; im=r[...,:3]*1.05+im*(1-r[...,3:4])
        return film(im,i,exp=.35,bloom=.16)
    return f
@shot('4-5a',2.5)
def s45():
    """手前を柱が横切り、奥で羽根車が回っている"""
    a=rd('s45_bg')[...,:3];cam=Cam('s45'); R=[rd(f's45_r{i:02d}') for i in range(12)]; pr=[(-1.3,.16),(2.1,.11),(3.6,.21),(6.0,.12)]
    def f(t,i):
        dx=(.040-.080*t/2.5)*W; x=zoom(a,1.10,.5,.5,dx=dx); r=zoom(R[i%12],1.10,.5,.5,dx=dx); x=r[...,:3]+x*(1-r[...,3:4]); acc=0
        for s in range(6):
            tt=t+s/6*.5/24; ov=np.ones((1,W),np.float32); xs=np.arange(W)
            for px,r_ in pr: cx=W/2+(px-(-3.2+5.4*tt/2.5)*1.0)/1.25*cam.f*W*.62; w=r_/1.25*cam.f*W*.62; ov*=1-np.clip((w-np.abs(xs-cx))/2.5+.5,0,1)[None]
            acc=acc+ov/6
        ov=np.repeat(cv2.GaussianBlur(acc.astype(np.float32),(0,0),7*H/1080),H,0)[...,None]; im=x*ov+(1-ov)*srgb('#3C4A50')*.018
        return film(im,i,exp=.35,bloom=.16)
    return f
@shot('4-7',9.46)
def s47():
    """発電室の灯りが順に落ち、真っ暗な中に小さな灯りが1つだけともる。細い手すりや灯りが歪まないよう、視差は使わずゆっくり寄るだけ"""
    L={k:rd('s47_'+k)[...,:3] for k in('one','key','sub','inner')}
    def f(t,i):
        e=ease(t/9.46); of=lambda q:(1-ss(q,q+.10,t))*(1-.8*math.exp(-((t-q+.22)/.05)**2)); on=ss(2.55,2.75,t)*(1-.6*math.exp(-((t-2.95)/.06)**2)); ad=ss(2.9,6.0,t)   # 目が暗さに慣れるように、羽根車の輪郭がかすかに見えてくる
        im=L['key']*(1.05*of(.55)+.030*ad)+L['sub']*(.9*of(1.05)+.035*ad)+L['inner']*(of(1.55)+.085*ad)+L['one']*2.6*on*flick(t,2,.02)+(L['key']+L['sub'])*.004
        return film(zoom(im,1.0+.085*e,.36,.46),i,exp=.35,bloom=.17)
    return f
if __name__=='__main__': main()
