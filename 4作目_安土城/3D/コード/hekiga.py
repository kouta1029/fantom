"""壁の絵（自作のイメージ）。立体の衣から輪郭と陰を取り、墨と淡い色で描く"""
import sys,types
for q in('bpy','mathutils'):
    try: __import__(q)
    except Exception: sys.modules[q]=types.ModuleType(q)
import sdf;from ch4 import *
C=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0);E=lambda a,r:(1,*a,0,0,0,*r);K=lambda z0,z1,r0,r1,f,y=0,y1=0:(2,0,y,z0,0,y1,z1,r0,r1,f)
def sage(hat=0,beard=1):
    P=[K(.0,.50,.20,.125,.72),K(.44,.80,.125,.115,.68),C((0,0,.80),(.10,0,.76),.05,.05),C((0,0,.80),(-.10,0,.76),.05,.05)]
    for s in(-1,1): P+=[C((s*.115,0,.76),(s*.165,-.05,.60),.050,.070),C((s*.165,-.05,.60),(s*.03,-.145,.61),.070,.060),C((s*.10,-.11,.57),(s*.075,-.125,.40),.065,.030)]
    P+=[C((0,0,.82),(0,-.012,.87),.032,.028),E((0,-.015,.910),(.040,.048,.056))]
    if beard: P+=[C((0,-.055,.875),(0,-.075,.77),.020,.004)]
    if hat==0: P+=[C((0,.005,.955),(0,.012,1.01),.030,.022)]
    if hat==1: P+=[C((-.045,0,.965),(.045,0,.965),.022,.022),C((0,.01,.97),(0,.03,1.04),.030,.018)]
    if hat==2: P+=[E((0,.02,.965),(.050,.05,.040))]
    return P
def seat(main):
    P=[E((0,-.03,.10),(.34,.24,.10)),K(.10,.60,.20,.165,.72),C((0,0,.60),(.13,0,.56),.06,.065),C((0,0,.60),(-.13,0,.56),.06,.065),C((0,0,.62),(0,-.01,.70),.045,.04),E((0,-.02,.79),(.070,.078,.095))]
    for s in(-1,1): P+=[C((s*.15,0,.55),(s*.21,-.06,.34),.062,.062),C((s*.21,-.06,.34),((s*.04,-.20,.26) if (s<0 or not main) else (.17,-.20,.48)),.060,.040)]
    if main: P+=[E((0,.0,.885),(.040,.045,.035)),C((-.073,-.01,.80),(-.075,-.01,.735),.012,.014),C((.073,-.01,.80),(.075,-.01,.735),.012,.014)]
    return P
@functools.lru_cache(None)
def relief(kind,yaw,px):
    """正面から見た深さ。戻り値: 形、輪郭、陰"""
    P=np.array(sage(*kind[1:]) if kind[0]=='s' else seat(kind[1]),float);h=1.10 if kind[0]=='s' else .98;w=.52 if kind[0]=='s' else .80;nx,nz_=int(px*w/h),px;x=np.linspace(-w/2,w/2,nx);z=np.linspace(h-.02,-.02,nz_);XX,ZZ=np.meshgrid(x,z);y=np.full(XX.shape,-.42);hit=np.zeros(XX.shape,bool);c,s=np.cos(yaw),np.sin(yaw)
    for _ in range(44): g=np.stack([XX*c-y*s,XX*s+y*c,ZZ],-1).reshape(-1,3);d=sdf._sdf(g,P,.018).reshape(XX.shape);hit|=d<.0016;y=np.where(hit,y,np.minimum(y+np.maximum(d,.0012)*.85,.5))
    m=(hit&(y<.45)).astype(F);D=np.where(m>0,y,.6).astype(F);gx,gz=np.gradient(D);e=np.clip((np.hypot(gx,gz)-.010*700/px)/(.02*700/px),0,1);n=np.clip(.5+(-np.gradient(cv2.GaussianBlur(np.where(m>0,D,0).astype(F),(0,0),3),axis=1))*px*.55,0,1);return m,e.astype(F),n.astype(F)*m
