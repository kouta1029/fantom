"""第4章 客の上にあった部屋"""
from film import *
CUTS=[('4-1',2.2,.5,[('黒漆',.42,120,.24,.30)],'復元イメージ'),('4-2',.3,.6,[('狩野永徳｜絵師',.52,80,.80,.22)],'絵は自作のイメージ'),('4-3',.3,.7,[('花鳥の間',.25,72,.5,.88)],'絵は自作のイメージ'),('4-4',.3,.7,[('竜虎',.52,110,.5,.50)],'絵は自作のイメージ'),
('4-5',.3,.6,[('絵は なし',.24,80,.76,.24)],'復元イメージ'),('4-6',.3,.7,[],'イメージ'),('4-7',.3,.7,[('八角形｜朱と金',.08,88,.22,.24)],'復元イメージ'),('4-8',.3,.5,[('約6m四方',.62,84,.24,.26)],'復元イメージ'),('4-9',0,0,[],'復元イメージ'),
('4-10',.3,.6,[('鐘 12',.66,96,.22,.26)],'復元イメージ'),('4-11',.4,1.0,[('記録は 見つからず',.60,68,.5,.86)],'復元イメージ'),('4-12',.3,.6,[('吹き抜け説｜未確定',.34,72,.80,.24)],'復元イメージ'),('4-13',.4,1.2,[('残り 5か月半',.62,96,.5,.26)],'イメージ')]
P,END=plan(CUTS,{'4-9':26.},tight=True)
def stroke(A,pts,w0,w1,v=1.,seed=0):
    """墨の線。太さが変わり、かすれる"""
    p=np.array(pts,float);n=max(8,int(np.hypot(*np.diff(p,axis=0).T).sum()/3));t=np.linspace(0,len(p)-1,n);x=np.interp(t,range(len(p)),p[:,0]);y=np.interp(t,range(len(p)),p[:,1]);k=max(1,n//(len(p)*2));ker=np.ones(2*k+1)/(2*k+1);x=np.convolve(np.pad(x,k,'edge'),ker,'valid');y=np.convolve(np.pad(y,k,'edge'),ker,'valid')
    for i in range(n): u=i/(n-1);w=(w0+(w1-w0)*u)*(.35+.65*min(1,8*u,8*(1-u)+.2));cv2.circle(A,(int(x[i]*8),int(y[i]*8)),int(max(.6,w)*8),float(v),-1,cv2.LINE_AA,3)
PW,PH=2720,800
def layers(): return np.zeros((PH,PW),F),np.zeros((PH,PW,3),F),np.zeros((PH,PW),F)   # 墨、色、色の濃さ
@functools.lru_cache(None)
def painting(kind):
    k,c,a=layers();r=np.random.default_rng({'ume':5,'tori':8,'ryu':3,'tora':4}[kind])
    def dab(x,y,s,col,al=1.): cv2.circle(c,(int(x*8),int(y*8)),int(s*8),tuple(map(float,col)),-1,cv2.LINE_AA,3);cv2.circle(a,(int(x*8),int(y*8)),int(s*8),float(al),-1,cv2.LINE_AA,3)
    def flower(x,y,s,col):
        for i in range(5): q=i*1.257+r.uniform(0,.3);dab(x+s*.62*np.cos(q),y+s*.62*np.sin(q),s*.50,np.array(col)*r.uniform(.85,1.08))
        dab(x,y,s*.24,(.80,.55,.12))
    if kind=='ume':
        def br(x,y,an,l,w,d):
            pts=[(x,y)];
            for i in range(4): an+=r.uniform(-.38,.38);x+=np.cos(an)*l/4;y+=np.sin(an)*l/4;pts.append((x,y))
            stroke(k,pts,w,w*.62,.92)
            if d==0: return
            for i in range(r.integers(2,4)): px,py=pts[r.integers(2,5)];br(px,py,an+r.choice((-1,1))*r.uniform(.4,1.15),l*r.uniform(.5,.8),w*.50,d-1)
            if d<=2:
                for i in range(5): px,py=pts[r.integers(1,5)];flower(px+r.uniform(-26,26),py+r.uniform(-26,26),r.uniform(12,20),(.92,.88,.80) if r.random()<.72 else (.72,.10,.08))
        br(260,820,-.75,620,34,4);br(700,560,-.35,560,22,4);br(1650,30,.55,620,24,4);br(2500,820,-2.2,520,26,4)
        for x0,y0 in((1180,690),(2100,650)): stroke(k,[(x0,y0),(x0+120,y0-50),(x0+280,y0-10),(x0+330,y0+110)],16,22,.8)
    if kind=='tori':
        for i in range(150): x=r.uniform(-60,PW+60);h_=r.uniform(170,430);b=r.uniform(-190,190);stroke(k,[(x,810),(x+b*.2,810-h_*.6),(x+b*.62,810-h_*.95),(x+b,810-h_*.86)],7,1.4,r.uniform(.45,.9))
        for i in range(30): x,y=r.uniform(60,PW-60),r.uniform(430,740);stroke(k,[(x,800),(x+r.uniform(-20,20),(y+800)/2),(x,y)],3,2,.8);flower(x,y,r.uniform(13,22),[(.90,.87,.80),(.60,.12,.08),(.26,.28,.50)][r.integers(3)])
        br_=[(PW*.62,60),(PW*.74,130),(PW*.86,120),(PW+40,200)];stroke(k,br_,26,34,.95);[stroke(k,[(PW*q,110),(PW*q-60,190),(PW*q-130,210)],10,3,.9) for q in(.70,.78,.86,.93)];[flower(PW*q+r.uniform(-50,50),150+r.uniform(-60,90),r.uniform(14,22),(.92,.86,.82)) for q in np.linspace(.62,.99,40)]
    if kind in('ryu','tora'):
        from scipy.spatial import cKDTree
        yy,xx=np.mgrid[0:PH:2,0:PW:2].astype(F)
        def tube(P_,W0):
            """中心線P_に沿った胴。戻り値: 長さ方向(画素)、横方向(-1..1)、中か"""
            p=np.array(P_,float);t=np.linspace(0,len(p)-1,60);q=np.stack([np.interp(t,range(len(p)),p[:,i]) for i in(0,1)],1)
            for _ in range(3): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
            from scipy.interpolate import splprep,splev
            tc,_=splprep(p.T,s=0,k=3);q=np.stack(splev(np.linspace(0,1,700),tc),1);d=np.gradient(q,axis=0);l=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];n=np.stack([-d[:,1],d[:,0]],1)/np.hypot(*d.T)[:,None]
            ds,i=cKDTree(q).query(np.stack([xx.ravel(),yy.ravel()],1));v=((np.stack([xx.ravel(),yy.ravel()],1)-q[i])*n[i]).sum(1);wd=np.interp(l[i]/l[-1],np.linspace(0,1,len(W0)),W0);return l[i].reshape(xx.shape).astype(F),(v/wd).reshape(xx.shape).astype(F),(ds/wd<1).reshape(xx.shape)&(i.reshape(xx.shape)>0)&(i.reshape(xx.shape)<699),q,n,l
        def lay(kk,cc,m,al):
            u_=lambda z:cv2.resize(z.astype(F),(PW,PH),interpolation=cv2.INTER_CUBIC);M_=np.clip(u_(m.astype(F)),0,1);k[:]=k*(1-M_*.92)+np.clip(u_(kk),0,1)*M_;A_=M_*al;c[:]=c*(1-A_[...,None])+np.stack([u_(cc[...,j]) for j in range(3)],-1)*A_[...,None];a[:]=np.maximum(a,A_)
        def kumo_(n,sd):
            r2=np.random.default_rng(sd)
            for i in range(n):
                x,y,s_=r2.uniform(0,PW),r2.uniform(40,PH-40),r2.uniform(60,130)
                for j in range(3): t_=np.linspace(.2,4.9,26);stroke(k,[(x+(s_-j*15)*np.cos(q)*(1-q*.13),y+(s_-j*15)*.55*np.sin(q)*(1-q*.13)) for q in t_],4.5-j,1.4,.42)
    if kind=='ryu':   # 竜の胴。うろこ、背びれ、爪だけが見える
        kumo_(16,3)
        for P_,W0 in(([(-80,250),(380,120),(820,330),(1200,640),(1650,700),(2100,430),(2500,120),(2850,60)],(120,150,170,175,165,150,120)),([(1130,-120),(1230,140),(1480,330),(1860,250),(2120,60),(2300,-140)],(95,120,130,125,105,90))):
            L_,v,m,q,n,l=tube(P_,W0);w_=150.
            for i in range(26,690,13): p_=q[i]-n[i]*np.interp(l[i]/l[-1],np.linspace(0,1,len(W0)),W0);d_=(q[i]-q[i-8]);d_/=np.hypot(*d_);stroke(k,[p_,p_-n[i]*(30+14*(i%2))-d_*16,p_-n[i]*(46+20*(i%2))-d_*52],10,1.6,.85)
            row=(v+1)*5.2;j=np.floor(row);fx=((L_/44.+.5*(j%2))%1)-.5;fy=row-j;sc=np.hypot(fx*1.05,(fy-.0)*.95);arc=np.exp(-((sc-.56)/.070)**2)*(v<.52);bel=np.exp(-((((L_/34.)%1)-.5)/.10)**2)*(v>=.52);edge=np.clip((np.abs(v)-.93)/.05,0,1)+np.exp(-((v-.52)/.02)**2)
            sh=np.sqrt(np.clip(1-(v*.96+.12)**2,.05,1));kk=np.clip(arc*.85+bel*.6+edge*.95+(1-sh)*.45+.30*np.clip(.45-sc,0,1)*(v<.52),0,1);cc=np.where((v<.52)[...,None],np.array([.13,.20,.16],F),np.array([.58,.42,.20],F))*(.35+1.0*sh[...,None]);lay(kk,cc,m,.78)
    if kind=='tora':   # 竹やぶの虎。しま模様の背と尾だけが見える
        for i in range(26):
            x=r.uniform(0,PW);w_=r.uniform(9,17);b=r.uniform(-60,60)
            for sg in(-1,1): stroke(k,[(x+sg*w_,-20),(x+b*.5+sg*w_,400),(x+b+sg*w_,820)],2.2,2.2,.55)
            for q in range(6): y=q*140+r.uniform(0,60);stroke(k,[(x+b*y/800-w_,y),(x+b*y/800,y+6),(x+b*y/800+w_,y)],4,4,.7)
            for q in range(5): y=r.uniform(20,560);an=r.uniform(.2,2.9);stroke(k,[(x,y),(x+60*np.cos(an),y+44*np.sin(an)),(x+150*np.cos(an),y+120*np.sin(an))],9,.8,.62)
        def shima(P_,W0,pit,sd,al=.86):
            L_,v,m,q,n,l=tube(P_,W0);nn=fbm(sd,7,4,xx.shape[1],xx.shape[0])-.5;ph=L_/pit+nn*1.5+.55*np.abs(v)**1.6;t_=np.abs((ph%1)-.5);wd=.235*(1-.45*np.abs(v+.25))*(.8+nn*1.1);st=np.clip((wd-t_)/.035,0,1)*np.clip((.86-np.abs(v+.12))*6,0,1);fur=np.clip(fbm(sd+9,300,70,xx.shape[1],xx.shape[0])*1.5-.55,0,1);sh=np.sqrt(np.clip(1-(v+.18)**2*.8,.05,1));edge=np.clip((np.abs(v)-.955)/.04,0,1)
            cc=(np.array([.78,.34,.06],F)*(1-np.clip(v*1.5-.25,0,1))[...,None]+np.array([.80,.68,.48],F)*np.clip(v*1.5-.25,0,1)[...,None])*(.35+.85*sh[...,None]);lay(np.clip(st*.96+edge*.7+fur*.30+(1-sh)*.35,0,1),cc,m,al)
        shima([(1880,560),(2060,330),(2230,170),(2130,60),(1960,110),(1900,30)],(52,48,45,42,38,20),56,31)
        shima([(-260,820),(300,690),(900,640),(1400,650),(1900,720),(2400,900),(2800,1150)],(330,335,330,330,330,330,320),104,61)
    k=k*np.clip(.55+.75*fbm(9,190,60,PW,PH),0,1);return cv2.GaussianBlur(k,(0,0),1.1),cv2.GaussianBlur(c,(0,0),.8),cv2.GaussianBlur(a,(0,0),.8)
