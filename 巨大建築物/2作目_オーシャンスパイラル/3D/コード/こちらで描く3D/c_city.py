from fx import *
from c_spiral import beads
from port import above
from c_sea import ocean,dusk,dome,comp_sea,head,ghead,UP,CS,RW,watP,skyP
"""球体のカット"""
SIG=(1/230,1/330,1/360)
def night(cam,t,k=1.,**a):
    q=dict(bot='#000308',low='#010A16',mid='#062A48',top='#125E86',ray=0,turb=.06); q.update(a); return sea(cam,t,**q)*k
def body(M,cams,c,bg,g0,g1,gain=None,sig=SIG,n=8,sph=(0,0,CZ,250.),gk=.30,gc='#7FC8E6',near=1.,wat=None,G=True,z0=0):
    im,z=draw(M,cams,n,g0=g0,g1=g1,gain=gain,sig=sig,wat=bg if wat is None else wat,sph=sph,near=near); a=im[...,3:4]; im=im[...,:3]+bg*(1-a)
    if G:
        Gm=ghead() if z0 else glass(); q,gz=draw(Gm,c,4,g0=srgb(gc)*gk,sig=sig,sph=sph,near=1.); b,gb=draw(Gm,c,4,g0=srgb(gc)*gk,sig=sig,sph=sph,near=1.,back=True); q*=(gz<z*1.002)[...,None]; b*=(gb<z*1.002)[...,None]; im=im*(1-q[...,3:4]*.05)+q[...,:3]+b[...,:3]*.8
    return im,z,a
@shot('1-4a',10.42)
def s14():
    S=ocean('d',wind=7.5,ang=1.2,amp=.9,swell=1.2); P=dusk(hor='#FF9C4A',mid='#8E6560',zen='#232C40',opp='#5C4A52',k=.75,glow=2.0,cov=.55); Wt=watP('#0B2A3A','#2A6A6A',.62,5.,5e-5); M=head(1); B=Rise(5200,((-2.6,2.6),(-1.6,3.4),(-2.6,1.6)),4,r=(.0012,.011),v=(.5,1.3),wob=.05); D=Dust(1500,((-30,30),(-30,30),(-30,30)),3,v=(.1,.1,.2),size=(.01,.03)); c0=np.array([0,0,CS])
    def zc(t): return .60-.09*t+.07*math.sin(t*1.7)-.75*ss(1.45,2.35,t)-3.0*ss(2.2,3.2,t)-15*ss(2.5,5.4,t)-46*ss(3.,10.4,t)-2.2*max(0,t-6)
    def cam(t):
        k=ss(1.2,6.0,t); y=-742+3*t+88*ss(2.4,10.4,t); z=zc(t); g=np.array([0,0,30.])*(1-k)+np.array([0,0,CS+34])*k; return lookcam((-34+2.0*t,y,z),g,22.5,.018*math.sin(t*1.1)*(1-ss(2,4,t)))
    def f(t,i):
        c=cam(t); S.at(t+4); out=None; L=S.lens(c,.30) if abs(c.p[2])<2.2 else np.full((H,W),1. if c.p[2]<0 else -1.,np.float32); un=np.clip(L/.004*.5+.5,0,1)[...,None]
        if un.min()<1:
            g0=np.array([1.,.50,.28],np.float32)*.10; o,z,m=dome(c,P,g0,.55,8); out,_=comp_sea(S,c,P,Wt,o,z,m,ss=2,ring=(0,0,RW,5.,.35))
        if un.max()>0:
            cl=ss(2.0,6.0,t); or_=1-ss(2.2,6.5,t); ex=100+420*cl; sg=(1/(ex*.80),1/(ex*1.12),1/(ex*1.20)); up=np.linspace(1,0,H)[:,None,None].astype(np.float32)**1.6
            bg=sea(c,t,bot='#000812',low='#021C32',mid='#0B4A6E',top='#2C86A0',ray=.10,rs=34)*(1.0-.42*cl); bg=bg+up*srgb('#FF8A3C')*.10*or_+srgb('#0F4C60')*.35*(1-cl)
            g0_=srgb('#4FA6C8')*(.26-.12*cl)+srgb('#FF9A50')*.10*or_; im,z,a=body(M,lambda u:cam(t+u*.02),c,bg,g0_,1.7+.5*cl,sig=sg,sph=(0,0,CS,250.),gk=.07,z0=1); mi,_=draw(M,c,4,g0=g0_*.6,g1=1.7+.5*cl,sig=sg,wat=bg*.55+srgb('#02131F')*.5,sph=(0,0,-CS,250.),near=1.,mirror=True)
            sf,sz=S.under(c,P,bg,(1/(ex*.5),1/(ex*.75),1/(ex*.8)),k=1.25,ss=2,mir=mi,mc=(0,0)); sf=np.where(np.isfinite(sf),sf,bg); fr=1/np.sqrt(((np.arange(W)+.5-W/2)[None]/(c.f*W))**2+((np.arange(H)+.5-H/2)[:,None]/(c.f*W))**2+1); zz=sz*fr; v=(cv2.blur((z<zz).astype(np.float32),(3,3)))[...,None]*(a>.02); im=im*v+sf*(1-v)
            w_=max(0.,1-abs(t-2.45)/1.3); 
            if t<6.5: C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=np.array([0,0,min(-1.2,c.p[2])+1.2]); p,r,e=B.at(t*1.0,(0,1.6,0)); dz=(zc(t+.01)-zc(t-.01))/.02; cl_=np.array([fbm(x*.9+z*.4,y*.9-z*.5,23,3) for x,y,z in p[:,:3]-np.array([0,0,1.])*t]); im=bubbles(im.astype(np.float32),C2,p,r,e*np.clip((cl_-.42)*5,0,1)*(1-ss(2.2,4.2,t))*.55,srgb('#FFD2A0')*(.30*or_)+srgb('#8FD0E0')*.30,srgb('#8FD0E0')*.05,near=.5,vel=(0,0,(.9-dz)*.5/24),sub=9)
            C3=Cam(m=c.M.copy(),lens=c.lens); C3.p=c.p*np.array([1,1,.25]); im=im+snow(D,C3,t,.22*ss(2.5,5,t)); im=haze(im,.30)
            if out is None: out=im
            else:
                d,b=meniscus(L,.010); out=np.nan_to_num(out,posinf=0,neginf=0)*(1-un)+im*un; out=out*(1-.72*d)+b*un*srgb('#FFC48A')*.35
        return film(out,i,exp=.0+.35*ss(2.6,6,t),bloom=.2,con=1.10,sat=1.2)
    return f
