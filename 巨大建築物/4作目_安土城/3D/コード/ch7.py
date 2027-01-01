"""第7章 残ったもの"""
from film import *
from ch4 import zoomed,stroke
CUTS=[('7-1',1.6,.7,[('信長の城を｜燃やしたのは誰か',.45,120,.5,.21)],''),('7-2',.4,.9,[('最も有力とされるのは 明智秀満｜問い3の答え',.40,72,.5,.82)],'イメージ'),('7-3',.3,1.0,[('反対の材料 2つ',.36,80,.24,.24)],'イメージ'),('7-4',.3,.9,[('頂上が 狙われた｜問い1の答え（本作の解釈）',.62,84,.5,.78)],'復元イメージ'),
('7-5',.3,.9,[('見せるための場所が、消えた｜本作の解釈',.62,76,.5,.30)],'復元イメージ'),('7-6',.4,.8,[('1585年 廃城',.62,96,.5,.24)],'イメージ'),('7-7',.3,.6,[('海を 渡った物',.55,84,.26,.24)],'イメージ'),('7-8',.3,.6,[('安土山図屏風',.22,84,.74,.17)],'自作のイメージ（現物は行方不明）'),
('7-9',.3,.7,[('天皇にも 譲らなかった',.30,76,.5,.115)],'イメージ'),('7-10',.3,.6,[('1585年 ローマ',.03,96,.5,.20)],'イメージ'),('7-11',.3,.9,[('1585年　1585年',.30,120,.5,.48)],'イメージ'),('7-12',.3,.6,[('1592年ごろ（研究者の説）',.10,68,.5,.17)],'イメージ'),
('7-13',.3,.8,[('残ったのは 小さな版画',.45,64,.70,.15)],'自作の画（実物の写しではない）'),('7-14',.3,.9,[('行方不明',.55,120,.40,.46)],'イメージ'),('7-15',.3,.9,[('まだ、どこかに？',.62,88,.5,.22)],'イメージ'),('7-16',.6,.8,[],'いまの姿（イメージ）'),('7-17',0,0,[],'')]
P,END=plan(CUTS,{'7-17':12.},tight=True)
TW=[[(-.07,.10),(-.055,.17),(.055,.17),(.07,.10),(-.07,.10)],[(-.10,.165),(-.05,.186),(0,.20),(.05,.186),(.10,.165),(-.10,.165)],[(-.048,.19),(-.042,.235),(.042,.235),(.048,.19)],[(-.075,.232),(-.035,.250),(0,.262),(.035,.250),(.075,.232),(-.075,.232)],[(-.028,.255),(-.024,.29),(.024,.29),(.028,.255)],[(-.05,.287),(-.022,.304),(0,.318),(.022,.304),(.05,.287),(-.05,.287)],[(0,.318),(0,.345)]]
@functools.lru_cache(None)
def castle_ink(w,h,s,cx,by,win=1):
    """自作の塔の線画。実物の写しではない"""
    k=np.zeros((h,w),F);T=lambda p:(cx+p[0]*s,by-(p[1]-.02)*s);r=np.random.default_rng(3)
    for q in TW: stroke(k,[T(p) for p in q],s*.0032,s*.0026,.95)
    stroke(k,[T(p) for p in((-.13,.02),(-.10,.06),(-.085,.10),(.085,.10),(.10,.06),(.13,.02))],s*.004,s*.004,.95)
    for j in range(5):
        y=.027+j*.0155;a=.126-j*.0088
        for i in range(-5,6): x=a*i/5;stroke(k,[T((x-.010,y)),T((x+.008,y+.001)),T((x+.010,y+.012))],s*.0014,s*.0012,.7)
    for y,a in((.128,.052),(.206,.036),(.268,.017)):
        for i in range(-3,4): x=a*i/3;stroke(k,[T((x,y)),T((x,y+.019))],s*.0022,s*.0020,.85)
    return cv2.GaussianBlur(k,(0,0),.7)
