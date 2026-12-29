"""第6章 容疑者"""
from film import *
from ch5 import naka,akari
def taimatsu(I,D):
    """たいまつの炎を、しんは黄、ふちは橙にして、まわりへ光をにじませる"""
    m=(np.clip((I[...,0]-1.6)/.8,0,1)*(D<60)).astype(F);b=cv2.GaussianBlur(m,(0,0),2.2);n=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),1.5);c=np.array([1.15,.40,.07],F)*(1-np.clip(b*1.6-.75,0,1)[...,None])+np.array([1.9,1.02,.34],F)*np.clip(b*1.6-.75,0,1)[...,None];g=cv2.GaussianBlur(m,(0,0),7)[...,None]*.9+cv2.GaussianBlur(m,(0,0),26)[...,None]*1.1;return I*(1-n[...,None])+c*n[...,None]+g*np.array([.55,.20,.045],F)
from ch4 import zoomed,stroke
CUTS=[('6-1',2.2,.7,[('誰が？',.25,120,.72,.34)],'イメージ'),('6-2',.3,.6,[('ほかの説｜野盗・雷',.10,76,.24,.22)],'イメージ'),('6-3',.3,.6,[('疑い 三つ',.40,96,.5,.22)],'文書は自作のイメージ'),('6-4',.35,.6,[('疑い1｜城下からの火',.10,96,.24,.24)],'復元イメージ'),
('6-5',.3,.5,[('『兼見卿記』6月15日',.30,68,.40,.82)],'文書は自作のイメージ'),('6-6',.3,.5,[('焼けていない',.62,88,.24,.24)],'復元イメージ'),('6-7',.3,.6,[('火の道が ない',.66,88,.5,.20)],'復元イメージ'),('6-8',.3,.7,[('疑い1 → 弱い',.45,80,.5,.20)],'文書は自作のイメージ'),
('6-9',.3,.6,[('織田信雄',.62,76,.5,.30),('明智秀満',.72,76,.80,.30)],'文書は自作のイメージ'),('6-10',.4,.5,[('疑い2｜織田信雄',.28,104,.50,.15)],'証言をもとにした想像'),('6-11',.3,.5,[('「なんらの理由もなく」',.42,72,.5,.84)],'証言をもとにした想像'),('6-12',.3,.6,[('父の城を？',.35,100,.24,.50)],'証言をもとにした想像'),
('6-13',.3,.6,[('「安土には 来ておらず」',.52,72,.5,.20)],'イメージ'),('6-14',.3,.5,[('1583年｜信雄が安土へ',.10,84,.24,.22)],'イメージ'),('6-15',.3,.7,[('疑い2 → 弱まる',.55,80,.5,.20)],'文書は自作のイメージ'),('6-16',.4,.5,[('疑い3｜明智秀満',.45,104,.24,.26)],'イメージ'),
('6-17',.3,.5,[('敗軍の作法（県の資料の見方）',.50,60,.5,.86)],'イメージ'),('6-18',.3,.6,[('三つの中で 最も有力',.62,76,.5,.20)],'文書は自作のイメージ'),('6-19',.3,.9,[('決まり？',.45,112,.5,.40)],'イメージ'),('6-20',.4,.6,[('合わない材料 二つ',.45,84,.5,.84)],'文字は自作のイメージ'),
('6-21',.3,.6,[('14日未明に 出た｜研究者の説',.36,56,.24,.15),('炎上｜14日〜15日未明',.72,56,.76,.72)],'イメージ'),('6-22',.3,.7,[('時刻が 合わない？',.52,84,.5,.22)],'イメージ'),('6-23',.3,.5,[('反対の記録',.45,92,.5,.50)],'文字は自作のイメージ'),('6-24',.3,.7,[('「火を掛けなかった」',.72,76,.5,.20)],'イメージ'),
('6-25',.3,2.0,[('だれが 書いた？',.45,96,.5,.18)],'文書は自作のイメージ'),('6-26',.2,.7,[('同じ 宣教師の記録',.55,80,.5,.20)],'文書は自作のイメージ'),('6-27',.3,.7,[('証言は 一つにつながる｜本作の解釈',.58,76,.5,.20)],'文書は自作のイメージ'),('6-28',.3,1.0,[('信じるか、疑うか｜本作の解釈',.60,88,.5,.22)],'イメージ')]
P,END=plan(CUTS,tight=True)
LAMP=.95
def lampglow(I,f,k=.10): return I+(np.exp(-(((X-W*.12)/520)**2+((Y-H*.10)/380)**2))*k)[...,None]*np.array([1.,.55,.22],F)
def desk_(S,f,N,off=0,sp=1.,z0=1.,z1=1.05,cx=.5,cy=.5):
    I=S(f,N,sp,off)*2.3;I=lampglow(I,f);z=z0+(z1-z0)*f/N;return zoomed(I,z,cx,cy)
