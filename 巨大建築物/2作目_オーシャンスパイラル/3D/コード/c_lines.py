from water import *
from c_mix import stk,flick
from c_gond import gondola,lookcam
"""白い光の線で描く、海の中の住まい。7-2 1965年 / 7-3 2026年 / 7-4 120日の部屋"""
class Wire:
    def __init__(s): s.L=[]
    def add(s,P,b=1.,w=2): s.L.append((np.asarray(P,np.float64),b,w)); return s
    def circ(s,c,r,ax='z',b=1.,w=2,n=48,a0=0,a1=360,ry=None):
        a=np.radians(np.linspace(a0,a1,n+1)); u,v=r*np.cos(a),(ry or r)*np.sin(a); z=0*a; P={'z':(u,v,z),'x':(z,u,v),'y':(u,z,v)}[ax]; return s.add(np.stack(P,-1)+np.array(c),b,w)
    def box(s,c,d,b=1.,w=2):
        x,y,z=np.array(d)/2; C=np.array(c); V=lambda i,j,k:C+np.array([i*x,j*y,k*z])
        for q in(-1,1): s.add([V(-1,-1,q),V(1,-1,q),V(1,1,q),V(-1,1,q),V(-1,-1,q)],b,w)
        for i in(-1,1):
            for j in(-1,1): s.add([V(i,j,-1),V(i,j,1)],b,w)
        return s
    def man(s,c,h=1.7,face=0,b=.9,sit=False,tank=False,w=2):
        """正面から見た人の輪郭"""
        o=np.array([(-.045,.0),(-.075,.02),(-.07,.27),(-.085,.50),(-.095,.60),(-.125,.50),(-.155,.505),(-.135,.66),(-.115,.795),(-.085,.825),(-.030,.845),(-.028,.872),(-.045,.90),(-.046,.955),(-.022,.995),(.022,.995),(.046,.955),(.045,.90),(.028,.872),(.030,.845),(.085,.825),(.115,.795),(.135,.66),(.155,.505),(.125,.50),(.095,.60),(.085,.50),(.07,.27),(.075,.02),(.045,.0),(.012,.02),(.006,.45),(-.006,.45),(-.012,.02),(-.045,.0)])*h
        cs,sn=math.cos(face),math.sin(face); s.add(np.stack([o[:,0]*cs,o[:,0]*sn,o[:,1]],-1)+np.array(c),b,w)
        if tank: s.box((c[0]+.0*h,c[1]+.09*h,c[2]+.70*h),(.11*h,.05*h,.26*h),b*.7,1)
        return s
    def draw(s,cam,crop=1.,w=W,h=H,rev=None,off=(0,0,0),fade=None,clip=True):
        lv={}; 
        for P,b,lw in s.L:
            Q=P+np.array(off); q,z=cam.proj(Q,w,h,crop); 
            for j in range(len(P)-1):
                if z[j]<.3 or z[j+1]<.3 or max(np.abs(q[j]).max(),np.abs(q[j+1]).max())>12000: continue
                e=b*(1 if rev is None else rev((P[j]+P[j+1])/2))*(1 if fade is None else fade((z[j]+z[j+1])/2))
                if e<.02: continue
                lv.setdefault(lw,[]).append((e,q[j],q[j+1]))
        o=np.zeros((h,w),np.float32)
        for lw,S in lv.items():
            m=np.zeros((h,w),np.uint8)
            for e,a,b in sorted(S,key=lambda k:k[0]): cv2.line(m,tuple(np.round((a-.5)*16).astype(int).tolist()),tuple(np.round((b-.5)*16).astype(int).tolist()),int(255*min(1,e)),lw,cv2.LINE_AA,4)
            o=np.maximum(o,m.astype(np.float32)/255)
        return o