@functools.lru_cache(None)
def hanga():
    """版画風の塔と門（自作の画）。平行な細い線で影をつける"""
    I=np.zeros((H,W),F);k=castle_ink(W,H,1750.,W*.34,H*.94).copy();gx,gy=W*.72,H*.90;L=lambda a,b,w=2.2,v=.95:stroke(k,[a,b],w,w,v)
    for sg in(-1,1):
        x=gx+sg*130;[L((x+q,gy),(x+q,gy-250),3) for q in(-26,26)];L((x-26,gy),(x+26,gy),3)
        for j in range(24): L((x-24,gy-6-j*10),(x+24,gy-9-j*10),.9,.6)
    for y,a in((250,205),(274,225),(300,205)): L((gx-a,gy-y),(gx+a,gy-y),3)
    stroke(k,[(gx-250,gy-296),(gx-120,gy-352),(gx,gy-384),(gx+120,gy-352),(gx+250,gy-296),(gx-250,gy-296)],3,3,.95);[L((gx-210+i*21,gy-300),(gx-116+i*11.6,gy-352+abs(i-10)*1.4),1.,.7) for i in range(21)]
    h=np.zeros((H,W),F)
    for i in range(-40,190): cv2.line(h,(i*13,0),(i*13-240,H),.8,1,cv2.LINE_AA)
    m=np.zeros((H,W),F);T=lambda p:(W*.34+p[0]*1750,H*.94-(p[1]-.02)*1750)
    for q in ([(0,.10),(0,.17),(.055,.17),(.07,.10)],[(0,.19),(0,.235),(.042,.235),(.048,.19)],[(0,.255),(0,.29),(.024,.29),(.028,.255)],[(0,.02),(0,.10),(.085,.10),(.13,.02)]): cv2.fillPoly(m,[np.array([T(p) for p in q],np.int32)],1.)
    for j in range(16): L((60+7*(j%3),H*.945+j*3.6),(W-60-9*(j%4),H*.945+j*3.6),.8,.45)
    for j in range(8):
        y=60+j*24;x0=W*(.52+.05*np.sin(j*1.7));stroke(k,[(x0,y),(x0+120,y-7),(x0+260+40*np.sin(j),y+3)],1.2,.8,.5)
    return np.clip(np.maximum(k,h*m*.7),0,1)
def summit_red(S,u,f,fi,A,E,m):
    """頂上だけが赤い山"""
    x,y=S.xy(u);hx=float(np.argmin(np.abs(x[0]-.477*S.w)));hy=float(np.argmin(np.abs(y[:,0]-.42*S.h)));z=S.w/(x[0,-1]-x[0,0])/1.1;I=S(u)*1.2;sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),1.)[...,None];L=np.exp(-(((X-hx)/(300*z))**2+((Y-hy)/(180*z))**2))[...,None]*(1+.08*np.sin(f*.8))*fi;I=I*(1+L*np.array([1.6,.3,0],F))+L*np.array([.40,.095,.016],F)*(.3+.7*sk);t,s=next(A);sc=.56*z;I=smoke(I,f,m,hx+14,hy-30,120*z,430,(.13,.05,.028),.8*fi,130);return addfire(I,t*(.5+.5*fi),s*fi,int(hx-180*sc),int(hy+30*z-460*sc),fi,.4,.18,sc)