def proj(p,cam,tgt,lens):
    a,b=np.array(cam,float),np.array(tgt,float);z=b-a;z/=np.linalg.norm(z);x=np.cross(z,[0,0,1.]);x/=np.linalg.norm(x);y=np.cross(x,z);d=np.array(p,float)-a;f=lens/36*W;return W/2+f*(d@x)/(d@z),H/2-f*(d@y)/(d@z)
def onwall(I,kind,z=1.,cx=.5,cy=.5,dx=0.):
    """金の壁(y=3)に絵をのせる。光は3Dの絵のものを使う"""
    q=np.float32([proj(p,(0,-1.55,1.18),(0,3,1.10),30) for p in((-3.4,3,2.1),(3.4,3,2.1),(3.4,3,.1),(-3.4,3,.1))]);q[:,0]=(q[:,0]-W*cx)*z+W/2;q[:,1]=(q[:,1]-H*cy)*z+H/2
    M=cv2.getPerspectiveTransform(np.float32([[0,0],[PW,0],[PW,PH],[0,PH]]),q);k,c,a=[cv2.warpPerspective(i,M,(W,H),flags=1) for i in painting(kind)];l=I.max(2,keepdims=True);gold=np.clip((I[...,:1]-I[...,2:]*1.9)/(I[...,:1]*.25+1e-3),0,1);gold=cv2.GaussianBlur(gold,(0,0),2.)[...,None]
    a=a[...,None]*gold;k=k[...,None]*gold;I=I*(1-a*.9)+c*l*1.05*a*.9;return I*(1-k*.94)+np.array([.03,.025,.02],F)*l*k
