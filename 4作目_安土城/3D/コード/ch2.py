"""第2章 巻き戻す"""
from film import *
CUTS=[('2-1',0,0,[],'復元イメージ'),('2-2',.6,.7,[('安土城 天主',.35,96,.24,.22)],'復元イメージ'),('2-3',.25,.4,[('1576年 着工',.16,80,.76,.18)],'イメージ'),('2-4',.25,.45,[('石垣 約22m｜当時の記録',.45,80,.80,.24)],'復元イメージ'),
('2-5',.25,.5,[('建物 約30m｜当時の記録',.35,66,.15,.18)],'復元イメージ'),('2-6',.25,.5,[('地上6階・地下1階',.05,76,.5,.90)],'復元イメージ'),('2-7',.3,.5,[('柱 204本｜当時の記録',.42,88,.5,.20)],'復元イメージ'),('2-8',.3,.45,[('ルイス・フロイス｜宣教師',.45,66,.25,.20)],'復元イメージ'),
('2-9',.25,.45,[('白と黒',.02,84,.145,.66),('赤、そして青',.52,72,.81,.30)],'復元イメージ'),('2-10',.25,.5,[('最上階は 金',.30,88,.5,.13)],'復元イメージ'),('2-11',.25,.5,[('金の飾り瓦',.55,76,.76,.80)],'復元イメージ'),('2-12',.3,.45,[('1577年｜城下町の決まりを出す',.30,76,.22,.18)],'イメージ'),
('2-13',.3,.5,[('正確な姿は 不明',.40,84,.5,.86)],''),('2-14',.25,.6,[],'復元イメージ'),('2-15',.4,.5,[('1579年5月',.02,88,.22,.20)],'復元イメージ'),('2-16',.3,.6,[('何のために？',.62,96,.5,.24)],'復元イメージ'),('2-17',.4,.9,[('1582年 元日',.55,104,.5,.30)],'イメージ')]
P,END=plan(CUTS,{'2-1':30.});P[0]['ld']=250
def G(cx,cy,sx,sy): return np.exp(-(((X-W*cx)/sx)**2+((Y-H*cy)/sy)**2))[...,None]
def proj(p,cam,tgt,lens):
    """世界の点を画面の位置へ"""
    a,b=np.array(cam,float),np.array(tgt,float);z=b-a;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(x,z);d=np.array(p,float)-a;f=lens/36*W;return W/2+f*(d@x)/(d@z),H/2-f*(d@y)/(d@z)
def soft(I,o,lv,B,w=.02): m=np.clip((lv-o)/w+.5,0,1)[...,None];return B*(1-m)+I*m
def rise(seed=9,n=170): return Emb(n,seed,(0,W,0,H),(.2,-5.),1)
def summit(N):
    """1-17の続き。火の粉を追って、画を引きながら上へ"""
    import ch1;S=Still('c16',pre=lambda a,d:a*np.minimum(1.,.045/np.maximum(cv2.GaussianBlur(a.max(2),(0,0),1.),1e-3))[...,None]);E=rise();E0=Emb(150,9,(420,860,60,460),(.0,1.),1);n1=ch1.P[-1]['n']
    for f in range(N):
        v=ease(f/N);z=2.6+.5*v;cy=.265-.045*v;S.z=(z,z);S.crop=(.5,max(cy,.5/z/1.1),1.);b=S(0)*np.array([1.,.95,.9],F)*.75*(1+.10*np.sin(f*.7)*np.sin(f*.31));x,y=S.xy(0);h=float(np.argmin(np.abs(y[:,0]-.235*S.h)));gl=np.exp(-(((X-W/2)/(150*z))**2+((Y-h)/(90*z))**2))[...,None]*np.array([.40,.095,.016],F);I=b+gl*(1+1.6*v);e=E.draw(I*0,f)*ease((f-10)/70)*np.clip(1.4-np.abs(X/W-.5)*2.2,0,1)[...,None];o=ch1.sparks(E0,n1+f,n1*.52,h,float(W/2),lambda q:q);yield I+e+o+cv2.GaussianBlur(o,(0,0),2.4)*1.4,f
