from lib import *
# 場面関数: f(t, e, D, **引数)  t=ショット内の秒, e(k)=k番目の句が始まる秒, D=ショットの長さ
def v01(t,e,D,a=0,b=150,dim=0):
    n=a+1+(b-a)*lin(0,D,t);im=full(sq('v01',n));concept(im);return im
def port(t,e,D,dim=1):
    m=sq('v01',44+t*3.2);im=full(m);cap(im,'一つの国、一社では難しい','',ap(t,e(2)-.1));concept(im)
    return im
def _sea(t,off=0,rate=.8):return full(sq('sea',1+(off+t*24*rate)%249))
def sea(t,e,D,port=0,off=0,dusk=0):
    if port==1:
        im=full(sq('v01',2+off*.12+t*7),1.02+.012*t,.5,.62)
    else:
        im=_sea(t,off)
        if port:
            g=ss(.5,1.3,t)*(1-ss(D-1.1,D-.25,t))*port*1.5
            p=scaled(P+'port.png',760,211);cable(im,960+(720/1460-.5)*760,0,452,1.6,g);put(im,p,580,444,g)
    if dusk:
        a=np.asarray(im).astype(np.float32)/255;y=np.linspace(0,1,H)[:,None,None];c=np.array([1.02,.80,.68])*(1-y)+np.array([.60,.58,.64])*y
        a=np.clip(a*c*(.98-.18*np.abs(y-.3)),0,1);im=Image.fromarray((a**1.12*255).astype('uint8'))
    if not port and not off and D>3:
        a=ap(t,e(1),.5);cap(im,'未着工','2026年12月時点',a)
    else:concept(im)
    return im
@functools.lru_cache(None)
def warp():
    r=np.random.default_rng(8);n=lambda k:np.asarray(Image.fromarray(r.normal(128,50,(k,k)).clip(0,255).astype('uint8')).resize((W,H),Image.BICUBIC)).astype(np.float32)/64-2
    return n(5),n(9),n(5)
@functools.lru_cache(None)
def tilta():return np.asarray(img(P+'tilt.png').convert('RGB')).astype(np.float32)
def tiltf(t,u,w=1440):
    k=w/W;y0=(2652-w*9/16-8)*(1-u)+30*u;x0=min(1224-w*.5-90*(1-min(1,u*1.2)),2048-w)
    s=tilta();n1,n2,n3=warp();ys=y0+(np.arange(H)+.5)*k-.5;xs=x0+(np.arange(W)+.5)*k-.5;yy=ys[:,None].astype(np.float32)
    cl=np.clip((yy-1790)/160,0,1)*np.clip((2430-yy)/120,0,1);se=np.clip((yy-2410)/60,0,1);bx=(xs[None]-1224)/300;by=(yy-2575)/75;ba=np.clip((np.maximum(np.abs(bx),np.abs(by))-1)*4,0,1)
    dx=cl*t*(1.6+.9*n1)*1.4+se*ba*(1.3*np.sin(yy*.55+t*2.1+n2*3));dy=cl*t*.7*n3+se*ba*(.9*np.sin(xs[None]*.12+yy*.4-t*1.7+n2*3))
    fx=np.clip(xs[None]+dx,0,2046.99);fy=np.clip(yy+dy,0,2650.99);ix=fx.astype(np.int32);iy=fy.astype(np.int32);ax=(fx-ix)[...,None].astype(np.float32);ay=(fy-iy)[...,None].astype(np.float32)
    o=(s[iy,ix]*(1-ax)+s[iy,ix+1]*ax)*(1-ay)+(s[iy+1,ix]*(1-ax)+s[iy+1,ix+1]*ax)*ay
    return Image.fromarray(np.clip(o,0,255).astype('uint8')),(1224-x0)/k,(2521-y0)/k
def _ease(t,D):x=lin(0,D,t);return .75*x+.25*x*x*(3-2*x)
def tilt(t,e,D,u0=0,u1=.4,cap_='',cs='',ci=0,**k):
    cap_=k.get('cap',cap_)
    im,x,y=tiltf(t,mix(u0,u1,_ease(t,D)));cable(im,x,0,y,2.0)
    if cap_:cap(im,cap_,cs,ap(t,e(ci)-.1))
    concept(im)
    return im
def spacebg(t,z=1.08,dy=26):return full(img(P+'space.png'),z,.5,.5+dy*.01*(t-3)*.12)
def space(t,e,D,q=None,year=None):
    im=full(img(P+'space.png'),1.06+.006*t,.35,.8);x=1180
    s=spr(sq('sta',20+t*8),.26);yy=250+3*t
    y1=H*1.0 if not year else mix(yy+40,H,out(1.2,3.6,t)) 
    cable(im,x,yy+58,y1,2.2);cable(im,x,0,yy-55,1.4,.75) if not year else None
    put(im,s,x-s.width/2,yy-s.height*.47)
    if q:
        a=ap(t,.5,.7);[text(im,l,130,430+k*150,104,FG,a,'l',w=700,serif=1,shadow=1.2,track=4) for k,l in enumerate(('なぜ、','塔ではなく','糸なのか'))]
    if year:
        a=ap(t,.2,.5);cap(im,'アルツターノフ',f'{year}年',a)
    concept(im);return im