def draw(k,N):
    if k=='7-1':
        import ch6;last=None;n6=ch6.P[-1]['n'];S=Still('h16',(1.10,1.0),crop=(.5,.47,1.));A=flames(560,640,[(200+j*22,620,24,18,1.2) for j in range(8)],80,7,cool=.0145);c=fbm(9,3.2,3,W*2)
        for f in range(N):
            u=f/N;q=ease(f/(24*2.0));w=ease((u-.24)*2.4);t,s=next(A);b=c[:,int(f*.5):int(f*.5)+W];bandy=.62-.16*q;bd=np.exp(-((Y/H-bandy)/(.030+.13*q))**2)*np.exp(-((X/W-.5)/(.10+1.5*q))**2)
            I=(np.zeros((H,W,3),F)+np.array([.010,.010,.018],F)*(1+3*q))+(bd*(.55+.55*b))[...,None]*np.array([.95,.40,.13],F)*(.35+.65*q)
            if q<1:
                g=np.exp(-(((X-W*.5)/480)**2+((Y-H*.62)/360)**2));I=I*q+(1-q)*g[...,None]*np.array([.36,.105,.022],F);sx=1+.10*q;r=addfire(np.zeros((H,W,3),F),t*(1-q*.3),s,int(W*.5-280),H-640+18,1.,.5,.13,1.);r=cv2.remap(r,(W*.5+(X-W*.5)/sx).astype(F),(Y-H*.42*q*q).astype(F),1,borderValue=0);I=I+r*(1-q)**1.2
            if w>0:
                h=S(u)*1.05;sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),1.)[...,None];h=h*(1-sk)*np.array([1.0,.82,.72],F)+sk*(h*.5+(bd*(.55+.55*b))[...,None]*np.array([.95,.46,.20],F));I=I*(1-w)+h*w
            yield grade(I,f,1.02,.25,1.02)
    elif k in('7-2','7-3'):
        S=Any_('j02',6,(1.,1.));C=Still('i16',(1.,1.))
        for f in range(N):
            u=f/N;fl=1+.09*np.sin(f*.7)*np.sin(f*.27+1)
            if k=='7-2': I=S(f,N,.70,int(N*.30))*1.4*fl;z=1.10+.10*u
            else: a=1-ease((u-.52)/.07);I0=S(10**4,N) if S.mv else S(0,N);I=I0*1.4*fl*a+np.minimum(I0,np.minimum(cv2.GaussianBlur(I0,(0,0),24)*1.0,.12)).mean(2,keepdims=True)*np.array([.10,.14,.22],F)*(1-a);z=1.20+.12*u
            yield grade(zoomed(I,z,.53,.48),f,1.06,.25,1.08)
    elif k=='7-4':
        S=Still('h14',(1.0,1.30),crop=(.49,.47,1.));A=flames(360,460,[(90+j*26,430,20,20,1.2) for j in range(8)],80,3,cool=.012);E=Emb(60,9,(430,850,0,330),(.5,-1.6));m=fbm(9,7,9,W,H*2)
        for f in range(N): I=summit_red(S,ease(f/N),f,ease(f/22),A,E,m);yield grade(E.draw(shim(I,f,H*.76,H*.92,3.),f),f,1.05,.24,1.08)
    elif k=='7-5':
        A=Still('j05a',(1.,1.12),par=.8);B=Still('j05b',(1.,1.12),par=.8);n=fbm(4,7,6)*.6+fbm(8,26,18)*.4;E=Emb(80,5,v=(.4,-1.2))
        for f in range(N):
            u=f/N;a,b=A(u)*1.15,B(u)*2.4;q=ease((u-.12)*1.45)*1.25-.10;d=np.clip(np.hypot((X/W-.5)*1.2,(Y/H-.45))*1.05,0,1)*.45+n*.62-.06;w=np.clip((q-d)/.05+.5,0,1)[...,None];ed=np.exp(-((d-q)/.022)**2)[...,None];I=a*(1-w)+b*w+ed*np.array([1.5,.42,.07],F)*(q>0)*(q<1.12);r=np.random.default_rng(2);yield grade(E.draw(I,f)*1. if .15<u<.85 else I,f,1.0,.27,1.05)
    elif k in('7-6','7-11'):
        A=Still('j06a',(1.,1.10),par=.9);B=Still('j06b',(1.,1.10),par=.9);n=fbm(4,9,7);R_=Any_('j10',4,(1.,1.)) if k=='7-11' else None
        for f in range(N):
            u=f/N
            if k=='7-6':
                a,b=[fog(q_(u)*1.1,q_.D,16,90,(.86,.84,.76),.42) for q_ in(A,B)];q=ease((u-.14)*1.5)*1.3-.15;w=np.clip((q-(n*.55+(1-Y/H)*.42))/.10+.5,0,1)[...,None];I=a*(1-w)+b*w;day=1+.12*np.sin(f*.5)*0;yield grade(I*day,f,.98,.27,1.06)
            else:
                b=fog(B(.6+.4*u)*1.1,B.D,16,90,(.86,.84,.76),.42);r_=R_(10**4,N)*1.1;w=1/(1+np.exp(-(X/W-.5-(Y/H-.5)*.0)*(14+0*u)))[...,None];mid=ease(u*3);I=b*(1-w*mid)+r_*w*mid;yield grade(zoomed(I,1.02+.05*u),f,.98,.27,1.05)
    elif k=='7-7':
        S=Still('9a',(1.16,1.02),crop=(.47,.46,.98));c=fbm(3,8,5,W*2)
        for f in range(N):   # 夕暮れの海を渡る帆船
            I=S(ease(f/N));sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),.8)[...,None];I=I*(1+sk*(c[:,int(f*.6):int(f*.6)+W][...,None]*.9-.45));wv=np.clip((Y-H*.64)/170,0,1);I=cv2.remap(I,(X+wv*3.*np.sin(Y*.16+f*.20+X*.01)).astype(F),(Y+wv*1.6*np.sin(X*.05+f*.23)).astype(F),1,borderMode=cv2.BORDER_REFLECT);yield grade(I,f,.88,.28,1.08)
    elif k=='7-8':
        S=Any_('j08',4,(1.,1.));K=castle_ink(1600,1000,2350.,820,930)
        q=np.float32([[W*.30,H*.92],[W*.92,H*.66],[W*.60,H*.10],[W*.16,H*.24]])
        M=cv2.getPerspectiveTransform(np.float32([[0,1000],[1600,1000],[1600,0],[0,0]]),q);kk=cv2.warpPerspective(K,M,(W,H));clouds=fbm(6,5,4)
        for f in range(N):
            u=f/N;I=S(f,N,.5,4)*1.7;gold=np.clip((I[...,:1]-I[...,2:]*1.4)/(I[...,:1]*.2+1e-3),0,1);rv=np.clip((ease(u*1.25)*1.25-(1-Y/H)*.9-.05)/.10,0,1)*1.;d=np.clip(kk*1.2,0,1)*rv;cl=np.clip(clouds*2.6-1.15,0,1)*rv;lgt=np.exp(-(((X-W*.62)/330)**2+((Y-H*.36)/230)**2))*ease((u-.35)*2);I=I*(1-(d[...,None]*(1-cl[...,None])*gold)*.85);I=I+(cl[...,None]*gold)*np.array([.16,.10,.03],F)+lgt[...,None]*np.array([.85,.60,.26],F)*.8;yield grade(zoomed(I,1.02+.10*u,.5+.02*u,.5),f,1.0,.26,1.05)
    elif k=='7-9':
        S=Any_('j09',3,(1.,1.08),par=.5)
        for f in range(N): yield grade(S(f,N,.66,8,.10)*1.45,f,1.05,.26,1.06)
    elif k=='7-10':
        S=Any_('j10',4,(1.,1.10),par=.7)
        for f in range(N): u=f/N;I=S(f,N,.62,10,.10)*1.1;b=np.clip(1-np.abs((X/W-.18)-(Y/H)*.42)*5,0,1)[...,None]*np.clip(1-Y/H*.8,0,1)[...,None]*.16;yield grade(I+b*np.array([1.,.88,.68],F),f,.98,.26,1.05)
    elif k=='7-12':
        S=Any_('j13',4,(1.,1.))
        for f in range(N): yield grade(S(f,N,.60,2,.10)*1.75,f,1.05,.26,1.0)
    elif k=='7-13':
        h=hanga();n=fbm(4,7,9);g=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype(F),(0,0),1.1)*.05;pa=(np.array([.62,.51,.35],F)*(.80+.34*n+g)[...,None]).astype(F);h=np.clip(h*(.75+.5*fbm(9,60,40)),0,1)[...,None];base=pa*(1-h*.86)
        for f in range(N): u=f/N;I=zoomed(base,1.16-.13*u,.5,.5)*(.55+.60*G(.42+.12*u,.5,560,360));yield grade(I,f,1.02,.26,.95)
    elif k=='7-14':
        S=Any_('j15',8,(1.,1.16),par=1.)
        for f in range(N): I=S(f,N,1.)*1.35;yield grade(I,f,1.05,.27,.92)
    elif k=='7-15':
        S=Still('j16',(1.,1.38),par=.9,crop=(.505,.52,.98));m=fbm(6,30,20,W*2,H*2)
        for f in range(N):
            u=f/N;I=S(ease(u))*1.9;x,y=S.xy(ease(u));hx=float(np.argmin(np.abs(x[0]-.50*S.w)));w=ease((u-.18)*2.2);go=np.clip((I[...,:1]-I[...,2:]*1.8)/(I[...,:1]*.3+1e-3),0,1);hy=float(np.argmin(np.abs(y[:,0]-.525*S.h)));_z=(y[1,0]-y[0,0]);sl=(np.exp(-((X-hx)/(70+80*u))**2)*np.exp(-((Y-hy)/(.165*S.h/_z))**2)*.8)[...,None];I=I*(1-go*.85*(1-sl*w))+go*sl*w*np.array([1.2,.80,.30],F)*.8;I=I+sl*w*np.array([.045,.03,.013],F)*np.clip(drift(m,f,.4,-.3)[...,None]*2-.6,0,1);yield grade(I,f,1.05,.25,1.05)
    elif k=='7-16':
        S=Still('c05a',(1.06,1.0),pan=(1.2,0),par=.4);Q=Still('c05b',(1.06,1.0),pan=(1.2,0),par=.4)
        for f in range(N): u=f/N;q=ease((u-.05)*1.4);I=(S(u)*1.6+Q(u)*.4)*q+Q(u)*.9*(1-q);I=fog(I,S.D,8,50,(.95,.80,.62),.28);yield grade(I+G(.12,.10,560,360)*np.array([.20,.13,.05],F)*q,f,1.03,.26,1.10)
    elif k=='7-17':
        A=Still('j18a',(1.,1.07),par=.2);B=Still('j18b',(1.,1.07),par=.2);E=Emb(70,3,v=(.1,-.7));c=fbm(8,3.6,3,W*2)
        for f in range(N):
            u=f/N;I=A(u)*1.15;d=A.D;sk=cv2.GaussianBlur((d>3000).astype(F),(0,0),1.)[...,None];I=fog(I,d,40,260,(1.,.78,.55),.40);I=I*(1+sk*(c[:,int(f*.5):int(f*.5)+W][...,None]*.7-.35))
            w=ease((u-.24)*5)*(1-ease((u-.52)*4.2))
            if w>.003: b=B(u);bk=((B.D<3000)&(Y<H*.86)).astype(F);bk=cv2.GaussianBlur(bk,(0,0),1.)[...,None];g=b.mean(2,keepdims=True)*np.array([2.6,1.70,.62],F)+b*.35;I=I*(1-bk*w*.74)+g*bk*w*.95;gg=cv2.GaussianBlur(bk[...,0],(0,0),26)[...,None];I=I+gg*w*np.array([.22,.13,.04],F);I=E.draw(I,f)*w+I*(1-w)
            J=grade(I,f,1.0,.26,1.10);tq=N-1-f
            if u>.56: g=int(f-N*.56);J=label(J,'信長の城を',72,.5,.34,g,999);J=label(J,'燃やしたのは誰か',100,.5,.52,g-8,999)
            yield J*(ease(tq/22) if tq<22 else 1.)
