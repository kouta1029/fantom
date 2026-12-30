"""第4章（客の上にあった部屋）と第5章（13日間）の3D"""
import shots3,os
from shots3 import *
import shots,shots1
def room(W,L,H,wall='goldp',post='lacq',floor='tatami',ceil='lacq',k=4):
    mesh('tm',[(-W/2,0,0),(W/2,0,0),(W/2,L,0),(-W/2,L,0)],[(0,1,2,3)],floor);mesh('ce',[(-W/2,0,H),(W/2,0,H),(W/2,L,H),(-W/2,L,H)],[(3,2,1,0)],ceil)
    if floor=='tatami':
        for i in range(1,int(L/1.8)+1): box(0,i*1.8,0,W,.03,.010,'black')
        for x in(-W/6,W/6): box(x,L/2,0,.03,L,.010,'black')
    for sg in(-1,1):
        for i in range(k): y=(i+.5)*L/k;box(sg*W/2,y,.08,.05,L/k-.14,2.05,wall);box(sg*W/2,y-L/k/2,0,.16,.16,H,post)
        box(sg*W/2,L/2,2.13,.16,L,.14,post);box(sg*W/2,L/2,2.27,.05,L,H-2.27,wall)
    n=max(2,round(W/1.6))
    for i in range(n): x=-W/2+(i+.5)*W/n;box(x,L,.08,W/n-.12,.05,2.05,wall);box(x-W/n/2,L-.02,0,.14,.16,H,post)
    box(0,L,2.27,W,.05,H-2.27,wall);box(0,L-.03,2.13,W,.12,.14,post)
    for i in range(int(L/.9)+1): box(0,i*.9,H-.09,W,.07,.09,post)
def stairs(W=1.1,n=12,rise=.24,run_=.23,m='lacq',y0=0):
    for i in range(n): box(0,y0+i*run_,i*rise,W,run_+.05,.05,m)
    for sg in(-1,1): mesh('st',[(sg*W/2,y0-.1,-.1),(sg*W/2,y0+n*run_,n*rise-.1),(sg*W/2,y0+n*run_,n*rise+.12),(sg*W/2,y0-.1,.12)],[(0,1,2,3)],m)
def shaft():
    """最上階へ上がる急な階段。黒漆の細い吹き抜けの中"""
    for i in range(13): box(0,-1.62+i*.245,-3.05+i*.235,1.36,.29,.05,'lacq');box(0,-1.50+i*.245,-3.05+i*.235-.02,1.36,.02,.03,'gold')
    for sg in(-1,1): box(sg*.76,-.6,-3.6,.08,4.4,3.6,'lacq');box(sg*.62,-.1,-.02,.05,3.3,.05,'gold') if False else None
    box(0,-1.35,-.02,1.6,2.6,.14,'lacq');box(0,1.62,-3.6,1.5,.06,3.6,'lacq')
def lakebg(z=-150):
    """最上階から見える湖と対岸の山"""
    mat('lk',(.02,.05,.07),.12);mesh('lk',[(-9000,-9000,z),(9000,-9000,z),(9000,9000,z),(-9000,9000,z)],[(0,1,2,3)],'lk');mat('far',(.05,.08,.12),.95);r=random.Random(3)
    for j,(d,h) in enumerate(((5200,420),(6800,700))):
        V=[];F=[];n=160
        for i in range(n+1): a=-1.5+3.*i/n;x,y=d*math.sin(a),d*math.cos(a);q=h*(.35+.65*(.5+.5*nz.fractal((a*3+j*7,0,0),1,2,5)));V+=[(x,y,z),(x,y,z+max(20,q))]
        for i in range(n): F.append((2*i,2*i+2,2*i+3,2*i+1))
        mesh('mt',V,F,'far')
CAMS.update({'g06':lambda t:((-.5+t*.10,-.6+t*.55,1.25),(.3,7,1.45),24),
'g08':lambda t:((1.35*math.cos(-1.9+t*.20),1.35*math.sin(-1.9+t*.20),1.42),(3.*math.cos(1.0+t*.20),3.*math.sin(1.0+t*.20),1.62),20),
'g10':lambda t:(lambda u:((0,-1.6+u*3.3,-1.75+u*3.1),(0,3.2+u*2.,.35+u*1.0),24))(shots4_ease(t/11.)),
'h06':lambda t:((0,-1.2+t*.55,1.4),(0,12,1.35),25),
'h13':lambda t:((-1.4+t*.12,-15+t*.75,1.7),(.2,2,3.0),28)})
def shots4_ease(u): u=min(1,max(0,u));return u*u*(3-2*u)
def flag(x,y,z,h,m,sway,seed=0):
    box(x,y,z,.05,.05,h,'wood');n=10;V=[];F=[]
    for j in range(n+1):
        for i in range(4): V.append((x+.03+i*.19,y+.05*math.sin(sway+j*.7+i*.9)*(i/3),z+h-.1-j*h*.055-(0)))
    for j in range(n):
        for i in range(3): q=j*4+i;F.append((q,q+1,q+5,q+4))
    mesh('fl',V,F,m,True)
def horse(loc,rot,ph,sc=1.,res=.022,rider=True):
    """駆ける馬の影"""
    c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0);e=lambda a,r:(1,*a,0,0,0,*r);H=mat('uma',(.018,.012,.008),.6,var=.3,scale=8)
    P=[c((0,-.52,1.12),(0,.42,1.16),.255,.235),e((0,-.60,1.12),(.23,.30,.28)),c((0,.50,1.22),(0,.95,1.66),.17,.115),c((0,.95,1.66),(0,1.30,1.50),.105,.068),c((0,.40,1.05),(0,.52,1.25),.2,.17)]
    for sg,y,o_ in((-.12,.42,0.),(.12,.42,.7),(-.13,-.68,3.4),(.13,-.68,4.0)):
        s_=math.sin(ph+o_);c_=math.cos(ph+o_);kx=y+.30*s_;kz=.62+.06*c_;fx=kx+(.26*s_-.18*max(0,c_));fz=max(.04,.10+.30*max(0,c_));P+=[c((sg,y,1.0),(sg,kx,kz),.105,.058),c((sg,kx,kz),(sg,fx,fz),.050,.036),c((sg,fx,fz),(sg,fx+.07,fz-.03),.045,.05)]
    P+=[c((0,-.86,1.2),(0,-1.25,1.05),.055,.04),c((0,-1.25,1.05),(0,-1.45,.75),.05,.02)]
    solid('uma',P,.09,res,H,noise=.004,ns=9,loc=loc,rot=rot,scale=sc)
    if rider:
        T=mat('nori',(.03,.03,.04),.8);solid('nr',[c((0,-.08,1.36),(0,.12,1.86),.17,.16),e((0,.24,2.10),(.10,.115,.13)),e((0,.23,2.17),(.15,.16,.09)),c((.16,-.02,1.36),(.24,.18,.98),.10,.07),c((-.16,-.02,1.36),(-.24,.18,.98),.10,.07),c((.20,.12,1.78),(.10,.46,1.50),.06,.05),c((-.20,.12,1.78),(-.10,.46,1.50),.06,.05)],.06,res*.8,T,noise=.004,ns=16,loc=loc,rot=rot,scale=sc)