def glow(l,col='#DDF6FF',k=1.): 
    s=cv2.resize(l,(W//4,H//4),interpolation=cv2.INTER_AREA); g=cv2.resize(cv2.GaussianBlur(s,(0,0),3.2),(W,H),interpolation=cv2.INTER_LINEAR)*1.1+cv2.resize(cv2.GaussianBlur(s,(0,0),13),(W,H),interpolation=cv2.INTER_LINEAR)*1.0; return (l[...,None]*3.0+g[...,None]*.55)*srgb(col)*k
def conshelf():
    w=Wire(); R=2.85
    for k in range(12): a=k/12*math.pi*2; w.add([(R*math.cos(e)*math.cos(a),R*math.cos(e)*math.sin(a),R*math.sin(e)) for e in np.linspace(-1.42,1.5,30)],.62,1)
    for e in(-60,-40,-20,0,20,40,60,78): e=math.radians(e); w.circ((0,0,R*math.sin(e)),R*math.cos(e),'z',1. if abs(e)<.01 else .62,2 if abs(e)<.01 else 1,64)
    for a in(-90,-38,-142,-64,-116): 
        a=math.radians(a); e=math.radians(18 if a!=math.radians(-90) else -14); c=np.array([math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)])*R*1.01; u=np.array([-math.sin(a),math.cos(a),0]); v=np.cross(c/R,u); th=np.linspace(0,2*math.pi,33); [w.add(c+np.outer(np.cos(th)*r,u)+np.outer(np.sin(th)*r,v),1.,2) for r in(.42,.34)]
    # 台と足、おもり
    w.box((0,0,-3.75),(11.5,6.4,.55),.95,2); w.box((0,0,-3.75),(5.2,6.4,.55),.6,1)
    for x in(-4.6,4.6): 
        for z in(-3.75,): w.circ((x,-2.6,z-.9),.62,'x',.8,1); 
        for y in(-2.2,2.2):
            for dx in(-1.0,1.0): w.circ((x+dx,y,-3.05),.52,'x',.8,1,24)
            w.add([(x-1,y,-2.53),(x+1,y,-2.53)],.7,1); w.add([(x-1,y,-3.57),(x+1,y,-3.57)],.5,1)
    for x in(-5.4,5.4):
        for y in(-2.9,2.9): w.add([(x,y,-4.02),(x*1.06,y*1.06,-5.6)],.95,2); w.circ((x*1.06,y*1.06,-5.6),.55,'z',.8,1,24)
    for a in range(6): a=a/6*2*math.pi+.3; w.add([(R*.80*math.cos(a),R*.80*math.sin(a),-1.75),(3.0*math.cos(a),2.4*math.sin(a),-3.5)],.8,1)
    w.circ((0,0,-2.75),.62,'z',.9,1); w.circ((0,0,-3.6),.62,'z',.9,1); [w.add([(.62*math.cos(q),.62*math.sin(q),-2.75),(.62*math.cos(q),.62*math.sin(q),-3.6)],.6,1) for q in np.linspace(0,6.28,9)]
    w.add([(0,0,R),(.2,0,R+1.2),(.1,0,40)],.55,1); w.add([(R*.93,0,0),(-R*.93,0,0)],.0)
    # 6人: 上の階に3人、下の階に3人
    for i,x in enumerate((-1.25,0.05,1.3)): w.man((x,-.3,.02),1.68,.1*(i-1),1.,w=2)
    for i,x in enumerate((-1.1,.1,1.15)): w.man((x,-.3,-1.86),1.66,.1*(1-i),1.,w=2)
    return w
def vanguard():
    w=Wire(); R=1.85; L=9.6
    for x in np.linspace(-L/2,L/2,9): w.circ((x,0,0),R,'x',.95 if x in(-L/2,L/2) else .6,2 if x in(-L/2,L/2) else 1,48)
    for a in range(0,360,30): a=math.radians(a); y,z=R*math.cos(a),R*math.sin(a); w.add([(-L/2,y,z),(L/2,y,z)],.95 if abs(math.cos(a))<.01 else .42,2 if abs(math.cos(a))<.01 else 1)
    for sx in(-1,1):
        for a in range(0,360,30): a=math.radians(a); w.add([(sx*(L/2+.85*math.sin(e)),R*math.cos(e)*math.cos(a),R*math.cos(e)*math.sin(a)) for e in np.linspace(0,1.57,9)],.5,1)
        w.circ((sx*(L/2+.6),0,0),R*.70,'x',.5,1,36)
    for x in(-2.9,-.6,1.7): [w.circ((x,-R*.98,.35),r,'y',1.,2,36) for r in(.52,.42)]
    # 入り口の部屋(下が海に開いている)
    w.box((L/2-1.6,0,-2.75),(3.0,2.6,1.9),.95,2); w.circ((L/2-1.6,0,-3.72),.85,'z',.9,2,36); w.add([(L/2-1.95,-.6,-1.9),(L/2-1.95,-.6,-4.9)],.8,1); w.add([(L/2-1.45,-.6,-1.9),(L/2-1.45,-.6,-4.9)],.8,1); [w.add([(L/2-1.95,-.6,z),(L/2-1.45,-.6,z)],.8,1) for z in np.arange(-4.9,-1.9,.3)]
    w.box((-1.4,0,-3.4),(7.6,3.6,.42),.85,2)
    for x in(-4.9,-1.4,2.1):
        for y in(-1.7,1.7): w.add([(x,y,-3.6),(x,y*1.25,-5.3)],.95,2); w.circ((x,y*1.25,-5.3),.5,'z',.7,1,20); w.add([(x,y,-3.2),(x,y*.6,-1.5)],.8,1)
    # 海面へのびる管と、うき
    w.add([(-3.2,0,R),(-3.4,.1,4),(-3.0,.2,8),(-2.4,.2,11.6)],.8,2); w.circ((-2.4,.2,11.7),1.2,'z',.95,2,40); w.circ((-2.4,.2,12.2),1.2,'z',.95,2,40); [w.add([(-2.4+1.2*math.cos(q),.2+1.2*math.sin(q),11.7),(-2.4+1.2*math.cos(q),.2+1.2*math.sin(q),12.2)],.6,1) for q in np.linspace(0,6.28,13)]
    for i,x in enumerate((-3.6,-1.7,.55,2.6)): w.man((x,-.2,-1.45),1.66,.15*(i%2*2-1),1.,w=2)
    for i in range(-9,10): w.add([(i*2.4,-9,-5.32),(i*2.4,14,-5.32)],.20,1)
    for j in range(-4,7): w.add([(-22,j*2.2,-5.32),(22,j*2.2,-5.32)],.20,1)
    return w
def passing(tag,wire,pose,dur,zpath,look):
    st=gondola(tag);cam=Cam(tag); D=Dust(1300,((-7,7),(.6,16),(-6,9)),4,v=(.05,.02,-.55),size=(.0015,.006))
    def f(t,i):
        z=1.02+.035*ease(t/dur); x=zoom(st,z,.5,.5); al=x[...,6:7]; wa,lv=look(t); bg=water(cam,t,crop=z,**wa); off=np.array(pose)+np.array([0,0,zpath(t)]); up=ss(.2,2.4,t); l=wire.draw(cam,z,off=off,rev=lambda p:ease((up*1.25-(p[2]+6)/14)*4) if up<1 else 1.,fade=lambda q:min(1,1.25*math.exp(-max(0,q-14)/60)))
        l*=1+.04*math.sin(t*9)*math.sin(t*2.3); bg=bg*(1-.30*cv2.GaussianBlur(cv2.resize(l,(W//4,H//4)),(0,0),30).max()*0)+glow(l,k=.62)+D.draw(cam,t,crop=z,near=.5,foc=6,ap=.01,maxr=9)[...,None]*srgb('#D5F3FA')*.16
        im=x[...,:3]*(.75-.25*lv)*flick(t,1,.012)+x[...,3:6]*(.25+.95*lv)+(bg+x[...,7:10]*.05*(1-lv*.8))*(1-al); return film(im,i,exp=.38,bloom=.17)
    return f
@shot('7-2',10.5)
def s72():
    zp=lambda t:7.2-1.35*t+ .0*t; path=lambda t:(lambda u:9.5*(1-u)**2.2 if u<1 else 0)(t/3.2)+1.0-.16*t-(max(0,t-8.6)**2)*1.15
    return passing('gB',conshelf(),(9.6,16.5,1.6),10.5,path,lambda t:(dict(bot='#010C1C',low='#053A68',mid='#0D6CA6',top='#3FAEDD',ray=.22,rs=10,gain=.62+.25*t/10.5),.42+.14*t/10.5))
@shot('7-3',9.5)
def s73():
    path=lambda t:(lambda u:10*(1-u)**2.2 if u<1 else 0)(t/2.9)+.9-.14*t-(max(0,t-7.9)**2)*1.2
    return passing('gA',vanguard(),(-1.0,19.0,1.35),9.5,path,lambda t:(dict(bot='#03324C',low='#0B6C94',mid='#25A6C8',top='#A5EEF4',ray=.62,rs=9,gain=.85+.35*t/9.5),.70+.2*t/9.5))
@shot('7-4',7.08)
def s74():
    w=Wire(); X,Y0,Y1,Z=2.7,-3.2,2.2,2.35
    # 部屋: 角の丸い筒
    rr=lambda y:[(X*math.copysign(abs(math.cos(a))**.5,math.cos(a)),y,Z/2+Z/2*math.copysign(abs(math.sin(a))**.5,math.sin(a))) for a in np.linspace(0,2*math.pi,97)]
    for y in np.linspace(Y0,Y1,7): w.add(rr(y),.85 if y==Y1 else .42,2 if y==Y1 else 1)
    for k in(0,8,16,24,32,40,48,56,64,72,80,88): w.add([rr(Y0)[k],rr(Y1)[k]],.42,1)
    for i in range(8): x=-2.1+i*.6; w.add([(x,Y0,.02),(x,Y1,.02)],.22,1)
    # 丸い窓、寝台、机、いす、自転車、棚
    C=np.array([.55,Y1,1.42]); [w.circ(tuple(C),r,'y',1.,2,64) for r in(.66,.60,.80)]; [w.circ((C[0]+.73*math.cos(a),Y1,C[2]+.73*math.sin(a)),.03,'y',.9,1,12) for a in np.linspace(0,6.283,17)]
    w.box((-1.95,.75,.24),(1.05,2.1,.40),.9,2); w.box((-1.95,.75,.50),(1.0,2.05,.14),.8,1); w.box((-1.95,1.50,.63),(.62,.36,.12),.9,1); w.add([(-2.45,-.0,.60),(-1.45,-.0,.60)],.7,1); w.add([(-2.45,.1,.60),(-1.45,.1,.60)],.5,1)
    w.box((1.95,.75,.72),(.95,1.5,.05),.95,2); [w.add([(x,y,0),(x,y,.70)],.8,1) for x in(1.5,2.4) for y in(.05,1.45)]; w.add([(1.72,.55,.76),(1.72,.95,.76),(2.0,.95,.76),(2.0,.55,.76),(1.72,.55,.76)],1.,1); w.add([(2.0,.55,.76),(2.08,.55,1.02),(2.08,.95,1.02),(2.0,.95,.76)],1.,1); w.circ((1.72,1.25,.83),.045,'z',.9,1,16); w.circ((1.72,1.25,.76),.04,'z',.9,1,16)
    w.box((2.3,1.95,1.45),(.55,.35,.03),.8,1); w.box((2.3,1.95,1.80),(.55,.35,.03),.8,1); [w.box((2.10+i*.07,1.95,1.60),(.045,.22,.24+.03*(i%3)),.8,1) for i in range(6)]
    bx,by=-.55,-.75; w.circ((bx,by+.45,.30),.27,'x',.95,2,40); w.circ((bx,by+.45,.30),.05,'x',.9,1,16); [w.add([(bx,by+.45,.30),(bx,by+.45+.27*math.cos(a),.30+.27*math.sin(a))],.45,1) for a in np.linspace(0,6.283,13)]; w.add([(bx,by-.45,.03),(bx,by+.8,.03)],.9,2); w.add([(bx,by-.28,.03),(bx,by-.20,.95)],.95,2); w.add([(bx,by-.24,.50),(bx,by+.45,.30)],.95,2); w.add([(bx,by+.45,.30),(bx,by+.36,1.10)],.95,2); w.add([(bx-.22,by+.30,1.12),(bx+.22,by+.30,1.12)],1.,2); w.add([(bx-.09,by-.34,.97),(bx+.09,by-.34,.97),(bx+.05,by-.08,.97),(bx-.05,by-.08,.97),(bx-.09,by-.34,.97)],1.,2)
    # 窓の前に立つ人
    w.man((-.30,1.35,.0),1.70,.05,1.,w=2)
    A=School(60,lambda t:np.array([-6+t*2.0,7.5,1.6+.3*math.sin(t)]),(3.2,1.4,.8),(.28,.45),5); D=Dust(500,((-3,3),(-3,2.1),(0,2.3)),3,size=(.0008,.002))
    def f(t,i):
        e=t/7.08; c=lookcam((-.02+.10*e,-4.25+1.15*ease(e),1.38),(.10+.10*e,2.2,1.24),25); l=w.draw(c,1.,rev=lambda p:ease((ss(0,1.7,t)*1.5-(Y1-p[1])/5.6)*3.),fade=lambda q:min(1.,1.15*math.exp(-max(0,q-4)/9)))
        wb=water(c,t,bot='#0B6C94',low='#1C93BA',mid='#4CC4DC',top='#C5F6F8',ray=.75,rs=6,gain=1.05); fs=draw_school(c,A,t)[...,None]*.8; wb=wb*(1-fs)+fs*srgb('#0A4A68'); q,_=c.proj(C[None]+np.array([[0,0,0]])); u,_=c.proj(np.array([C+np.array([.60*math.cos(a),0,.60*math.sin(a)]) for a in np.linspace(0,6.283,72)])); m=np.zeros((H,W),np.uint8); cv2.fillPoly(m,[np.round(u*16).astype(np.int32)],255,cv2.LINE_AA,4); m=m.astype(np.float32)[...,None]/255*ss(0,1.0,t)
        # 窓からの光: 床と空気へ
        sm=cv2.resize(m[...,0],(W//8,H//8),interpolation=cv2.INTER_AREA); sh=np.zeros_like(sm); 
        for k in range(26): s_=1+k*.075; M=np.array([[s_,0,(1-s_)*q[0,0]/8-k*.9],[0,s_,(1-s_)*q[0,1]/8+k*3.1]]); sh+=cv2.warpAffine(sm,M,(W//8,H//8))*math.exp(-k*.10)/26
        sh=cv2.resize(cv2.GaussianBlur(sh,(0,0),4),(W,H),interpolation=cv2.INTER_CUBIC)[...,None]; im=np.zeros((H,W,3),np.float32)+srgb('#04182A')*.55; im=im+sh*srgb('#6FD6EA')*.95*(1+.10*math.sin(t*1.1)); im=im*(1-m)+wb*m*1.25; pm=np.zeros((H,W),np.uint8); im=im+glow(l,k=.60)+D.draw(c,t,near=.4)[...,None]*srgb('#D5F3FA')*(.05+sh*1.4); return film(im,i,exp=.30,bloom=.20)
    return f
if __name__=='__main__': main()