@shot('1-5a',5.29)
def s15():
    M=city(1); D=Dust(500,((-14,14),(-14,14),(-14,14)),3,v=(.02,.02,-.03),size=(.004,.012))
    T2=Mesh(); [setattr(T2,k,getattr(M,k)) for k in('V','T','F','C0','C1','U','G','N','A')]; T2.P4=M.P4.copy(); m_=T2.P4[:,1]>5; T2.P4[m_,0]=1.9;T2.P4[m_,1]=3.7; M=T2
    def cam(t): k=t/5.29; a=-1.05+.10*k; r=151-1.5*k; p=np.array([r*math.cos(a),r*math.sin(a),CZ-20+2.6+1.2*k]); return lookcam(p,(4*math.cos(a+1.2),4*math.sin(a+1.2),CZ+58+22*k),17,.02-.015*k)
    def f(t,i):
        c=cam(t); bg=night(c,t,.80-.35*t/5.29,mid='#0A3A5C',top='#1F7298',ray=.25,rs=14); im,z,a=body(M,lambda u:cam(t+u*.02),c,bg,srgb('#4C9CC4')*(.34-.12*t/5.29),1.25,near=.5,gk=.22); return film(haze(im,.22)+snow(D,c,t,.0),i,exp=.35,bloom=.22,con=1.10,sat=1.2)
    return f
def sweep(t,a,b,seed=5,soft=.8,order=None):
    """窓の組ごとに、ばらばらに灯る"""
    r=np.random.default_rng(seed); th=a+(b-a)*(r.random(601)**.8 if order is None else order); g=np.clip((t-th)/soft,0,1); g=g*g*(3-2*g); g[0]=ss(a,b,t); return g.astype(np.float32)