def score(g,S,E,o):
    """曲は切らずに弦が高く開いていく。最後に金の和音で終わる"""
    bed,shaku,koto,beat,LV=(g[k] for k in('bed','shaku','koto','beat','LV'))
    for k,c,x,h,t in (('7-1','Bb',.40,.34,0),('7-2','Dm',.36,.16,.14),('7-3','Gm',.30,.16,0),('7-4','Bb',.44,.30,.20),('7-5','F',.42,.38,0),('7-6','Dm',.36,.34,0),('7-7','C',.42,.42,0),('7-8','F',.44,.46,0),('7-9','Gm',.40,.36,0),('7-10','D',.50,.54,0),('7-11','Bb',.42,.40,0),('7-12','Gm',.36,.30,0),('7-13','Dm',.34,.26,0),('7-14','Dsus',.26,.20,0),('7-15','A',.36,.34,.06),('7-16','Bb',.44,.46,0)): bed(S[k],E[k],c,x,h,t)
    a=S['7-17'];bed(a,a+3.4,'C',.48,.52,0);bed(a+3.4,E['7-17']+.6,'D',.54,.60,0)
    koto(S['7-1']+.8,'Bb3 F4 Bb4 D5 - C5 - Bb4 -',.55,50);koto(S['7-6']+.5,'D4 - F4 A4 - G4 - F4 - D4',.55,48);koto(S['7-8']+.4,'F4 A4 C5 F5 - E5 - C5 - A4 -',.52,52);koto(S['7-10']+.4,'D4 F#4 A4 D5 - F#5 - A5 - F#5 -',.52,58);koto(S['7-12']+.4,'G3 D4 G4 Bb4 - A4 - G4 -',.5,48);koto(S['7-16']+.6,'Bb3 F4 Bb4 D5 - F5 - D5 -',.55,52);koto(a+.4,'C4 G4 C5 E5 - D5 - F#5 - A5 - D6 -',.55,58)
    shaku(S['7-1']+3.2,(('D5',.7),('F5',2.2)),52);shaku(S['7-5']+3.,(('C5',.7),('A4',2.4)),50);shaku(S['7-7']+.8,(('E5',.7),('G5',1.6),('E5',1.8)),54);shaku(S['7-14']+.5,(('A4',.8),('G4',.8),('D4',2.2)),48);shaku(a+3.6,(('A5',1.2),('F#5',1.2),('D5',3.6)),60)
    beat(S['7-4'],S['7-5'],1.2,50);beat(S['7-7'],S['7-11'],1.2,46)
    LV+=[(o+1.5,-26),(S['7-2'],-29),(S['7-4']+2,-26.5),(S['7-6'],-28),(S['7-8'],-26),(S['7-10']+2,-24.5),(S['7-12'],-28),(S['7-14']+1,-31.5),(S['7-15']+3,-28),(S['7-16']+3,-25.5),(a+4,-21),(a+10,-22)]
