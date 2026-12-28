"""第6章（容疑者）と第7章（残ったもの）の3D"""
import shots4
from shots4 import *
import shots,shots1
E_=shots4_ease
def img(n,f,rough=.85,back=(.42,.32,.20)):
    m=mat(n,(1,1,1),rough);nt=m.node_tree;b=nt.nodes['Principled BSDF'];t=nt.nodes.new('ShaderNodeTexImage');t.image=D.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tx',f'{f}.png'),check_existing=True);g=nt.nodes.new('ShaderNodeNewGeometry');mx=nt.nodes.new('ShaderNodeMix');mx.data_type='RGBA';nt.links.new(g.outputs['Backfacing'],mx.inputs[0]);nt.links.new(t.outputs[0],mx.inputs[6]);mx.inputs[7].default_value=(*back,1);nt.links.new(mx.outputs[2],b.inputs['Base Color']);return m
def sheet(n,W,H,fn,m,nx=28,ny=14):
    """fn(u,v)->(x,y,z)。表が上。紙の絵をUVで貼る"""
    m=m if isinstance(m,str) else m.name;V=[fn(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)];Fc=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)];o=mesh(n,V,Fc,m,True);uv=o.data.uv_layers.new(name='uv')
    for p in o.data.polygons:
        for li in p.loop_indices: v=o.data.loops[li].vertex_index;uv.data[li].uv=((v%(nx+1))/nx,(v//(nx+1))/ny)
    return o
def doc(i,x,y,rot,W=.40,H=.26,flip=0.,z=.001,m=None,seed=1):
    """文書1枚。flip 0→1 で横の軸のまわりに裏返る"""
    a=flip*math.pi;c,s=math.cos(rot),math.sin(rot);q=nz.noise((seed*3.1,0,0))
    def fn(u,v):
        px=(u-.5)*W;py=(v-.5)*H;w=.0035*(1+nz.noise((u*3+seed,v*2.5,seed)))*(1-abs(math.sin(a)));bend=.05*math.sin(a)*(1-(2*u-1)**2)
        X_=px*math.cos(a)-0*1.;Z=-px*math.sin(a)*-1;Z=Z+abs(math.sin(a))*W/2+w+bend*math.cos(a)*0;X_+=bend*math.sin(a)
        return (x+X_*c-py*s,y+X_*s+py*c,z+Z)
    return sheet('doc',W,H,fn,m)
def desk(lamp=True,sun=1.):
    """薄明かりの机。奥に障子"""
    mat('tsukue',(.085,.045,.022),.32,coat=.35,var=.35,scale=5,bump=.12);box(0,.25,-.05,1.9,1.0,.05,'tsukue');box(0,.25,-.12,1.8,.9,.07,'tsukue');mesh('yk',[(-5,-2,-.42),(5,-2,-.42),(5,4,-.42),(-5,4,-.42)],[(0,1,2,3)],'tatami')
    mat('shoji',(.75,.78,.80),.9,emit=((.45,.58,.80),.42*sun));box(0,2.3,-.4,5,.02,2.4,'shoji')
    for i in range(13): box(-2.4+i*.4,2.27,-.4,.025,.03,2.4,'wood')
    for i in range(7): box(0,2.27,-.3+i*.36,5,.03,.02,'wood')
    if lamp:
        mat('kawa',(.10,.07,.05),.6,var=.3,scale=20);n=40;V=[];Fc=[];pr=[(.0,.0),(.03,.0),(.05,.012),(.058,.024),(.052,.024),(.045,.014),(.0,.008)];x0,y0=-.62,.50
        for rr,z in pr:
            for i in range(n): a=i/n*6.283;V.append((x0+rr*math.cos(a),y0+rr*math.sin(a),z+.16))
        for j in range(len(pr)-1):
            for i in range(n): Fc.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        mesh('sara',V,Fc,'kawa',True);box(x0,y0,0,.028,.028,.16,'lacq');box(x0,y0,0,.14,.14,.014,'tsukue');box(x0+.018,y0,.176,.060,.004,.004,'snow')
def desklight(sun=1.,key=1.,tgt=(0,.2,0)):
    flush();world((.004,.006,.010),(.010,.014,.022),1.);light('w','AREA',(-.3,2.1,1.0),13*sun,(.60,.76,1),1.6,target=(0,.2,0));light('k','AREA',(-1.1,-.3,.9),2.6*key,(1,.70,.42),.28,target=tgt)
def byobu(u,x,y,z,n=6,w=.62,h=1.72,m='byo',rot=0.,cx=True):
    """六曲の屏風。u=1で開き、0で閉じる"""
    a=math.radians(88-66*u);P=[(0,0)]
    for i in range(n): P.append((P[-1][0]+w*math.cos(a),P[-1][1]+(w*math.sin(a) if i%2==0 else -w*math.sin(a))))
    ox=P[-1][0]/2 if cx else 0
    for i in range(n):
        (x0,y0),(x1,y1)=P[i],P[i+1];an=math.atan2(y1-y0,x1-x0);X_,Y_=(x0+x1)/2-ox,(y0+y1)/2;c,s=math.cos(rot),math.sin(rot);wx,wy=x+X_*c-Y_*s,y+X_*s+Y_*c;box(wx,wy,z,w*.985,.022,h,'lacq',an+rot);nx,ny=math.sin(an+rot),-math.cos(an+rot);box(wx+nx*.010,wy+ny*.010,z+.05,w*.90,.008,h-.10,m,an+rot)
def ishidan(W,n,green,seed=4,steps=(.20,.62)):
    """石段。green 0=使われている頃 1=草におおわれた後"""
    r=random.Random(seed);L=[];h,d=steps
    for i in range(-3,n):
        x=-W/2
        while x<W/2: w=r.uniform(.5,1.1);L.append((x+w/2,i*d+r.uniform(-.04,.04),i*h+r.uniform(-.02,.02),w,d*1.05,h*1.5,r.uniform(-.04,.04)));x+=w+.02
    rocks(L,'moss' if green>.3 else 'stone',seed,2,.12);mesh('u',[(-60,-6,-6*h/d-.12),(60,-6,-6*h/d-.12),(60,n*d+30,(n*d+30)*h/d-.12),(-60,n*d+30,(n*d+30)*h/d-.12)],[(0,1,2,3)],'soil')
    fn=lambda q:(lambda s_,y:(s_*q.uniform(W/2+.05,W/2+7),y,y*h/d-.10))(q.choice((-1,1)),q.uniform(-1.5,n*d));tufts(9000,fn,r,.24)
    if green>0:
        def g2(q): y=q.uniform(-1.2,n*d);i=math.floor(y/d+.5);return (q.uniform(-W/2,W/2),i*d-d*.45+q.uniform(-.08,.10),i*h+.02-h*.25)
        tufts(int(15000*green),g2,r,.30)
    return r
def men(k,t,torch=True,n=44,raise_=0.):
    r=random.Random(21);Q=crowd_defs(snow_=False);mat('taim',(1,.6,.25),.9,emit=((1,.42,.11),26.))
    for i in range(n):
        sg=-1 if i%2 else 1;j=i//2;x=sg*(3.0+1.25*(j%2)+r.uniform(-.15,.15));y=3+j*1.05+r.uniform(-.2,.2);put_man(Q,i,(x,y,0),(math.pi/2 if sg<0 else -math.pi/2)+r.uniform(-.2,.2)+math.pi*0,r.uniform(.95,1.04))
        if i%2==0 or i%4==1: dz=(1.35+1.0*E_(raise_*1.5-.25*r.random()-.0));xx=x-sg*.35;box(xx,y,dz,.04,.04,.75,'wood');box(xx,y,dz+.75,.10,.10,.16,'taim');(j%2==0) and light('l','POINT',(xx,y,dz+1.0),34,(1,.46,.15),.16)
CAMS.update({'j15':lambda t:((-.35,-1.+t*.55,1.5),(.35,14,1.45),26),'i16':lambda t:((-.9,.0+t*.10,1.35),(.45,6,1.30),30),'i17':lambda t:((0,-.62+t*.02,1.0),(.10,1,.98),40)})
RC5=('j15',)
def build5(k,f,s):
    t=f/24;CL.clear();now_mats();mat('snow',(.80,.84,.90),.7,bump=.25,var=.05,scale=30);mat('hinoki',(.40,.24,.12),.62,var=.28,scale=6,bump=.25);mat('lacq',(.006,.005,.005),.10,coat=1.,var=.2,scale=2.5);mat('goldp',(.95,.60,.17),.30,1.,var=.14,scale=1.6,bump=.05);mat('byo',(.92,.60,.20),.34,1.,var=.30,scale=2.6,bump=.05);mat('tatami',(.24,.21,.095),.85,var=.12,scale=14,bump=.15);mat('ash',(.050,.045,.042),.95,bump=1.,var=.6,scale=5.)
    r=random.Random(5)
    if k[:2]=='iD' or k in('i01','i05','i18','i25','j08','j13'):
        J=[img(f'ja{i}',f'ja{i}') for i in range(3)];LA=img('la','la');pos=[(-.44,.17,.05),(0,.20,-.02),(.44,.17,-.06)]
        if k=='i01': desk(sun=.8);doc(0,.05,.18,.03,.52,.33,0,m=J[0]);desklight(.8,.35);o=camera((-.42,-.62,.42),(-.50,.60,.16),36);dof(o,1.12,5.)
        if k in('iDa','iDb','iDc','iDd','iDe'):   # 三つの文書。a:並ぶ b:1枚目が伏せられる c:2枚目が半分 d:2枚が重なる e:重なった紙
            desk();u=E_(t/1.25);p=[list(q) for q in pos];fl=[0,0,0];z=[.001,.001,.001];M2=[J[0],LA,J[2]] if k in('iDd','iDe') else [J[0],J[1],J[2]]
            if k=='iDa': y0=(1-E_(t/1.0));p[0][1]-=.0;p[1][1]-=.0
            if k=='iDb': fl[0]=u
            if k in('iDc','iDd','iDe'): fl[0]=1.
            if k=='iDc': fl[1]=.42*u
            if k=='iDd': M2=[J[0],LA,LA];p[1][0]=.0+.20*u;p[2][0]=.44-.225*u;p[2][1]+=.02*u;z[2]=.006
            if k=='iDe': M2=[J[0],LA,LA];p[1][0]=.20;p[2][0]=.215;p[2][1]+=.02;z[2]=.006
            for i in range(3): doc(i,*p[i],flip=fl[i],z=z[i],m=M2[i],seed=i+1)
            desklight();o=camera((0,-.74,.80),(0,.19,.0),37);dof(o,1.35,7.)
        if k=='i05': desk(False);doc(0,0,.2,.06,.62,.40,0,m=J[0],seed=2);desklight(.7,.5);o=camera((-.02,-.16,.30),(.02,.22,.0),42);dof(o,.49,3.2)
        if k=='i25': desk(False);doc(0,0,.18,.03,.28,.36,E_(t/2.2),m=LA,seed=3);desklight(.8,.9);o=camera((0,-.52,.62),(0,.19,.05),42);dof(o,.98,5.)
        if k=='i18':   # 軍記物。頁がめくれる
            desk(False);W_,H_=.20,.28;u=E_(t/1.3)
            for sg in(-1,1):
                for q in range(6): sheet('pg',W_,H_,lambda a,b,sg=sg,q=q:((a*W_*sg if sg>0 else -(1-a)*W_),.06+b*H_,.004+.0022*q+.012*math.sin(min(1,(a if sg>0 else 1-a)*2.2)*math.pi/2)*(1-(a if sg>0 else 1-a)*.6)),J[1 if sg>0 else 0])
            an=math.pi*u
            def fn(a,b,d=0.):   # 紙の束の丸みに沿って置き、裏にも字を入れる
                rr=a*W_;th=an+.9*math.sin(an)*(a-.5)*(1 if u<.5 else -1)*.8;nx_=min(1,max(0,rr*abs(math.cos(th))/W_));z0=.0172+.012*math.sin(min(1,nx_*2.2)*math.pi/2)*(1-nx_*.6)
                return (rr*math.cos(th)+d*math.sin(th),.06+b*H_,z0+rr*max(0,math.sin(th))-d*math.cos(th))
            sheet('fp',W_,H_,fn,J[2]);sheet('bp',W_,H_,lambda a,b:fn(1-a,b,.0009),J[1]);box(0,.20,.0,.42,.30,.004,'black');desklight(.8,1.);o=camera((-.10,-.36,.42),(.01,.20,.03),44);dof(o,.70,4.)
        if k=='j08':   # 金の紙と筆
            mat('kinshi',(.93,.62,.22),.42,.85,var=.22,scale=5,bump=.10);desk(False);sheet('ks',1,1,lambda u,v:((u-.5)*1.5,-.15+v*.8,.002),'kinshi' if False else M['kinshi']);x0,y0=-.12+.30*E_(t/3.6),.20+.05*math.sin(t*3.2);c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0)
            solid('fu',[c((x0+.012,y0+.004,.030),(x0+.10,y0+.03,.30),.0055,.0055)],.003,.0012,'take_' if False else mat('jiku',(.30,.17,.07),.4,var=.3,scale=30));solid('ho',[c((x0,y0,.004),(x0+.010,y0+.003,.030),.0012,.0065)],.003,.0008,mat('ho',(.015,.013,.012),.5));desklight(1.0,2.2,(0,.2,0));o=camera((-.30,-.34,.40),(.04,.24,.02),40);dof(o,.80,4.5)
        if k=='j13':   # ペンが塔の線を引く
            desk(False);sheet('wp',1,1,lambda u,v:((u-.5)*.40,.02+v*.36,.002+.002*nz.noise((u*3,v*3,1.))),mat('yoshi',(.60,.50,.34),.85,var=.14,scale=7,bump=.06))
            S_=[[(-.07,.10),(-.055,.17),(.055,.17),(.07,.10),(-.07,.10)],[(-.085,.17),(0,.195),(.085,.17),(-.085,.17)],[(-.042,.19),(-.036,.235),(.036,.235),(.042,.19)],[(-.06,.235),(0,.262),(.06,.235),(-.06,.235)],[(-.024,.255),(-.02,.29),(.02,.29),(.024,.255)],[(-.04,.29),(0,.325),(.04,.29),(-.04,.29)],[(-.02,.10),(-.02,.14),(.02,.14),(.02,.10)]];Lg=[(a,b) for q in S_ for a,b in zip(q,q[1:])];tot=sum(math.dist(a,b) for a,b in Lg);go_=tot*(.42+.42*t/4.2);d_=0;tip=S_[0][0];mat('ink',(.035,.020,.012),.5)
            for a,b in Lg:
                l=math.dist(a,b);e=min(1,max(0,(go_-d_)/l))
                if e<=0: break
                b2=(a[0]+(b[0]-a[0])*e,a[1]+(b[1]-a[1])*e);an=math.atan2(b[1]-a[1],b[0]-a[0]);box((a[0]+b2[0])/2,(a[1]+b2[1])/2,.0042,l*e+.0008,.0011,.0006,'ink',an);tip=b2;d_+=l
            c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0);x0,y0=tip;solid('pn',[c((.004,-.002,.012),(.075,-.030,.165),.0022,.0030)],.002,.0007,mat('hane',(.72,.68,.60),.7),loc=(x0,y0,0));solid('nb',[c((0,0,.0046),(.005,-.002,.015),.0004,.0022)],.001,.0005,M['ink'],loc=(x0,y0,0))
            V=[];Fc=[]
            for i in range(24): u=i/23;w_=.020*math.sin(min(1,u*1.6)*1.57)*(1-.3*u);bx,by,bz=x0+.030+.060*u,y0-.012-.024*u,.065+.135*u;V+=[(bx-w_,by-w_*.6,bz),(bx,by,bz),(bx+w_*.7,by+w_*.7,bz)]
            for i in range(23): q=i*3;Fc+=[(q,q+1,q+4,q+3),(q+1,q+2,q+5,q+4)]
            mesh('ha',V,Fc,'hane',True);desklight(1.1,1.6);o=camera((-.10,-.22,.30),(.01,.20,.02),44);dof(o,.52,4.)
    if k=='i02':   # 雷の林と影
        ground(40,.3,'soil',160,f=.3);lc=leafclump(260,6,.4,'black')
        for i in range(70): x,y=r.uniform(-14,14),r.uniform(1.5,36);(abs(x)>1.3 or y>14) and (box(x,y,-.3,.3+.2*r.random(),.3+.2*r.random(),16,'wood',r.uniform(0,3)),[inst(lc,(x+r.uniform(-1,1),y,r.uniform(6,13)),r.uniform(1.4,2.4),(0,0,r.uniform(0,6))) for q in range(3)])
        for i,(x,y,ro) in enumerate(((-1.9,8.5,.5),(.7,11.,-.3),(2.9,9.5,.8))): samurai((x,y,0),ro,1.66,step=.6-i*.5,res=.016,top=(.01,.01,.012),bot=(.01,.01,.012),hat=i==1,straw=i==2,wings=False,seed=i)
        tufts(5000,lambda q:(q.uniform(-10,10),q.uniform(0,20),.0),r,.35);flush();world((.05,.07,.12),(.20,.25,.36),.7);light('b','AREA',(2,34,12),22000,(.62,.76,1),16.,target=(0,6,1));camera((-.3,-2.2,1.35),(.2,10,2.3),28)
    if k=='i04':   # 夕暮れの湖から見た城山と町
        top=hill();water(sc=.10,st=.10);world((.10,.16,.34),(.95,.44,.22),1.);light('s','SUN',(0,0,0),1.6,(1,.52,.26),.03,target=(50,30,-9));M['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=4.;camera((-250,-1000,12),(20,0,88),44)
    if k=='i07':   # 百々橋口。緑のままの石段と寺の門
        rr=ishidan(3.4,46,.10,7)
        for i in range(70): sg=rr.choice((-1,1));x,y=sg*rr.uniform(3.6,17),rr.uniform(-1,34);tree(x,y,y*.323,rr.uniform(8,13),rr,rr.random()<.4)
        gatehouse(0,24,24*.323,3.6)
        for o in list(D.objects):
            if o.name.startswith('gs'): D.objects.remove(o)
        flush();world((.42,.55,.70),(.86,.88,.80),1.);light('s','SUN',(0,0,0),4.2,(1,.90,.70),.03,target=(24,18,-36));camera((-.7,-3.4,1.5),(.25,14,6.0),27)
    if k in('i10','i10e','i11'):   # 夜の広場
        mesh('g',[(-90,-40,0),(90,-40,0),(90,90,0),(-90,90,0)],[(0,1,2,3)],'soil');gatehouse(0,32,0,7.6)
        for sg in(-1,1): box(sg*24,33,0,32,1.,1.6,'stone');box(sg*24,33,1.6,32,.4,2.0,'white');box(sg*24,33,3.6,32,1.4,.18,'tile')
        for o in list(D.objects):
            if o.name.startswith('gs'): D.objects.remove(o)
        if k!='i10e': men(k,t,raise_=0. if k=='i10' else min(1.6,t/1.1))
        if k=='i10': samurai((.35,3.4,0),.05,1.68,res=.009,wings=True,top=(.10,.055,.03),bot=(.05,.04,.045))
        flush();world((.010,.015,.034),(.022,.028,.05),1.);light('m','SUN',(0,0,0),.55 if k!='i10e' else 1.1,(.45,.62,1),.02,target=(40,44,-34));camera(*(((-.7,-1.0,1.6),(.25,14,1.9),28) if k!='i11' else ((-.4,-.2,1.1),(.2,14,3.2),24)))
    if k=='i12':   # 炎に照らされた旗
        n=40;V=[];Fc=[]
        for j in range(n+1):
            for i in range(n+1): u,v=i/n,j/n;V.append((u*1.15,.16*math.sin(u*5+v*2.2)*u+.05*math.sin(u*11-v*6)*u,v*3.2))
        for j in range(n):
            for i in range(n): q=j*(n+1)+i;Fc.append((q,q+1,q+n+2,q+n+1))
        mat('nuno',(.62,.55,.45),.85,var=.12,scale=9,bump=.12);o=mesh('ha',V,Fc,'nuno',True);o.location=(-.5,4,1.2);box(-.53,4,-1,.06,.06,5.6,'wood');box(.05,4,4.42,1.2,.05,.05,'wood')
        a=[(math.cos(i/40*6.283),math.sin(i/40*6.283)) for i in range(40)];flush();world((.006,.008,.016),(.02,.016,.02),1.);light('f','AREA',(1.9,2.2,.3),120,(1,.38,.10),.7,target=(0,4,2.4));light('b','AREA',(-3,6,4),30,(.4,.55,1),2.,target=(0,4,3));camera((-.9,-1.6,1.4),(.15,4,2.85),36)
    if k in('i16','j02'):   # 天主の中。手燭を持つ影
        room(6.4,9.,3.1,wall='goldp',floor='lacq',ceil='goldp');tu=-.0 if k=='i16' else 1.0*E_(t/2.6);samurai((.35,4.2,0),.12+tu,1.70,res=.010,wings=True,arms=((.125,-.02,.64),(.13,.17,.60),(-.12,-.01,.64),(-.10,.05,.53)),top=(.02,.018,.02),bot=(.018,.016,.018),seed=2)
        a=.12+tu;c,s_=math.cos(a),math.sin(a);hx,hy=.22,.36;px,py=.35+hx*c-hy*s_,4.2+hx*s_+hy*c;mat('hono',(1,.7,.3),.9,emit=((1,.50,.16),60.));box(px,py,1.02,.09,.09,.012,'bronze' if 'bronze' in M else 'black');box(px,py,1.03,.022,.022,.09,'snow');solid('fl',[(1,0,0,.03,0,0,0,.010,.010,.030)],.004,.003,M['hono'],loc=(px,py,1.13));flush();world((0,0,0),(0,0,0),0);light('c','POINT',(px,py+.06,1.24),52,(1,.55,.20),.03);light('b','AREA',(-2.6,.5,2.4),5,(.45,.6,1),1.2,target=(.3,4,1.));camera(*CAMS['i16'](0 if k=='j02' else t))
    if k=='i17':   # 手燭の火が襖の端へ
        for i in range(2): mesh('pn',[(-1.4+i*1.45,1.,0),(-1.4+i*1.45+1.38,1.,0),(-1.4+i*1.45+1.38,1.,2.),(-1.4+i*1.45,1.,2.)],[(0,1,2,3)],'goldp');box(-1.4+i*1.45+1.4,.98,0,.045,.04,2.,'lacq');box(-1.4+i*1.45-.01,.98,0,.045,.04,2.,'lacq')
        mesh('bk',[(-3,1.05,0),(3,1.05,0),(3,1.05,2.4),(-3,1.05,2.4)],[(0,1,2,3)],'black');x0=.40-.24*E_(t/3.4);y0=.80;bronze();n=36;V=[(x0+a_*math.cos(i/n*6.283),y0+a_*math.sin(i/n*6.283),z_) for a_,z_ in((.045,.86),(.05,.872),(.0,.862)) for i in range(n)];mesh('di',V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(2) for i in range(n)],'bronze',True)
        solid('ro',[(0,x0,y0,.862,x0,y0,.945,.0095,.0085,0)],.002,.0014,mat('rou',(.85,.72,.50),.5));solid('e',[(0,x0+.045,y0-.01,.864,x0+.30,y0-.16,.850,.008,.009,0)],.002,.002,'lacq' if False else M['lacq']);mat('hono',(1,.7,.3),.9,emit=((1,.50,.16),70.));solid('fl',[(1,0,0,0,0,0,0,.0075,.0075,.026)],.003,.0016,M['hono'],loc=(x0,y0,.978))
        flush();world((.001,.001,.002),(.002,.002,.003),1.);light('c','POINT',(x0,y0+.012,.985),3.2,(1,.55,.20),.012);o=camera((-.10,-.35,1.02),(.10,1,.97),42);dof(o,1.2,4.)
    if k in('j05a','j05b'):   # 金の壁と、灰になった壁
        if k=='j05b': [M.pop(q,None) for q in('goldp','lacq','tatami')];mat('goldp',(.055,.050,.047),.95,bump=1.2,var=.7,scale=3.);mat('lacq',(.02,.018,.017),.95,bump=1.,var=.5,scale=6);mat('tatami',(.045,.040,.037),.95,bump=1.,var=.5,scale=5)
        room(6.4,8.4,3.2,ceil='goldp');flush();world((0,0,0),(0,0,0),0);light('w','AREA',(-1.,-.6,1.4),260,(.85,.90,1),1.5,target=(0,6,.6));light('a','AREA',(1,6,2.8),60 if k=='j05a' else 12,(1,.70,.38),2.,target=(0,4,0));camera((-.3,-.4,1.3),(.25,7,1.35),24)
    if k in('j06a','j06b'): ishidan(5.2,40,0. if k=='j06a' else 1.);rr=random.Random(77);[tree(sg*rr.uniform(4.4,18),y,y*.323,rr.uniform(7,12),rr,rr.random()<.4) for sg in(-1,1) for y in [rr.uniform(0,34) for _ in range(34)]];flush();world((.42,.55,.70),(.90,.86,.76),1.);light('s','SUN',(0,0,0),4.,(1,.84,.60),.03,target=(26,20,-30));camera((-.9,-3.2,1.25),(.3,14,5.6),27)
    if k=='j09':   # 屏風が折りたたまれ、箱に入る
        room(6.4,8.,3.1,wall='lacq');u=1-E_(t/2.4);d=E_((t-2.7)/1.6);byobu(u*.96+.02,0,4.2-0*d,.62-.58*d if t>2.4 else .62*E_((t-1.4)/1.));W_=1.05
        for q,c_ in enumerate(((.105,.056,.026),(.130,.072,.034),(.090,.048,.022))): mat(f'sugi{q}',c_,.42,var=.22,scale=5,bump=.12)
        mat('tetu',(.03,.03,.032),.38,.85,var=.2,scale=20)
        for sg in(-1,1):   # 杉板の長持。板の継ぎ目、鉄の帯金、足
            for q in range(4):
                z_=.10+q*.205;box(0,4.42+sg*.42,z_,W_+.1,.045,.199,f'sugi{(q*2+(sg>0))%3}');box(sg*(W_/2),4.42,z_,.045,.80,.199,f'sugi{(q+1)%3}')
            box(0,4.42+sg*.42,.90,W_+.16,.075,.035,'sugi2');box(sg*(W_/2+.02),4.42,.90,.075,.86,.035,'sugi2')
            for x_ in(-.46,.46):
                box(x_,4.42+sg*.447,.08,.055,.008,.84,'tetu');box(x_*1.06,4.42+sg*.41,0,.09,.09,.10,'sugi2')
                for z_ in(.16,.40,.62,.84): box(x_,4.42+sg*.452,z_,.022,.010,.022,'tetu')
        box(0,3.968,.62,.20,.012,.03,'tetu')
        flush();world((0,0,0),(0,0,0),0);light('w','AREA',(-1.4,.4,2.4),110,(1,.80,.55),1.,target=(0,4.2,.9));light('b','AREA',(2.6,1.,1.6),34,(.6,.74,1),1.,target=(0,4.2,.8));camera((-.7,.3,1.65),(.05,4.3,.92),30)
    if k=='j10':   # 大理石の広間に、金の屏風が開く
        mat('dairi',(.62,.60,.57),.10,var=.22,scale=.9,coat=.3);mat('dairi2',(.16,.13,.115),.10,var=.4,scale=1.2,coat=.3);mat('kabe',(.55,.47,.38),.8,var=.12,scale=2)
        for i in range(-8,8):
            for j in range(-2,18): box(i*1.0+.5,j*1.0,-.05,.995,.995,.05,'dairi' if (i+j)%2 else 'dairi2')
        n=28
        for sg in(-1,1):
            for j in range(5):
                x,y=sg*3.7,1.+j*3.;V=[];Fc=[]
                pr=[(.46,0),(.46,.25),(.36,.36),(.33,.5),(.29,5.2),(.38,5.35),(.46,5.6),(.46,5.8)]
                for rr,z in pr:
                    for i in range(n): a=i/n*6.283;V.append((x+rr*math.cos(a),y+rr*math.sin(a),z))
                for q in range(len(pr)-1):
                    for i in range(n): Fc.append((q*n+i,q*n+(i+1)%n,(q+1)*n+(i+1)%n,(q+1)*n+i))
                mesh('co',V,Fc,'dairi',True)
            box(sg*3.7,7.,5.8,1.1,16,.7,'dairi');box(sg*6.2,7.,0,.2,18,9,'kabe')
        box(0,14.6,0,13,.2,9,'kabe');box(0,7.,8.6,13,18,.2,'kabe');box(0,8.1,0,5.4,2.4,.18,'dairi');byobu(.02+.96*E_(t/3.6),0,7.9,.18,w=.72,h=1.95);flush();world((.02,.02,.025),(.03,.03,.035),1.);light('s','AREA',(-5.6,3.5,7.),1500,(1,.86,.64),1.2,target=(.4,8,.9));light('b','AREA',(4,-1.5,5.),260,(.70,.82,1),2.4,target=(0,8,1.));camera((-.8,-.6,1.35),(.1,8,1.9),27)
    if k=='j15':   # 長い廊下。屏風のあった壁だけが白い
        mat('ishi',(.30,.27,.24),.30,var=.3,scale=2,coat=.1);mat('kabe2',(.27,.215,.165),.88,var=.35,scale=1.6,bump=.12);mat('ato',(.62,.56,.48),.88,var=.08,scale=2,bump=.1);mesh('f',[(-1.9,-3,0),(1.9,-3,0),(1.9,26,0),(-1.9,26,0)],[(0,1,2,3)],'ishi')
        for sg in(-1,1): box(sg*2.,11,0,.2,30,4.2,'kabe2')
        box(0,26,0,5,.2,4.2,'kabe2');mesh('c',[(-2,-3,4.2),(2,-3,4.2),(2,26,4.2),(-2,26,4.2)],[(3,2,1,0)],'kabe2');box(1.895,6.6,.62,.01,3.7,1.8,'ato')
        for j in range(8): box(0,-1+j*3.4,3.9,4.,.24,.3,'wood')
        for j in (0,2,3,4,5): light('l','AREA',(-1.8,1.+j*3.6,2.8),60,(.80,.88,1),.8,target=(1.2,1.4+j*3.6,.6))
        light('q','AREA',(-1.7,6.6,2.6),90,(1,.92,.80),.8,target=(1.9,6.6,1.4));flush();world((.01,.012,.016),(.02,.02,.025),1.);camera(*CAMS['j15'](t))
    if k=='j16':   # 暗い棚の奥に、金の光が一筋
        mat('tana',(.10,.065,.038),.8,var=.35,scale=5,bump=.5)
        for sg in(-1,1):
            for z in(.10,.85,1.6,2.35,3.1): box(sg*1.65,5,z,1.1,14,.06,'tana')
            for i in range(9): box(sg*1.14,-1+i*1.6,0,.10,.10,3.4,'tana')
            for i in range(60): z=r.choice((.16,.91,1.66,2.41));h=r.uniform(.2,.55);box(sg*r.uniform(1.35,1.95),r.uniform(-.5,11),z,r.uniform(.3,.6),r.uniform(.3,.8),h,r.choice(('tana','black','kawa' if 'kawa' in M else 'wood')),r.uniform(-.1,.1))
        mesh('f',[(-4,-3,0),(4,-3,0),(4,14,0),(-4,14,0)],[(0,1,2,3)],'ishi' if 'ishi' in M else 'tana');box(0,12.2,0,6,.2,4,'tana');byobu(.30,.0,9.4,0,w=.42,rot=.0);flush();world((.002,.003,.005),(.004,.005,.008),1.);light('g','AREA',(.55,7.4,3.2),130,(1,.80,.50),.05,target=(.10,9.4,.9));light('b','AREA',(0,-2.,3.),60,(.45,.6,1),1.6,target=(0,6,.6));o=camera((-.12,-1.6,1.45),(.03,9.6,1.05),32);dof(o,11.,4.)
    if k in('j18a','j18b'):   # いまの山頂。金の天主が一瞬だけ重なる
        if k=='j18a': dai(hole=True)
        else:
            ground(60,.1,'soil',60);tenshu(2.6,False)
        flush();world((.40,.52,.72),(1.,.80,.56),1.);light('s','SUN',(0,0,0),4.,(1,.76,.46),.03,target=(26,34,-14));camera((-7.5,-47,12.5),(.6,0,18.2),17)
_p4=shots.build;_c4=shots1.cam1
def pick5(k,f,s): (build5 if k[0] in 'ij' else _p4)(k,f,s)
shots.build=pick5;shots1.build1=pick5;shots1.cam1=lambda k,f:CAMS[k](f/24) if k in RC5 else _c4(k,f)
if __name__=='__main__':
    shots.THR=int(os.environ.get('THR','4'));shots.STEP=int(os.environ.get('STEP','1'));shots.OUT=os.environ.get('OUT','o');K,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]);a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>5 else (0,1)
    for k in K.split(','):
        try: (shots1.runcam(k,w,h,spp,a,b,shots.STEP,shots.OUT,shots.THR) if k in RC+RC5+shots3.RC+('d07','d07b','c02','c06') else run(k,w,h,spp,a,b))
        except Exception as e: import traceback;traceback.print_exc()