@shot('1-9',10.83)
def s19():
    M=city(1); R=rib_lines();C=city_lines(); SL=helix_lines()[:0]; D=Dust(1400,((-40,40),(-40,40),(-40,40)),3,v=(.1,.1,.15),size=(.01,.035)); lc=srgb('#DDF2FA')
    def cam(t): k=t/10.83; a=-1.72+.17*ease(k); d=742-62*ease(k); return lookcam((d*math.cos(a),d*math.sin(a),CZ+44-26*k),(0,0,CZ-2),25,0)
    def f(t,i):
        c=cam(t); w=ss(1.4,5.6,t); nt=ss(4.6,9.4,t); gn=sweep(t,4.9,9.2); g=ss(4.8,9.0,t)
        bg=night(c,t,1.,mid='#0A4668',top='#2A8AA0',low='#04203A',ray=.35,rs=15)*(.55+.55*w)*(1-.78*nt); im,z,a=body(M,lambda u:cam(t+u*.02),c,bg,srgb('#4FA0C6')*(.40*(1-.80*nt)),2.3*g+.02,gain=gn,gk=.24*(1-.75*nt),sig=(1/330,1/480,1/520)); im=bg*(1-w)+im*w
        l=lines(c,R,1.7,((0,0,CZ),250.),.30)+lines(c,C,1.2)*.55*(1-g); l=l*(1-ss(2.6,7.0,t)); im=im*(1-.55*l[...,None])+l[...,None]*lc*.80
        C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=c.p-cam(5).p; return film(haze(im,.30)+snow(D,C2,t,.20*w),i,exp=.30,bloom=.22,con=1.10,sat=1.2)
    return f
@shot('2-5',6.71)
def s25():
    M=merge(city(1),sp.build(b0=0,b1=60,seg=8,ar=40)) ; B=Rise(5200,((-46,46),(-4,100),(-46,46)),7,r=(.02,.15),v=(5.0,10.),wob=.5)
    def cam(t): k=t/6.71; a=-1.25+.05*k; d=356-14*k; return lookcam((d*math.cos(a),d*math.sin(a),-590+30*ease(k)),(0,0,-300+12*k),21,-.02)
    def f(t,i):
        c=cam(t); bg=night(c,t,.40,low='#010A16',mid='#04233C',top='#0E4664',ray=.16,rs=17); im,z,a=body(M,lambda u:cam(t+u*.02),c,bg,srgb('#3F92BC')*.10,2.1,gk=.07,sig=(1/300,1/420,1/450)); C2=Cam(m=c.M.copy(),lens=c.lens); d=-c.R[:,2]; C2.p=np.array([0,0,0.]); C2.M[:3,3]=0; p,r,e=B.at(t); q=np.stack([p[:,0],p[:,1],p[:,2]],-1); az=math.atan2(d[0],d[1]); q=np.stack([q[:,0]*math.cos(az)+q[:,1]*math.sin(az),-q[:,0]*math.sin(az)+q[:,1]*math.cos(az),q[:,2]+26],-1); im=haze(im,.30); im=bubbles(im.astype(np.float32),C2,q,r,e*.9,srgb('#A8E0F0')*.30,srgb('#FFC98A')*.10,near=5.,fog=55,vel=(0,0,7*.5/24)); return film(im,i,exp=.45,bloom=.22,con=1.10,sat=1.2)
    return f
