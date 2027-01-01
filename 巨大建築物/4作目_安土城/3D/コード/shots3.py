"""第3章の3D（元日の客）"""
import shots2
from shots2 import *
import shots,shots1
_light3=light
def light(*a,**k):
    """灯りの面そのものは画に写さない"""
    o=_light3(*a,**k)
    for q in D.objects:
        if q.type=='LIGHT' and q.data.type=='AREA': q.visible_camera=False
    return o
def crowd_defs(n=8,res=.022,snow_=True):
    """人の形を数種類だけ作り、あとは写しを置く（大勢を軽く描くため）"""
    Q=[]
    cs=[(.03,.035,.05),(.06,.035,.03),(.035,.05,.04),(.08,.07,.055),(.05,.045,.07),(.10,.05,.035),(.02,.022,.03),(.07,.075,.08)]
    for i in range(n):
        pre=set(D.objects);samurai((0,0,0),0,1.64,step=(-1.,-.5,0,.5,1.,.7,-.7,.2)[i%8],top=cs[i%8],bot=(.03,.03,.035),res=res,hat=i%3==0,straw=i%4==1,wings=i%2==0 and i%4!=1,seed=i);new=[o for o in D.objects if o not in pre]
        Q.append([(o.data,o.location.copy(),o.rotation_euler.copy()) for o in new])
        for o in new: D.objects.remove(o)
    return Q
def put_man(Q,i,loc,rot,s=1.):
    for d,l,r_ in Q[i%len(Q)]:
        o=D.objects.new('m',d);C.collection.objects.link(o);o.location=loc;o.rotation_euler=(0,0,rot);o.scale=(s,)*3
LV_=(-1.,-.7,-.35,0.,.35,.7,1.)
def crowd_walk(n=8,res=.022):
    """歩く人。型ごとに歩幅を7段用意し、あとは写しを置く"""
    cs=[(.03,.035,.05),(.06,.035,.03),(.035,.05,.04),(.08,.07,.055),(.05,.045,.07),(.10,.05,.035),(.02,.022,.03),(.07,.075,.08)];Q={}
    for i in range(n):
        for j,v in enumerate(LV_):
            pre=set(D.objects);samurai((0,0,0),0,1.64,step=v,top=cs[i%8],bot=(.03,.03,.035),res=res,hat=i%3==0,straw=i%4==1,wings=i%2==0 and i%4!=1,seed=i);new=[o for o in D.objects if o not in pre]
            Q[i,j]=[(o.data,o.location.copy(),o.rotation_euler.copy()) for o in new]
            for o in new: D.objects.remove(o)
    return Q
def put_walk(Q,i,loc,rot,s,ph):
    """ph: 歩みの位相"""
    v=math.sin(ph);j=min(range(7),key=lambda q:abs(LV_[q]-v))
    for d,l,r_ in Q[i%8,j]:
        o=D.objects.new('m',d);C.collection.objects.link(o);o.location=(loc[0],loc[1],loc[2]+.022*abs(math.cos(ph)));o.rotation_euler=(0,0,rot);o.scale=(s,)*3
def snowtree(x,y,z,h,r): 
    tree(x,y,z,h,r,0)
    for i in range(16): u=r.uniform(.4,1.);R=h*.17*(1.15-u)*1.6;a=r.uniform(0,6.28);inst(SN[0],(x+R*.7*math.cos(a),y+R*.7*math.sin(a),z+u*h+.25),h*.07*r.uniform(.8,1.4),(0,0,a))