@functools.lru_cache(None)
def ink():
    k=np.load('tx/la_ink.npy').astype(F)/255;return k
def latin(I,f,a,dx=0,z=1.):
    """暗闇に浮かぶ異国の筆記（読ませない）"""
    k=ink();h,w=k.shape;s=.98*z;m=cv2.warpAffine(k,np.float32([[s*1.35,-.05,W*.5-w*s*.675+dx],[.03,s*1.35,H*.5-h*s*.42-f*.5]]),(W,H),flags=1);n=drift(fbm(4,5,4),f,.7,.2);m=m*np.clip(n*1.9-.25,0,1)*np.exp(-((Y/H-.5)/.40)**4)*np.exp(-((X/W-.5)/.46)**6);g=cv2.GaussianBlur(m,(0,0),6)*.8;return I+((m+g)*a)[...,None]*np.array([.92,.74,.46],F)
def hillpos(S,u): x,y=S.xy(u);return float(np.argmin(np.abs(x[0]-.477*S.w))),float(np.argmin(np.abs(y[:,0]-.29*S.h)))
def draw(k,N):
    if k=='6-1':
        S=Still('i01',(1.12,1.0),par=.4);Q=Still('h17',(1.,1.));m=fbm(9,8,9,W,H*2)
        for f in range(N):
            u=f/N;I=S(u)*1.9;x,y=S.xy(u);lx=float(np.argmin(np.abs(x[0]-.387*S.w)));ly=float(np.argmin(np.abs(y[:,0]-.488*S.h)));q=ease((f-6)/54);fall=1-.55*ease(u*1.1);I=kemuri(I,f+215,lx,ly+2,380,16,.62*fall+.1,(.62,.66,.72))
            if q<1: b=fog(Q(0)*1.25,Q.D,6,46,(.60,.58,.57),.42);b=kemuri(b,f+215,W*.503,H*.700,330,15,.60);b=zoomed(b,2.13+.05*u,.503,.585);b=np.roll(b,int((lx-W*.5)*ease(f/54)),1);I=b*(1-q)+I*q
            yield grade(I,f,1.02,.25,.92)
    elif k=='6-2':
        S=Still('i02',(1.,1.10),par=1.);c=fbm(7,3.5,3,W*2);r=np.random.default_rng(5);bt=[]
        p=[(.63*W,-10.)]
        while p[-1][1]<H*.42: p.append((p[-1][0]+r.uniform(-34,30),p[-1][1]+r.uniform(14,34)))
        L_=np.zeros((H,W),F);[cv2.line(L_,tuple(int(t*8) for t in a),tuple(int(t*8) for t in b),1.,3,cv2.LINE_AA,3) for a,b in zip(p,p[1:])]
        for f in range(N):
            u=f/N;I=S(u)*1.15;sk=cv2.GaussianBlur((S.D>300).astype(F),(0,0),1.)[...,None];n=c[:,int(f*1.6):int(f*1.6)+W][...,None];fl=sum(a*np.exp(-((f-N*t)/w)**2) for a,t,w in((2.4,.30,2.),(1.5,.325,3.),(2.8,.55,2.2),(1.,.58,4.)));clr=ease((u-.72)*4.);I=I*(1+sk*(n*1.3-.75)*(1-clr))*(.75+fl*.9);I=I+sk*cv2.GaussianBlur(L_,(0,0),1.)[...,None]*3.*np.clip(fl-1.2,0,1);I=fog(I,S.D,6,46,(.24+.40*clr,.30+.38*clr,.42+.30*clr),.35+.30*clr);yield grade(I,f,1.0+.05*clr,.28,.92)
    elif k in('6-3','6-9'):
        S=Any_('iDa' if k=='6-3' else 'iDb',3,(1.,1.))
        for f in range(N):
            I=desk_(S,f if k=='6-3' else 10**4,N,z0=1.0 if k=='6-3' else 1.05,z1=1.08 if k=='6-3' else 1.14,cx=.5 if k=='6-3' else .56)
            if k=='6-3': u=f/N;l=sum(np.exp(-(((X-W*x)/230)**2+((Y-H*.56)/190)**2))*ease((u-.10-.17*i)*5) for i,x in enumerate((.18,.5,.82)));I=I*(.45+1.0*l[...,None]*np.array([1.05,.92,.74],F))
            else: l=np.exp(-(((X-W*.44)/240)**2+((Y-H*.58)/190)**2))+np.exp(-(((X-W*.80)/240)**2+((Y-H*.58)/190)**2));I=I*(.50+.75*l[...,None]*np.array([1.05,.92,.74],F))
            yield grade(I,f,1.05,.26,1.0)
    elif k in('6-4','6-6'):
        S=Still('i04',(1.,1.));G_=flames(200,220,[(100,205,16,12,1.1)],60,4,cool=.030);m=fbm(9,8,9,W,H*2)
        for f in range(N):
            u=f/N;z=(1.25-.18*u) if k=='6-4' else 1.5+.15*u;cy=.52 if k=='6-4' else .47;cx=.46 if k=='6-4' else .44;S.z=(z,z);S.crop=(cx,cy,1.);I=S(0)*1.05;I=fog(I,S.D,600,3200,(1.,.62,.42),.45);x,y=S.xy(0);t,s=next(G_)
            path=[(.30,.655),(.33,.625),(.36,.59),(.385,.56)];v=0. if k=='6-4' else min(1,ease(u*1.7))*2.2;i=min(2,int(v));w=v-i;px=path[i][0]*(1-w)+path[i+1][0]*w;py=path[i][1]*(1-w)+path[i+1][1]*w;fx=float(np.argmin(np.abs(x[0]-px*S.w)));fy=float(np.argmin(np.abs(y[:,0]-py*S.h)));p=1. if k=='6-4' else 1-ease((u-.52)*4)
            I=I+np.exp(-(((X-fx)/90)**2+((Y-fy)/60)**2))[...,None]*np.array([.42,.13,.02],F)*p*(.9+.1*np.sin(f*.8));sc=.42*(1 if k=='6-4' else .55+.45*p)
            if p>.03: I=addfire(I,t*(.5+.5*p),s*p,int(fx-100*sc),int(fy-210*sc),p,.5,.10,sc)
            I=smoke(I,f,m,fx+4,fy-14,34,230,(.30,.24,.25),.55*(p if k=='6-4' else max(p,.75*(1-ease((u-.75)*4)))),50);yield grade(shim(I,f,H*(.78 if k=='6-4' else .9),H*.98,3.),f,.98,.27,1.08)
    elif k=='6-5':
        S=Still('i05',(1.,1.10),par=.2)
        for f in range(N): u=f/N;I=S(u)*2.1;p=ease((u-.12)*1.3);yy=H*(.05+.95*p);xx=W*.52-(yy-H*.5)*.10;b=np.exp(-((X-(W*.505-(Y-H*.5)*.13))/62)**2)*np.clip((yy-Y)/60+.5,0,1);I=I*(.42+1.05*b[...,None]*np.array([1.10,.92,.66],F));yield grade(I,f,1.05,.27,1.0)
    elif k=='6-7':
        S=Still('i07',(1.,1.17),par=1.1,crop=(.5,.5,.98))
        for f in range(N): I=S(f/N)*1.05;I=fog(I,S.D,12,80,(.74,.80,.72),.42);I=I+G(.60,.20,360,240)*np.array([.24,.21,.12],F);yield grade(bob(I,f,.13,3.,2.),f,.98,.27,1.08)
    elif k in('6-8','6-15'):
        S=Any_('iDb' if k=='6-8' else 'iDc',3,(1.,1.));cx=.445 if k=='6-8' else .5
        for f in range(N): I=desk_(S,f,N,int(N*.34),1.,1.16,1.20,cx,.53);yield grade(I*(.70+.45*G(.36 if k=='6-8' else .5,.55,360,240)),f,1.05,.26,1.0)
    elif k in('6-10','6-13'):
        S=Still('i10',(1.0,1.12) if k=='6-10' else (1.12,1.12),par=.7);Q=Still('i10e',(1.12,1.18),par=.7) if k=='6-13' else None;E=Emb(26,5,(200,1080,200,600),(.1,-1.6));m=fbm(6,6,4,W*2,H*2)
        for f in range(N):
            u=f/N;I=S(u)*1.6;fl=1+.08*np.sin(f*.83)*np.sin(f*.31);I=I*(1+(fl-1)*(I[...,:1]>I[...,2:]*1.3));I=taimatsu(I,S.D)
            if k=='6-13':
                n=drift(m,f,-1.,.4)[:,:W];w=np.clip((ease((u-.10)*2.4)*2.2-n)/.35,0,1)[...,None];b=fog(Q(u)*1.9,Q.D,10,70,(.07,.075,.11),.5);I=fog(I,S.D,10,70,(.07,.075,.11),.5)*(1-w)+b*w;I=E.draw(I,f)*(1-ease((u-.2)*2.5))+I*ease((u-.2)*2.5) if u<.6 else I
            else: I=E.draw(I,f)
            if k=='6-10': I=fog(I,S.D,10,70,(.07,.075,.11),.5)
            yield grade(I,f,1.06,.25,1.06)
    elif k=='6-11':
        S=Any_('i11',3,(1.,1.10),par=.8);E=Emb(60,8,v=(.2,-3.))
        for f in range(N): I=S(f,N,1.,int(N*.18),.06)*1.5;I=I*(1+.10*np.sin(f*.83)*np.sin(f*.31)*(I[...,:1]>I[...,2:]*1.3));I=taimatsu(I,S.D);yield grade(E.draw(I,f),f,1.06,.26,1.08)
    elif k=='6-12':
        S=Still('i12',(1.,1.10));E=Emb(50,4,v=(1.,-3.))
        for f in range(N): I=S(f/N)*1.5;a=6*np.sin(X*.012-f*.20+Y*.006)*np.clip((X/W-.40)*5,0,1)*(S.D<9);I=cv2.remap(I,X,(Y+a).astype(F),1);fl=1+.20*np.sin(f*.9)*np.sin(f*.37+1);yield grade(E.draw(I*fl,f),f,1.05,.28,1.08)
    elif k=='6-14':
        S=Any_('d12y',6,(1.02,1.16),par=.8,crop=(.54,.47,1.))
        for f in range(N): I=S(f,N)*1.12;I=fog(I,S.D,40,900,(.84,.80,.72),.50);yield grade(I,f,1.0,.27,1.12)
    elif k in('6-16','6-19'):
        S=Still('i16',(1.,1.09) if k=='6-16' else (1.09,1.11),par=.6)
        for f in range(N):
            u=f/N;fl=1+.09*np.sin(f*.7)*np.sin(f*.27+1);a=1. if k=='6-16' else 1-ease((u-.40)/.10);I=S(u)*1.4*fl*a
            if a<1: I=I+S(u).mean(2,keepdims=True)*np.array([.10,.14,.22],F)*(1-a)
            yield grade(I,f,1.06,.25,1.08)
    elif k=='6-17':
        S=Any_('i17',6,(1.,1.10))
        for f in range(N): I=S(f,N,.52,0,.06)*1.5*(1+.10*np.sin(f*.7)*np.sin(f*.27+1));q=cv2.GaussianBlur(I.max(2),(0,0),5)[...,None];fl=((I[...,2]>.09*I[...,0])&(I[...,0]>6)&(np.abs(X-cv2.minMaxLoc(I[...,2])[3][0])<40)).astype(F);hi=cv2.GaussianBlur(fl,(0,0),1.5)[...,None];hg=(cv2.GaussianBlur(fl,(0,0),16)*.9+cv2.GaussianBlur(fl,(0,0),60)*2.)[...,None]*np.array([1.,.52,.16],F);w_=I.copy();w_[fl>0]=0;q=cv2.GaussianBlur(w_.max(2),(0,0),5)[...,None];I=hg+np.array([1.5,1.15,.62],F)*hi+(1-hi)*I/(1+2.6*np.clip(q-.08,0,None));yield grade(I,f,1.05,.27,1.10)
    elif k=='6-18':
        S=Any_('i18',2,(1.,1.06))
        for f in range(N): I=S(f,N,1.,int(N*.26))*1.7;yield grade(zoomed(I,1.02+.06*f/N),f,1.05,.27,1.0)
    elif k in('6-20','6-23'):
        c=fbm(6,4,3,W*2)
        for f in range(N):
            u=f/N;g=f+(0 if k=='6-20' else 220);I=np.zeros((H,W,3),F)+np.array([.010,.014,.026],F);n=c[:,int(g*.8):int(g*.8)+W];I=I+(n**2*.05)[...,None]*np.array([.6,.75,1.],F)
            mo=1. if k=='6-20' else 1-ease(u*2.2);mx,my=W*.78,H*.27;d=np.hypot(X-mx,Y-my);I=I+(np.clip((58-d)/2.,0,1)*(.70+.25*fbm(12,9,6)))[...,None]*np.array([.86,.88,.92],F)*mo*(1-.35*n[...,None])+np.exp(-(d/170)**2)[...,None]*np.array([.12,.14,.19],F)*mo;J=latin(I,g,ease((u-.05)*2.2)*.75 if k=='6-20' else .75+.25*ease(u*2))
            if k=='6-23': _m=np.exp(-(((X/W-.5)/.27)**4+((Y/H-.5)/.13)**4))[...,None]*.88;J=J*(1-_m)+I*_m
            yield grade(J,f,1.05,.24,1.0)
    elif k=='6-21':
        A=Any_('h12',3,(1.,1.06),pan=(3,0),par=.8);B=Still('h14',(1.42,1.42),crop=(.5,.46,1.));T=flames(360,460,[(90+j*26,430,20,20,1.2) for j in range(8)],80,3,cool=.012);m=fbm(9,7,9,W,H*2);c=fbm(6,4,3,W*2)
        for f in range(N):
            u=f/N;a=np.minimum(A(f,N,.62)*1.3,.55)[:,::-1];L_=a*1.2
            # 右: 燃える城。夜明けの説の時刻から、日が一度白み、また暮れてから火が上がる
            sk=cv2.GaussianBlur((B.D>5e3).astype(F),(0,0),1.)[...,None] if hasattr(B,'D') else 0;b=B(0)*1.1;sk=cv2.GaussianBlur((B.D>5e3).astype(F),(0,0),1.)[...,None];x,y=B.xy(0);hx=float(np.argmin(np.abs(x[0]-.477*B.w)));hy=float(np.argmin(np.abs(y[:,0]-.42*B.h)));fi=ease((u-.62)*5);t,s=next(T);b=np.roll(b,int(W*.75-hx),1);sk=np.roll(sk,int(W*.75-hx),1);hx=W*.75
            gl=np.exp(-(((X-hx)/330)**2+((Y-hy)/210)**2))[...,None]*(1+.1*np.sin(f*.8));b=b+gl*fi*np.array([.42,.10,.018],F)*(.3+.7*sk)
            if fi>.02: b=smoke(b,f,m,hx+20,hy-40,170,420,(.16,.06,.03),.8*fi,120);b=addfire(b,t*(.4+.6*fi),s*fi,int(hx-150),int(hy+44-385),fi,.4,.18,.84)
            day=np.sin(np.pi*np.clip((u-.30)/.34,0,1))**1.5;w=1/(1+np.exp(-(X/W-.5)*26))[...,None];I=L_*(1-w)+b*w;mid=np.exp(-((X/W-.5)/(.10+.42*day))**2)[...,None];I=I*(1+.7*day*mid)+mid*day*np.array([.62,.50,.40],F)*(1-Y/H*.7)[...,None]*.75;dim=(1-.70*ease((u-.40)*4));I=I*(1-(1-w)*(1-dim)*.75);yield grade(I,f,1.04,.25,1.05)
    elif k=='6-22':
        A=Any_('h12',3,(1.10,1.0),pan=(-3,0),par=.8);B=Still('h14',(1.18,1.14),crop=(.5,.44,1.))
        for f in range(N):
            u=f/N;a=np.minimum(A(f,N,.62)*1.35,.55);sk=cv2.GaussianBlur((A.D>4000).astype(F),(0,0),1.)[...,None];b=B(u)*1.3;b=b[:, :];hz=int(H*.10);b=np.roll(b,(-hz,-int(W*.18)),(0,1));bh=np.roll((B.D<5e3).astype(F),(-hz,-int(W*.18)),(0,1));bh=cv2.GaussianBlur(bh,(0,0),1.)[...,None]*np.clip((H*.62-Y)/20,0,1)[...,None];I=a*(1-sk*bh)+(b*.55+np.array([.018,.022,.034],F))*sk*bh;I=I[:,::-1];z=1.10-.10*u;yield grade(fog(zoomed(I,z,.5,.5),np.full((H,W),60.,F),14,900,(.30,.33,.44),.0),f,1.0-.12*u,.26,1.0)
    elif k=='6-24':
        S=Still('h13',(1.18,1.0),par=.8,crop=(.5,.48,.97))
        for f in range(N): I=S(f/N)*1.7;I=akari(naka(fog(I,S.D,16,90,(.13,.16,.24),.55),S.D));yield grade(I,f,1.1,.24,1.0)
    elif k in('6-25','6-26','6-27'):
        S=Any_({'6-25':'i25','6-26':'iDd','6-27':'iDe'}[k],2 if k=='6-25' else 3,(1.,1.));m=fbm(5,4,3)
        for f in range(N):
            u=f/N
            if k=='6-25': I=S(f,N,.85,int(N*.42))*2.1;I=zoomed(I,1.02+.05*u);I=I*(.62+.5*G(.5,.55,430,300))
            elif k=='6-26': I=desk_(S,f,N,int(N*.12),1.,1.06,1.16,.62,.54);I=I*(.55+.6*G(.55,.55,330,220))
            else:
                I=desk_(S,f,N,0,1.,1.16,1.22,.68,.54);q=ease((u-.10)*2.2)
                for sg in(-1,1): d=np.zeros((H,W),F);cx=W*(.44+sg*(.40-.13*q));cv2.ellipse(d,(int(cx),int(H*.30)),(62,80),0,0,360,1.,-1);cv2.ellipse(d,(int(cx+sg*20),int(H*.80)),(190,290),0,0,360,1.,-1);d=cv2.GaussianBlur(d,(0,0),16)[...,None];I=I*(1-d*.72*q)
                I=I*(.65+.6*G(.44,.56,300,210))
            yield grade(I,f,1.05,.26,1.0)
    elif k=='6-28':
        A=flames(560,640,[(200+j*22,620,24,18,1.2) for j in range(8)],80,7,cool=.0145);E=Emb(50,4,(420,860,120,700),(.2,-2.6))
        def man(sg):
            q=cv2.imread('o/kage_l.png' if sg<0 else 'o/kage_r.png',-1)[...,3].astype(F)/255;z=1.55;cx=366 if sg<0 else 1074-720;return cv2.GaussianBlur(cv2.warpAffine(q,np.array([[z,0,W*.5+sg*370-cx*z],[0,z,H*.10-232*z]],F),(W,H),flags=cv2.INTER_CUBIC),(0,0),1.8)
        M_=[man(-1),man(1)];sm=fbm(6,6,4,W*2,H*2)
        for f in range(N):
            u=f/N;t,s=next(A);gl=np.exp(-(((X-W*.5)/480)**2+((Y-H*.62)/360)**2))*(.95+.08*np.sin(f*.7));I=gl[...,None]*np.array([.36,.105,.022],F)+(drift(sm,f,.5,1.6)*.05)[...,None]*np.array([1.,.35,.12],F);sw=.5+.5*np.sin(f*.05)
            for i,m in enumerate(M_): a=(1-ease((u-.62)*3.2))*(.96 if i==0 else .96);w=1+.10*(sw if i==0 else 1-sw);edge=cv2.GaussianBlur(m,(0,0),5)-m*.98;I=I*(1-(m*a)[...,None])+np.clip(edge,0,1)[...,None]*np.array([.42,.13,.03],F)*a*w*.6
            I=addfire(I,t,s,int(W*.5-280),H-640+18,1.,.5,.13,1.0);yield grade(E.draw(I,f),f,1.05,.25,1.10)