BAL=(-612.,-818.,-1024.)
def ballast():
    """砂を入れる3つの球(直径200m)と、つなぐ索"""
    M=Mesh(); L_,T=ico(28)
    for z in BAL: V=L_*100+np.array([0,0,z]); up=L_[:,2]; th=np.arctan2(L_[:,1],L_[:,0]); uv=np.stack([th*62,L_[:,2]*100],-1)[T]; w=np.abs(uv[:,:,0].max(1)-uv[:,:,0].min(1))>150; uv[w,:,0]=np.where(uv[w,:,0]<0,uv[w,:,0]+2*math.pi*62,uv[w,:,0]); M.add(V,T,16,(.34*(.30+.70*np.clip(up*.6+.45,0,1)))[:,None]*np.ones(3),(.02,.018,.015),uv=uv,n=L_,a=(.40,.395,.38))
    A=[];B=[];zz=[-505]+[z for z in BAL]
    for k in range(12):
        a=k/12*2*math.pi; r=72; p=[np.array([r*math.cos(a)*.9,r*math.sin(a)*.9,-498])]
        for z in BAL: p+=[np.array([101*math.cos(a),101*math.sin(a),z+18]),np.array([101*math.cos(a),101*math.sin(a),z-18])]
        A+=p[:-1];B+=p[1:]
    q=bars(np.array(A),np.array(B),.9,6); v,t=quads(q.reshape(-1,4,3)); M.add(v,t,0,(.10,.10,.10),(.012,.010,.008),a=(.32,.32,.32))
    for z in BAL:
        for dz in(-18,18): c=circ(101.,z+dz,72); q=bars(c[:,0],c[:,1],1.5,4); v,t=quads(q.reshape(-1,4,3)); M.add(v,t,0,(.10,.10,.10),(.012,.010,.008),a=(.32,.32,.32))
        a=np.arange(12)/12*2*math.pi; P,_=boxes(np.stack([102.6*np.cos(a),102.6*np.sin(a),0*a+z+18],-1),np.full((12,3),2.0)); v,t=quads(P.reshape(-1,4,3)); M.add(v,t,5,(0,0,0),srgb('#EAF6FF')*3.2)
    return M.done()
@shot('2-6a',4.79)
def s26():
    S_=sp.build(b0=0,b1=74,seg=8,ar=40); M=merge(city(1),S_,ballast()); D=Dust(1800,((-60,60),(-60,60),(-60,60)),3,v=(.2,.1,.2),size=(.02,.06))
    def cam(t): k=ss(-.4,4.9,t); a=-1.30+.42*k; r=165+75*k; z=-430-330*k; return lookcam((r*math.cos(a),r*math.sin(a),z),(0,0,z-60-95*(1-k)-20*k),17,.05*(1-k))
    def f(t,i):
        c=cam(t); k=ss(1.0,3.6,t); bg=night(c,t,.75,mid='#0A3A60',top='#2478A0'); d=-c.R[:,2]; Ls=[(np.array([190*math.cos(a+.55*s),190*math.sin(a+.55*s),z+70]),srgb('#D8ECFF')*1.35e4*k_,420.,900.) for (z,k_) in zip(BAL,(ss(.9,1.9,t),ss(1.7,2.7,t),ss(2.5,3.6,t))) for a,s in((-1.0,1),(-1.0,-1))]
        im,z,a=body(M,lambda u:cam(t+u*.02),c,bg,srgb('#3F92BC')*.16,1.15,gk=.10) if False else (None,None,None)
        im,z=draw(M,lambda u:cam(t+u*.02),8,g0=srgb('#3F92BC')*.17,g1=1.15,sig=(1/260,1/340,1/360),wat=bg,sph=(0,0,CZ,250.),near=1.,lights=Ls); im=im[...,:3]+bg*(1-im[...,3:4]); C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=c.p*np.array([.3,.3,.35]); return film(haze(im,.30)+snow(D,C2,t,.16),i,exp=.45,bloom=.22,con=1.10,sat=1.15)
    return f


