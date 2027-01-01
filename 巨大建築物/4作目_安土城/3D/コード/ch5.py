"""第5章 13日間"""
from film import *
from ch4 import zoomed,proj
CUTS=[('5-1',2.2,.6,[('6月2日 京都｜本能寺の変',.10,92,.24,.24)],'復元イメージ'),('5-2',.3,.5,[('安土へ 急報',.40,84,.23,.20)],'イメージ'),('5-3',.3,.5,[('留守役 蒲生賢秀',.28,72,.24,.22)],'イメージ'),('5-4',.4,.5,[('6月3日',.02,76,.22,.20),('「火をかけて」',.70,84,.76,.24)],'イメージ'),
('5-5',.3,.8,[('「焼くことは できない」（要約）',.82,64,.5,.84)],'イメージ'),('5-6',.3,.7,[('1度目は 燃えなかった',.34,72,.5,.22)],'イメージ'),('5-7',.3,.5,[('6月5日｜明智光秀が入城',.03,84,.22,.22)],'イメージ'),('5-8',.3,.5,[('蔵が 開かれた',.52,76,.76,.22)],'イメージ'),
('5-9',.3,.6,[('見せる城 → 奪われる城',.30,64,.5,.86)],'イメージ'),('5-10',.3,.6,[('6月13日｜山崎の戦い',.02,84,.19,.22)],'イメージ'),('5-11',.3,.5,[('守将 明智秀満',.52,80,.76,.22)],'イメージ'),('5-12',.3,.6,[('14日 未明（研究者の説）',.62,60,.5,.16)],'イメージ'),
('5-13',.3,.7,[('だれが 残っていた？',.30,72,.31,.24)],'イメージ'),('5-14',.3,1.2,[('14日 〜 15日 未明',.20,76,.5,.20)],'復元イメージ'),('5-15',0,0,[],'炎上（復元イメージ）'),('5-16',.8,.8,[('約3年 → 一夜',.45,88,.5,.20)],'復元イメージ'),('5-17',.4,1.2,[('6月16日｜秀吉たちが入城',.04,76,.24,.22)],'イメージ')]
P,END=plan(CUTS,{'5-15':30.},tight=True)
def akari(I):
    """門の奥の四角い灯りを、にじむ丸い灯りにする"""
    m=((I[...,0]>I[...,2]*1.8)&(I[...,0]>.35)&(np.abs(X-W*.5)<W*.12)&(np.abs(Y-H*.48)<H*.14)).astype(F);n=float(m.mean())*W*H
    if n<20: return I
    x,y=float((m*X).mean()/m.mean()),float((m*Y).mean()/m.mean());r=n**.5*.5;k=np.clip(cv2.GaussianBlur(cv2.dilate(m,np.ones((9,9))),(0,0),1.5),0,1);b=1-np.clip(cv2.dilate(m,np.ones((13,13))),0,1);w=cv2.GaussianBlur(b,(0,0),12)[...,None]+1e-4;I=I*(1-k[...,None])+cv2.GaussianBlur(I*b[...,None],(0,0),12)/w*k[...,None]
    q=np.sqrt(((X-x)/(r*.62))**2+((Y-y)/(r*.92))**2);return I+np.clip(1.25-q,0,1)[...,None]*np.array([1.5,.85,.32],F)+np.exp(-(q/2.2)**2)[...,None]*np.array([.42,.17,.045],F)+np.exp(-(q/6)**2)[...,None]*np.array([.10,.04,.012],F)
def naka(I,D):
    """門の奥の白い建物を、夜の闇に沈める。灯りだけ残す"""
    m=cv2.GaussianBlur(((D>30)&(D<60)).astype(F),(0,0),1.5)[...,None];l=np.clip(I[...,:1]-I[...,2:]*1.15,0,1);return I*(1-m)+(I*.16+l*np.array([.55,.30,.12],F)+np.array([.008,.011,.018],F))*m