def hotoke(q):
    (x0,y0,z0),(x1,y1,z1)=q
    if 'butuE' not in M:
        m=mat('butuE',(.80,.50,.15),.34,1.,var=.22,scale=2.2,bump=.06);nt=m.node_tree;b=nt.nodes['Principled BSDF'];src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None;t=nt.nodes.new('ShaderNodeTexImage');t.image=D.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tx','butu.png'),check_existing=True);nt.links.new(t.outputs[0],b.inputs['Base Color'])
    o=mesh('bt',[(x0,y0,z0),(x1,y1,z0),(x1,y1,z1),(x0,y0,z1)],[(0,1,2,3)],'butuE');uv=o.data.uv_layers.new(name='uv')
    for li,c in zip(o.data.polygons[0].loop_indices,((0,0),(1,0),(1,1),(0,1))): uv.data[li].uv=c
def kabe(y,W,L):
    """賢人の絵の壁。4枚で1つながり"""
    if 'kenjin' not in M:
        m=mat('kenjin',(.80,.50,.15),.34,1.,var=.22,scale=2.2,bump=.06);nt=m.node_tree;t=nt.nodes.new('ShaderNodeTexImage');t.image=D.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'tx','kenjin.png'),check_existing=True);nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    a,b=y-L/8+.08,y+L/8-.08;o=mesh('kw',[(-W/2+.004,a,.12),(-W/2+.004,b,.12),(-W/2+.004,b,2.2),(-W/2+.004,a,2.2)],[(0,1,2,3)],'kenjin');uv=o.data.uv_layers.new(name='uv')
    for li,c in zip(o.data.polygons[0].loop_indices,((a/L,0),(b/L,0),(b/L,1),(a/L,1))): uv.data[li].uv=c