COL=[(.10,.17,.20),(.34,.10,.06),(.13,.20,.12),(.40,.26,.08),(.20,.13,.22)]
def put(c,k,x,y,px,kind,yaw,col,seed,al=.55):
    m,e,n=relief(kind,yaw,px);h,w=m.shape;x0,y0=int(x-w/2),int(y-h);r=np.random.default_rng(seed);f=np.zeros((h,w),F)
    if kind[0]=='s':   # 衣のひだ
        for i in range(9): a=(i-4)/4.;stroke(f,[(w*(.5+a*.13),h*.40),(w*(.5+a*.19+r.uniform(-.02,.02)),h*.62),(w*(.5+a*.33+r.uniform(-.03,.03)),h*.97)],.0034*px,.0018*px,.75)
        for q in(-1,1): [stroke(f,[(w*(.5+q*.10),h*(.42+i*.022)),(w*(.5+q*.24),h*(.47+i*.026)),(w*(.5+q*.31),h*(.41+i*.02))],.0030*px,.0012*px,.75) for i in range(3)]
        fx,fy=w*.5+np.sin(yaw)*.03*px,h*.185
    else:
        for i in range(6): stroke(f,[(w*(.40+i*.03),h*.36),(w*(.36+i*.05),h*.58),(w*(.24+i*.105),h*.80)],.0034*px,.0016*px,.75)
        for i in range(5): stroke(f,[(w*.12,h*(.90+i*.012)),(w*.5,h*(.80+i*.035)),(w*.88,h*(.90+i*.012))],.0030*px,.0014*px,.7)
        fx,fy=w*.5,h*.20
    for q in(-1,1): stroke(f,[(fx+q*.008*px,fy),(fx+q*.018*px,fy-.002*px),(fx+q*.027*px,fy+.001*px)],.0024*px,.0012*px,.9)
    stroke(f,[(fx-.008*px,fy+.030*px),(fx+.008*px,fy+.030*px)],.0018*px,.0014*px,.8)
    ink_=np.clip(np.maximum(e,f*m),0,1);X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(c.shape[1],x0+w),min(c.shape[0],y0+h);sl=(slice(Y0,Y1),slice(X0,X1));ss=(slice(Y0-y0,Y1-y0),slice(X0-x0,X1-x0));hh=np.linspace(1,0,h)[:,None]*np.ones((1,w),F);flesh=((hh>(.80 if kind[0]=='s' else .70))&(hh<(.875 if kind[0]=='s' else .93)))[...,None]
    cc=np.where(flesh,np.array([.62,.42,.22],F),np.array(col,F));a=(m*al)[ss][...,None];c[sl]=c[sl]*(1-a)+(cc*(.55+.9*n[...,None]))[ss]*a;k[sl]=np.maximum(k[sl]*(1-m[ss]*.9),ink_[ss]*.9)
def gold(w,h,s): return np.zeros((h,w,3),F)+np.array([.80,.50,.15],F)*(.75+.5*fbm(4,6,5,w,h))[...,None]
def fin(p,c,k,s,wear=.62):
    h,w=k.shape;n=np.clip(.25+wear*1.5*fbm(s,14,10,w,h),0,1);k=cv2.GaussianBlur(k,(0,0),.8)*n;base=gold(w,h,s);c=base+(cv2.GaussianBlur(c,(0,0),1.)-base)*n[...,None];c=c*(1-.86*k[...,None]);cv2.imwrite(p,(np.clip(c,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1])
def kumo(c,k,r,n,y0,y1):
    """たなびく雲と山の線"""
    h,w=k.shape
    for i in range(n): x,y,l=r.uniform(0,w),r.uniform(y0,y1)*h,r.uniform(.16,.34)*w;[stroke(k,[(x-l/2+j*30,y+j*9),(x-l*.1,y-8+j*9),(x+l/2-j*36,y+4+j*9)],2.2,1.,.45) for j in range(3)]
if __name__=='__main__':
    w,h=1024,900;c=gold(w,h,4);k=np.zeros((h,w),F);r=np.random.default_rng(2);kumo(c,k,r,5,.05,.30)
    for q,(rr,t_) in enumerate(((235,3),(225,2),(150,2))): cv2.circle(k,(512,330 if q<2 else 250),rr,.75,t_,cv2.LINE_AA)
    for a in np.linspace(0,2*np.pi,48,endpoint=False): stroke(k,[(512+160*np.cos(a),250+160*np.sin(a)*1.),(512+205*np.cos(a),265+205*np.sin(a))],1.6,.8,.5)
    for i,(x,y,p,yw) in enumerate(((190,560,300,.5),(845,560,300,-.5),(330,620,300,.3),(700,620,300,-.3))): put(c,k,x,y,p,('b',0),yw,COL[i%5],i,.5)
    put(c,k,512,740,560,('b',1),0.,(.42,.13,.05),9,.6)
    pass
    for i,(x,yw) in enumerate(((110,.7),(915,-.7),(285,.5),(745,-.5))): put(c,k,x,890,340,('b',0),yw,COL[(i+2)%5],20+i,.55)
    fin('tx/butu.png',c,k,7)
    w,h=2740,750;c=gold(w,h,5);k=np.zeros((h,w),F);r=np.random.default_rng(6);kumo(c,k,r,12,.06,.40)
    for x0 in(60,1010,2050): stroke(k,[(x0,430),(x0+130,250),(x0+220,300),(x0+330,170),(x0+470,330),(x0+640,440)],4,2,.5)
    for i,(x,p,kd,yw) in enumerate(((210,610,('s',1,1),.35),(470,560,('s',0,1),-.45),(890,640,('s',1,1),.2),(1130,560,('s',2,1),-.5),(1370,590,('s',0,0),.5),(1700,650,('s',1,1),-.25),(1960,570,('s',2,1),.45),(2330,620,('s',0,1),-.3),(2570,560,('s',1,1),.5))): put(c,k,x,735,p,kd,yw,COL[i%5],40+i,.55)
    fin('tx/kenjin.png',c,k,8)
    a=cv2.imread('tx/butu.png');b=cv2.imread('tx/kenjin.png');b=cv2.resize(b,(1900,520));cv2.imwrite('o/z.jpg',np.vstack([b,np.hstack([cv2.resize(a,(592,520)),np.zeros((520,1308,3),np.uint8)])]))