def draw(k,N):
    if k=='5-1':
        S=Still('h01',(1.20,1.05),crop=(.5,.48,1.));Q=Still('g14r',(1.1,1.1));c=fbm(6,4,3,W*2)
        for f in range(N):
            u=f/N;I=S(u)*1.5;sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),1.)[...,None];n=c[:,int(f*.45):int(f*.45)+W][...,None];I=I*(1+sk*(n*1.0-.55));I=shim(I,f,H*.70,H*.86,3.);q=ease((f-4)/50)
            if q<1: z=1.1;b=Q(0)*1.35*(1+.1*np.sin(f*.7));I=b*(1-q)+I*q
            yield grade(I,f,1.02,.25,1.10)
    elif k=='5-2':
        A=Still('d12n',(1.,1.07),par=.6);B=Still('d12m',(1.,1.07),par=.6);r=np.random.default_rng(4);J=r.uniform(-.09,.09,(2,64)).astype(F);c=fbm(5,3.4,3,W*2)
        for f in range(N):   # 灯りが手前から城へ向かって、次々にともる
            u=f/N;a=A(u);b=B(u);D_=np.clip(B.D,1,400);q=np.log(D_/5.)/np.log(150/5.);sd=(X>W*(.452+.0*u)).astype(np.int32);t_=.06+.62*q+J[sd,np.clip((D_/6.5).astype(np.int32),0,63)];m=np.clip((u-t_)/.035,0,1);m=cv2.GaussianBlur((m*m*(3-2*m)).astype(F),(0,0),2.)[...,None]
            fk=1+.07*np.sin(f*.83)+.05*np.sin(f*1.37+1);I=a*1.5+np.maximum(b-a,0)*m*1.9*fk;I=I*(1+(B.D>5e3).astype(F)[...,None]*(c[:,int(f*.5):int(f*.5)+W][...,None]*.8-.45));yield grade(I,f,1.04,.27,1.05)
    elif k=='5-3':
        S=Any_('h03',4,(1.,1.10),pan=(-2,0),par=.5)
        for f in range(N): I=S(f,N,1.)*1.4;yield grade(I*(1+.05*np.sin(f*.8)*np.sin(f*.3)),f,1.08,.26,1.05)
    elif k in('5-4','5-5'):
        S=Any_('h04' if k=='5-4' else 'h05',4,(1.,1.0));fl=flames(300,420,[(150,392,7,9,1.25)],40,6,cool=.034)
        for f in range(N):
            u=f/N;I=S(f,N,.62 if k=='5-5' else 1.)*1.35;q=.92+.06*np.sin(f*.61)*np.sin(f*.23+1)+.04*np.sin(f*1.7);dim=1-.55*ease((u-.30)*2.4) if k=='5-5' else 1.;I=I*q*dim;z=(1.0+.22*ease(u)) if k=='5-4' else 1.22-.10*u
            fx,fy=proj((.047,0,.188),(-.06,-.52,.24),(.02,0,.185),50 if k=='5-4' else 42)
            if not S.mv: fx,fy=(fx-W/2)*1.1+W/2,(fy-H/2)*1.1+H/2
            I=I+(np.exp(-(((X-fx)/150)**2+((Y-fy)/170)**2))*.10*q*dim)[...,None]*np.array([1.,.46,.13],F)
            # 灯明の炎。しずく形で、ゆっくり傾く
            t=6*np.sin(f*.17)+2.*np.sin(f*.53);h=(92+7*np.sin(f*.4))*(.62+.38*dim);v=np.clip((fy+16-Y)/h,0,1);cx=fx+t*v*v;ww=13.*np.sin(np.pi*np.clip(v,0,1)**.62)**.9+.01;m=np.clip((ww-np.abs(X-cx))/2.4+.4,0,1)*(Y<fy+16)*(Y>fy+16-h);m=cv2.GaussianBlur(m.astype(F),(0,0),1.3)[...,None];co=np.array([1.5,.98,.42],F)*(1-v[...,None]*.25)+np.array([-.9,-.5,.35],F)*np.clip(1-v[...,None]*7,0,1)
            hand=(S.D<.50)[...,None]*1. if k=='5-5' else 0.
            I=I*(1-m)+co*m*(.55+.45*dim) if True else I
            yield grade(zoomed(I,z,.5+.05*(z-1)/.22*.5,.5),f,1.05,.26,1.08)
    elif k=='5-6':
        S=Any_('h06',4,(1.,1.12),par=.8)
        for f in range(N): I=S(f,N,.72)*1.5;yield grade(I,f,1.08,.26,1.05)
    elif k=='5-7':
        S=Any_('h07',4,(1.,1.10),pan=(2,0),par=.8)
        for f in range(N): I=S(f,N,.8)*1.1;I=fog(I,S.D,12,70,(.86,.82,.76),.40);yield grade(bob(I,f,a=3.),f,1.0,.28,1.10)
    elif k=='5-8':
        S=Still('h08',(1.,1.14),par=1.1)
        for f in range(N): I=S(f/N)*1.15;d=drift(fbm(5,20,12,W*2,H*2),f,.5,-.2);yield grade(I+(np.clip(d-.55,0,1)*.10)[...,None]*np.array([1,.8,.5],F),f,1.02,.28,1.08)
    elif k=='5-9':
        S=Still('h09',(1.12,1.0),par=.7)
        for f in range(N): yield grade(S(f/N)*1.35,f,1.05,.30,.92)
    elif k=='5-10':
        S=Still('h10b',(1.,1.09),par=.9);r=np.random.default_rng(3);R_=np.column_stack([r.uniform(0,W,520),r.uniform(0,H,520),r.uniform(.3,1,520)])
        for f in range(N):
            I=S(f/N)*1.55;I=fog(I,S.D,7,40,(.46,.54,.58),.42);e=np.zeros((H,W),F)
            for x,y,s in R_: yy=(y+f*46*s)%(H+80)-40;xx=(x-f*7*s)%W;cv2.line(e,(int(xx*8),int(yy*8)),(int((xx-6*s)*8),int((yy+42*s)*8)),float(.42*s),1,cv2.LINE_AA,3)
            fl=1.6*np.exp(-((f-N*.40)/2.2)**2)+.9*np.exp(-((f-N*.40-7)/2.8)**2);I=I*(1+fl);yield grade(I+cv2.GaussianBlur(e,(0,0),.7)[...,None]*np.array([.62,.70,.76],F)*(1+fl*.6),f,1.0,.30,.90)
    elif k=='5-11':
        S=Any_('h11',3,(1.,1.10),par=.6)
        for f in range(N): I=S(f,N,.9)*1.6;yield grade(I*(1+.04*np.sin(f*.7)*(I[...,:1]>I[...,2:]*1.3)),f,1.08,.25,1.05)
    elif k=='5-12':
        S=Any_('h12',3,(1.,1.06),pan=(3,0),par=.8)
        for f in range(N): I=np.minimum(S(f,N,.62)*1.4,.55);I=fog(I,S.D,14,900,(.34,.36,.46),.42);yield grade(I,f,1.02,.27,1.02)
    elif k=='5-13':
        S=Still('h13',(1.,1.18),par=.8,crop=(.5,.48,.97));r=np.random.default_rng(8)
        for f in range(N): I=S(ease(f/N))*1.7;I=akari(naka(fog(I,S.D,16,90,(.10,.13,.20),.55),S.D));yield grade(I*(1+.12*np.sin(f*.5)*np.sin(f*.21)*(I[...,:1]>I[...,2:]*1.4)),f,1.1,.24,1.0)
    elif k=='5-14':
        S=Still('h14',(1.10,1.16),crop=(.5,.47,1.));c=fbm(7,3.4,2.6,W*2)
        for f in range(N):
            u=f/N;I=S(u)*1.9;sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),1.)[...,None];n=c[:,int(f*2.4):int(f*2.4)+W][...,None];cv=ease(u*1.25);mx,my=W*.74,H*.20;moon=np.clip((26-np.hypot(X-mx,Y-my))/1.5,0,1)[...,None];hz=np.exp(-(((X-mx)/170)**2+((Y-my)/140)**2))[...,None];cl=np.clip(n*1.7-.75+cv*1.0,0,1);I=I+sk*((moon*.85+hz*.10)*(1-cl*.985)+hz*cl*(1-cl)*.35)*np.array([.86,.90,1.],F);I=I*(1-sk*cl*.55);I=shim(I,f,H*.72,H*.88,3.2);yield grade(I*(1-.62*cv),f,1.05,.24,.95)
    elif k=='5-15': yield from fire30(N)
    elif k=='5-16':
        S=Still('h16',(1.06,1.0),crop=(.5,.47,1.));m=fbm(9,8,9,W,H*2)
        for f in range(N):
            u=f/N;I=S(u)*1.05;I=fog(I,S.D,700,3000,(.72,.70,.70),.40);x,y=S.xy(u);hx=float(np.argmin(np.abs(x[0]-.477*S.w)));hy=float(np.argmin(np.abs(y[:,0]-.415*S.h)))
            for i,(dx,ww) in enumerate(((-34,50),(4,86),(40,56))): I=smoke(I,f+i*60,np.roll(m,i*200,1),hx+dx,hy+10,ww*1.9,330,(.17,.16,.165),.92,90)
            yield grade(shim(I,f,H*.72,H*.88,2.),f,1.0,.24,.72)
    elif k=='5-17':
        S=Still('h17',(1.,1.));KE=((.503,.700,330,15,.60,0.),(.215,.655,230,11,.42,2.),(.835,.640,220,10,.40,4.),(.660,.600,150,7,.30,5.))
        for f in range(N):   # 遠くの人影から、手前の細い煙だけへ寄る
            u=f/N;I=S(0)*1.25;I=fog(I,S.D,6,46,(.60,.58,.57),.42);q=ease((u-.36)*1.75);z=1.03+.05*u+1.05*q;cx,cy=.5+.003*q,.5+.085*q
            for x,y,h,w,k_,sd in KE: I=kemuri(I,f,W*x,H*y,h,w,k_,seed=sd)
            yield grade(zoomed(I,z,cx,cy),f,1.02,.27,.80)