R0=820/2200
def globesp(d):  # 直径d[px]の地球
    w=max(8,round(d/(2*R0)/2)*2);return scaled(P+'globe.png',w,w)
def _put(im,m,cx,cy,k,rot,ax=.5,ay=.5,a=1):
    # m を拡大率k・時計回りrot度で、画像内の点(ax,ay)が画面の(cx,cy)に来るよう置く
    if k<.45:m=m.resize((max(2,round(m.width*k*1.6)),max(2,round(m.height*k*1.6))),Image.LANCZOS);k/=1.6*k
    r=math.radians(rot);c,s=math.cos(r)/k,math.sin(r)/k;px,py=m.width*ax,m.height*ay
    o=m.transform((W,H),Image.AFFINE,(c,s,px-c*cx-s*cy,-s,c,py+s*cx-c*cy),Image.BICUBIC);A=o.getchannel('A')
    if a<1:A=A.point(lambda v:int(v*a))
    im.paste(o.convert('RGB'),(0,0),A)
def whole(t,e,D,bare=0):
    # 全景: 地球(半径1)から上向きに クライマー→駅→先端の重り。大きさは誇張
    t1=2.75;t2=D-1.25;tm=t2+.35;p=ss(t1,tm,t);push=t/D
    z=math.exp(mix(math.log(264+14*push),math.log(2300),p**1.5));roll=mix(57,0,ss(t1,tm-.1,t))
    fx,fy=mix(0,0,p),mix(2.02,1.02,ss(t1,t1+.95,t));sx,sy=mix(985,1045,p),mix(612,760,p);r=math.radians(roll);cr,sr=math.cos(r),math.sin(r)
    S=lambda x,y:(sx+((x-fx)*cr+(y-fy)*sr)*z,sy-((y-fy)*cr-(x-fx)*sr)*z)
    im=full(img(P+'space_plain.png'),1.04+.01*t+.35*p,.5,.5)
    g=S(0,0);_put(im,img(P+'globev.png'),g[0],g[1],z/820,roll)
    a,b=S(0,1.0),S(0,4.80);w=3+1.2*p;seg(im,a,b,(206,214,220),1,w)
    q=(t*.62)%1.0                                       # 地球から外へ走る光
    if p<.5:
        for k in range(10):y=1+3.6*((q-.012*k)%1);u=S(0,y);v=S(0,y+.06);seg(im,u,v,(255,226,170),(1-k/10)*.8*(1-2*p),w*1.25)
    f=1/306
    _put(im,sq('climb',20+t*16),*S(0,1.80+.07*t),z*f*.27,roll)
    _put(im,sq('sta',14+t*11),*S(0,3.02),z*f*.52,roll,.5,.47)
    _put(im,img(P+'ring.png'),*S(0,4.70),z*f*.44,roll,.5,.62)
    if bare:return im
    text(im,'宇宙エレベーター',112,205,102,FG,ap(t,.25,.5)*(1-ss(t1-.25,t1+.1,t)),'l',w=700,serif=1,shadow=1.2,track=6)
    text(im,'2050年を目標に描かれた、建設構想',116,300,42,(214,222,229),ap(t,.55,.5)*(1-ss(t1-.25,t1+.1,t)),'l',w=600,shadow=1.2)
    if t>t2:
        m,x,y=tiltf(t,mix(.40,.0,out(t2,D-.1,t)));cable(m,x,0,y,2.0);m=full(m,1+.34*ss(t2+.2,D+.3,t),.56,1.0);im=Image.blend(im,m,ss(t2,tm,t))
    concept(im,'構想イメージ｜縮尺は実際と異なる' if t<t2+.2 else '構想イメージ');return im