@shot('2-8b',6.29)
def s28():
    """嵐の海面から、屋根といっしょに沈む。水の中は静か"""
    S=ocean('st',wind=17,ang=1.2,amp=1.0,lam=1.25,seed=9,swell=5.); P=skyP('#1B2530','#121B26','#0A1018','#8FB0D0',.12,30,-150,.72,'#0A0F16','#3A4A5C','#141C26',.60); Wt=watP('#010A12','#06262E',.80,.5,3.0e-4,fc=.35); M0=city(1);G0=glass(); B=Rise(5200,((-2.6,2.6),(-1.6,3.4),(-2.6,1.6)),4,r=(.0012,.012),v=(.5,1.3),wob=.05); D=Dust(1500,((-30,30),(-30,30),(-30,30)),3,v=(.05,.05,.05),size=(.01,.03))
    def up(t): return UP-3-10*ss(-.5,1.6,t)-86*ss(.9,6.9,t)
    def zc(t): return 1.55+.55*math.sin(t*1.5+.6)-1.9*ss(.35,1.35,t)-2.6*ss(1.1,2.3,t)-32*ss(1.5,6.6,t)
    def cam(t): k=ss(.8,6.2,t); return lookcam((-40+3*t,-318-62*ss(.6,5.2,t),zc(t)),np.array([0,0,24.])*(1-k)+np.array([0,0,CZ+up(t)+150])*k,24,.035*math.sin(t*1.6)*(1-ss(1,3,t)))
    def f(t,i):
        c=cam(t); u=up(t); S.at(t*1.0+5); L=S.lens(c,.30) if abs(c.p[2])<6 else np.full((H,W),1. if c.p[2]<0 else -1.,np.float32); un=np.clip(L/.004*.5+.5,0,1)[...,None]; out=None; cs=CZ+u; M=move(M0,(0,0,u))
        if un.min()<1:
            o,z=draw(M,c,8,g0=srgb('#7C98B0')*.16,g1=3.2,near=2.); mi,_=draw(above(M),c,4,g0=srgb('#5E7C96')*.08,g1=3.2,near=2.,mirror=True); rw=math.sqrt(max(1.,250**2-cs**2)) if abs(cs)<250 else 0; out,_=comp_sea(S,c,P,Wt,o,z,mi,ss=2,ring=(0,0,rw,16.,1.0 if rw else 0)); out=np.nan_to_num(out,posinf=0,neginf=0); out=out+rain(t,1,1500,.35,38,.028)*srgb('#9FB8CC')
        if un.max()>0:
            cl=ss(1.0,3.6,t); ex=120+300*cl; sg=(1/(ex*.80),1/(ex*1.12),1/(ex*1.20)); bg=sea(c,t,bot='#000409',low='#010C1A',mid='#052238',top='#0D3E58',ray=0,turb=.05)*(1.0-.25*cl); g0_=srgb('#3F92BC')*.12; im,z=draw(M,lambda q:cam(t+q*.02),8,g0=g0_,g1=1.9,sig=sg,wat=bg,sph=(0,0,cs,250.),near=1.); a=im[...,3:4]; im=im[...,:3]+bg*(1-a); Gm=move(G0,(0,0,u)); q,_=draw(Gm,c,4,g0=srgb('#7FC8E6')*.06,sig=sg,sph=(0,0,cs,250.),near=1.); im=im*(1-q[...,3:4]*.05)+q[...,:3]; mi,_=draw(M,c,4,g0=g0_*.6,g1=1.9,sig=sg,wat=bg*.55+srgb('#02131F')*.5,sph=(0,0,-cs,250.),near=1.,mirror=True)
            sf,sz=S.under(c,P,bg,(1/(ex*.5),1/(ex*.75),1/(ex*.8)),k=1.2,ss=2,mir=mi,mc=(0,0)); sf=np.where(np.isfinite(sf),sf,bg); fr=1/np.sqrt(((np.arange(W)+.5-W/2)[None]/(c.f*W))**2+((np.arange(H)+.5-H/2)[:,None]/(c.f*W))**2+1); v=cv2.blur((z<sz*fr).astype(np.float32),(3,3))[...,None]*(a>.02); im=im*v+sf*(1-v)
            if t<4.5: C2=Cam(m=c.M.copy(),lens=c.lens); C2.p=np.array([0,0,min(-1.2,c.p[2])+1.2]); p,r,e=B.at(t,(0,1.6,0)); dz=(zc(t+.01)-zc(t-.01))/.02; cl_=np.array([fbm(x*.9+z_*.4,y*.9-z_*.5,23,3) for x,y,z_ in p-np.array([0,0,1.])*t]); im=bubbles(im.astype(np.float32),C2,p,r,e*np.clip((cl_-.36)*5,0,1)*(1-ss(1.8,4.2,t))*.7,srgb('#A8D8E8')*.16,srgb('#FFC98A')*.06,near=.5,vel=(0,0,(.9-dz)*.5/24),sub=9)
            C3=Cam(m=c.M.copy(),lens=c.lens); C3.p=c.p*np.array([1,1,.3]); im=haze(im+snow(D,C3,t,.12*ss(1.5,4,t)),.30)
            if out is None: out=im
            else: d,b=meniscus(L,.010); out=out*(1-un)+im*un; out=out*(1-.72*d)+b*un*srgb('#8FB4C8')*.10
        return film(out,i,exp=1.15-.75*ss(.9,2.6,t),bloom=.22,con=1.10,sat=1.15)
    return f