def fire30(N):
    """暗い天主の奥の火 → 窓が順に赤くなる → 金の最上階 → 鐘 → 山の全景。区切りは重ねてつなぐ"""
    T=[int(x*24) for x in(5.5,10.5,5.,4.,5.)];T[-1]=N-sum(T[:4])
    def seg(i,n):
        if i==0:
            S=Still('g01',(1.14,1.26),par=.8);fl=flames(560,460,[(200+j*32,440,18,13,1.05) for j in range(6)],10,8,cool=.022);E=Emb(26,4,(420,860,120,500),(.2,-2.))
            for f in range(n):
                u=f/n;t,s=next(fl);g=ease(u*1.1);I=S(u)*.10*(1+.0*g);L=np.exp(-(((X-W*.5)/(200+330*g))**2+((Y-H*.60)/(180+260*g))**2))[...,None];I=I+S(u)*L*np.array([1.7,.50,.14],F)*(.25+1.6*g)*(1+.12*np.sin(f*.9)*np.sin(f*.37));sc=.30+.62*g;h_,w_=int(460*sc),int(560*sc);r=addfire(I,t*(.45+.55*g),s,int(W*.5-w_/2),int(H*.655-h_),1.,.7,.10,sc);m=np.clip((Y-H*.655)/6,0,1)[...,None];rf=cv2.flip(r,0);yy=(2*H*.655-Y).astype(F);rf=cv2.remap(r,(X+3*np.sin(Y*.2+f*.3)).astype(F),yy,1);I=r*(1-m)+(r*.9+np.maximum(rf-I,0)*.22)*m
                yield grade(E.draw(I,f)*1.0 if g>.5 else I,f,1.08,.24,1.10)
        if i==1:
            v=cv2.VideoCapture('o/fire_ch2.mp4');L_=int(v.get(7));p=-1;im=None
            for f in range(n):
                j=min(L_-1,int(f*L_/n))
                while p<j:
                    ok,q=v.read();p+=1
                    if ok: im=q
                z=1.08+.05*f/n;yield np.clip(zoomed(im[...,::-1].astype(F)/255,z,.5,.5),0,1)
        if i==2:
            S=Still('g14r',(1.,1.13),par=.6);A=flames(420,620,[(60+j*34,600,22,16,1.2) for j in range(9)],70,5,cool=.013);B=flames(420,620,[(60+j*34,600,22,16,1.2) for j in range(9)],70,9,cool=.013);E=Emb(90,6,v=(.4,-4.),sz=2)
            for f in range(n):
                u=f/n;I=S(u)*1.7*(1+.12*np.sin(f*.9)*np.sin(f*.33));a,s=next(A);b,s2=next(B);I=addfire(I,a,s,-150,H-640,1.,.6,.10,1.05);I=addfire(I,b,s2,W-300,H-640,1.,.6,.10,1.05);h=fbm(5,6,8);dx=5*np.sin(Y*.05-f*.5+h*8);I=cv2.remap(I,(X+dx*np.clip(1-Y/H,0,1)).astype(F),Y,1,borderMode=cv2.BORDER_REFLECT);yield grade(E.draw(I,f),f,1.05,.26,1.14)
        if i==3:
            S=Any_('h15b',2,(1.,1.06),par=.3);A=flames(640,520,[(40+j*40,505,30,16,1.2) for j in range(15)],70,12,cool=.012);E=Emb(120,7,v=(.6,-5.),sz=2)
            for f in range(n): I=S(f,n,1.)*1.25*(1+.14*np.sin(f*.9)*np.sin(f*.41));a,s=next(A);I=addfire(I,a,s,-60,H-430,1.,.6,.13,2.2);j=2.;yield grade(E.draw(shake(I,j*np.cos(f*1.7),j*np.sin(f*2.2),1.01),f),f,1.03,.27,1.12)
        if i==4:
            S=Still('h14',(1.42,1.16),crop=(.5,.46,1.));A=flames(360,460,[(90+j*26,430,20,20,1.2) for j in range(8)],80,3,cool=.012);E=Emb(110,9,(430,850,0,330),(.8,-1.6));m=fbm(9,7,9,W,H*2)
            for f in range(n):
                u=f/n;z=1.42-.26*u;S.crop=(.5,.46+.02*u,1.);I=S(u)*.9;x,y=S.xy(u);hx=float(np.argmin(np.abs(x[0]-.477*S.w)));hy=float(np.argmin(np.abs(y[:,0]-.42*S.h)));a,s=next(A);sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),1.)[...,None]
                L=np.exp(-(((X-hx)/(330*z))**2+((Y-hy)/(190*z))**2))[...,None]*(1+.1*np.sin(f*.8));I=I*(1+L*np.array([2.,.4,.0],F))+L*np.array([.42,.10,.018],F)*(.35+.65*sk);I=smoke(I,f,m,hx+20,hy-40,150*z,520,(.16,.06,.03),.85,160);sc=.62*z;I=addfire(I,a,s,int(hx-180*sc),int(hy+34*z-460*sc),1.05,.4,.20,sc);rf=np.exp(-((X-hx)/(90*z))**2)*np.clip((Y-H*.80)/60,0,1);rf=rf*(.6+.4*np.sin(Y*.35+f*.4+3*np.sin(X*.02)));yield grade(E.draw(I+rf[...,None]*np.array([.42,.11,.02],F),f),f,1.05,.24,1.10)
    last=None
    for i,n in enumerate(T):
        for f,J in enumerate(seg(i,n)):
            q=ease(f/14);yield J if last is None or q>=1 else last*(1-q)+J*q
        last=J