def globe(t,e,D,mode='len',off=0):
    im=full(img(P+'space_plain.png'),1.03+.004*t,.5,.5);cy=540
    if mode=='len':
        z=out(.4,3.4,t);d=mix(1250,190,z);x=mix(620,190,z);L=96000/12756*d
        p=out(.6,3.2,t);x1=x+d/2+L*p
        seg(im,(x+d*.47,cy),(min(W+20,x1),cy),(214,220,226),1,2.4)
        g=globesp(d);put(im,g,x-g.width/2,cy-g.height/2)
        if x1<W:circ(im,x1,cy,7,(230,234,238),ss(2.8,3.3,t))
        a=ap(t,1.2);text(im,'96,000',1010,300,190,FG,a,w=900);text(im,'km',1010+tw('96,000',190,900)/2+30,330,84,FG,a,'l',w=800)
        b=ap(t,e(1) if D>4 else 2.6)
        if b>0:
            y=720;a0=x+d/2;U=12756*math.pi/12756*d
            for k in range(3):
                q=lin(e(1)+k*.45,e(1)+.5+k*.45,t);s0=a0+k*U;s1=min(a0+(k+1)*U,a0+L)
                if q>0:seg(im,(s0,y),(s0+(s1-s0)*q,y),AC if k<2 else CY,1,8);seg(im,(s0,y-22),(s0,y+22),AC if k<2 else CY,1,3)
                text(im,('地球1周','2周','まだ余る')[k],(s0+s1)/2,y+58,42,AC if k<2 else CY,ap(t,e(1)+.2+k*.45),w=700)
        text(im,'公式構想値（2012年）｜縮尺は実際の比率',80,86,38,MU,ap(t,1),'l',w=600)
        return im
    d=mix(230,196,_ease(t,D));x=mix(150,170,t/D);L=96000/12756*d;x0=x+d*.47;dash=mode=='dash'
    seg(im,(x0,cy),(x+d/2+L,cy),(214,220,226),.95 if not dash else .8,2,1,26 if dash else 0,t*6 if dash else 0)
    g=globesp(d);put(im,g,x-g.width/2,cy-g.height/2);xs=x+d/2+36000/12756*d
    s=spr(sq('sta',40+t*6),.13).rotate(-90);put(im,s,xs-s.width/2,cy-s.height/2,.45 if dash else 1);circ(im,x+d/2+L,cy,8,(230,234,238),.5 if dash else 1)
    if off:
        for a,s1,s2,xx in((ap(t,.6),'静止軌道','36,000km',xs),(ap(t,1.3),'先端の重り','96,000km',x+d/2+L)):text(im,s1,min(xx,W-190),cy+100,40,MU,a,w=600);text(im,s2,min(xx,W-190),cy+160,56,FG,a,w=800)
    concept(im,'構想イメージ｜縮尺は実際の比率');return im
def stn(t,e,D,z=1.2,z1=None,x=960):
    im=full(img(P+'space.png'),1.05+.01*t,.3,.9);z=mix(z,z1 or z*1.1,_ease(t,D));s=spr(sq('sta',8+t*13),z);y=560
    cable(im,x,0,y-110*z,2.6+z);cable(im,x,y+110*z,H,2.6+z);put(im,s,x-s.width/2,y-s.height*.47);concept(im);return im
def ring(t,e,D,d=0,z=0):
    u=_ease(t,D);im=full(img(P+'space.png'),1.04+.01*t,.2,.7);k=mix(.62,.98,u) if z else mix(.94,.78,u);r=scaled(P+'ring.png',round(1060*1.1),round(454*1.1));r=spr(r,k/1.1);y=mix(250,190,u)
    cable(im,960,y+r.height*.97,H,2.4);put(im,r,960-r.width/2,y);concept(im);return im
@functools.lru_cache(4)
def _tick(x):return 0
def climb(t,e,D,v='mid',off=0,cap_='',cs='',**k):
    cap_=k.get('cap',cap_);x=k.get('x',960)
    if v=='far':
        im=full(img(P+'space_plain.png'),1.04,.5,.5);g=globesp(1750);put(im,g,x-g.width/2,mix(700,735,t/max(D,1)))
        cable(im,x,0,mix(1001,1036,t/max(D,1)),2.0);s=spr(sq('climb',1+(off+t*16)%143),.23);y=mix(520,360,_ease(t,D));put(im,s,x-s.width/2,y-s.height/2);concept(im);return im
    N=1+min(142,off+t*16)
    if v=='low':
        im,_,_=tiltf(t,mix(.12,.58,_ease(t,D)),1500);s=spr(sq('climb',N),.86);y=560;sp=620
    else:
        im=full(img(P+'space.png'),1.16,.35,max(0,.78-.045*t) if v!='stop' else .5);s=spr(sq('climbhot' if v=='hot' else 'climb',N if v!='stop' else 60+t*2),mix(1.0,1.06,t/D));y=555;sp=0 if v=='stop' else 300
    if v=='low':x=1130
    if v=='beam':
        a=ss(.6,1.6,t)*(.8+.2*math.sin(t*5));B=np.zeros((H,W,1),np.float32);yy=np.arange(H)[:,None];xx=np.arange(W)[None];yb=y+300;h=np.clip((yy-yb)/(H-yb),0,1);w=170-95*h
        m=np.exp(-((xx-x)/w)**2*1.6)*(yy>yb-8)*(.62-.25*h)*a;A=np.asarray(im).astype(np.float32);A+=m[...,None]*np.array([90,190,235]);im=Image.fromarray(np.clip(A,0,255).astype('uint8'))
    put(im,s,x-s.width/2,y-s.height/2)
    k_=s.height/1080;w=46*k_
    for j in range(-1,14):   # 帯を流れる目印
        yy=(j*150+t*sp)%(H+150)-75
        if yy<y-345*k_ or yy>y+335*k_:rect(im,(x-w*.36,yy-3,x+w*.36,yy+3),(150,160,168),.55)
    if s.height<1080 or 1:
        for (a,b) in((0,y-s.height/2+1),(y+s.height/2-1,H)):
            if b-a>1:rect(im,(x-w/2,a,x+w/2,b),(74,79,84),1)
    if v=='stop':
        im=fade(im,.18+.30*ss(0,2,t));a=.5+.5*math.sin(t*3.6);circ(im,x+70,y-262,30,RD,.22*a);circ(im,x+70,y-262,7,(255,110,80),.35+.65*a)
    if v=='beam':a=ap(t,e(4)-.1);cap(im,'電力は、外から','レーザー・マイクロ波の案',a)
    if cap_:cap(im,cap_,cs,ap(t,e(2)))
    if not k.get('nc'):concept(im)
    return im