def flash(I,a): return I+a*np.array([1.,.55,.2],F)
def draw(k,N):
    if k=='2-1':
        A,B_,C_,D_=150,85,235,73;sm=summit(A);c=fbm(9,10,4,W*2)
        for f in range(A):
            I,_=next(sm);J=grade(I,f,1.05,.24,1.08);last=J;yield J
        S=Seq('d1b',3);E=rise(5,120)
        for f in range(B_):
            I=S(f)*1.5;I=fog(I,S.D,8,60,(.20,.075,.03),.55);J=grade(E.draw(I,f),f,1.05,.24,1.05);q=ease(f/14);last2=J;yield last*(1-q)+J*q
        v=cv2.VideoCapture('o/fire_ch2.mp4');fr=[]
        while True:
            ok,im=v.read()
            if not ok: break
            fr.append(im)
        fr=fr[::-1];n=len(fr);keep=None
        for f in range(C_):
            j=min(n-1,int(f*n/C_));J=cv2.remap(fr[j],((X-W/2)/1.08+W/2).astype(F),((Y-H/2)/1.08+H/2).astype(F),cv2.INTER_CUBIC)[...,::-1].astype(F)/255;q=ease(f/14);last3=J;yield last2*(1-q)+J*q
        S=Seq('d1c',3);E=rise(6,50)
        for f in range(D_): J=grade(E.draw(S(f)*1.35,f)*1.,f,1.05,.26,1.05);q=ease(f/12);yield last3*(1-q)+J*q
        last4=J;M_=N-A-B_-C_-D_;S=Still('1b',(1.24,1.04),pan=(1.,0),crop=(.5,.44,.95));c=fbm(6,4,3)
        for f in range(M_):
            u=f/M_;I=S(1-(1-u)**2);sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),.8)[...,None];I=I*(1+sk*(c[...,None]*.6-.35));go=np.clip((I[...,1:2]-I[...,:1]*.38)/(I[...,:1]*.15+1e-3),0,1)*np.clip((I[...,:1]-I[...,2:]*2.6)/(I[...,:1]*.3+1e-3),0,1)*(1-sk);p=(f/M_*1.9-.35);fl=np.exp(-(((X-Y*.35-W*(-.1+1.0*p))/130)**2))[...,None];lit=ease((u-.02)*1.8);I=np.minimum(I,2.5)*(.16+.84*lit)*np.array([1,.9+.1*lit,.8+.2*lit],F);I=I*(1+go*.5*lit)+go*np.minimum(S.a.max(),I[...,:1]+.25)*fl*np.array([2.6,1.6,.5],F);J=grade(I,f,.85,.24,1.18);q=ease(f/14);yield last4*(1-q)+J*q
    elif k=='2-2':
        S=Still('d02',(1.12,1.0),pan=(-1.5,0),par=.25);c=fbm(9,8,4,W*2)
        for f in range(N): I=S(f/N);sk=cv2.GaussianBlur((S.D>3000).astype(F),(0,0),1.)[...,None];I=fog(I,S.D,260,2600,(1.0,.60,.34),.55);I=I*(1+sk*(c[:,int(f*.5):int(f*.5)+W][...,None]*.8-.4))+G(.93,.42,380,240)*np.array([.75,.36,.12],F);yield grade(I,f,.92,.28,1.14)
    elif k=='2-3':
        S=Seq('d03',6) if len(glob.glob('r/d03_*.exr'))>1 else Still('d03',(1.02,1.10),pan=(-2.4,0),par=.4);m=fbm(7,4,3,W*2,H)
        for f in range(N): I=(S(f) if isinstance(S,Seq) else S(f/N))*1.15;I=fog(I,S.D,10,70,(1.0,.62,.38),.62);n=m[:,int(f*1.1):int(f*1.1)+W]*np.clip(Y/H*2-.9,0,1)*.35;I=I*(1-n[...,None])+np.array([.95,.62,.40],F)*n[...,None];I=I+G(.86,.40,360,260)*np.array([.6,.32,.12],F);yield grade(I,f,.95,.30,1.08)
    elif k=='2-4':
        S=Still('d04',(1.,1.06));B=Still('d04b',(1.,1.06));O=Still('d04o',(1.,1.06));c=fbm(9,8,4,W*2)
        for f in range(N):
            u=f/N;a,b,o=S(u),B(u),O(u)[...,0];lv=.02+1.05*ease(u*1.35);h=np.clip((lv-o)/.05,0,1);dy=(1-h)**2*26*(o<lv+.02);o2=cv2.remap(o,X,(Y+dy).astype(F),1);I=soft(cv2.remap(a,X,(Y+dy).astype(F),1),o2,lv,b,.012);dust=np.exp(-((o-lv)/.05)**2)*(o<.97)*(o>.01);I=I+cv2.GaussianBlur(dust.astype(F),(0,0),9)[...,None]*np.array([.16,.13,.10],F)*(u<.75);yield grade(I*1.1,f,.98,.28,1.08)
    elif k=='2-5':
        S=Still('d05',(1.,1.05));B=Still('d05b',(1.,1.05));O=Still('d05o',(1.,1.05));q0=[proj(p_,(-46,-86,14),(9,0,27),25) for p_ in [(x,-4,z) for x in(27,41) for z in np.linspace(22,52,11)]]
        for f in range(N):
            u=f/N;a,b,o=S(u),B(u),O(u)[...,0];lv=.02+1.05*ease(u*1.7);I=soft(a,o,lv,b,.012);I=grade(I*1.05,f,.98,.28,1.08);z=(1+.05*u)*1.10;T_=lambda p_:((p_[0]-W/2)*z+W/2,(p_[1]-H/2)*z+H/2);L_=np.zeros((H,W),F);fi=np.zeros((H,W),F);g=ease((u-.40)*2.6);n=10*g
            for j in range(10):
                if j>=n: break
                a_,b_,c_,d_=[tuple(int(t*8) for t in T_(q0[i])) for i in(j,j+1,11+j+1,11+j)];al=min(1,n-j);cv2.fillPoly(fi,[np.array([a_,b_,c_,d_],np.int32)],.20*al,cv2.LINE_AA,3);cv2.polylines(L_,[np.array([a_,b_,c_,d_],np.int32)],True,.9*al,2,cv2.LINE_AA,3)
            I=I*(1-fi[...,None])+fi[...,None]*np.array([.75,.9,1.],F);I=np.clip(I+(L_+cv2.GaussianBlur(L_,(0,0),4)*.6)[...,None]*np.array([.75,.9,1.],F)*.8,0,1)
            if g>.2: x_,y_=T_(proj((34,-4,54),(-46,-86,14),(9,0,27),25));I=label(I,'10階建てのビル',44,x_/W,(y_-34)/H,int((u-.52)*N),N-1-f)
            yield I
    elif k=='2-6':
        S=Still('d06',(1.,1.08),crop=(.5,.5,1.05));B=Still('d06n',(1.,1.08),crop=(.5,.5,1.05));FL=[-3.2,0,7,12.2,17,21.8,27,33.]
        ys=[proj((0,0,22+a),(0,-104,33),(0,0,35.6),47)[1] for a in FL]
        for f in range(N):
            u=f/N;a,b=S(u),B(u);x,y=S.xy(u);yy=y/S.h*H;m=np.zeros((H,W),F)
            for i in range(7): on=ease((u-.06-.085*i)/.05)*(1+.5*np.exp(-max(0,(u-.06-.085*i))*30));m+=on*((yy<=ys[i])&(yy>ys[i+1]))
            m=cv2.GaussianBlur(m*(S.D<400),(0,0),1.2)[...,None];I=b*.8+(a-b*.6)*m*1.7;yield grade(np.maximum(I,0),f,1.1,.24,1.1)
    elif k=='2-7':
        S=Seq('d07b',6)
        for f in range(N): I=S(f*.78)*1.5;I=fog(I,S.D,6,60,(.16,.085,.035),.75);yield grade(I,f,1.1,.22,1.05)
    elif k=='2-8':
        S=Still('d08',(1.0,1.10),par=.35)
        for f in range(N):
            I=S(f/N)*1.15;dx=2.2*np.sin(f*.055);wv=np.clip((Y-H*.55)/130,0,1);sea=(S.D>25).astype(F);I=cv2.remap(I,(X+dx+wv*sea*2.4*np.sin(Y*.14+f*.2+X*.012)).astype(F),(Y+3.*np.sin(f*.05)).astype(F),1,borderMode=cv2.BORDER_REFLECT);I=fog(I,S.D,300,2600,(.95,.70,.50),.5);yield grade(I,f,.95,.28,1.1)
    elif k in('2-9','2-14'):
        S=Still('d09',(1.0,1.07) if k=='2-9' else (1.07,1.12))
        for f in range(N):
            u=f/N;I=S(u)*1.05
            if k=='2-9': p=1.02-1.05*ease(u*1.08);b=np.exp(-((Y/H-p)/.13)**2)[...,None];nd=(S.D<400)[...,None];I=I*(.42+.95*b+.55*(Y/H>p)[...,None]*(1-b));I=I+nd*b*np.array([.10,.07,.03],F)
            else:
                I=I*1.0;q=ease(u*2.2);E_=edges();I=I*q+(1-q)*(E_[0][...,None]*np.array([.9,.75,.5],F)+np.array([.012,.014,.022],F))
            yield grade(I,f,1.0,.26,1.12)
    elif k=='2-13':
        E_=edges();r=[(.93,1.06),(1.07,.95),(1.0,1.10),(.97,.90)]
        for f in range(N):
            u=f/N;am=1-.0*u;I=np.zeros((H,W,3),F)+np.array([.012,.014,.022],F)
            for i,(a,b) in enumerate(r):
                w=.5+.5*np.sin(f*.085+i*1.7);sx=1+(a-1)*(.6+.4*np.sin(f*.05+i))*2.0;sy=1+(b-1)*(.6+.4*np.sin(f*.06+i*2))*1.6;e=cv2.remap(E_[i%2],(W*.5+(X-W*.5)/sx).astype(F),(H*.96+(Y-H*.96)/sy).astype(F),1);I=I+(e*w*.55)[...,None]*np.array([.9,.75,.5],F)
            yield grade(I+E_[0][...,None]*.0,f,1.05,.2)
    elif k=='2-10':   # 金の最上階へ寄る。日の光が金の上を流れる
        S=Still('1b',(1.45,1.95),pan=(1.2,0),crop=(.5,.56,.95));c=fbm(6,4,3)
        for f in range(N):
            u=f/N;I=S(ease(u*1.02));sk=cv2.GaussianBlur((S.D>5e3).astype(F),(0,0),.8)[...,None];I=I*(1+sk*(c[...,None]*.6-.35));go=np.clip((I[...,1:2]-I[...,:1]*.38)/(I[...,:1]*.15+1e-3),0,1)*np.clip((I[...,:1]-I[...,2:]*2.2)/(I[...,:1]*.3+1e-3),0,1)*(1-sk);p=1.5*u-.25;gl=np.exp(-(((X-Y*.35-W*(-.1+1.0*p))/150)**2))[...,None];yield grade(np.minimum(I,2.5)*(1+1.3*gl*go),f,1.0,.27,1.15)
    elif k=='2-11':
        S=Still('d11',(1.06,1.12),pan=(5.5,-1.),par=.3)
        for f in range(N): I=S(f/N)*1.08;go=np.clip((I[...,:1]-I[...,2:]*2.2)/.3,0,1);fl=np.exp(-(((X-W*(-.1+1.3*f/N))/120)**2))[...,None];yield grade(I+go*fl*np.array([1.4,.9,.35],F),f,1.0,.28,1.12)
    elif k=='2-12':
        S=Seq('d12',6) if len(glob.glob('r/d12_*.exr'))>1 else Still('d12',(1.,1.13),par=.6)
        for f in range(N): I=(S(f) if isinstance(S,Seq) else S(f/N))*1.12;I=fog(I,S.D,40,900,(.80,.78,.74),.55);yield grade(I,f,1.0,.26,1.12)
    elif k=='2-15':
        S=Still('d09n',(1.,1.10))
        for f in range(N): u=f/N;I=S(u)*1.2;w=ease((u-.10)*5);l=np.clip((I[...,:1]-I[...,2:]*1.15)*4,0,1);l=cv2.GaussianBlur(l,(0,0),6)[...,None];I=I*(1-l*(1-w)*.93)*(1+w*.12*np.sin(f*.6)*l);yield grade(I,f,1.1,.22,1.08)
    elif k in('2-16','2-17'):
        S=Still('d16',(1.,1.));R7=Seq('7b',4);c=fbm(6,4,3)
        n16=[p['n'] for p in P if p['id']=='2-16'][0];n17=[p['n'] for p in P if p['id']=='2-17'][0];T_=n16+n17
        for f in range(N):
            g=f+(0 if k=='2-16' else n16);v=ease(g/(n16*1.02));z=1.10+.42*v;cy=.47+.17*v;S.z=(z,z);S.crop=(.5,min(cy,1-.5/z/1.1),1.);I=S(0)*1.5;x,y=S.xy(0);hy=.615*S.h;wv=np.clip((y-hy)/(S.h*.10),0,1);I=cv2.remap(I,(X+wv*4.*np.sin(Y*.13+g*.17+X*.01)).astype(F),(Y+wv*2.*np.sin(X*.045+g*.2)).astype(F),1,borderMode=cv2.BORDER_REFLECT)
            sn=ease((g-n16*.60)/(n16*.5))
            if k=='2-17':
                q=ease((f-n17*.10)/(n17*.55));J=R7(max(0,min(60,(f-n17*.2)*.55)));J=fog(J,R7.D,10,42,(.78,.83,.92),.8);qq=np.clip(q*1.9-(1-Y/H)*.9,0,1)[...,None];I=I*(1+q*1.0)*(1-qq)+J*qq*(.55+.45*q)
            if sn>.02: I=I*1.0;I=I*(1-sn)+snow(I,g,int(420),5,.85 if k=='2-17' else .5)*sn
            q=ease((f-n17*.10)/(n17*.55)) if k=='2-17' else 0.;yield grade(I,f,1.12-.20*q,.24+.03*q,1.06)