def zoomed(I,z,cx=.5,cy=.5): return cv2.remap(I,((X-W/2)/z+W*cx).astype(F),((Y-H/2)/z+H*cy).astype(F),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def fires(I,f,k=.6):
    """部屋の奥の口から差す赤い光"""
    return I*(1+k*.18*np.sin(f*.7)*np.sin(f*.29+1))
def draw(k,N):
    if k=='4-1':
        S=Still('g01',(1.,1.14),par=.8)
        for f in range(N):
            u=f/N;I=S(ease(u))*1.45;q=ease(f/52);w=np.exp(-(np.abs(X/W-.5)/(.62-.40*ease(u*1.6)))**6)[...,None];cold=np.clip(I[...,2:]-I[...,:1]*.85,0,1);I=I-cold*np.array([.6,.8,1.],F)*(1-w)*.8;yield grade(np.maximum(I,0)*(.05+.95*q)+(1-q)*np.array([.004,.005,.008],F),f,1.1,.24,1.06)
    elif k in('4-2','4-3','4-4'):
        S=Still('g02' if k=='4-2' else 'g03',(1.,1.))
        for f in range(N):
            u=f/N;kd='ume' if k=='4-2' else 'tori' if k=='4-3' else ('ryu' if u<.46 else 'tora')
            if k=='4-2': z,cx,cy=1.10+.12*u,.40+.18*u,.50
            elif k=='4-3': z,cx,cy=1.16+.05*u,.47+.05*u,.52
            else: g=(u/.46 if u<.46 else (u-.46)/.54);z,cx,cy=1.55+.13*g,((.50+.03*g) if u<.46 else (.60-.03*g)),.50
            I=zoomed(S(0),z,cx,cy);I=onwall(I*1.5,kd,z,cx,cy)
            if k=='4-3':
                r=np.random.default_rng(12);e=np.zeros((H,W),F)
                for i in range(9):
                    bx=(r.uniform(.05,.95)*W+f*3.4*r.uniform(.8,1.3))%(W*1.2)-W*.1;by=H*r.uniform(.24,.50)+12*np.sin(f*.09+i);s=r.uniform(20,34);w=np.sin(f*.62+i*1.9);stroke(e,[(bx-s*1.1,by+4),(bx,by),(bx+s*.9,by-5)],3.4,2.2,.95)
                    for sg in(-1,1): stroke(e,[(bx,by),(bx-s*.42,by-w*s*.75*(1 if sg>0 else .7)),(bx-s*1.25,by-w*s*1.15*(1 if sg>0 else .75)+4)],4.4,1.,.92)
                l=I.max(2,keepdims=True);e=cv2.GaussianBlur(e,(0,0),.7)[...,None];I=I*(1-e*.92)+l*e*np.array([.05,.04,.035],F)
            fl=.86+.10*np.sin(f*.83)*np.sin(f*.31+1)+.05*np.sin(f*2.1);lx=(.05+.85*ease(u*1.1)) if k!='4-4' else .5+.16*np.sin(f*.05);L=np.exp(-(((X-W*lx)/(330 if k=='4-2' else 420))**2+((Y-H*.56)/(330 if k!='4-4' else 300))**2))[...,None];q=.55+.45*ease(f/14)
            yield grade(I*(.13+1.05*L*fl)*q*np.array([1.05,.95,.82],F),f,1.1,.28,1.08)
    elif k=='4-5':
        S=Any_('g06',8,(1.,1.18),par=1.2)
        for f in range(N): I=S(f,N)*1.5;I=fog(I,S.D,3,22,(.40,.44,.50),.30);m=np.clip(1-np.abs((X/W-.5)*1.2+(Y/H-.42)*.2)*2.6,0,1)[...,None]*np.clip(1-Y/H,0,1)[...,None]*.10;yield grade(I+m*np.array([.75,.85,1.],F),f,1.05,.28,.95)
    elif k=='4-6':
        S=Any_('g07',3,(1.,1.10),par=.5);E=Emb(20,8,v=(.0,-.35),box=None) if False else None
        for f in range(N): I=S(f,N,.8)*1.3;I=I*np.array([1.06,.86,.55],F);yield grade(I,f,1.1,.26,1.1)
    elif k=='4-7':
        S=Any_('g08',6,(1.,1.12),pan=(6,0),par=.8)
        for f in range(N): I=S(f,N,.9)*1.12;q=ease(f/10);yield grade(I*(1+(1-q)*1.6)+(1-q)*np.array([.5,.16,.05],F),f,1.,.27,1.14)
    elif k=='4-8':
        S=Any_('g10',4,(1.,1.16),par=1.)
        for f in range(N): I=S(f,N,96/N)*1.15;yield grade(I,f,1.0,.26,1.12)
    elif k=='4-9':
        T=[int(x*24) for x in(9.0,5.0,5.0,7.0)];T[-1]=N-sum(T[:3]);S=Any_('g10',4,(1.16,1.3),par=1.);c=fbm(9,8,4,W*2)
        def seg(i,n):
            if i==0:
                for f in range(n): v=f/n;I=S(f+96,N,1.) if S.mv else S(int(f*N/n),N);yield grade(I*1.15,f+130,1.0,.26,1.12)
            if i==1:
                Q=Still('g13',(1.,1.09),par=.6)
                for f in range(n): I=Q(f/n)*1.15;I=fog(I,Q.D,900,7000,(.98,.72,.50),.60);sk=(Q.D>8800).astype(F);sk=cv2.GaussianBlur(sk,(0,0),1.)[...,None];I=I*(1+sk*(c[:,int(f*.5):int(f*.5)+W][...,None]*.7-.35));yield grade(I,f,.95,.27,1.12)
            if i==2:
                Q=Still('1b',(1.0,1.20),pan=(1.8,0),crop=(.5,.47,1.))
                for f in range(n): I=Q(f/n)*1.05;p=1.5*f/n-.25;gl=np.exp(-(((X-Y*.3-W*(-.1+1.0*p))/130)**2))[...,None]*np.clip((I[...,:1]-I[...,2:]*2)/.4,0,1);yield grade(I*(1+.7*gl),f,1.,.27,1.15)
            if i==3:
                Q=Any_('g11',3,(1.,1.10),pan=(2,0),par=.5)
                for f in range(n): yield grade(Q(f,n)*1.12,f,1.0,.27,1.12)
        last=None
        for i,n in enumerate(T):
            for f,J in enumerate(seg(i,n)):
                q=ease(f/12);yield J if last is None or q>=1 else last*(1-q)+J*q
            last=J
    elif k=='4-10':
        S=Still('g12',(1.12,1.30),pan=(2.,0),par=.5,crop=(.43,.5,1.));Q=Any_('g11',3,(1.12,1.2),pan=(2,0),par=.5);A=int(N*.60)
        for f in range(N): yield grade((S(f/A)*1.12 if f<A else Q(f-A,N-A)*1.12),f,1.,.26,1.12)
    elif k=='4-11':
        S=Still('g14',(1.12,1.0),par=.5);c=fbm(9,8,4,W*2)
        for f in range(N): I=S(ease(f/N))*1.1;I=fog(I,S.D,900,7000,(.98,.74,.52),.55);yield grade(I,f,.98,.26,1.10)
    elif k=='4-12':
        S=Still('d06',(1.02,1.08),crop=(.5,.5,1.05));B=Still('d06n',(1.02,1.08),crop=(.5,.5,1.05));cam=((0,-104,33),(0,0,35.6),47)
        for f in range(N):
            u=f/N;I=(S(u)*.75+B(u)*.4)*.95;x,y=S.xy(u);w=ease((u-.10)*4)*(1-ease((u-.62)*4))
            q=[proj(p_,*cam) for p_ in((-2.9,0,19.),(2.9,0,19.),(2.9,0,43.),(-2.9,0,43.))];q=[((a/W*S.w-S.w*.5)/(x[0,-1]-x[0,0])*W+W/2,(b/H*S.h-S.h*.5)/(y[-1,0]-y[0,0])*H+H/2) for a,b in q];L_=np.zeros((H,W),F)
            for i in range(4):
                a,b=np.array(q[i]),np.array(q[(i+1)%4]);n=int(np.hypot(*(b-a))/13)
                for j in range(n):
                    if (j+int(f*.12))%2==0: p0=a+(b-a)*j/n;p1=a+(b-a)*(j+1)/n;cv2.line(L_,tuple(int(t*8) for t in p0),tuple(int(t*8) for t in p1),1.,3,cv2.LINE_AA,3)
            m=np.zeros((H,W),F);cv2.fillPoly(m,[(np.array(q)*8).astype(np.int32)],1.,cv2.LINE_AA,3);m=cv2.GaussianBlur(m,(0,0),3)[...,None]*w;j=1 if (f%37)>2 else .6;I=I*(1-m*.72*j);I=I+((L_+cv2.GaussianBlur(L_,(0,0),5)*.7)*w*j)[...,None]*np.array([.72,.88,1.],F)*.9;yield grade(I,f,1.08,.24,1.05)
    elif k=='4-13':
        S=Still('g14',(1.,1.));Q=Still('g14r',(1.,1.));E=Emb(40,6,v=(.2,-1.6))
        for f in range(N):
            u=f/N;z=1.+.10*u;S.z=Q.z=(z,z);w=ease((u-.22)*1.75);I=S(0)*1.1*(1-w)*(1-.4*w);b=fires(Q(0)*1.35,f);I=I+b*w;I=I*(1-w*.5)+E.draw(I,f)*w*.5 if w>.05 else I;yield grade(I,f,1.02,.27,1.12)
def score(g,S,E,o):
    """とても静か。低い弦を絶やさず、尺八と箏を少しだけ。最上階で弦が開く"""
    bed,shaku,koto,beat,LV=(g[k] for k in('bed','shaku','koto','beat','LV'))
    for k,c,x,h,t in (('4-1','Dm',.20,0,0),('4-2','Dsus',.22,.08,0),('4-3','F',.24,.16,0),('4-4','Gm',.32,0,.16),('4-5','Dm',.18,0,0),('4-6','A',.26,0,.16),('4-7','D',.34,.30,0),('4-8','Bb',.36,.28,0),('4-10','F',.34,.28,0),('4-11','Dsus',.22,.12,0),('4-12','Gm',.24,.06,0),('4-13','A',.34,.10,.22)): bed(S[k],E[k],c,x,h,t)
    a=S['4-9'];bed(a,a+6.5,'Bb',.42,.38,0);bed(a+6.5,a+13,'F',.48,.46,0);bed(a+13,a+19.5,'C',.46,.44,0);bed(a+19.5,E['4-9'],'D',.44,.42,0)
    koto(S['4-2']+.6,'D4 - G4 - A4 - - - D5 - A4',.55,46);koto(S['4-3']+.3,'F4 A4 C5 -',.4,50);koto(S['4-7']+.3,'D4 F#4 A4 - D5 - A4 - F#4 -',.55,50);koto(a+.4,'Bb3 F4 Bb4 D5 - F5 - D5 - C5 - A4 - F4 - A4 C5 - E5 - G5 - E5 - C5 - D5 - F#5 - A5 - F#5 -',.62,56);koto(S['4-10']+.3,'F4 - C5 - A4 - F4',.55,48)
    shaku(S['4-1']+.9,(('A4',.8),('D5',2.0)),44);shaku(a+3.4,(('D5',.7),('F5',1.6),('D5',.8),('C5',2.6)),58);shaku(a+13.6,(('E5',.8),('G5',1.6),('E5',.7),('D5',3.0)),60);shaku(S['4-11']+.6,(('A4',.7),('G4',.7),('D4',2.4)),46)
    beat(S['4-13']+E['4-13']*0+2.4,E['4-13'],2.4,48)
    LV+=[(o+1.5,-33),(S['4-4'],-32),(S['4-5'],-34),(S['4-7'],-30),(a+3,-25),(a+12,-22.5),(a+22,-23.5),(S['4-11'],-31),(S['4-12'],-32),(E['4-13'],-28)]
def sfx(g,S,E,o):
    put,amb,ns,r,thump,bell,step,fire=(g[k] for k in('put','amb','ns','r','thump','bell','step','fire'));SR=48000;a=S['4-9']
    amb(o-1.5,a+9,70,260,-40,.5,2.,2.);amb(S['4-5']-.4,S['4-6']+.8,180,900,-34,.55,1.,1.);amb(a+6,S['4-11']+5,140,900,-35,.5,2.,3.);amb(S['4-12'],E['4-13']+2,70,300,-38,.5)
    def silk(): n=int(.55*SR);q=np.arange(n)/n;return ns(n,2200,7500)*np.sin(q*np.pi)**1.5
    for t in (S['4-1']+1.,S['4-1']+4.4,S['4-2']+2.,S['4-3']+.8,S['4-5']+1.2,S['4-7']+1.): put(silk(),t,-36,r.uniform(.35,.65))
    for i in range(6): put(step(i),S['4-8']+.2+i*.62,-28,.45+.1*(i%2))
    n=int(2.2*SR);q=np.arange(n)/n;put(ns(n,120,600)*np.sin(q*np.pi)**1.4,S['4-6']+.6,-25);put(ns(n,150,900)*np.sin(q*np.pi)**1.4,a+.8,-26)
    put(bell(3.2),a+19.4,-20,.55);put(bell(3.2),a+22.4,-23,.40);put(bell(3.),S['4-10']+(E['4-10']-S['4-10'])*.6,-21,.55);put(bell(3.),S['4-11']+3.6,-29,.38)
    t=S['4-13']+1.2;i=0
    while t<E['4-13']: put(bell(2.6),t,-24+i*.8,.5);t+=2.4;i+=1
    f=fire(E['4-13']-S['4-13']-1.5,.5);put(f*np.linspace(0,1,len(f))**1.5,S['4-13']+1.5,-24)
if __name__=='__main__': main(P,draw,END)