def spool(t,e,D,off=0):im=full(sq('spool',1+off+t*17));concept(im,'試料のイメージ');return im
def tester(t,e,D,off=0):
    im=full(sq('tester',1+off+t*17))
    if D<5 and off==0:cap(im,'約15名体制','2024年時点',ap(t,.4))
    if off==30:cap(im,'12.5 GPa','2026年の報告',ap(t,e(1)-.1))
    concept(im,'試料のイメージ');return im
def lab6(t,e,D):im=full(img(P+'s06.png').convert('RGB'),1.02+.014*t,.6,.6);concept(im,'再現イメージ');return im
def ship(t,e,D,st=0):
    im=full(img(P+'space.png'),1.08+.005*t,.1,.95);s=sq('ship',1+131*lin(.2,D-.6,t));im.paste(s.convert('RGB'),(0,0),s.getchannel('A'));concept(im);return im
def unfold(t,e,D):
    im=full(img(P+'space.png'),1.1,.6,.8);a=e(2)-.2;f=1+71*lin(0,a,t) if t<a else 72+78*lin(a,e(4)-.3,t) if t<e(4)-.3 else 150+42*lin(e(4)-.3,D,t)
    s=spr(sq('unfold',f),1.0);put(im,s,960-s.width/2,0)
    text(im,'三角柱 ×3',170,250,64,FG,ap(t,e(0)+.3)*(1-ap(t,e(3))),'l',w=800,shadow=1);text(im,'六角柱',170,250,64,FG,ap(t,e(3)+.3),'l',w=800,shadow=1)
    b=ap(t,e(4));text(im,'体積',170,760,52,MU,b,'l',w=600);n=mix(1,6,out(e(4),e(5)+.4,t));text(im,f'{n:.0f}倍',165,880,170,AC,b,'l',w=900,shadow=1);concept(im);return im
def debris(t,e,D,st=0):
    im=full(img(P+'space.png'),1.06,.3+.02*t,.8);x=1230 if st else 1100;cable(im,x,0,H,3.2 if st else 2.2)
    s=sq('debris2' if st else 'debris',1+119*lin(-.2,max(D,4.5),t));im.paste(s.convert('RGB'),(0,0),s.getchannel('A'))
    if not st:cap(im,'秒速 7〜8 km','宇宙ごみの速さ',ap(t,e(2)))
    else:cap(im,'回避策は、未確立','',ap(t,e(2)))
    concept(im);return im
def cubes(t,e,D,st=0):
    im=full(img(P+'space.png'),1.1+.006*t,.2,.95);s=sq('cubes2' if st else 'cubes',1+149*lin(0,D*(.85 if st else 1),t));o=(130,-130) if st else (0,0);im.paste(s.convert('RGB'),o,s.getchannel('A'))
    if st:cap(im,'2025年9月19日 放出','STARS-Me2「蓬莱」',ap(t,.2))
    concept(im,'計画の模式イメージ' if st else '模式イメージ');return im
def reentry(t,e,D):
    im=full(img(P+'space.png'),1.45+.01*t,.0,1.0);u=lin(.8,D,t);pts=[]
    f=lambda q:(1500-1050*q,150+330*q**1.7*1.9)
    for k in range(40):
        q=u-.28*(1-k/39)*min(1,u*3)
        if q>=0:pts.append(f(q))
    gl=ss(.35,.8,u)
    for k in range(1,len(pts)):
        a=(k/len(pts))**2;seg(im,pts[k-1],pts[k],(255,mix(235,170,gl),mix(220,90,gl)),a*(.35+.65*gl),1+3.5*a*gl)
    if pts:
        x,y=pts[-1];circ(im,x,y,16*gl+3,(255,170,90),.25);circ(im,x,y,5*gl+1.8,(255,240,220),1-ss(.93,1,u))
    if t<e(2)-.1:cap(im,'通信は確立せず','放出後',ap(t,e(1)-1.2))
    else:cap(im,'2026年3月10日 再突入','STARS-Me2「蓬莱」',ap(t,e(2)))
    concept(im,'模式イメージ');return im