@functools.lru_cache(None)
def edges():
    S=Still('d09',(1.07,1.07));I=S(0);g=(np.clip(1-np.exp(-I.mean(2)*1.4),0,1)**.45*255).astype(np.uint8);d=S.D;m=cv2.dilate((d<250).astype(np.uint8),np.ones((5,5)))*(Y<H*.86).astype(np.uint8);e=cv2.Canny(cv2.GaussianBlur(g,(0,0),1.1),50,120).astype(F)/255*m;dd=(np.abs(cv2.Laplacian(np.log(np.clip(d,1,1e3)),cv2.CV_32F))>.05).astype(F)*m;a=np.clip(cv2.GaussianBlur(np.maximum(e*.55,dd),(0,0),.7)*1.4,0,1);b=np.clip(cv2.GaussianBlur(dd,(0,0),.8)*1.4,0,1);return a+cv2.GaussianBlur(a,(0,0),5)*.8,b+cv2.GaussianBlur(b,(0,0),5)*.8
def score(g,S,E,o):
    """時間が戻る所は逆に弦が寄せ、金が出る所で開く。2-13は細く、2-16で太鼓が戻る"""
    bed,shaku,koto,beat,LV=(g[k] for k in('bed','shaku','koto','beat','LV'));a=S['2-1']
    for q,c,x,h,t in ((0,'5',.44,.10,.40),(6.2,'Bb',.42,.18,.34),(9.8,'Gm',.48,.22,.44),(19.6,'A',.44,.30,.30),(22.6,'D',.54,.52,.0)): bed(a+q,a+{0:6.2,6.2:9.8,9.8:19.6,19.6:22.6,22.6:30.}[q],c,x,h,t)
    for k,c,x,h,t in (('2-2','Bb',.46,.40,0),('2-3','Gm',.40,.24,0),('2-4','Dm',.44,.20,.06),('2-5','F',.46,.32,0),('2-6','C',.42,.32,0),('2-7','Dm',.34,.16,0),('2-8','Gm',.34,.22,0),('2-9','F',.42,.34,0),('2-10','D',.50,.48,0),('2-11','G',.46,.42,0),('2-12','Bb',.40,.28,0),('2-13','Dsus',.22,.08,0),('2-14','Dm',.34,.24,0),('2-15','Bb',.36,.30,0),('2-16','Gm',.40,.26,.12),('2-17','Dm',.44,.22,.10)): bed(S[k],E[k],c,x,h,t)
    koto(a+22.8,'D4 F#4 A4 D5 - F#5 - D5 - A4 F#4 -',.55,60);koto(S['2-3']+.3,'G3 D4 Bb4 - A4 - G4 -',.5,52);koto(S['2-5']+.4,'F4 A4 C5 F5 - C5 -',.5,54);koto(S['2-9']+.2,'F4 - A4 C5 - A4 - F5',.5,54);koto(S['2-10']+.3,'D4 F#4 A4 D5 - F#5 - D5 A4',.5,60);koto(S['2-12']+.4,'F4 Bb4 D5 - C5 - Bb4',.5,52);koto(S['2-15']+.3,'Bb3 F4 Bb4 - D5 - C5',.5,50)
    beat(a,a+9.6,.75,60);beat(a+9.8,a+19.6,1.5,56);beat(S['2-2']+.2,S['2-7'],1.,54);beat(S['2-9'],S['2-13'],1.,52);beat(S['2-16']+.2,E['2-17']-.2,1.,56)
    shaku(a+23.2,(('A4',.6),('D5',1.4),('F#5',2.4)),62);shaku(S['2-7']+1.,(('D5',.6),('A4',2.2)),48);shaku(S['2-13']+.5,(('A4',.7),('G4',2.0)),46);shaku(S['2-15']+.4,(('D5',.6),('Bb4',2.)),50)
    LV+=[(o+2,-25),(o+12,-23.5),(o+21,-25.5),(o+25,-22),(S['2-2']+1,-26),(S['2-7'],-29),(S['2-10'],-25.5),(S['2-13'],-32),(S['2-15'],-29),(S['2-16'],-28),(S['2-17'],-26.5)]