def score(g,S,E,o):
    """低い弦だけの静かな部屋から始め、容疑者ごとに色を変える。太鼓は疑いが動く所だけ"""
    bed,shaku,koto,beat,LV=(g[k] for k in('bed','shaku','koto','beat','LV'));T=['Dm','Gm','Dsus','Bb','Gm','F','C','Dm','A','Gm','Eb','Bb','Dsus','F','Gm','Dm','A','Bb','Dsus','Gm','Dm','Gm','Dsus','Eb','5','Bb','Gm','A']
    for i,(p,c) in enumerate(zip(P,T)):
        k=p['id'];x,h,t={**{q:(.24,0,0) for q in('6-1','6-19','6-25')},**{q:(.44,.16,.32) for q in('6-11','6-12','6-21','6-28')},**{q:(.36,0,.24) for q in('6-2','6-10','6-16','6-17')}}.get(k,(.32,.12,.06));bed(S[k],E[k],c,x,h,t)
    for k,n in (('6-3','D4 - G4 - A4 -'),('6-5','G3 D4 - Bb4 - A4 - G4 - D4 -'),('6-7','C4 E4 G4 - E4 - D4 - C4'),('6-9','C#4 E4 A4 - - G4 - E4'),('6-14','F4 A4 C5 - A4 - G4 - F4 -'),('6-18','Bb3 D4 F4 - Bb4 - A4 - F4'),('6-26','Bb3 F4 Bb4 D5 -')): koto(S[k]+.4,n,.52,48)
    beat(S['6-4'],S['6-5'],1.2,46);beat(S['6-10'],S['6-13'],.9,58);beat(S['6-16'],S['6-19'],1.2,52);beat(S['6-21'],S['6-23'],.75,56);beat(S['6-26'],S['6-28'],1.,52);beat(S['6-28'],E['6-28'],.75,58)
    shaku(S['6-1']+.6,(('A4',.7),('D4',2.2)),42);shaku(S['6-6']+1.2,(('C5',.6),('A4',1.8)),48);shaku(S['6-13']+.5,(('D5',.7),('A4',2.4)),46);shaku(S['6-20']+.4,(('G4',.7),('Bb4',.7),('A4',2.)),48);shaku(S['6-23']+.4,(('D5',2.4),),44)
    LV+=[(o+1.5,-34),(S['6-2']+4,-29),(S['6-3'],-31),(S['6-5'],-30),(S['6-8'],-31),(S['6-11'],-26.5),(S['6-13'],-31.5),(S['6-16'],-29),(S['6-18'],-28),(S['6-19']+1,-34),(S['6-21']+4,-26.5),(S['6-23'],-31),(S['6-25']+1,-37),(S['6-26']+1,-29),(S['6-28']+3,-25.5),(E['6-28'],-27)]