def descend(t,e,D):
    u=lin(0,D,t);im,x,y=tiltf(t,mix(.52,.0,ss(-.1,1.0,u)));k=ss(0,1,u);ye=mix(420,y-10,ss(.1,.97,u));cable(im,x,0,ye,2.2);circ(im,x,ye,5,(70,78,86) if u>.35 else (230,234,238),1);concept(im);return im
def holder(t,e,D,off=0,c=0):
    im=full(img(P+'space.png'),1.7,.05+.01*t,1.0);s=sq('holder',1+off+t*20);im.paste(s.convert('RGB'),(0,0),s.getchannel('A'))
    if c:cap(im,'強さが、低下','最長769日の宇宙実験',ap(t,e(4)-.1))
    concept(im,'船外実験の模式イメージ');return im
def cnt(t,e,D):
    im=grad((10,15,23),(24,34,46)).copy();s=sq('cnt',1+t*21);im.paste(s.convert('RGB'),(0,0),s.getchannel('A'))
    cap(im,'鋼鉄を、はるかに超える','分子1本の強さ（理論値 100〜150GPa）',ap(t,e(3)-.1));concept(im,'模式イメージ');return im
def bundle(t,e,D):
    im=grad((10,15,23),(24,34,46)).copy();s=sq('bundle',1+t*20);im.paste(s.convert('RGB'),(0,0),s.getchannel('A'));cap(im,'つなぎ目で、弱くなる','束ねた糸',ap(t,e(4)-.1));concept(im,'模式イメージ');return im
def upside(t,e,D):
    A=climb(t,e,D,v='mid',off=20,nc=1);r=180*ss(e(1)-.3,e(3)+.6,t);z=1+.78*math.sin(math.radians(min(180,r)))
    if r<=.2:concept(A)
    else:
        th=math.radians(r);c,s=math.cos(th)/z,math.sin(th)/z;A=A.transform((W,H),Image.AFFINE,(c,s,960-960*c-540*s,-s,c,540+960*s-540*c),Image.BICUBIC)
        concept(A,a=ss(150,180,r))
    if t>e(3)+.6:
        a=ap(t,e(3)+.7);arrow(A,(1500,690),(1500,380),AC,a,8,h=34);text(A,'外へ引かれる',1500,760,52,AC,a,w=800,shadow=1.3)
    return A
@functools.lru_cache(None)
def stormbg():
    a=np.asarray(img(P+'tilt.png').convert('RGB').crop((560,1560,2000,2370)).resize((W+130,H),Image.BICUBIC)).astype(np.float32)/255
    g=a.mean(2,keepdims=True);a=(g*.75+a*.25);y=np.linspace(0,1,H)[:,None,None];a=a**1.7*np.array([.50,.56,.66])*(.55+.35*y);return a.astype(np.float32)
@functools.lru_cache(None)
def noise2(seed):
    r=np.random.default_rng(seed);o=np.zeros((H,W+330),np.float32)
    for k,a in((4,1),(9,.6),(20,.35),(44,.2)):o+=np.asarray(Image.fromarray(r.normal(128,45,(k,k*2)).clip(0,255).astype('uint8')).resize((W+330,H),Image.BICUBIC)).astype(np.float32)/128*a-a
    return o
def storm(t,e,D):
    q_=lambda A,x:(lambda i,u:A[:,i:i+W]*(1-u)+A[:,i+1:i+1+W]*u)(int(x),x-int(x));a=q_(stormbg(),128-min(127,t*7))*(1+.22*q_(noise2(3),328-min(327,t*22))[...,None]);fl=0;tb=e(4)+.1
    for t0,x0,y0,s in((1.1,420,500,.6),(1.25,420,500,1),(tb,1330,470,1.2),(tb+.16,1330,470,.7),(tb+2.2,640,560,.6)):
        q=max(0,1-(t-t0)/.35) if t>=t0 else 0
        if q>0:
            yy,xx=np.mgrid[0:H,0:W].astype(np.float32);g=np.exp(-(((xx-x0)/520)**2+((yy-y0)/300)**2))*q*s;fl=max(fl,q*s);a=a+g[...,None]*np.array([.55,.62,.85])*(.35+1.2*a)
    im=Image.fromarray((np.clip(a,0,1)*255).astype('uint8'));cable(im,1100,0,H,2.6,1,False,(176,184,192))
    if tb<=t<tb+.30:
        r=np.random.default_rng(4);x,y=1390,150;pts=[(x,y)]
        while y<880:y+=r.uniform(18,46);x+=r.uniform(-34,32);pts.append((x,y))
        al=1-(t-tb)/.30;poly(im,pts,(190,205,255),al*.5,9);poly(im,pts,(248,250,255),al,3)
        k=len(pts)//3;x,y=pts[k];br=[(x,y)]
        for _ in range(8):y+=r.uniform(14,34);x+=r.uniform(8,44);br.append((x,y))
        poly(im,br,(225,232,255),al*.7,2)
    cap(im,'確かめる方法そのものが課題','落雷・大気電位｜2021年の論文',ap(t,e(7)-.1),84);concept(im);return im