def cam4(k,f): return CAMS[k](f/24)
def build4(k,f,s):
    t=f/24;CL.clear();now_mats();mat('snow',(.80,.84,.90),.7,bump=.25,var=.05,scale=30);mat('hinoki',(.40,.24,.12),.62,var=.28,scale=6,bump=.25);mat('lacq',(.006,.005,.005),.10,coat=1.,var=.2,scale=2.5);mat('goldp',(.95,.60,.17),.30,1.,var=.14,scale=1.6,bump=.05);mat('tatami',(.24,.21,.095),.85,var=.12,scale=14,bump=.15);mat('andon',(1,.8,.5),.9,emit=((1,.66,.32),5.));mat('red2',(.55,.045,.015),.30,coat=.6,var=.12,scale=4);mat('ash',(.018,.016,.015),.95,bump=1.,var=.6,scale=5.);mat('burnt',(.10,.075,.062),.9,bump=1.,var=.65,scale=3.2);mat('mizu',(.10,.34,.50),.85,var=.1,scale=10)
    r=random.Random(5)
    def cloth(): 
        m=M['lacq'];b=m.node_tree.nodes['Principled BSDF'];b.inputs['Roughness'].default_value=.12
    if k=='g01':   # 窓の内側。黒漆の部屋
        room(6.4,9.,3.0,wall='lacq',floor='lacq',ceil='lacq')
        for sg in(-1,1): box(sg*1.6,6.2,0,.22,.22,.06,'lacq');box(sg*1.6,6.2,.06,.18,.18,.46,'andon');light('l','POINT',(sg*1.45,6.0,.35),16,(1,.60,.28),.14)
        flush();world((0,0,0),(0,0,0),0);light('w','AREA',(0,-.4,1.7),170,(.70,.82,1),1.7,target=(0,5,.6));camera((-.3,.4,1.45),(.35,8,1.25),23)
    if k in('g02','g03','g04'):   # 金の襖絵の壁。絵は合成で描く
        W=3.4;n=4
        for i in range(n): x=-W+(i+.5)*2*W/n;box(x,3.,.10,2*W/n-.10,.04,2.0,'leafw')if False else mesh('pn',[(x-W/n+.05,3.,.10),(x+W/n-.05,3.,.10),(x+W/n-.05,3.,2.10),(x-W/n+.05,3.,2.10)],[(0,1,2,3)],'goldp')
        for i in range(n+1): x=-W+i*2*W/n;box(x,2.97,.04,.07,.07,2.12,'lacq')
        box(0,2.97,2.10,2*W+.2,.10,.12,'lacq');box(0,2.97,0,2*W+.2,.12,.10,'lacq');box(0,3.03,2.2,2*W+.2,.05,1.,'goldp' if k!='g02' else 'lacq')
        mesh('tm',[(-6,-3,0),(6,-3,0),(6,3.1,0),(-6,3.1,0)],[(0,1,2,3)],'tatami' if k!='g02' else 'lacq');flush();world((.01,.012,.02),(.02,.02,.025),1.);light('a','AREA',(-1.6,.8,.9),46,(1,.66,.34),.5,target=(0,3,1.1));light('b','AREA',(1.9,1.2,.7),26,(1,.60,.28),.35,target=(1.2,3,1.1));camera((0,-1.55,1.18),(0,3,1.10),30)
    if k=='g06':   # 屋根裏。絵のない低い部屋
        mat('yane',(.16,.105,.062),.9,var=.35,scale=5,bump=.7);mesh('f',[(-6,-3,0),(6,-3,0),(6,14,0),(-6,14,0)],[(0,1,2,3)],'yane')
        for sg in(-1,1): mesh('rf',[(sg*4.2,-3,.2),(sg*4.2,14,.2),(0,14,3.3),(0,-3,3.3)],[(0,1,2,3)],'yane')
        for i in range(12): 
            y=-2+i*1.4;box(0,y,2.02 if i%2 else 2.35,8,.26,.28,'wood')
            for sg in(-1,1):
                box(sg*1.7,y,0,.22,.22,2.4,'wood')
                m=Vector((sg*2.1,y,1.75));o=box_obj(.14,.14,5.3,'wood');o.location=(sg*4.2,y+.3,.2);o.rotation_euler=(0,-sg*math.atan2(4.2,3.1),0)
        box(0,13.6,0,8,.1,1.1,'yane');box(-2.3,13.6,1.1,3.4,.1,2.2,'yane');box(2.3,13.6,1.1,3.4,.1,2.2,'yane')
        for q in range(5): box(-.5+q*.25,13.55,1.1,.05,.06,1.2,'black')
        flush();world((0,0,0),(.8,.9,1.),0.);light('w','AREA',(0,14.4,1.8),900,(.80,.90,1),1.3,target=(0,3,.3));light('k','AREA',(0,-2.2,1.7),14,(1,.72,.44),1.,target=(0,4,1));camera(*cam4('g06',f))
    if k in('g08','h08x'):   # 八角の部屋。外の柱は朱、内の柱は金
        P=ringpts(4.3,4.3,8);Q=ringpts(2.5,2.5,8);mat('butu',(.80,.50,.15),.34,1.,var=.22,scale=2.2,bump=.06);mesh('f',[(x,y,0) for x,y in ringpts(4.6,4.6,8)],[tuple(range(8))],'lacq');mesh('c',[(x,y,3.3) for x,y in ringpts(4.6,4.6,8)],[tuple(range(8))[::-1]],'goldp')
        for i in range(8):
            a,b=np.array(P[i]),np.array(P[(i+1)%8]);m=(a+b)/2;l=np.linalg.norm(b-a);an=math.atan2(*(b-a)[::-1]);d=(b-a)/l
            box(*a,0,.28,.28,3.3,'red2',an+.39);box(*m,2.45,l,.16,.2,'red2',an);box(*m,0,l,.18,.16,'red2',an);box(*m,2.65,l,.05,.65,'butu',an)
            if i%2:
                for q in range(-7,8): box(*(m+d*q*.21),.16,.05,.06,2.3,'red2',an)
            else: hotoke([(*(m-d*(l/2-.16)),.16),(*(m+d*(l/2-.16)),2.45)])
            a2=np.array(Q[i])
            if i%2==0: box(*a2,0,.22,.22,3.3,'gold',an+.39)
            c_=np.array(Q[(i+1)%8]);m2=(a2+c_)/2;box(*m2,2.9,np.linalg.norm(c_-a2),.12,.18,'gold',math.atan2(*(c_-a2)[::-1]))
        flush();world((.45,.58,.80),(1.,.82,.62),1.3);light('s','SUN',(0,0,0),6,(1,.78,.50),.03,target=(-40,42,-24));light('a','AREA',(0,0,3.1),70,(1,.72,.42),1.6,target=(0,0,0));camera(*cam4('g08',f))
    if k in('g07',):   # 扉のすき間の光
        room(3.4,6.,2.5,wall='lacq',floor='lacq',ceil='lacq');u=shots4_ease((t-.5)/2.2);box(-.62-.02-u*.10,5.86,.05,1.2,.06,2.1,'lacq');box(.62+.02+u*.10,5.86,.05,1.2,.06,2.1,'lacq')
        flush();world((0,0,0),(0,0,0),0);[D.objects.remove(o) for o in list(D.objects) if False];light('a','AREA',(0,5.94,1.2),0.,(1,.5,.25),1.);mat('gl',(1,.5,.2),.9,emit=((1,.36,.12),26.));box(0,5.90,.05,.04+u*.20,.01,2.1,'gl');flush();light('l','AREA',(0,5.8,1.2),10+70*u,(1,.42,.16),.5,target=(0,0,.4));camera((.12,.5+t*.10,1.35),(0,6,1.25),30)
    if k in('g10','g12','g14','g14r','g13'):   # 最上階。内も外も金
        W=6.;H=3.1;mesh('f',[(-W/2,1.6,0),(W/2,1.6,0),(W/2,W+1.6,0),(-W/2,W+1.6,0),(-W/2,1.6-1.6,0),(-.7,0,0),(-.7,1.6,0),(.7,0,0),(W/2,0,0),(.7,1.6,0)],[(0,1,2,3),(4,5,6,0),(7,8,1,9)],'lacq')
        for i in range(8): box(0,2.+i*.8,0,W,.025,.008,'gold')
        mesh('ce',[(-W/2,0,H),(W/2,0,H),(W/2,W+1.6,H),(-W/2,W+1.6,H)],[(3,2,1,0)],'goldp')
        for i in range(8): box(-W/2+i*W/7,(W+1.6)/2,H-.09,.07,W+1.6,.09,'gold');box(0,i*(W+1.6)/7,H-.09,W,.07,.09,'gold')
        L=W+1.6
        for sg in(-1,1):
            for i in range(4): y=(i+.5)*L/4;mesh('w',[(sg*W/2,y-L/8+.08,.12),(sg*W/2,y+L/8-.08,.12),(sg*W/2,y+L/8-.08,2.2),(sg*W/2,y-L/8+.08,2.2)],[(0,1,2,3)],'goldp') if k!='g12' or sg>0 else kabe(y,W,L);box(sg*W/2,y-L/8,0,.17,.17,H,'gold')
            box(sg*W/2,L/2,2.2,.17,L,.14,'gold');box(sg*W/2,L/2,2.34,.05,L,H-2.34,'goldp');box(sg*W/2,L/2,0,.17,L,.12,'gold')
        u=shots4_ease((t-4.6)/2.2) if k=='g10' else 1.
        for sg in(-1,1):
            box(sg*2.35,L,.05,1.3,.06,2.15,'goldp');box(sg*(.85+u*1.45),L-.07,.05,1.68,.05,2.15,'goldp');box(sg*W/2,L,0,.18,.18,H,'gold')
        for x in(-1.72,1.72): box(x,L,0,.17,.17,H,'gold')
        box(0,L,2.2,W,.17,.14,'gold');box(0,L,2.34,W,.05,H-2.34,'goldp');shaft() if k=='g10' else None
        if k=='g10':
            for o in list(D.objects): pass
        rail([(-4.4,L+1.4),(4.4,L+1.4),(4.4,L+1.5),(-4.4,L+1.5)],0,h=.85);box(0,L+.8,-.12,9,1.6,.12,'red2')
        flush();lakebg()
        if k in('g14','g14r','g12'): box(0,4.6,0,1.9,1.9,.10,'tatami');box(0,4.6,.10,.62,.62,.09,'red2');flush()
        if k=='g14r': world((.02,.02,.05),(.42,.075,.02),1.);light('s','AREA',(0,L+3,1.4),900,(1,.20,.04),3.,target=(0,2,1.4));light('a','AREA',(0,4,2.9),9,(1,.6,.3),2.,target=(0,4,0))
        else: world((.20,.36,.62),(1.,.80,.58),1.15);light('s','SUN',(0,0,0),5.5,(1,.74,.44),.02,target=(9,-40,-15));light('a','AREA',(0,3.4,2.9),46,(1,.76,.46),2.4,target=(0,3.4,0))
        if k=='g10': camera(*cam4('g10',f))
        elif k=='g12': camera((1.7,1.0,1.35),(-2.9,5.4,1.5),24)
        elif k=='g13': camera((.9,7.2,1.62),(-.5,40,-6.),26)
        else: camera((-.2,.5,1.30),(.1,9,1.12),24)
    if k in('g11','h15b'):   # 軒に下がる鐘
        tenshu(ZS);
        if k=='g11': world((.24,.40,.68),(1.,.80,.58),1.);light('s','SUN',(0,0,0),5.5,(1,.74,.44),.02,target=(30,40,-20))
        else: world((.015,.012,.02),(.34,.055,.012),1.);light('s','AREA',(-9,-14,ZS+20),5200,(1,.26,.05),5.,target=(-5,-5,ZS+30));light('s2','AREA',(-1.5,-9,ZS+24),1500,(1,.36,.08),2.,target=(-5,-5,ZS+30))
        n=30;pr=[(0,.95),(.10,.94),(.20,.86),(.245,.70),(.25,.40),(.275,.16),(.33,.0),(.29,.0),(.22,.3),(.2,.7)]
        th=(.13 if k=='g11' else .34)*math.sin(t*(2.2 if k=='g11' else 4.2));V=[];F=[]
        for (rr,z) in pr:
            for i in range(n): a=i/n*2*math.pi;V.append((rr*math.cos(a),rr*math.sin(a),z-1.1))
        for j in range(len(pr)-1):
            for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        bronze();o=mesh('kn',V,F,'bronze',True);o.scale=(.9,)*3;P_=(-5.15,-5.15,ZS+30.02-(max(0,t-2.2)**2*4.9 if k=='h15b' else 0));o.location=P_;o.rotation_euler=(th*.6,th,0);z_=box_obj(.03,.03,-.55,'bronze');z_.location=(P_[0],P_[1],P_[2]-.9);z_.rotation_euler=(th,th*1.4,0)
        c=camera((-7.35,-8.0,ZS+28.55),(-4.75,-4.6,ZS+29.55),32);dof(c,3.6,4.)
    # ---- 第5章 ----
    if k in('h01',):   # 赤い空の下、静かな安土
        top=hill();water(sc=.12,st=.10);world((.010,.012,.028),(.50,.085,.022),1.);light('m','SUN',(0,0,0),.10,(.5,.6,1),.02,target=(50,40,-45));M['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=7.;camera((-250,-1000,12),(30,0,86),46)
    if k in('h02','h02b'):   # 夜の町。戸が次々に開く
        r=random.Random(12);mat('ita',(.16,.125,.095),.9,var=.4,scale=5,bump=.6);mat('tuti',(.34,.26,.17),.95,var=.2,scale=3,bump=.3);mat('hi',(1,.6,.25),.9,emit=((1,.50,.16),3.2));mesh('g',[(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[(0,1,2,3)],'soil')
        for x0,sg in((-5.4,1),(5.4,-1)):
            y=-5;j=0
            while y<70:
                w=6.4;h=3.1;d=7.6;x=x0;yy=y+w/2;box(x-sg*.4,yy,0,d-.8,w,h,'tuti')
                for i in range(5): box(x+sg*(d/2+.03),yy-w/2+i*w/4,0,.14,.16,h,'wood')
                box(x+sg*(d/2),yy,h*.70,.1,w,h*.30,'tuti')
                for i in range(4):
                    on=.25+j*.16+(sg>0)*.12+(i%2)*.1;u=shots4_ease((t-on)/.35) if i in(1,2) else 0
                    box(x+sg*(d/2-.02)-sg*.02,yy-w/2+(i+.5)*w/4+u*(w/4-.2)*(1 if i==2 else -1),.05,.05,w/4-.12,h*.66,'black')
                    if u>0: box(x+sg*(d/2-.38),yy-w/2+(i+.5)*w/4,.05,.03,w/4-.12,h*.66,'hi')
                on=.25+j*.16
                if t>on: light('l','POINT',(x+sg*(d/2+.5),yy,1.2),46*shots4_ease((t-on)/.4),(1,.54,.20),.3)
                rh=d*.23;D_=d/2+.95;v=[(-D_,-w/2-.35,h-.12),(D_,-w/2-.35,h-.12),(D_,w/2+.35,h-.12),(-D_,w/2+.35,h-.12),(0,-w/2-.35,h+rh),(0,w/2+.35,h+rh)];mesh('r',[(x+a_,yy+b_,c_) for a_,b_,c_ in v],[(0,3,5,4),(1,4,5,2),(0,4,1),(2,5,3)],'ita');y+=w+.5;j+=1
        Q=crowd_defs();
        for i in range(26): sg=r.choice((-1,1));sp=r.uniform(1.6,2.8);y0=r.uniform(4,46);put_man(Q,i,(r.uniform(-1.4,1.4),y0+sg*t*sp,0),(0 if sg>0 else math.pi)+r.uniform(-.2,.2),1.)
        flush();world((.010,.014,.032),(.06,.030,.030),1.);light('m','SUN',(0,0,0),.6,(.45,.62,1),.02,target=(45,30,-34));camera((-.4,-4.2,2.0),(.3,26,2.6),24)
    if k=='h03':   # 留守役の背中。手に鍵の束
        room(6.4,10,3.,wall='lacq',floor='lacq',ceil='lacq');c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0);samurai((.25,2.6,0),.0,1.70,res=.006,wings=True,arms=((.125,-.02,.64),(.13,.05,.50),(-.12,-.01,.64),(-.10,.05,.53)),top=(.045,.04,.035),bot=(.035,.03,.03));bronze()
        solid('te',[(1,0,0,0,0,0,0,.040,.034,.052)],.01,.004,M['skin'] if 'skin' in M else mat('skin',(.42,.25,.17),.55),loc=(.475,2.70,.80))
        for i in range(24): a=i/24*6.283;box(.475+.055*math.cos(a),2.70,.70+.055*math.sin(a)*1.,.016,.012,.012,'bronze')
        for i in range(6): a=-.6+i*.24;x0,z0=.475+.05*math.sin(a),.655;o=box_obj(.014,.010,-.17-.02*(i%3),'bronze');o.location=(x0,2.69+.01*i,z0);o.rotation_euler=(0,-a*.5+.05*math.sin(t*2.2),0);o=box_obj(.045,.010,-.03,'bronze');o.location=(x0+.0,2.69+.01*i,z0-.15);o.rotation_euler=(0,-a*.5,0)
        for sg in(-1,1): box(sg*2.0,7.,0,.22,.22,.06,'lacq');box(sg*2.0,7.,.06,.18,.18,.5,'andon');light('l','POINT',(sg*1.8,6.8,.4),30,(1,.60,.28),.15)
        flush();world((0,0,0),(0,0,0),0);light('k','AREA',(1.8,1.,1.5),30,(1,.66,.36),.6,target=(.4,2.7,.8));light('b','AREA',(-2,0,2.4),14,(.5,.65,1),1.4,target=(.2,2.6,1.2));o=camera((1.05,.95,.98),(.30,2.75,.93),34);dof(o,1.85,3.2)
    if k in('h04','h05'):   # 灯明。手がそっと覆う
        mat('kawa',(.10,.07,.05),.6,var=.3,scale=20);n=40;V=[];F=[];pr=[(.0,.0),(.03,.0),(.05,.012),(.058,.024),(.052,.024),(.045,.014),(.0,.008)]
        for rr,z in pr:
            for i in range(n): a=i/n*6.283;V.append((rr*math.cos(a),rr*math.sin(a),z+.16))
        for j in range(len(pr)-1):
            for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
        mesh('sara',V,F,'kawa',True);box(0,0,0,.028,.028,.16,'lacq');box(0,0,-.012,.14,.14,.014,'lacq');box(.018,0,.176,.060,.004,.004,'snow')
        mesh('tb',[(-4,-2,-.012),(4,-2,-.012),(4,4,-.012),(-4,4,-.012)],[(0,1,2,3)],'lacq');mesh('bk',[(-3,1.6,-.1),(3,1.6,-.1),(3,1.6,2.4),(-3,1.6,2.4)],[(0,1,2,3)],'goldp')
        w=1.
        if k=='h05':
            J,kn=sdf.flat(.85);P=[(0,*a,*b,r1,r2,0) for a,b,r1,r2 in J['palm']]
            for f_,r_ in zip(J['f'],J['r']):
                for i in range(3): P.append((0,*f_[i],*f_[i+1],r_[i],r_[i+1],0))
            sk=mat('skh',(.40,.225,.145),.5,var=.12,scale=50,bump=.10);sk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.12;u=shots4_ease((t-1.2)/3.4)
            h=solid('hand',P+kn,.010,.0015,sk,noise=.00008,ns=300);h.rotation_euler=(-.10,-1.18,-.25);h.location=(.33-.16*u,-.045,.215);sl=solid('sl',[(0,.004,-.036,-.115,.004,-.075,-.34,.050,.085,0)],.004,.003,mat('slv',(.05,.042,.035),.9,var=.3,scale=90,bump=.3),noise=.0022,ns=60);sl.rotation_euler=h.rotation_euler;sl.location=h.location;w=1-.5*u
        flush();world((.004,.005,.008),(.006,.006,.007),1.);light('fl','POINT',(.045,0,.205),1.5*w,(1,.52,.18),.008);o=camera((-.06,-.52,.24),(.02,0,.185),50 if k=='h04' else 42);dof(o,.52,4.5)
    if k=='h06':   # 無人の廊下。戸が閉まる
        corridor(16);u=shots4_ease((t-1.6)/2.6)
        for sg in(-1,1): box(sg*(1.30-u*.66),13.9,.08,1.28,.06,2.2,'goldp')
        mat('dw',(1,.8,.6),.9,emit=((.9,.62,.42),2.6));box(0,14.6,0,2.6,.02,2.6,'dw');flush();world((0,0,0),(0,0,0),0);light('a','AREA',(0,14.2,1.2),max(4,330*(1-u)),(1,.72,.46),1.8*(1.02-u*.95),target=(0,0,.3));light('k','AREA',(0,-1.,2.4),10,(.5,.65,1),1.4,target=(0,8,1));camera(*cam4('h06',f))
    if k=='h07':   # 水色の旗が門をくぐる
        road(gate=False,y1=30);gatehouse(0,14,14*.323,7.6)
        for m_ in('snow',):
            nt=M[m_].node_tree
            for n_ in nt.nodes:
                if n_.type=='VALTORGB': n_.color_ramp.elements[0].color=(.055,.075,.030,1);n_.color_ramp.elements[1].color=(.10,.125,.05,1)
        Q=crowd_defs(snow_=False)
        for i in range(54):
            y=1.5+i*.42+t*.55;x=r.uniform(-2.8,2.8);z=math.floor(y/.62+.6)*.20+.22;put_man(Q,i,(x,y,z),r.uniform(-.08,.08),r.uniform(.95,1.04))
            if i%2==0: flag(x+.2,y,z+.9,2.9,'mizu',t*4+i,i)
        flush();world((.16,.24,.38),(.72,.66,.60),.9);light('s','SUN',(0,0,0),3.4,(1,.80,.58),.03,target=(26,34,-26));camera((-1.7,-3.4,1.9),(.5,14,7.6),25)
    if k=='h08':   # 金の部屋に、泥の足跡
        mat('mud',(.016,.010,.006),.75,var=.5,scale=60);room(6.4,8.4,3.2,ceil='goldp')
        for tr in range(5):
            x0=r.uniform(-1.4,1.4);dx=r.uniform(-.16,.16)
            for i in range(15):
                y=-.2+i*.42+r.uniform(-.05,.05);x=x0+dx*i*.42+(.10 if i%2 else -.10);a=r.uniform(-.2,.2);V=[];n=16
                z_=.0022+.00012*(tr*15+i);sd=1 if i%2 else -1;ca,sa=math.cos(a),math.sin(a);P_=lambda u,v:(x+u*ca-v*sa,y+u*sa+v*ca,z_)
                n=26   # 足の裏: かかと、土踏まず、指のつけ根、5本の指
                for q in range(n): b=q/n*6.283;v_=math.sin(b);wd=.034+.012*max(0,v_)-(.013 if sd*math.cos(b)<0 else .003)*math.exp(-((v_+.15)/.42)**2);V.append(P_(wd*math.cos(b)+r.uniform(-.002,.002),.098*v_+r.uniform(-.002,.002)))
                mesh('md',V,[tuple(range(n))],'mud')
                for q in range(5): tx=-sd*(.031-.0155*q);ty=.118-.0042*q*q*.55;tr_=.0125-.0014*q;mesh('md',[P_(tx+tr_*math.cos(b),ty+tr_*1.25*math.sin(b)) for b in [w*.7854 for w in range(8)]],[tuple(range(8))],'mud')
        for i in range(5): x,y=r.uniform(-2,2),r.uniform(3,7);box(x,y,0,.62,.42,.34,'lacq',r.uniform(-.6,.6));box(x+r.uniform(-.5,.5),y+.5,0,.64,.44,.05,'lacq',r.uniform(-.8,.8))
        bronze();flush();world((0,0,0),(0,0,0),0);light('w','AREA',(-1.,-.6,1.4),260,(.85,.90,1),1.5,target=(0,6,.2));light('a','AREA',(1,6,2.8),60,(1,.70,.38),2.,target=(0,4,0));o=camera((-.3,-.55,.46),(.25,5,.42),24);dof(o,2.0,4.)
    if k=='h09':   # 空になった蔵の棚
        mat('tana',(.12,.075,.042),.8,var=.35,scale=5,bump=.5);mat('ktuti',(.32,.29,.24),.95,var=.2,scale=3,bump=.3);box(0,6.2,0,8,.2,4,'ktuti')
        for sg in(-1,1):
            box(sg*2.9,2.5,0,.2,8,4,'ktuti')
            for z in(.45,1.15,1.85,2.55): box(sg*2.35,2.8,z,.9,6.4,.06,'tana')
            for i in range(5): box(sg*1.93,-.2+i*1.5,0,.12,.12,2.9,'tana')
        for z in(.45,1.15,1.85,2.55): box(0,5.7,z,3.6,.8,.06,'tana')
        mesh('f',[(-4,-3,0),(4,-3,0),(4,7,0),(-4,7,0)],[(0,1,2,3)],'tana');mesh('c',[(-4,-3,3.6),(4,-3,3.6),(4,7,3.6),(-4,7,3.6)],[(3,2,1,0)],'tana')
        for i in range(3): box(r.uniform(-1.2,1.2),r.uniform(1.4,4.6),0,.6,.42,.30,'lacq',r.uniform(-.8,.8))
        box(2.3,3.4,1.21,.3,.3,.22,'lacq',.3);flush();world((0,0,0),(0,0,0),0);light('w','AREA',(.6,-2.2,2.2),130,(.80,.88,1),1.,target=(-.2,6,.8));light('k','POINT',(-1.2,3,2.6),6,(1,.65,.35),.2);camera((.15,-2.2,1.3),(-.05,5.7,1.35),24)
    if k=='h10':   # 雨の竹やぶ。馬だけが走る
        mat('take',(.055,.095,.035),.42,var=.35,scale=3);mat('take2',(.035,.07,.02),.7,var=.5,scale=3);mesh('g',[(-60,-20,0),(60,-20,0),(60,80,0),(-60,80,0)],[(0,1,2,3)],'soil');lc=leafclump(240,5,.17,'take2')
        for i in range(520):
            x,y=r.uniform(-26,26),r.uniform(-1,44)
            if abs(y-7.6)<1.5 or (y<3 and abs(x)<2.2): continue
            h=r.uniform(8,13);o=box_obj(.085,.085,h,'take');o.location=(x,y,0);tx,ty=r.uniform(-.07,.07),r.uniform(-.07,.07);o.rotation_euler=(tx,ty,r.uniform(0,3))
            for q in range(3): u=r.uniform(.5,1.);inst(lc,(x+ty*h*u,y-tx*h*u,h*u),r.uniform(.8,1.3),(0,0,r.uniform(0,6)))
        horse((-5.5+t*4.4,7.6,0),-math.pi/2,t*13.,rider=False,res=.018);flush();world((.09,.13,.17),(.26,.32,.36),.9);light('b','AREA',(3,40,9),9000,(.70,.82,.95),16.,target=(0,4,1));camera((-.6+t*.5,-2.6,1.5),(.4+t*1.1,9,1.7),30)
    if k=='h10b':   # 雨の竹やぶ。水色の旗、槍、陣笠だけが残る
        mat('take',(.055,.095,.035),.42,var=.35,scale=3);mat('take2',(.035,.07,.02),.7,var=.5,scale=3);mat('doro',(.050,.040,.028),.30,var=.5,scale=1.5,bump=1.1);mat('mizuw',(.13,.30,.39),.55,var=.35,scale=5);mat('kasa',(.018,.016,.015),.22,coat=.6,var=.3,scale=8);mat('hogin',(.45,.46,.48),.25,.95,var=.3,scale=20);mat('mizutama',(.02,.025,.03),.06)
        n=130;V=[];hz=lambda x,y:.075*nz.noise((x*.9,y*.9,1))+.03*nz.noise((x*3.3,y*3.3,4))
        for j in range(n+1):
            for i in range(n+1): x=-7+14*i/n;y=-3+14*j/n;V.append((x,y,hz(x,y)))
        mesh('g',V,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)],'doro',True)
        mesh('g2',[(-60,10,-.05),(60,10,-.05),(60,80,-.05),(-60,80,-.05)],[(0,1,2,3)],'doro');mesh('mz',[(-7,-3,-.018),(7,-3,-.018),(7,11,-.018),(-7,11,-.018)],[(0,1,2,3)],'mizutama')
        lc=leafclump(240,5,.17,'take2')
        for i in range(560):
            x,y=r.uniform(-22,22),r.uniform(1.5,44)
            if y<7 and abs(x-.2)<2.6+y*.12: continue
            h=r.uniform(8,13);o=box_obj(.085,.085,h,'take');o.location=(x,y,-.1);tx,ty=r.uniform(-.08,.08),r.uniform(-.08,.08);o.rotation_euler=(tx,ty,r.uniform(0,3))
            for q in range(3): u=r.uniform(.45,1.);inst(lc,(x+ty*h*u,y-tx*h*u,h*u),r.uniform(.8,1.3),(0,0,r.uniform(0,6)))
        for i in range(420): x,y=r.uniform(-4,4),r.uniform(-1,9);o=mesh('ha',[(0,0,0),(.05,.012,.006),(.13,0,.002),(.05,-.012,.006)],[(0,1,2,3)],'take2');o.location=(x,y,hz(x,y)+.006);o.rotation_euler=(r.uniform(-.2,.2),r.uniform(-.2,.2),r.uniform(0,6))
        # 傾いた旗。ぬれて重く垂れ、裾が破れている
        bx,by,lean=.75,3.0,-.36;L=2.75;o=box_obj(.036,.036,L,'wood');o.location=(bx,by,-.1);o.rotation_euler=(.10,lean,0);dx,dy,dz=math.sin(lean),-math.sin(.10)*math.cos(lean),math.cos(lean);W_=26;H_=44;V=[]
        for j in range(H_+1):
            v=j/H_;px,py,pz=bx+dx*(L-.12-v*1.55),by+dy*(L-.12-v*1.55),-.1+dz*(L-.12-v*1.55)
            for i in range(W_+1):
                u=i/W_;g=.50*u*(1-.35*v);dr=.62*u*u+.10*u;V.append((px-g*.92-.02,py-.02+.085*math.sin(u*19+v*2.6+1.5*math.sin(v*3))*(.35+u)+.03*nz.noise((u*4,v*5,2)),pz-dr-.03*u*math.sin(v*9)))
        mesh('hata',V,[(j*(W_+1)+i,j*(W_+1)+i+1,(j+1)*(W_+1)+i+1,(j+1)*(W_+1)+i) for j in range(H_) for i in range(W_) if not (j/H_>.80+.17*nz.noise((i*.33,0,7)) or (i/W_>.90+.10*nz.noise((j*.3,3,1))))],'mizuw',True)
        # 折れた槍と陣笠
        o=box_obj(.032,.032,2.6,'wood');o.location=(-1.75,2.35,.05);o.rotation_euler=(0,math.pi/2-.03,.42);mesh('ho',[(0,0,.0),(.0,.022,.012),(.0,-.022,.012),(.30,0,.008)],[(0,1,3),(0,3,2),(1,2,3)],'hogin').location=(.61,3.41,.10)
        def kasa(x,y,z,rx,ry):
            m_=40;V=[(0,0,.17)];F=[]
            for q in range(1,9):
                for i in range(m_): a_=2*math.pi*i/m_;V.append((.235*q/8*math.cos(a_),.235*q/8*math.sin(a_),.17*(1-(q/8)**1.25)))
            F=[(0,1+i,1+(i+1)%m_) for i in range(m_)]+[(1+(q-1)*m_+i,1+q*m_+i,1+q*m_+(i+1)%m_,1+(q-1)*m_+(i+1)%m_) for q in range(1,8) for i in range(m_)]
            o=mesh('ks',V,F,'kasa',True);o.location=(x,y,z);o.rotation_euler=(rx,ry,0)
        kasa(-.62,1.75,.045,.12,-.30);kasa(1.75,4.3,.16,1.25,.4)
        flush();world((.09,.13,.17),(.26,.32,.36),.9);light('b','AREA',(2,34,10),9000,(.70,.82,.95),16.,target=(0,3,1));light('k','AREA',(-4.5,.2,4.2),190,(.66,.80,.95),2.2,target=(.3,3,.8));camera((-.15,-1.75,.62),(.05,3.4,1.02),30)
    if k in('h11','h13'):   # 門の上の見張りと早馬 / 人のいない門
        gatehouse(0,3,0,6.4);mesh('g',[(-60,-40,0),(60,-40,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],'soil')
        for sg in(-1,1):
            stonepoly([(sg*q,y) for q,y in((8.,1.2),(34,1.2),(34,14),(8.,14))][::sg],0,3.6,.2,6,1.,mt='moss');box(sg*21,2.2,3.6,26,.4,1.9,'white');box(sg*21,2.2,5.5,26,1.3,.16,'tile')
            for i in range(12): x,y=sg*r.uniform(9,32),r.uniform(8,30);tree(x,y,3.,r.uniform(9,14),r,i%2)
        for o in list(D.objects):
            if o.name.startswith('gs'): D.objects.remove(o)
        if k=='h11':
            for x in(-4.6,4.6): box(x,.1,0,.10,.10,1.9,'wood');box(x,.1,1.9,.34,.34,.42,'andon');light('l','POINT',(x,-.3,2.0),60,(1,.50,.18),.2)
            pass
            horse((3.2-t*.5,-13.+t*2.1,0),.12,t*12.,res=.018);box(3.2-t*.5+.55,-13.+t*2.1+.5,2.2,.18,.18,.28,'andon');light('t','POINT',(3.2-t*.5+.5,-13.+t*2.1+.6,2.3),46,(1,.52,.20),.12)
        else:
            mat('hi1',(1,.6,.25),.9,emit=((1,.50,.16),4.));box(4.6,38,6.5,1.2,.1,1.0,'hi1');[tree(4.6+q*2.6+r.uniform(-.6,.6),42+r.uniform(-2,3),-.2,r.uniform(9,13),r,q%2) for q in range(-5,6)];box(4.6,38.1,5.,.12,.12,2.4,'wood');light('l','POINT',(4.6,36.8,7),60,(1,.52,.2),.3)
        flush();world((.010,.015,.034),(.024,.032,.056),1.);light('m','SUN',(0,0,0),.9 if k=='h13' else .5,(.45,.62,1),.02,target=(40,44,-34));camera(*(((-3.2,-17.5,1.7),(.7,2.2,3.4),29) if k=='h11' else cam4('h13',f)))
    if k=='h12':   # 湖沿いを駆ける馬の列
        mat('mizu2',(.05,.065,.09),.85,var=.15,scale=.4);water(m='mizu2',sc=.35,st=.25);V=[];F=[]
        mesh('g',[(-90,-9,.25),(90,-9,.25),(90,9.6,.30),(-90,9.6,.30),(-90,13,-.4),(90,13,-.4)],[(0,1,2,3),(3,2,5,4)],'soil')
        for i in range(7): x=-7.5+i*3.1+t*3.2;horse((x,6.+.5*math.sin(i*2.),.3),-math.pi/2,t*13+i*1.7,res=.024)
        r2=random.Random(2);tufts(5200,lambda q:(q.uniform(-16,26),q.uniform(-1.5,8),.27),r2,.32)
        for d,h in((5200,360),(7000,620)):
            V=[];F=[];n=140
            for i in range(n+1): x=-7000+14000*i/n;q=h*(.4+.6*(.5+.5*nz.fractal((x*.0007+h,0,0),1,2,5)));V+=[(x,d,-1),(x,d,max(16,q))]
            for i in range(n): F.append((2*i,2*i+2,2*i+3,2*i+1))
            mesh('mt',V,F,'black')
        flush();world((.020,.040,.085),(.30,.26,.30),.9);light('s','SUN',(0,0,0),.6,(.5,.65,1),.03,target=(-24,-40,-14));camera((-2.6+t*2.2,-5.2,1.25),(.8+t*2.4,8,1.75),28)
    if k=='h14':   # 雲が月を隠し、山が黒くなる
        top=hill();water(sc=.12,st=.10);world((.010,.016,.036),(.030,.042,.070),1.);light('m','SUN',(0,0,0),.85,(.45,.62,1),.02,target=(40,60,-34));camera((-250,-1000,12),(20,0,104),42)
    if k=='h16':   # 夜明けの煙。湖が灰色
        (now_hill(),hill(castle=False,trees=11000));water(sc=.08,st=.12);top=shots.hill.hz(0,0)
        L=[]
        stonepoly(grow(KI,.5),0,20,.32,1,1.6);[setattr(o,'location',(0,0,top-3)) for o in D.objects if o.name.startswith(('stones','core'))]
        mat('ash2',(.03,.027,.025),.95,var=.5,scale=.8);q0=set(D.objects)
        for i in range(150): x,y=r.uniform(-14,14),r.uniform(-11,11);o=box_obj(.4,.4,r.uniform(1.5,7),'ash2');o.location=(x,y,top+16.8);o.rotation_euler=(r.uniform(-1.3,1.3),r.uniform(-1.3,1.3),0)
        flush();world((.30,.33,.38),(.62,.58,.56),.9);light('s','SUN',(0,0,0),1.3,(1,.80,.62),.05,target=(-46,30,-14));camera((-250,-1000,16),(16,0,82),50)
    if k=='h17':   # 灰の上を歩く足。礎石
        shots_build['6a'](s,r,t)
shots_build={}
def _six(s,r,t):
    ground(40,.16,'ash',220,f=.5);L=[]
    for i in range(-4,5):
        for j in range(0,9):
            if i==0 and j==3: continue
            L.append((i*2.12+.3,j*2.12+.2,.04,r.uniform(.9,1.2),r.uniform(.85,1.1),.42,r.uniform(0,3)))
    rocks(L,'burnt',3,3,.16)
    for i in range(90): x,y=r.uniform(-9,9),r.uniform(-1,18);box(x,y,.02,r.uniform(.05,.14),r.uniform(.3,1.6),r.uniform(.05,.12),'ash',r.uniform(0,3.1))
    for j,(x,y0,sd) in enumerate(((2.9,13.2,0.),(3.9,14.6,1.2),(1.9,15.2,2.2),(-4.6,16.,.6))): samurai((x,y0+t*.35,.05),0.,1.66,step=math.sin(t*4.2+sd),top=(.03,.03,.035),bot=(.035,.03,.028),wings=False,res=.014,feet=(.25,.18,.09),seed=j)
    flush();world((.10,.12,.15),(.46,.43,.42),.9);light('s','SUN',(0,0,0),2.2,(1,.76,.54),.03,target=(-30,-34,-13));o=camera((-.55,-1.7,.78),(.35,6.0,.62),29);dof(o,3.4,5.6)
shots_build['6a']=_six
_p3=shots3.pick3;_c3=shots1.cam1
def pick4(k,f,s): (build4 if k[0] in 'gh' else _p3)(k,f,s)
shots.build=pick4;shots1.build1=pick4;shots1.cam1=lambda k,f:cam4(k,f) if k[0] in 'gh' else _c3(k,f)
RC=('g06','g08','h13')
if __name__=='__main__':
    shots.THR=int(os.environ.get('THR','4'));shots.STEP=int(os.environ.get('STEP','1'));shots.OUT=os.environ.get('OUT','o');K,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]);a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>5 else (0,1)
    for k in K.split(','):
        try: (shots1.runcam(k,w,h,spp,a,b,shots.STEP,shots.OUT,shots.THR) if k in RC else run(k,w,h,spp,a,b))
        except Exception as e: import traceback;traceback.print_exc()