def sfx(g,S,E,o):
    put,amb,ns,r,thump,step,fire,riser,crumb,bird,brush=(g[k] for k in('put','amb','ns','r','thump','step','fire','riser','crumb','bird','brush'));SR=48000
    amb(o-1.5,S['6-2'],60,240,-37,.5,1.5,1.);ro=[('6-3','6-4'),('6-5','6-6'),('6-8','6-10'),('6-15','6-16'),('6-18','6-19'),('6-25','6-28')]
    for a,b in ro: amb(S[a]-.5,S[b]+.4,60,240,-38,.5,.8,.8)
    amb(S['6-2']-1.,S['6-3']+.6,250,1500,-29,.5,1.,1.,.55,.5);L_=E['6-2']-S['6-2']
    for t in(.30,.55): n=int(3.2*SR);q=np.arange(n)/SR;put(ns(n,35,300)*np.exp(-q*1.2)*np.minimum(1,q*12)*(1+.5*np.sin(q*15)),S['6-2']+t*L_+.25,-12)
    def paper(d=.5): n=int(d*SR);q=np.arange(n)/n;return ns(n,1400,7800)*np.sin(q*np.pi)**1.3*(.5+.5*r.random(n))*(.6+.4*np.sin(q*60))
    for k,t in(('6-3',.3),('6-3',.8),('6-3',1.3),('6-5',.2),('6-26',.7),('6-15',.34*5)): put(paper(.35),S[k]+t,-31,r.uniform(.4,.6))
    for k,w in(('6-8',.34),('6-15',.34),('6-25',.42)): t=S[k]+w*(E[k]-S[k]);put(paper(.9),t,-26,.5);put(thump(.3,95),t+(1.2 if k!='6-25' else 2.2),-27,.5)
    h=E['6-18']-S['6-18'];[put(paper(.9),S['6-18']+h*(.175+.5*i),-27,.5) for i in(0,1)]
    amb(S['6-4']-.5,S['6-5']+.5,120,700,-33,.5,1.,1.,.6,.4);amb(S['6-6']-.5,S['6-8']+.4,140,900,-35,.5);f=fire(E['6-4']-S['6-4']+.4,.4);put(f,S['6-4'],-29,.35);f=fire(3.6,.5);put(f*np.linspace(1,0,len(f)),S['6-6'],-26,.42)
    for t,q in((.6,3300),(2.6,2900),(5.,3500)): put(bird(q,3),S['6-7']+t,-33,r.uniform(.2,.8))
    f=fire(E['6-12']-S['6-10']+1.4,.9);n=len(f);put(f*np.interp(np.arange(n)/n,(0,.1,.5,.9,1),(.2,.6,1.,.9,0)),S['6-10']-.2,-15);amb(S['6-10'],S['6-13'],180,800,-33,.5);put(riser(.9),S['6-11']+.3,-25);put(thump(1.,55),S['6-11']+1.2,-17);amb(S['6-12'],S['6-13'],120,700,-29,.5,.8,1.,.6,.7)
    amb(S['6-13']-.4,S['6-14']+.6,140,900,-32,.5);amb(S['6-14']-.5,S['6-15']+.4,250,1400,-35,.5,1.,1.,.4,.6);[put(bird(3100+i*200,3),S['6-14']+1+i*2.6,-35,.3+.2*i) for i in range(3)]
    f=fire(E['6-17']-S['6-16'],.25);put(f,S['6-16'],-31);amb(S['6-16']-.4,S['6-18'],60,240,-36,.5);t=S['6-19']+.42*(E['6-19']-S['6-19']);n=int(.5*SR);q=np.arange(n)/n;put(ns(n,500,3500)*np.sin(q*np.pi)**1.5,t-.1,-24)
    amb(S['6-20']-.4,S['6-26']+.2,90,600,-35,.5,1.,1.);G_=g.get('gallop')
    if G_: G_(S['6-21']+.1,S['6-21']+5.,-26,-34,.5,.15);G_(S['6-22'],E['6-22'],-27,-35,.4,.2);G_(S['6-24']+.6,E['6-24']-.5,-28,-40,.5,.3)
    d=E['6-21']-S['6-21'];f=fire(d*.42+.5,.9);put(f*np.linspace(0,1,len(f))**.6*np.minimum(1,np.linspace(12,0,len(f))),S['6-21']+d*.60,-18,.7)
    f=fire(E['6-28']-S['6-28']+2.2,.9);n=len(f);put(f*np.interp(np.arange(n)/n,(0,.2,.8,1),(.2,.7,1.,0)),S['6-28']-.3,-17)
if __name__=='__main__': main(P,draw,END)