def finale(t,e,D):
    # 海→雲→宇宙→地球の全景まで切らずに引く
    a=8.3
    if t<a:
        im,x,y=tiltf(t*.8,ss(-1.5,a+1.2,t)*1.0,1440);cable(im,x,0,y,2.0)
    if t>a-2.4:
        u=ss(a-2.4,D-3,t);z=1-(1-u)**2;d=mix(5200,250,z**.8);cx=960;top=mix(930,820,z)
        g=full(img(P+'space_plain.png'),1.04,.5,.5);s=globesp(min(d,3000)) if d<3000 else None
        if s is None:
            w=round(d/(2*R0));k=2200/w;x0=1100-960*k;y0=(2200/2-820)-top*k;s2=img(P+'globev.png').transform((W,H),Image.AFFINE,(k,0,x0,0,k,y0),Image.BICUBIC);g.paste(s2.convert('RGB'),(0,0),s2.getchannel('A'))
        else:
            w=round(d/(2*R0)/2)*2;s2=img(P+'globev.png').resize((w,w),Image.BICUBIC);put(g,s2,960-w/2,top-(w/2-d/2))
        cable(g,960,0,top+6,2.0);L=96000/12756*d;yy=top-L
        im=g if t>=a else Image.blend(im,g,ss(a-2.4,a,t))
    q=ap(t,D-4.6,1.2);text(im,'構想の中にある。',960,560,78,FG,q*0,w=700,serif=1)
    concept(im,'構想イメージ｜未着工',1-ss(D-4.4,D-3.6,t))
    if t>D-4.6:
        k=ss(D-4.6,D-3.6,t);im=fade(im,.72*k);text(im,'宇宙エレベーター建設構想',960,400,84,FG,k,w=700,serif=1,track=4);text(im,'2026年12月時点　未着工',960,500,42,MU,k,w=600)
        text(im,'主な資料：大林組『季刊大林』53号（2012年）、大林組技術研究所報 No.85（2021年）、JAXA、Institute for Exotic Science、ISEC',960,850,28,MU,k,w=500);text(im,'映像は構想をもとにしたイメージです　｜　VOICEVOX：青山龍星',960,905,28,MU,k,w=500)
    return fade(im,ss(D-.9,D-.1,t))
def title(t,e,D,ch=2):
    from script import TITLE
    f={2:lambda:tiltf(t,.36+.012*t)[0],3:lambda:_sea(t,30),4:lambda:full(sq('spool',90+t*14)),5:lambda:climb(t,e,D,v='far',x=1600),6:lambda:full(sq('v01',300+t*6)),7:lambda:full(sq('v01',2+t*6),1.03,.5,.6),8:lambda:space(t,e,D)}[ch]
    im=f();im=fade(im,.30,(8,12,20));shade(im,'l',.80);a=ss(.15,.7,t);b=ss(.35,1.0,t);s=TITLE[ch];sz=104 if len(s)<13 else 92
    text(im,f'第{ch}章',132,410,46,AC,a,'l',w=700,track=8);seg(im,(134,470),(134+300,470),(200,210,220),a*.8,2,out(.2,1.1,t))
    text(im,s,128,580,sz,FG,b,'l',w=700,serif=1,shadow=1.2,track=4);return fade(im,1-ss(0,.4,t))

# ───── 視聴者目線の直しで加えた場面
def yarn(t,e,D):
    im=full(sq('yarn',1+t*20));concept(im,'糸の模式イメージ');return im
def snap(t,e,D):
    b=e(3)+.15;f=1+65*min(1,t/b)**.8 if t<b else 66+(t-b)*22;im=full(sq('snap',f),1.012)
    if t<b:                                                 # 切れる前の細かな震え
        k=ss(b-2.2,b,t)*3.2;im=im.transform((W,H),Image.AFFINE,(1,0,k*math.sin(t*71),0,1,k*math.sin(t*93+1)),Image.BICUBIC)
    a=ap(t,b+.05,.25);text(im,'約9.7倍',960,250,210,AC,a,w=900,shadow=1.4);text(im,'必要な強さは、いまの',960,85,56,FG,a,w=700,shadow=1.2)
    text(im,'第三者試算（2026年）｜安全のための余裕（1.5倍）を含む。余裕なしでも約6.5倍',960,1000,40,(200,212,222),ap(t,b+.5),w=600,shadow=1.4);return im