@shot('3-6',7.0)
def s36():
    """ガラスのエレベーターで、街の階を抜けて球体の底へ下りる"""
    M=city(1); r=np.random.default_rng(2); th=math.radians(float(os.environ.get('TH','116'))); P0=np.array([62*math.cos(th),62*math.sin(th)])
    def zz(t): return -168-46*t+.55*max(0,t-3.4)**2
    def cam(t): a=th+math.radians(18-6*t/7); q=P0+np.array([math.cos(a),math.sin(a)])*60; return lookcam((*P0,zz(t)),(*q,zz(t)-15-7*ss(3.6,5.5,t)),18,0)
    F=Mesh(); X=[-1.62,.10,1.82]; P1,_=boxes([[x,1.55,0] for x in X],[[.050,.09,8.]]*3); P2,_=boxes([[0,1.52,-1.02],[0,1.62,1.22]],[[6.6,.055,.050],[6.6,.09,.10]]); v,q=quads(np.concatenate([P1,P2]).reshape(-1,4,3)); F.add(v,q,1,(.020,.024,.027),(.010,.008,.006),a=(.16,.16,.16)); P3,_=boxes([[x+.030,1.50,0] for x in X],[[.006,.006,8.]]*3); v,q=quads(P3.reshape(-1,4,3)); F.add(v,q,1,(.03,.035,.04),(.20,.13,.07)); F.done(); fc=lookcam((0,0,0),(0,10,-1.4),17,0)
    def f(t,i):
        c=cam(t); k=t/7; bg=night(c,t,.62*(1-.72*k),mid='#0A3A5C',top='#1A6A90',ray=.10,rs=14); im,z,a=body(M,lambda u:cam(t+u*.5/24),c,bg,srgb('#4C9CC4')*.20*(1-.70*k),1.45,gk=.07,near=.5,n=14)
        # 床の中を通る一瞬は暗い
        fs=1-.92*math.exp(-((zz(t)+359)/4.5)**2); im=im*fs; p=((zz(t)+300)/17.)%1; fl=math.exp(-((p-.5)/.13)**2)*ss(3.9,4.6,t); fr,_=draw(F,fc,8,g0=srgb('#5FB0D8')*(.55*(1-.7*k)),g1=.5+1.5*fl,near=.2,lights=[((0,.1,2.2),srgb('#FFC98C')*(.10+.55*fl),8.,.6)])
        y=(np.arange(H)[:,None]+.5)/H; x=(np.arange(W)[None]+.5)/W; yy=.5+(p-.5)*1.9; rf=(np.exp(-((x-.18)/.16)**2)+.7*np.exp(-((x-.74)/.18)**2))*np.exp(-((y-yy)/.05)**2)*.035*ss(3.9,4.6,t)+np.exp(-((y-.10)/.012)**2)*np.exp(-((x-.30)/.10)**2)*.030; im=haze(im,.25)+rf[...,None].astype(np.float32)*srgb('#FFC98C'); im=fr[...,:3]+im*(1-fr[...,3:4]); return film(im,i,exp=.45,bloom=.22,con=1.10,sat=1.2)
    return f
@shot('7-6',8.0)
def s76():
    """球体の中を、昼の光へ昇る"""
    M=city(1)
    def cam(t): k=ease(t/8.4+.02); a=-.62+.42*k; hh=-6+176*k; r=float(np.interp(hh,[-6,30,62,95,130,170],[138,128,117,132,146,136])); z=CZ+hh; return lookcam((r*math.cos(a),r*math.sin(a),z),(-22*math.cos(a+.6),-22*math.sin(a+.6),z+52+62*k),17,.03-.03*k)
    def f(t,i):
        c=cam(t); k=ease(t/8.4+.02); d=.55+1.15*k; bg=sea(c,t,bot='#01182C',low='#0A4A72',mid='#1F8CB4',top='#BDF0F4',ray=.55,rs=17,sz=1.55)*d; im,z,a=body(M,lambda u:cam(t+u*.5/24),c,bg,srgb('#BFE6F2')*(.75+1.5*k),.55*(1-.65*k),gk=.55,gc='#CFF2FA',near=.5,sig=(1/200,1/420,1/480)); return film(haze(im,.24),i,exp=.05+.25*k,bloom=.26,con=1.08,sat=1.12)
    return f