def score(g,S,E,o):
    """時計のような太鼓。日付が進むごとに間隔がつまる。炎で全部が鳴り、夜明けで弦だけが残る"""
    bed,shaku,koto,beat,LV=(g[k] for k in('bed','shaku','koto','beat','LV'));boom=g['boom']
    for k,c,x,h,t in (('5-1','A',.36,.06,.24),('5-2','Dm',.44,0,.34),('5-3','Gm',.36,.08,.12),('5-4','Eb',.34,0,.20),('5-5','Bb',.34,.22,0),('5-6','F',.32,.22,0),('5-7','Dm',.44,.10,.24),('5-8','Gm',.42,.10,.20),('5-9','Eb',.38,.10,.18),('5-10','Dm',.48,.10,.36),('5-11','Gm',.38,0,.24),('5-12','Dm',.46,.10,.38),('5-13','Dsus',.26,.06,.10),('5-14','A',.40,0,.34),('5-16','Dm',.26,.20,0),('5-17','Gm',.30,.18,0)): bed(S[k],E[k],c,x,h,t)
    a=S['5-15'];bed(a,a+5.5,'Dm',.46,0,.44);bed(a+5.5,a+11,'Bb',.60,.36,.56);bed(a+11,a+16,'Gm',.70,.52,.66);bed(a+16,a+21,'Eb',.78,.62,.70);bed(a+21,a+25,'A',.74,.66,.66);bed(a+25,E['5-15'],'Dm',.60,.50,.40)
    beat(S['5-1']+2.4,S['5-3'],1.2,54);beat(S['5-3'],S['5-7'],1.2,48);beat(S['5-7'],S['5-10'],1.,54);beat(S['5-10'],S['5-13'],.75,58);beat(S['5-13']+.2,S['5-14'],1.5,46);beat(S['5-14'],a+5.4,.75,58);beat(a+5.5,a+25,.5,66)
    for t in(5.5,11,16,21): boom(a+t,100)
    shaku(S['5-5']+.6,(('D5',.6),('Bb4',.7),('A4',2.)),50);shaku(a+8,(('D5',.5),('F5',2.)),70);shaku(a+16.4,(('G5',.5),('Eb5',2.4)),74);shaku(a+25.4,(('A4',.8),('D5',2.6)),62);shaku(S['5-16']+.9,(('F4',.8),('D4',2.4)),48);koto(S['5-17']+.5,'G3 D4 - Bb3 - A3 - G3',.6,44)
    LV+=[(o+2,-29),(S['5-2'],-26),(S['5-4'],-29),(S['5-6'],-30),(S['5-8'],-27),(S['5-10'],-25.5),(S['5-12'],-25.5),(S['5-13'],-30),(S['5-14'],-27),(a+4,-24),(a+12,-20),(a+22,-18.5),(a+27,-21),(S['5-16']+1,-30),(E['5-17'],-31)]