def pillar(t,e,D,st=0):
    if st==0:
        a,b=e(3)-.75,e(4)+.75;f=1+37*lin(0,a,t) if t<a else mix(38,104,lin(a,b,t)) if t<b else mix(104,170,lin(b,D,t))
    else:
        a,b=e(2)+.1,e(4)+.6;f=mix(150,172,lin(0,a,t)) if t<a else mix(172,240,lin(a,b,t)) if t<b else mix(240,300,lin(b,D,t))
    im=full(sq('pillar',f))
    if st==0:
        q=ap(t,e(2)-.1)*(1-ss(a-.1,a+.3,t));text(im,'地上では',120,300,54,MU,q,'l',w=700,shadow=1);text(im,'鉛筆の太さ',116,420,120,FG,q,'l',w=900,shadow=1);text(im,'直径 約8mm',122,535,60,AC,q,'l',w=800,shadow=1)
        q=ap(t,e(4)-.1);text(im,'静止軌道では',90,190,54,MU,q,'l',w=700,shadow=1);text(im,'直径 約1m',86,310,118,FG,q,'l',w=900,shadow=1)
        q=ap(t,e(6)-.1);text(im,'断面積で',90,520,54,MU,q,'l',w=700,shadow=1);w=text(im,'16,100',86,640,150,AC,q,'l',w=900,shadow=1);text(im,'倍',86+w+14,656,72,AC,q,'l',w=800,shadow=1)
    else:
        q=1-ap(t,e(2)-.1);text(im,'いまの糸',90,190,54,MU,q,'l',w=700,shadow=1);text(im,'直径 約1m',86,310,118,FG,q,'l',w=900,shadow=1)
        q=ap(t,e(2)-.05);text(im,'強さが2倍の糸',90,190,60,CY,q,'l',w=800,shadow=1);d=mix(100,9,ss(a,b,t));text(im,f'直径 約{d:.0f}cm' if d<99.5 else '直径 約1m',86,310,118,FG,q,'l',w=900,shadow=1)
    concept(im,'第三者試算（2026年）をもとに本作で計算');return im
def cabin(t,e,D,v='1',bg='port'):
    if bg=='port':                                          # 港が遠ざかる
        k=math.exp(mix(math.log(.36),math.log(1.22),_ease(t,D)));cy=mix(630,738,_ease(t,D));im=img(P+'tilt.png').convert('RGB').transform((W,H),Image.AFFINE,(k,0,1224-985*k,0,k,2560-cy*k),Image.BICUBIC);cable(im,985,0,cy-38/k,2.2)
    elif bg in('rise','limb'):
        im,x,y=tiltf(t,mix(.14,.46,ss(-.8,e(4)+.6,t)) if bg=='rise' else mix(.26,.33,t/D));cable(im,x,0,y,2.0);q=ss(e(3)-.2,e(4)+.3,t) if bg=='rise' else 0
        if q>0:
            b=full(img(P+'space_plain.png'),1.05,.5,.5);R=mix(3300,2500,ss(e(3)-.2,D,t));_put(b,img(P+'globev.png').convert('RGBA'),880,470+R,R/820,-20);im=Image.blend(im,b,q)
    else:
        im=full(img(P+'space_plain.png'),1.05+.004*t,.5,.5);g=img(P+'globev.png').convert('RGBA')
        if bg=='day1':_put(im,g,1010,1400+4*t,1075/820,-14)
        else:_put(im,g,1085,545,mix(240,235,t/D)/820,-10)
    s=sq('cabin2',1+min(182,round(t*24))) if v=='2' else sq({'1':'cabin1','b':'cabinb','2':'cabin2','3':'cabin3'}[v],1+t*min(17,(nseq({'1':'cabin1','b':'cabinb','2':'cabin2','3':'cabin3'}[v])-1)/D));A=s.getchannel('A')
    im=Image.composite(s.convert('RGB'),im,A)
    if bg=='rise':cap(im,'高度 100 km','出発から約30分｜時速200kmの場合',ap(t,e(1)-.1))
    if bg=='day1':cap(im,'体重は、約3分の1','出発から1日｜高度 約4,800km',ap(t,e(2)-.1))
    if bg=='day8':cap(im,'8日目の地球','静止軌道の高さ｜本作の計算',ap(t,e(3)-.1))
    concept(im,'想像イメージ');return im
def cargo(t,e,D,st=0):
    a,b=e(6)-.3,e(7)+.5;f=1+117*t/D if not st else mix(118,126,lin(0,a,t)) if t<a else mix(126,166,lin(a,b,t)) if t<b else mix(166,240,lin(b,D,t))
    im=_sea(t,150 if st else 40);s=sq('cargo',f);im=Image.composite(s.convert('RGB'),im,s.getchannel('A'))
    if not st:cap(im,'1kg あたり 数万円','試算（2012年資料）',ap(t,e(2)))
    else:cap(im,'必要な量の、約5分の1','建設費1,000億ドルを20年・100ドル/kgで返す場合｜本作の計算',ap(t,e(7)-.1))
    concept(im);return im