SN=[]
def road(gate=True,y1=52,walls_=True,seed=9):
    """雪の坂道。両側に石垣と塀、上に門"""
    r=random.Random(seed);SN.clear();SN.append(leafclump(140,3,.20,'snow'));SN.append(leafclump(140,3,.20,'snow'))
    for i in range(-10,int(y1/.62)): box(0,i*.62,i*.20-.4,8.4,.70,.6,'stone');box(0,i*.62-.02,i*.20+.2,8.2,.58,.035,'snow')
    for sg in(-1,1):
        L=[];
        for i in range(-6,int(y1/1.1)):
            zb=i*1.1*.323
            for j in range(2): L.append((sg*(4.9+.12*j),i*1.1+r.uniform(-.1,.1),zb+.25+j*.75,1.1,1.22,.95,r.uniform(-.06,.06)))
        rocks(L,'moss',4+sg,2,.14)
        for i in range(-6,int(y1/1.1)): zb=i*1.1*.323;box(sg*5.0,i*1.1,zb+1.42,1.3,1.16,.16,'snow');box(sg*5.35,i*1.1,zb+1.5,.35,1.12,1.5,'white');box(sg*5.35,i*1.1,zb+3.0,1.1,1.14,.14,'tile');box(sg*5.35,i*1.1,zb+3.13,1.05,1.14,.10,'snow')
        for i in range(26): x,y=sg*r.uniform(7.5,18),r.uniform(-4,y1+8);snowtree(x,y,y*.323+.4,r.uniform(7,12),r)
    mesh('u',[(-60,-8,-4.),(60,-8,-4.),(60,90,27.),(-60,90,27.)],[(0,1,2,3)],'snow')
    if gate: gatehouse(0,y1-8,(y1-8)*.323,7.6)
def gatehouse(x,y,z,w):
    for sg in(-1,1):
        for yy in(-1.6,1.6): box(x+sg*w/2,y+yy,z,.62,.55,4.4,'wood')
        box(x+sg*w/2,y,z,.3,3.,4.2,'black');box(x+sg*(w/2+2.4),y,z,4.2,3.,4.2,'white');box(x+sg*(w/2+2.4),y-1.56,z,4.2,.1,2.4,'black')
    box(x,y,z+4.2,w+9.2,3.8,.5,'wood');box(x,y,z+4.7,w+8.4,3.4,2.6,'white');box(x,y-1.76,z+4.7,w+8.4,.1,1.4,'black')
    for i in range(5): box(x-w/2-2+i*(w+4)/4,y-1.82,z+5.5,1.1,.1,1.0,'black')
    ov=1.3;hw,hd=w/2+4.2+ov,1.7+ov;v=[(x-hw,y-hd,z+7.2),(x+hw,y-hd,z+7.2),(x+hw,y+hd,z+7.2),(x-hw,y+hd,z+7.2),(x-hw,y,z+9.4),(x+hw,y,z+9.4)];mesh('gr',v,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)],'tile');mesh('gs',[(a,b,c+.13) for a,b,c in v],[(0,1,5,4),(2,3,4,5)],'snow');box(x,y,z+9.35,2*hw,.5,.45,'tile');box(x,y,z+9.8,2*hw,.5,.10,'snow')
def snowday(st=1.,sun=1.2,tgt=(-30,30,-24)): world((.42,.52,.70),(.85,.90,.98),.8*st);light('s','SUN',(0,0,0),sun,(1,.9,.75),.1,target=tgt)
def goldroom(W=6.4,L=8.4,H=3.2,open_=True):
    """御幸の間。金の壁と格天井、黒い框"""
    mesh('tm',[(-W/2,0,0),(W/2,0,0),(W/2,L,0),(-W/2,L,0)],[(0,1,2,3)],'tatami')
    for i in range(1,int(L/1.8)+1): box(0,i*1.8,.0,W,.035,.012,'black')
    for x in(-W/6,W/6): box(x,L/2,.0,.035,L,.012,'black')
    k=5
    for sg in(-1,1):
        for i in range(k): y=(i+.5)*L/k;box(sg*W/2,y,.1,.05,L/k-.14,2.1,'goldp');box(sg*W/2,y-L/k/2,0,.16,.14,H,'lacq')
        box(sg*W/2,L/2,2.2,.16,L,.14,'lacq');box(sg*W/2,L/2,2.34,.06,L,H-2.34,'goldp')
    for i in range(4): x=-W/2+(i+.5)*W/4;box(x,L,.42,W/4-.12,.05,1.95,'goldp');box(x-W/8,L-.02,0,.14,.16,H,'lacq')
    box(0,L-.1,0,W,2.2,.40,'lacq');box(0,L-.1,.40,W-.1,2.1,.03,'tatami');box(0,L-1.2,.30,W,.06,.14,'goldp');box(0,L,2.36,W,.06,H-2.36,'goldp');box(0,L-.03,2.28,W,.12,.14,'lacq')
    mesh('ce',[(-W/2,0,H),(W/2,0,H),(W/2,L,H),(-W/2,L,H)],[(3,2,1,0)],'goldp')
    for i in range(9): box(-W/2+i*W/8,L/2,H-.10,.07,L,.10,'lacq')
    for i in range(12): box(0,i*L/11,H-.10,W,.07,.10,'lacq')
    for sg in(-1,1):   # 金具
        for i in range(k+1):
            for z in(.9,2.27): box(sg*(W/2-.09),i*L/k,z,.02,.17,.17,'gold')