def sfx(g,S,E,o):
    put,amb,ns,r,thump,bell,step,fire,riser,coin,crumb=(g[k] for k in('put','amb','ns','r','thump','bell','step','fire','riser','coin','crumb'));SR=48000;a=S['5-15']
    amb(o-1.8,S['5-2']+.6,60,260,-35,.5,1.8,1.);amb(S['5-1'],S['5-2'],3800,5200,-47,.3,1.,1.,.6,2.2);put(bell(2.8),S['5-1']+.4,-24)
    amb(S['5-2']-1.2,S['5-3']+.4,250,1100,-27,.5,1.2,1.,.5,.8);amb(S['5-2']-.8,S['5-3']+.2,900,2800,-35,.5,1.,1.,.5,1.1)
    for i in range(14): put(thump(.22,120),S['5-2']+.2+i*.17+r.uniform(0,.08),r.uniform(-26,-19),r.uniform(.2,.8))
    for i in range(30): put(step(i),S['5-2']+.3+i*.19,r.uniform(-32,-26),r.uniform(.3,.7))
    for i in range(7): put(coin(),S['5-3']+.5+i*.72+r.uniform(0,.2),-32,.58)
    amb(S['5-3'],S['5-7'],60,240,-38,.5);f=fire(E['5-5']-S['5-4'],.25);put(f,S['5-4'],-33)
    n=int(1.6*SR);q=np.arange(n)/n;put(ns(n,140,800)*np.sin(q*np.pi)**1.2,S['5-6']+2.6,-24);put(thump(.7,70),S['5-6']+5.6,-15);[put(step(i),S['5-6']+.4+i*.8,-30-i*1.4,.5) for i in range(5)]
    amb(S['5-7']-1.,S['5-8']+.8,120,900,-31,.5,1.,1.,.4,.7);[put(thump(.2,95),S['5-7']+i*.27,r.uniform(-29,-23),r.uniform(.35,.65)) for i in range(20)];n=int(5.5*SR);put(ns(n,300,1400)*np.clip(np.sin(np.arange(n)/SR*21)**2,0,1)*.7*np.hanning(n),S['5-7'],-32)
    for i in range(8): put(coin(),S['5-8']+4.4+i*.42+r.uniform(0,.15),r.uniform(-31,-25),r.uniform(.3,.7))
    amb(S['5-8'],S['5-10'],60,300,-36,.5);put(thump(1.,52),S['5-9']+.2,-20)
    amb(S['5-10']-1.4,S['5-11']+1.2,1500,8000,-27,.5,1.4,1.6,.12);amb(S['5-10']-1.,S['5-11']+1.,200,900,-33,.5)
    n=int(3.4*SR);q=np.arange(n)/SR;put(ns(n,35,240)*np.exp(-q*1.1)*np.minimum(1,q*9)*(1+.5*np.sin(q*17)),S['5-10']+.40*(E['5-10']-S['5-10'])+.5,-13)
    def gallop(t0,t1,l0,l1,p0=.5,p1=.5,rate=.46):
        t=t0
        while t<t1:
            u=(t-t0)/(t1-t0)
            for d,v in((0,0),(.09,-2),(.20,-1)): put(thump(.13,88)+ns(int(.13*SR),200,1500)*np.exp(-np.arange(int(.13*SR))/SR*50)*.35 if len(thump(.13,88))==int(.13*SR) else thump(.13,88),t+d+r.uniform(0,.012),l0+(l1-l0)*u+v,p0+(p1-p0)*u)
            t+=rate
    g['gallop']=gallop;gallop(S['5-10']+.3,E['5-10']-.3,-27,-24,.25,.7);gallop(S['5-11']-.6,E['5-11']-2.5,-33,-21,.6,.5)
    for i in range(4): gallop(S['5-12']-.4+i*.13,E['5-12']+.4,-27-i,-29-i,.3+i*.1,.7-i*.05,.44+i*.01)
    amb(S['5-12'],S['5-13']+.6,150,900,-33,.5);amb(S['5-13']-.4,S['5-15']+3,120,800,-31,.5,1.5,2.,.55,.3);n=int(2.*SR);q=np.arange(n)/SR;put(np.sin(6.283*(190+30*np.sin(q*5))*q)*np.hanning(n)*.3+ns(n,400,1200)*np.hanning(n)*.12,S['5-13']+1.6,-33,.62)
    f=fire(31.5,1.5);n=len(f);put(f*np.interp(np.arange(n)/n,(0,.12,.35,.7,.9,1),(.03,.22,.6,1.,.6,0)),a+.2,-6);amb(a+4,a+31,35,180,-21,.5,4.,3.)
    for t in(5.,11.,16.,21.): put(thump(2.,36),a+t+.5,-13)
    for i in range(60): put(crumb(),a+7+r.uniform(0,20),r.uniform(-28,-17),r.uniform(.15,.85))
    for i in range(6): put(bell(1.6),a+21.+i*.36,-19+r.uniform(-2,1),.5)
    put(bell(4.),a+24.6,-15,.5);put(thump(1.6,44),a+24.6,-12)
    amb(a+27,E['5-17']+2,90,500,-33,.5,2.5,2.);[put(step(i),S['5-17']+.3+i*.75,-28,.45+.1*(i%2)) for i in range(9)];[put(crumb(),S['5-17']+r.uniform(.3,7),-32,r.uniform(.3,.7)) for i in range(18)]
if __name__=='__main__': main(P,draw,END)