def down(t,e,D,hot=0,off=0):
    im=full(img(P+'space_plain.png'),1.05,.5,.5);u=min(1,t/9);vy=mix(1221,1250,u);_put(im,img(P+'globev.png').convert('RGBA'),960,vy,mix(930,860,u)/820,8+t*.4)
    poly(im,[(952,500),(968,500),(961,vy),(959,vy)],(150,160,168),1,1,fill=True);s=sq('down',1+off*.3+t*15);c=s.convert('RGB')
    if hot:
        x=np.asarray(c).astype(np.float32)/255;l=x.mean(2,keepdims=True);k=.62*ss(.3,D-.8,t)*(.92+.08*math.sin(t*4));x=x*(1-k)+np.clip(l*np.array([1.75,.52,.26]),0,1)*k;c=Image.fromarray((x*255).astype('uint8'))
    im.paste(c,(0,0),s.getchannel('A'));concept(im);return im
@functools.lru_cache(None)
def puff():   # 雲の中を抜けるときの白いかたまり(縦に長い、つなぎ目なし)
    r=np.random.default_rng(12);o=np.zeros((1600,W//2),np.float32)
    for k,a in((5,1),(11,.6),(24,.35),(60,.16)):
        n=r.normal(0,1,(k,max(3,int(k*1.2))));n=np.concatenate([n,n,n]);o+=np.asarray(Image.fromarray(n.astype(np.float32)).resize((W//2,4800),Image.BICUBIC))[1600:3200]*a
    return (o-o.min())/(o.max()-o.min())
def _launch(t):
    # 海面近くの港へ寄り、傾きながら一気に昇る
    q=lin(.9,4.45,t);u=.60*q**2.3;w=mix(1010,1440,ss(.6,3.0,t))-60*ss(0,1.3,t);im,x,y=tiltf(t,u,w);cable(im,x,0,y,2.6)
    r=math.radians(-3.2*ss(.7,2.4,t)+9*ss(2.2,4.5,t)*-1);z=1+1.35*abs(math.sin(r))*1.35+.01
    c,s=math.cos(r)/z,math.sin(r)/z;cy=560
    return im.transform((W,H),Image.AFFINE,(c,s,960-c*960-s*cy,-s,c,cy+s*960-c*cy),Image.BICUBIC)
def ascent(t,e,D):
    # 新しい冒頭(台詞なし): 海の港から急上昇→雲を突き抜ける→糸の周りを回り込みながら駅と先端の重りへ→全景まで一気に引く。t>=4は3D(seq/ascend)
    a3,b3=4.0,4.5;x4=D-.7;im=None
    if t<b3:
        v=ss(1.6,3.6,t);n=1 if t<1.6 else 3
        fs=[np.asarray(_launch(t+k*.011*v)).astype(np.float32) for k in range(n)];a=sum(fs)/n
        c=ss(1.75,2.55,t)*(1-ss(2.95,3.6,t))                  # 雲の中
        if c>0:
            p=puff();oy=int((t-1.7)**2*1500)%1600;m=np.roll(p,oy,0)[:H//2];m=np.asarray(Image.fromarray(m).resize((W,H),Image.BICUBIC));k=np.clip((m-.62+c*.80)*2.4,0,1)[...,None]*min(1,c*1.4);a=a*(1-k)+np.array([232,238,245])*(.86+.14*m[...,None])*k
        im=Image.fromarray(np.clip(a,0,255).astype('uint8'))
    if t>=a3:
        g=full(sq('ascend',1+round((t-a3)*24)));im=g if im is None else Image.blend(im,g,ss(a3,b3,t))
    if t>x4:im=Image.blend(im,whole0(t-D),ss(x4,D-.05,t))
    K=((.6,1),(2.4,9),(3.1,16),(3.5,50),(4.2,300),(6.3,4000),(9.5,36000),(11.75,96000));h=math.exp(np.interp(t,[a for a,_ in K],[math.log(b) for _,b in K]));h=0 if t<.6 else h
    h=int(h) if h<100 else int(h/10)*10 if h<1000 else int(h/100+.5)*100
    a=ap(t,.7,.6)*(1-ss(13.3,13.8,t));shade(im,'b',.45,a*(1-.35*ss(4.2,5.4,t)))
    if a>0:text(im,'高度',84,868,44,(214,222,229),a,'l',w=600,shadow=1.4);n=f'{h:,}';text(im,n,78,960,120,FG,a,'l',w=900,shadow=1.4);text(im,'km',78+tw(n,120,900)+22,978,58,FG,a,'l',w=800,shadow=1.4)
    for s,a0,a1 in(('静止軌道の駅',8.75,10.5),('先端の重り',11.35,13.3)):
        q=ap(t,a0)*(1-ss(a1,a1+.4,t));text(im,s,84,790,60,AC,q,'l',w=800,shadow=1.4)
    concept(im,'構想イメージ｜縮尺は実際と異なる');return fade(im,1-ss(0,.35,t))
def whole0(t):   # 次のカット(全景)の出だし。文字なし
    return whole(t,lambda k:0,T11(),bare=1)
def T11():
    import json;q=json.load(open('audio/timing.json',encoding='utf8'))['1-1'];return round(q['st'][2]*24-.12*24)/24