def sfx(g,S,E,o):
    put,amb,ns,r,thump,step,fire,riser,bird,brush,bell,uguisu=(g[k] for k in('put','amb','ns','r','thump','step','fire','riser','bird','brush','bell','uguisu'));SR=48000;a=S['7-17']
    f=fire(5.,.7);put(f*np.linspace(1,0,len(f))**1.4,o-.6,-17);amb(o-1.2,S['7-2']+.8,140,900,-35,.5,1.5,1.5);put(thump(1.6,42),o+2.2,-20)
    f=fire(E['7-3']-S['7-2'],.25);put(f*np.linspace(1,.6,len(f)),S['7-2'],-31);amb(S['7-2'],S['7-4'],60,240,-37,.5);n=int(.5*SR);put(ns(n,500,3500)*np.hanning(n),S['7-3']+.52*(E['7-3']-S['7-3']),-25)
    f=fire(E['7-5']-S['7-4'],1.);n=len(f);put(f*np.interp(np.arange(n)/n,(0,.1,.5,.8,1),(.2,1.,.9,.3,0)),S['7-4'],-19);n=int(5*SR);put(ns(n,900,6000)*np.hanning(n)*(.5+.5*r.random(n)),S['7-5']+.6,-31)
    amb(S['7-6']-1.,S['7-7']+.8,250,1800,-34,.5,1.2,1.2,.5,.4);[put(bird(fq,3),S['7-6']+t,-34,p) for t,fq,p in((.8,3200,.3),(3.6,2800,.7),(6.6,3500,.4))]
    amb(S['7-7']-1.4,S['7-8']+1.,90,900,-28,.5,1.6,1.4,.65,.22);n=int(1.2*SR);[put(np.sin(6.283*np.cumsum(150+40*np.sin(np.arange(n)/SR*4+j))/SR)*np.hanning(n)*.4,S['7-7']+1.+j*2.4,-34,.5) for j in range(2)]
    amb(S['7-8'],S['7-10'],60,260,-39,.5);t=S['7-8']+.4
    while t<E['7-8']-.8: put(brush(.6),t,-31,.5);t+=r.uniform(.7,1.2)
    for j in range(5): put(thump(.2,150),S['7-9']+.7+j*.5,-29,.4+.05*j)
    put(thump(.7,75),S['7-9']+6.4,-20);amb(S['7-10']-.8,S['7-12']+.4,120,520,-35,.5,1.2,1.2,.2,.3);[put(step(i),S['7-10']+.6+i*.9,-30,.4+.03*i) for i in range(6)];put(bell(3.4),S['7-10']+.3,-31,.6);put(bell(3.4),S['7-11']+.6,-32,.4)
    t=S['7-12']+.3
    while t<E['7-12']-.4: n=int(r.uniform(.14,.34)*SR);put(ns(n,2400,9000)*np.hanning(n)*(.6+.4*r.random(n)),t,-30,.54);t+=r.uniform(.24,.46)
    amb(S['7-13'],S['7-16'],60,260,-38,.5);amb(S['7-14'],S['7-15']+.6,140,480,-35,.5);[put(step(i),S['7-14']+.4+i*1.,-30-i,.5) for i in range(4)]
    amb(S['7-16']-1.6,E['7-17'],600,4200,-40,.5,2.,1.);amb(S['7-16']-1.,E['7-17'],140,700,-37,.5,1.5,1.);[put(bird(fq,k_),S['7-16']-.8+t,l,p) for t,fq,k_,p,l in((0,3300,3,.3,-33),(2.4,2800,2,.75,-34),(4.8,3600,3,.4,-34),(8.6,3100,3,.6,-33),(13.,3400,4,.35,-32),(16.4,2900,2,.7,-33))];put(uguisu(),a+8.4,-29,.6);put(bell(4.),a+2.9,-24,.5);put(riser(1.8),a+1.2,-31)
if __name__=='__main__': main(P,draw,END)