CAMS={'e01':lambda t:((.35+.05*math.sin(t*3),-1.4+t*.55,.05+(-1.4+t*.55)*.323+1.62+.03*abs(math.sin(t*3.2))),(.1,9+t*.55,(9+t*.55)*.323+1.55),30),
'e07':lambda t:((-.35+.05*t,-1.6+t*.75,1.5),(0,10,1.45),25),
'e08':lambda t:((-1.2+t*.22,.6+t*.30,1.45),(1.5-t*.55,7.5,1.55),20)}
def cam3(k,f): return CAMS[k](f/24)
def build3(k,f,s):
    t=f/24;CL.clear();now_mats();mat('snow',(.80,.84,.90),.7,bump=.25,var=.05,scale=30);mat('hinoki',(.40,.24,.12),.62,var=.28,scale=6,bump=.25);mat('lacq',(.006,.005,.005),.10,coat=1.,var=.2,scale=2.5);mat('goldp',(.95,.60,.17),.30,1.,var=.14,scale=1.6,bump=.05);mat('tatami',(.24,.21,.095),.85,var=.12,scale=14,bump=.15);mat('andon',(1,.8,.5),.9,emit=((1,.66,.32),5.))
    r=random.Random(5)
    if k in('e01','e05'):
        road();Q=crowd_walk() if k=='e01' else crowd_defs()
        for i in range(64):
            y=3.2+i*.62+r.uniform(-.2,.2)
            if k=='e01' and y<4 and i>0: continue
            x=(0.0 if i==0 else r.uniform(-3.2,3.2));yy=y+t*(.55 if k=='e01' else .45);z=(math.floor(yy/.62+.6)+min(1,max(0,((yy/.62+.6)%1-.6)/.4)))*.20+.24;(put_walk(Q,i,(x,yy,z),r.uniform(-.08,.08),r.uniform(.95,1.04),t*3.4+i*1.9) if k=='e01' else put_man(Q,i,(x,yy,z),r.uniform(-.08,.08),r.uniform(.95,1.04)))
        flush();snowday()
        if k=='e01': camera(*CAMS['e01'](t))
        else: camera((-1.9,21.,8.6),(.6,44,17.6),30)
    if k=='e02':   # 坂を埋める列。上から
        road(gate=False,y1=80);Q=crowd_defs(res=.03)
        for i in range(330): y=r.uniform(-4,76);x=r.uniform(-3.5,3.5);put_man(Q,i,(x,y,math.floor(y/.62+.6)*.20+.24),r.uniform(-.1,.1),r.uniform(.95,1.04))
        flush();snowday(1.,2.2,(-34,24,-26));camera((-7.5,-13,18.5),(1.2,21,5.),31)
    if k in('e03','e04a','e04b'):   # 石垣の際。石が1つ転がる → 崩れる
        ground(60,.10,'snow',160,f=.4,z=0);P=[(-26,0),(26,0),(26,20),(-26,20)]
        if k!='e04b': stonepoly(P,0,7.,.22,4,.95,face=(0,),mt='moss')
        else:
            stonepoly([(-26,0),(-5,0),(-5,20),(-26,20)],0,7.,.22,4,.95,face=(0,1),mt='moss');stonepoly([(6,0),(26,0),(26,20),(6,20)],0,7.,.22,6,.95,face=(0,3),mt='moss')
            L=[]
            for i in range(420): a=r.gauss(.5,3.1);b=r.uniform(-7.5,3);h=max(0,(3-abs(a-.5)*.62))*max(0,1-abs(b+1.2)/7.5)*1.05;q=r.uniform(.5,1.25);L.append((a,b,h*r.uniform(.5,1.05)+.15,q,q*.8,q*.65,r.uniform(0,3)))
            rocks(L,'moss',7,2,.18);mesh('ob',[(-5.4,2.6,0),(6.4,2.6,0),(6.4,5.6,7.),(-5.4,5.6,7.)],[(0,1,2,3)],'soil')
        [box(*q,'snow') for q in (((0,10.4,6.95,52,20,.14),) if k!='e04b' else ((-15.6,10.4,6.95,21,20,.14),(16.2,10.4,6.95,20,20,.14),(.5,14.4,6.95,14,12,.14)))];Q=crowd_defs() if k=='e03' else None
        if k=='e03': 
            for i in range(60): put_man(Q,i,(r.uniform(-16,16),r.uniform(1.4,7),7.08),math.pi/2+r.uniform(-.25,.25),r.uniform(.95,1.04))
        if k=='e03':
            L=[]
            for j in range(5):
                t0=.3+j*.18;q=max(0,t-t0);x=-1.+j*.55;z=6.6-4.9*q*q*.75;y=-.6-q*1.3
                if z<.2: z=.2;y-=.6
                if q>0: L.append((x+q*.4,y,z,.5-.05*j,.42,.36,q*4+j))
            if L: rocks(L,'moss',2,2,.2)
        flush();snowday(.9,1.6,(-20,40,-30));camera((-5.4,-9.5,1.4),(.3,1.5,4.4),27)
    if k=='e06':   # 天主の足元の白い砂
        tenshu(ZS);mesh('sn',[(-300,-300,.0),(300,-300,.0),(300,300,.0),(-300,300,.0)],[(0,1,2,3)],'snow');Q=crowd_defs()
        for i in range(26): put_man(Q,i,(-15+r.uniform(-5.5,8),-47+r.uniform(0,7),.05),-.35+r.uniform(-.4,.4),r.uniform(.95,1.04))
        flush();snowday(.9,2.4,(24,44,-34));camera((-19,-53,1.45),(-3.4,-10,24.5),17)
    if k in('e07','e07b'):   # 戸が開く前後の廊下
        corridor(20);
        for i in range(6):
            for sg in(-1,1): box(sg*1.02,2.4+i*2.8,.02,.20,.20,.06,'lacq');box(sg*1.02,2.4+i*2.8,.08,.17,.17,.42,'andon');light('l','POINT',(sg*.85,2.4+i*2.8,.4),5.,(1,.60,.28),.12)
        e=D.objects.new('E',None)
        flush();pre=set(D.objects);goldroom();flush();C.collection.objects.link(e)
        for o in set(D.objects)-pre-{e}: o.parent=e
        e.location=(0,19.4,0);world((0,0,0),(0,0,0),0);light('a','AREA',(0,23.5,2.8),420,(1,.74,.42),3.,target=(0,23,0));light('b','AREA',(0,20.5,1.7),200,(1,.68,.36),1.8,target=(0,0,.6));camera(*CAMS['e07'](t))
    if k in('e08',):
        goldroom();flush();world((0,0,0),(0,0,0),0);light('w','AREA',(0,-.6,1.9),300,(.75,.86,1),2.6,target=(0,6,1.));light('a','AREA',(0,4,2.9),70,(1,.72,.40),2.6,target=(0,4,0))
        for x in(-2.4,2.4): box(x,6.4,.02,.24,.24,.10,'lacq');box(x,6.4,.12,.2,.2,.62,'andon');light('l','POINT',(x*.93,6.1,.55),26,(1,.60,.28),.15)
        flush();camera(*CAMS['e08'](t))
    if k=='e06b':   # 戸が開いて、金の光が雪に落ちる
        u=min(1,max(0,(t-.5)/1.6));u=u*u*(3-2*u);mesh('sn',[(-30,-30,0),(30,-30,0),(30,1.2,0),(-30,1.2,0)],[(0,1,2,3)],'snow');box(0,1.7,.0,24,1.6,.72,'wood');box(0,2.4,.72,24,2.4,.05,'hinoki')
        for i in range(-6,7): box(i*1.95,3.4,.75,.22,.22,3.0,'wood')
        for i in range(-6,6):
            x=i*1.95+.975
            if i in(-1,0): 
                sg=-1 if i==-1 else 1;box(x+sg*u*1.7,3.44+.08,.78,1.86,.05,2.35,'white')
                for q in range(5): box(x+sg*u*1.7,3.40+.08,.78+q*.47,1.86,.04,.03,'black')
            else:
                box(x,3.44,.78,1.74,.05,2.35,'white')
                for q in range(5): box(x,3.40,.78+q*.47,1.74,.04,.03,'black')
        box(0,3.4,3.15,24,.3,.35,'wood');box(0,3.4,3.5,24,.2,1.4,'white');mesh('ev',[(-14,-.4,3.75),(14,-.4,3.75),(14,4,5.6),(-14,4,5.6)],[(0,1,2,3)],'tile');mesh('ev2',[(-14,-.45,3.90),(14,-.45,3.90),(14,4,5.75),(-14,4,5.75)],[(0,1,2,3)],'snow')
        flush();pre=set(D.objects);goldroom(W=8);flush();e=D.objects.new('E',None);C.collection.objects.link(e)
        for o in set(D.objects)-pre-{e}: o.parent=e
        e.location=(0,3.7,.76);world((.10,.15,.26),(.26,.32,.44),.6);light('a','AREA',(0,6.4,3.),1500,(1,.70,.36),2.2,target=(0,-2,0));light('b','AREA',(0,8,3.3),240,(1,.72,.40),3.,target=(0,8,0));Q=crowd_defs()
        for i,(x,y) in enumerate(((-1.9,-3.2),(-1.1,-3.9),(1.5,-3.4),(2.4,-4.1),(-3.1,-4.3),(3.4,-3.3))): put_man(Q,i+1,(x,y,0),r.uniform(-.2,.2))
        camera((.1,-9.2,1.55),(0,3,1.95),30)
    if k=='e09':   # 襖が一枚ずつ開く
        for j,y in enumerate((3.,6.,9.,12.)):
            u=min(1,max(0,(t-.15-j*.42)/.55));u=u*u*(3-2*u)
            for sg in(-1,1):
                box(sg*(1.0+.06+u*1.9),y,.06,1.96,.05,2.2,'goldp');box(sg*(1.0+.06+u*1.9),y-.03,.03,1.98,.03,.05,'lacq')
                box(sg*(.14+u*1.9),y-.04,1.0,.09,.02,.13,'lacq')
                box(sg*3.1,y,.0,2.4,.12,3.2,'goldp');box(sg*2.02,y,0,.16,.16,3.2,'lacq')
            box(0,y,2.28,4.2,.16,.14,'lacq');box(0,y,2.42,4.2,.06,.8,'goldp')
            for sg in(-1,1): light('l','POINT',(sg*1.55,y+1.3,.7),12,(1,.62,.30),.15)
        mesh('tm',[(-4,-2,0),(4,-2,0),(4,20,0),(-4,20,0)],[(0,1,2,3)],'tatami');mesh('ce',[(-4,-2,3.1),(4,-2,3.1),(4,20,3.1),(-4,20,3.1)],[(3,2,1,0)],'lacq')
        for i in range(12): box(0,i*1.8-1,.0,8,.035,.012,'black')
        box(0,15.5,0,8,.1,3.2,'goldp');flush();world((0,0,0),(0,0,0),0);light('a','AREA',(0,14,2.4),200,(1,.74,.42),2.,target=(0,12,.6));light('b','AREA',(0,-1.2,2.4),36,(.6,.75,1),1.6,target=(0,3,1.));camera((0,-1.6+t*.25,1.35),(0,9,1.32),29)
    if k in('e10','e11','e11b'):   # 馬屋の入り口の人影
        mesh('g',[(-30,-30,0),(30,-30,0),(30,3,0),(-30,3,0)],[(0,1,2,3)],'snow');mesh('g2',[(-6,3,.01),(6,3,.01),(6,16,.01),(-6,16,.01)],[(0,1,2,3)],'soil')
        for sg in(-1,1): box(sg*1.9,3,0,.4,.4,3.4,'wood');box(sg*4.2,3,0,4.2,.2,3.4,'tuti' if 'tuti' in M else 'wood');box(sg*5.5,9,0,.2,12,3.4,'wood')
        for i in range(4):
            for sg in(-1,1): box(sg*2.6,5+i*2.4,0,.24,.24,3.2,'wood');box(sg*4,5+i*2.4,1.0,2.8,.12,.14,'wood');box(sg*4,5+i*2.4,1.6,2.8,.12,.14,'wood')
        box(0,3,3.2,12,.5,.5,'wood');flush();pre=set(D.objects);box(0,9.5,3.4,12,13,.2,'black');flush();[setattr(o_,'visible_camera',False) for o_ in set(D.objects)-pre];mesh('ev',[(-9,.6,3.5),(9,.6,3.5),(9,6,6.2),(-9,6,6.2)],[(0,1,2,3)],'tile');mesh('ev2',[(-9,.55,3.66),(9,.55,3.66),(9,6,6.36),(-9,6,6.36)],[(0,1,2,3)],'snow')
        q=min(1,max(0,(t-.7)/1.1));q=q*q*(3-2*q)
        arms=None if k=='e10' else ((.13,.02+.03*q,.63),(.10+.03*q,.05+.23*q,.53+.08*q),(-.12,-.01,.64),(-.10,.05,.53))
        samurai((0,3.6,0),math.pi,1.74,res=.007,arms=arms,wings=True,top=(.012,.011,.014),bot=(.012,.012,.014));flush();world((.05,.07,.12),(.14,.18,.27),.55);light('b','AREA',(0,13,2.1),2600,(1,.60,.27),3.,target=(0,2,1.));light('k','AREA',(-4,-6,4),30,(.55,.7,1),4.,target=(0,3,1))
        if k=='e10': o=camera((.0,-6.5,1.35),(0,3.6,1.45),34)
        else: o=camera((.45,-.9,1.42),(.0,3.6,1.20),40);dof(o,3.9,3.2)
    if k=='e12':   # 銭が弧を描いて、後ろの山へ
        bronze();o0=None
        for i in range(260): a=r.uniform(0,6.28);d=abs(r.gauss(0,.10));z=.0015+max(0,.075*(1-d/.20))*r.random();q,o0=coin((d*math.cos(a)*1.4,.55+d*math.sin(a),z),(r.gauss(0,.3),r.gauss(0,.3),r.uniform(0,6)),r=.0125,o0=o0)
        for i in range(34):
            t0=.05*i+r.uniform(0,.05)-.4;u=(t-t0)/.62
            if u<0: continue
            sx,sy,ez=r.gauss(0,.05),r.gauss(0,.05),.05
            if u<1: p=(-.05+sx*u,-.62+1.17*u+sy*u,.72*(1-u)+.05*u+1.05*u*(1-u));rot=(u*r.uniform(6,14),u*r.uniform(4,10),i)
            else: p=(sx,.55+sy,.045+r.uniform(-.02,.03));rot=(r.gauss(0,.3),r.gauss(0,.3),i)
            coin(p,rot,r=.0125,o0=o0)
        o0.location=(5,5,-5);mesh('tb',[(-4,-4,0),(4,-4,0),(4,4,0),(-4,4,0)],[(0,1,2,3)],'soil');flush();world((.02,.025,.04),(.06,.055,.05),1.);light('a','AREA',(-.8,1.3,.9),40,(1,.64,.32),.35,target=(0,.3,.2));light('b','AREA',(1.1,-.3,.9),10,(.55,.7,1),.5,target=(0,.3,.2));o=camera((.62,-.55,.34),(-.02,.30,.26),34);dof(o,.95,4.)
    if k=='e13':   # 列が続く。馬屋の中から外を見る
        mesh('g',[(-40,-1,0),(40,-1,0),(40,60,0),(-40,60,0)],[(0,1,2,3)],'snow');mesh('g2',[(-6,-9,.01),(6,-9,.01),(6,0,.01),(-6,0,.01)],[(0,1,2,3)],'soil')
        for sg in(-1,1): box(sg*2.1,0,0,.4,.4,3.4,'wood');box(sg*5,0,0,5.4,.2,3.4,'black')
        box(0,0,3.2,14,.5,.6,'wood');box(0,-5,3.5,14,10,.2,'black');samurai((0,-1.5,0),0,1.76,res=.008,wings=True,top=(.012,.011,.014),bot=(.012,.012,.014),arms=((.13,.02,.63),(.12,.24,.60),(-.12,-.01,.64),(-.10,.05,.53)));Q=crowd_walk()
        for i in range(60): y=.9+i*.72-(t*.35);put_walk(Q,i,(.35*math.sin(y*.18)+r.uniform(-.25,.25)+(0 if i<8 else r.uniform(-1.2,1.2)),y,0),math.pi+r.uniform(-.1,.1),r.uniform(.94,1.03),t*3.0+i*2.1)
        SN.clear();SN.append(leafclump(140,3,.20,'snow'))
        for i in range(24): snowtree(r.uniform(-24,24),r.uniform(30,56),0,r.uniform(8,13),r)
        flush();snowday(1.15,1.6,(-20,-40,-26));light('a','AREA',(-3,-5,2.4),26,(1,.62,.30),1.,target=(0,-1.5,1.2));camera((-.95,-4.6,1.62),(.25,4,1.28),30)
    if k=='e14':   # 異国の靴が、廊下を進む
        corridor(18);mat('boot',(.022,.013,.009),.62,var=.5,scale=22,bump=.2);mat('robe',(.016,.015,.018),.92,var=.2,scale=30);c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0)
        for j,(x0,ph) in enumerate(((-.05,0.),(.62,1.4))):
            y=1.2+j*.9+t*.55
            for sg in(-1,1):
                w=math.sin(t*3.6+ph+(0 if sg>0 else math.pi));yy=y+.05+w*.15;z=max(0,math.cos(t*3.6+ph+(0 if sg>0 else math.pi)))*.10
                solid('bt',[c((0,-.06,.040),(0,.13,.034),.046,.044),c((0,.13,.034),(0,.215,.026),.044,.024)],.012,.006,M['boot'],loc=(x0+sg*.088,yy,z*.45))
            q=math.sin(t*3.6+ph);solid('rb',[(2,q*.012,.02+abs(q)*.02,.075,0,.0,1.5,.27,.19,.8),*[(0,.262*math.cos(v)*(1+.04*math.sin(3*v+j)),.262*math.sin(v)*.8+.02,.07,.17*math.cos(v),.17*math.sin(v)*.8,1.1,.030,.012,0) for v in [i*.5236+.2*j+q*.03 for i in range(12)]]],.03,.012,M['robe'],noise=.006,ns=10,seed=j,loc=(x0,y,0))
        world((0,0,0),(0,0,0),0);light('a','AREA',(0,15,1.6),420,(1,.70,.40),1.8,target=(0,0,.3));light('c','AREA',(-1.3,.3,.9),24,(1,.66,.38),.45,target=(.2,2.2,.15));light('d','AREA',(1.6,1.0,.7),16,(.62,.74,1),.4,target=(.2,2.2,.15));o=camera((-1.02,.25+t*.42,.20),(.22,1.75+t*.52,.27),30);dof(o,1.7,11.)
    if k in('e15','e16','e15t'):   # 闇の中、提灯で縁どられた天主
        top=hill();water(sc=.12,st=.10);world((.003,.005,.013),(.008,.011,.022),1.);light('m','SUN',(0,0,0),.05,(.45,.62,1),.02,target=(50,40,-45));mat('cho',(1,.7,.3),.9,emit=((1,.50,.16),60.));z0=top-3+ZS
        for P_,z in () if k=='e15t' else ((grow(KI,2.4),4.5),(ringpts(16.6,13.6),10.5),(ringpts(13,10.8),15.9),(ringpts(6.7,6.7,8),24.4),(ringpts(5.3,5.3),29.6)):
            n=len(P_)
            for i in range(n):
                a,b=np.array(P_[i]),np.array(P_[(i+1)%n]);l=np.linalg.norm(b-a);kk=max(2,int(l/1.7))
                for j in range(kk): p=a+(b-a)*j/kk;box(p[0],p[1],z0+z-.7,.42,.42,.62,'cho')
                if (a+b)[1]<2: m=(a+b)/2*1.12;light('l','POINT',(m[0],m[1],z0+z-1.2),5200,(1,.52,.18),1.2)
        if k!='e15t':   # 中腹の寺の提灯
            x0,y0=-105,-150;h=shots.hill.hz(x0,y0)
            for z in(3.6,6.4):
                for i in range(16): box(x0-9+i*1.2,y0-6,h+z,.4,.4,.6,'cho')
            light('l','POINT',(x0,y0-10,h+5),5200,(1,.52,.18),1.2)
        flush();
        if k=='e15': camera((-230,-900,20),(0,0,96),62)
        else:
            mat('hull',(.055,.030,.018),.6,var=.4,scale=2.5,bump=.4)
            for i in range(46):
                x,y=-230+r.uniform(-150,190),-880+r.uniform(60,400);a=r.uniform(-.3,.3)+1.3;mesh('bo',[(x+q*math.cos(a)-w*math.sin(a),y+q*math.sin(a)+w*math.cos(a),z) for q,w,z in((-3.2,-.6,.7),(3.2,-.3,.9),(3.2,.3,.9),(-3.2,.6,.7),(-2.6,-.35,-.1),(2.8,-.15,-.1),(2.8,.15,-.1),(-2.6,.35,-.1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'hull');box(x,y,2.6,.34,.34,.5,'cho');box(x,y,.6,.07,.07,2.,'hull');box(x+1.,y,.6,.4,.5,1.3,'hull');light('t','POINT',(x,y,3.2),320,(1,.45,.13),.5)
            flush();camera((-235,-880,7.),(-40,-200,54),40)
    if k=='e18':   # 雪の中の天主。列が麓まで
        top=hill();M['leaf'].node_tree;water(sc=.1,st=.1);world((.40,.50,.68),(.84,.89,.97),.85);light('s','SUN',(0,0,0),1.8,(1,.88,.72),.06,target=(-30,34,-24))
        for m_,c_ in(('ground',(.74,.78,.84)),('leaf',(.20,.25,.25)),('tile',(.62,.67,.74))):
            nt=M[m_].node_tree
            for n_ in nt.nodes:
                if n_.type=='VALTORGB': n_.color_ramp.elements[0].color=(*[q*.62 for q in c_],1);n_.color_ramp.elements[1].color=(*c_,1)
        hz=shots.hill.hz;mat('ppl',(.05,.045,.05),.9);mat('path',(.60,.64,.70),.9)
        for i in range(900):
            u=i/900;a=-1.95+.62*math.sin(u*9.)*(1-u*.4);d=36+u*250;x,y=d*math.cos(a),d*math.sin(a);h=hz(x,y)
            for q in range(2): box(x+r.uniform(-1.6,1.6),y+r.uniform(-1.6,1.6),h+.2,.55,.55,1.7,'ppl')
        flush();camera((-150,-620,92),(6,0,92),52)
    if k=='e19':   # 見上げたまま、最上階の窓へ
        tenshu();world((.42,.52,.70),(.80,.86,.96),.85);light('s','SUN',(0,0,0),1.6,(1,.9,.75),.08,target=(24,44,-34));camera((-8.5,-22,ZS+21.5),(0,0,ZS+28.2),30)
_p2=shots2.pick;_c12=shots1.cam1
def pick3(k,f,s): (build3 if k[0]=='e' else _p2)(k,f,s)
shots.build=pick3;shots1.build1=pick3;shots1.cam1=lambda k,f:cam3(k,f) if k[0]=='e' else _c12(k,f)
RC=('e07','e08')
if __name__=='__main__':
    shots.THR=int(os.environ.get('THR','4'));shots.STEP=int(os.environ.get('STEP','1'));shots.OUT=os.environ.get('OUT','o');K,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]);a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>5 else (0,1)
    for k in K.split(','):
        try: (shots1.runcam(k,w,h,spp,a,b,shots.STEP,shots.OUT,shots.THR) if k in RC else run(k,w,h,spp,a,b))
        except Exception as e: import traceback;traceback.print_exc()