def sfx(g,S,E,o):
    put,amb,bird,crumb,fire,ns,r,thump,riser,step,bell=(g[k] for k in('put','amb','bird','crumb','fire','ns','r','thump','riser','step','bell'));SR=48000;a=S['2-1']
    f=fire(20.5,1.4)[::-1];n=len(f);put(f*np.interp(np.arange(n)/n,(0,.12,.48,.8,1),(.35,.8,1.,.5,.02)),a-.6,-9);amb(a-.5,a+23,60,300,-30,.5,1.,3.)
    for t,d in((5.0,1.2),(8.6,1.2),(18.4,1.2),(21.4,1.2)): put(riser(d),a+t,-25)
    n=int(3.*SR);q=np.arange(n)/n;put(ns(n,90,700)*q**2.4,a+19.6,-20);put(thump(2.,38),a+22.6,-15);put(bell(3.),a+22.7,-27,.6)
    amb(a+21.5,S['2-13']+.5,140,1100,-38,.5,2.,2.)
    for t,fq,p,l in((24.,3200,.25,-34),(26.5,2800,.75,-36),(29.,3500,.4,-35)): put(bird(fq,3),a+t,l,p)
    def knock(): n=int(.22*SR);q=np.arange(n)/SR;return (np.sin(6.283*(620*q))*np.exp(-q*42)+ns(n,500,3500)*np.exp(-q*70)*.5)
    t=S['2-3']+.2
    while t<E['2-4']-.4: put(knock(),t,r.uniform(-34,-27),r.uniform(.25,.75));t+=r.uniform(.28,.62)
    for i in range(22): put(crumb(),S['2-4']+.3+i*.17,r.uniform(-34,-26),r.uniform(.3,.7))
    for i in range(7): put(thump(.5,64),S['2-6']+(.06+.085*i)*(E['2-6']-S['2-6']),-25)
    amb(S['2-7']-.5,S['2-8'],60,240,-34,.5,.8,1.);amb(S['2-8']-.6,S['2-9']+.8,120,700,-33,.5,1.2,1.2,.6,.4)
    for i in range(5): put(step(i),S['2-7']+.8+i*1.1,-31,.5)
    amb(S['2-12']-.6,S['2-13']+.3,250,1400,-36,.55,1.,1.,.4,.6);amb(S['2-13']-.3,S['2-16']+1,60,240,-38,.5)
    amb(S['2-15']-.4,S['2-17']+1,3800,5200,-46,.3,1.,2.,.6,2.2);amb(S['2-17']-1.4,E['2-17']+1.5,90,600,-33,.5,2.2,1.2)
    for i in range(6): put(thump(.18,130),S['2-17']+.8+i*.55,-30,.46)
if __name__=='__main__': main(P,draw,END)