@shot('7-9b',5.54)
def s79():
    """断面図が、そのまま海の中の全景に変わる"""
    from PIL import Image
    p=B+'still/79a_last.jpg'; dg=np.asarray(Image.open(p).convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32) if os.path.exists(p) else None
    M=merge(city(0),tube_mesh('full')); r=np.random.default_rng(12); gn=np.ones(int(M.G.max())+1,np.float32); P,D_,ph=beads(300); bb=np.minimum((ph/(2*math.pi)*sp.NB).astype(int),299); C=srgb('#FFC98C')[None]*np.ones((300,1)); lit=r.uniform(.5,1.1,300)
    def cam(t):
        k=ss(.3,6.2,t); s=.2114*1.27**k*W/1920; d=21440*(4700/21440)**k; cx=(620+(930-620)*k)/1920; zc=-1750-150*k; c=lookcam((0,d,zc),(0,0,zc),s*d/W*36,0); c.shift=(.5-cx,0); return c,s,zc,k,d
    X=np.arange(W)[None]/W*1920
    def f(t,i):
        c,s,zc,k,d=cam(t); Z=(zc+(H/2-np.arange(H)-.5)/s)[:,None]; q=np.array([-3700,-2600,-1700,-900,-350,-60,0,30,500]); cl=np.stack([srgb(h) for h in('#00040A','#01080F','#03121F','#072C44','#125C78','#3FA3B4','#8FD6DA','#6FBCC8','#3F8CA0')]); bg=np.stack([np.interp(Z[:,0],q,cl[:,j]) for j in range(3)],-1)[:,None,:].astype(np.float32)*np.ones((1,W,1),np.float32)
        u=(X-1100)/np.maximum(900-Z*.32*1.0,200)*7; sh=np.array([fbm(a+t*.05,t*.06,51,4) for a in np.linspace(-9,9,400)]); sh=np.clip((np.interp(u,np.linspace(-9,9,400),sh)-.46)*4,0,1)*np.exp(np.minimum(Z,0)/520); bg=bg*(1+1.0*sh[...,None])*.62; bg=bg.astype(np.float32); ex=9000
        im,_=draw(M,lambda a:cam(t+a*.02)[0],10,g0=srgb('#9FD6E6')*(.30+.05*k),g1=2.6,gain=gn*1.5,sig=(1/ex,1/(ex*1.6),1/(ex*1.8)),wat=bg*.0+srgb('#0A3F62')*.5,near=5.); a=im[...,3:4]; dk=np.interp(Z[:,0],[-3600,-1600,-500,0],[.16,.26,.62,1.])[:,None,None].astype(np.float32); G=glow(c,P,D_,C*lit[:,None],7.,20000,1.5,halo=.8); cg=np.zeros((H//4,W//4),np.float32); qq,_z=c.proj(np.array([[0,0,CZ]]),W//4,H//4); cv2.circle(cg,(int(qq[0,0]),int(qq[0,1])),max(2,int(190*s/4)),1.,-1,cv2.LINE_AA); cg=cv2.GaussianBlur(cg,(0,0),26*SC)*.55+cv2.GaussianBlur(cg,(0,0),70*SC)*.8; G=G+cv2.resize(cg,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*srgb('#FFC98C')*.22; im=im[...,:3]*(dk+.0)+bg*(1-a)+G*np.interp(Z[:,0],[-3600,-900,-400],[1.,.9,.4])[:,None,None].astype(np.float32)
        o=film(haze(im[:,::-1],.45),i,exp=.35,bloom=.26,con=1.14,sat=1.12)
        if dg is not None and t<1.9: w=1-ss(.15,1.75,t); o=np.clip(o*(1-w)+dg*w,0,255).astype(np.uint8)
        return o
    return f
if __name__=='__main__': main()
