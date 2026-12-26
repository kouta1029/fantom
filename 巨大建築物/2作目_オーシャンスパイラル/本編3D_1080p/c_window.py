from water import *
def trace(ln,c,P,p,w=3,v=1.):
    """折れ線を、始まりから割合pまで描く。lnは線の濃さ"""
    P=np.array(P,float); s=np.linalg.norm(np.diff(P,axis=0),axis=1); L=s.sum()*p; u,_=c.proj(P); o=[u[0]]
    for j in range(len(s)):
        if L<=0: break
        k=min(1,L/s[j]); o.append(u[j]+(u[j+1]-u[j])*k); L-=s[j]
    q=np.zeros((H,W),np.uint8); cv2.polylines(q,[np.round(np.array(o)*16).astype(np.int32)],False,255,max(1,round(w*H/1080)),cv2.LINE_AA,4); np.maximum(ln,q.astype(np.float32)/255*v,out=ln)
def winpt(u,v,off=1.9): TL=math.radians(22); return np.array([1.,0,0])*u+np.array([0,-math.sin(TL),math.cos(TL)])*v-np.array([0,math.cos(TL),math.sin(TL)])*off+np.array([0,0,-1.35])
@shot('3-1',10.0)
def s31():
    a=rd('s31_in');cam=Cam('s31');z=openz(rd('s31_in','Depth'),a[...,3],cam,(0,0,-1.35),(0,math.cos(math.radians(22)),math.sin(math.radians(22))));m=rd('s31_man');zm=np.full(z.shape,24.,np.float32)
    A=School(420,lambda t:np.array([-34+t*3.4,34+3*math.sin(t*.25),19+2*math.sin(t*.3+1)]),(15,9,5.5),(.9,1.5),3); C=School(260,lambda t:np.array([40-t*2.2,62,37+2*math.sin(t*.2)]),(20,10,5),(1.0,1.6),7); D=Dust(900,((-30,30),(4,40),(0,45)),2,size=(.02,.05))
    hz=1-np.exp(-np.minimum(z,80)/160)[...,None]
    def f(t,i):
        e=t/10; d=(0,0,2.2*e); c=cam.move(d); bg=water(c,t,ray=.34,rs=14,top='#4FC0E6',mid='#0B62A0',low='#042C58',bot='#010A1C'); sh=c.proj
        far=draw_school(c,C,t)[...,None]*.55; bg=bg*(1-far)+far*srgb('#0A4E7C'); near=draw_school(c,A,t)[...,None]*.86; bg=bg*(1-near)+near*srgb('#052C4C')
        bg=bg+D.draw(c,t,gain=.10)[...,None]*srgb('#9BE2F2')
        L=1+.05*math.sin(t*.7)+.03*math.sin(t*1.63+1); x=dolly(np.concatenate([a,hz],-1),z,cam.lens,d,shift=cam.shift); al=x[...,3:4]
        im=x[...,:3]*L*1.25+al*x[...,4:5]*srgb('#0E5E92')*.55; im=im+bg*(1-al)
        p=dolly(m,zm,cam.lens,d,shift=cam.shift); im=p[...,:3]*L+im*(1-p[...,3:4])
        p1=ss(6.55,7.75,t)
        if p1>0:
            # 三角形の底辺に、寸法の線を引く
            ln=np.zeros((H,W),np.float32); trace(ln,c,[winpt(-24.6,.9),winpt(24.6,.9)],p1,4); trace(ln,c,[winpt(-24.6,-.4),winpt(-24.6,2.2)],min(1,p1*6),4); trace(ln,c,[winpt(24.6,-.4),winpt(24.6,2.2)],ss(.86,1,p1),4); g=cv2.resize(cv2.GaussianBlur(cv2.resize(ln,(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),4*H/1080),(W,H),interpolation=cv2.INTER_LINEAR); im=im*(1-ln[...,None]*.9)+ln[...,None]*srgb('#FFE2B0')*2.6+g[...,None]*srgb('#FFC98A')*.55
        return film(im,i,exp=.35)
    return f
NW=(0,math.cos(math.radians(22)),math.sin(math.radians(22)))
@shot('2-1',7.5)
def s21():
    a=rd('s21_lamp');b=rd('s21_sea');cam=Cam('s21');z=openz(rd('s21_lamp','Depth'),a[...,3],cam,(0,0,-1.35),NW);P=rd('s21_lamp','Position'); fl=((np.abs(P[...,2])<.02)&(a[...,3]>.5)).astype(np.float32); fl=cv2.GaussianBlur(fl,(0,0),1.)
    lamps=json.load(open(B+'lay/s21_lamps.json')); A=School(160,lambda t:np.array([-18+t*1.3,30,16+math.sin(t*.3)]),(12,7,4),(.9,1.5),5); st=np.concatenate([a,b[...,:3],fl[...,None]],-1); wc=srgb('#FFB266')
    def f(t,i):
        # 1.6秒から、建物が少し持ち上がり、灯りだけが遅れて揺れる
        k=ss(1.4,3.4,t); hv=.10*k*math.sin(2*math.pi*(t-1.4)/7.2) if t>1.4 else 0; d=(0,-hv*1.6,.55*t/7.5); c=cam.move(d); ro=.22*k*math.sin(2*math.pi*(t-1.7)/7.6)
        x=dolly(st,z,cam.lens,d,pitch=math.radians(-.16*k*math.sin(2*math.pi*(t-1.4)/7.2)) if t>1.4 else 0,shift=cam.shift); al=x[...,3:4]
        bg=water(c,t,bot='#010510',low='#021631',mid='#073A66',top='#1B74A6',ray=.12,rs=11); sh=draw_school(c,A,t)[...,None]*.7; bg=bg*(1-sh)+sh*srgb('#010B1A')
        im=x[...,:3]*.95+x[...,4:7]*.8+bg*(1-al)*.62; rf=np.zeros((H//2,W//2,3),np.float32); gl=im; cab=np.zeros((H,W),np.uint8); pts=[]
        for n,(X,Y,Z,r) in enumerate(lamps):
            l=46-Z; w=2*math.pi/(8.2+.9*math.sin(n*2.3)); th=(.30+.10*math.sin(n*1.7))*k*math.sin(w*(t-1.9)) if t>1.4 else 0; q=np.array([[X+th,Y+th*.35,Z-hv*0],[X,Y,46.],[X+th,Y+th*.35,-Z]]); u,zz=c.proj(q); R=r*cam.f*W/zz[0]; pts.append((u,R,zz[0])); cv2.line(cab,tuple(np.round(u[0]*16).astype(int).tolist()),tuple(np.round(u[1]*16).astype(int).tolist()),255,1,cv2.LINE_AA,4)
        im=im*(1-cab[...,None].astype(np.float32)/255*.72)
        for u,R,zz in sorted(pts,key=lambda p:-p[2]):
            fa=1/(1+(zz/60)**2); disc(im,u[0,0],u[0,1],R,wc*6.5*fa,1.2); disc(rf,u[2,0]/2,u[2,1]/2,R/2*1.05,wc*2.2*fa,1.)
        rf=cv2.GaussianBlur(rf,(0,0),sigmaX=2.2,sigmaY=13); im=im+cv2.resize(rf,(W,H))*x[...,7:8]*.55
        return film(im,i,exp=.25,bloom=.17,hal=.07)
    return f
@shot('3-5a',5.1)
def s35():
    a=rd('s35_sun');b=rd('s35_sky');cam=Cam('s35');z=openz(rd('s35_sun','Depth'),a[...,3],cam,(0,0,-1.35),NW);P=rd('s35_sun','Position'); r=(math.radians(-40),math.radians(14)); sun=np.array([0,0,-1.]); cx,sx=math.cos(r[0]),math.sin(r[0]); sun=np.array([0,sx,-cx]); cz,sz=math.cos(r[1]),math.sin(r[1]); sun=np.array([-sz*sun[1],cz*sun[1],sun[2]])
    X,Y=floorhit(P,sun); st=np.concatenate([a,b[...,:3],X[...,None],Y[...,None]],-1); A=School(170,lambda t:np.array([-13+t*5.2,-2+t*.6,13.+.6*math.sin(t)]),(9,4.5,3.),(1.0,1.7),11); org=(-32,-45)
    def f(t,i):
        d=(.55*t/5.1-.27,0,.35*t/5.1); c=cam.move(d); c=Cam(m=c.M.copy(),lens=c.lens*1.035,shift=(c.shift[0]*1.035,c.shift[1]*1.035)); x=dolly(st,z,cam.lens,d,shift=cam.shift,crop=1.035); al=x[...,3:4]; bg=water(c,t,ray=.34,rs=14,top='#4FC0E6',mid='#0B62A0',low='#042C58',bot='#010A1C')
        q=cv2.resize(x[...,7:9],(W//2,H//2),interpolation=cv2.INTER_AREA); ca=caustic(q[...,0]+.4*np.sin(q[...,1]*.7),q[...,1],t*.55+4,8.5,3.2); cb=caustic(q[...,0]*1.03+3,q[...,1]*.97+7,t*.43+20,14.,3.2); m=.30+1.15*ca+.70*cb; m=cv2.resize(cv2.GaussianBlur(m,(0,0),1.6),(W,H),interpolation=cv2.INTER_LINEAR)
        sh=fish_shadow(A,t,sun,org,64.); s=texat(sh,x[...,7],x[...,8],org,64.); im=x[...,:3]*(m*(.12+.88*s))[...,None]*1.15+x[...,4:7]*.9+bg*(1-al)
        return film(im,i,exp=.18,bloom=.14,con=1.14)
    return f
if __name__=='__main__': main()
