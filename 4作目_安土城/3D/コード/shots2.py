"""第2章の3D。使い方は shots1.py と同じ"""
import shots1
from shots1 import *
import shots
def order_pass(objs_key):
    """物が現れる順番を、明るさ(0-1)として描くための材質。面ごとに色を持たせる"""
    m=D.materials.new('ord');m.use_nodes=True;t=m.node_tree;t.nodes.clear();a=t.nodes.new('ShaderNodeVertexColor');a.layer_name='o';e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial');t.links.new(a.outputs[0],e.inputs[0]);t.links.new(e.outputs[0],o.inputs[0])
    for ob in list(D.objects):
        if ob.type!='MESH': continue
        me=ob.data;n=len(me.vertices);co=np.empty(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);k=objs_key(ob,co);k=np.broadcast_to(np.asarray(k,float),(n,));lay=me.color_attributes.new('o','FLOAT_COLOR','POINT');c=np.ones((n,4));c[:,:3]=np.clip(k,0,1)[:,None];lay.data.foreach_set('color',c.ravel());me.materials.clear();me.materials.append(m)
    world((1,1,1),(1,1,1),1.)
    for ob in list(D.objects):
        if ob.type=='LIGHT': D.objects.remove(ob)
def frame(z=ZS,floors=((KI,0,5,2.1),(ringpts(14.3,11.3),7,11,2.1),(ringpts(10.6,8.4),13.2,16.4,2.1),(ringpts(4.4,4.4,8),21.6,24.9,1.7),(ringpts(3.2,3.2),26.9,30.1,1.6))):
    """建てかけの天主。柱と梁だけ"""
    r=random.Random(4)
    for j,(P,a,b,st) in enumerate(floors):
        top=floors[j+1][1] if j<4 else b;P=np.array(P)
        lo,hi=P.min(0),P.max(0);nx=int((hi[0]-lo[0])/4.2);ny=int((hi[1]-lo[1])/4.2)
        pts=[]
        for i in range(len(P)):
            p,q=P[i],P[(i+1)%len(P)];l=np.linalg.norm(q-p);k=max(1,round(l/st))
            for u in range(k): pts.append((p+(q-p)*u/k,.28))
            m=(p+q)/2;an=math.atan2(*(q-p)[::-1])
            for zz in(b,b-.9,a+.1): box(m[0],m[1],z+zz,l+.6,.26,.30,'hinoki',an)
        for i in range(1,nx):
            for u in range(1,ny):
                p=lo+(hi-lo)*np.array([i/nx,u/ny]);
                if j<3 or True: pts.append((p,.34))
        for p,w in pts: box(p[0],p[1],z+a,w,w,top-a+.3,'hinoki')
        for i in range(0,nx+1):
            x=lo[0]+(hi[0]-lo[0])*i/nx;yy=(hi[1]-lo[1])*(.80 if j==0 and i in(0,nx) else .98);box(x,(lo[1]+hi[1])/2,z+b+.28,.30,yy,.34,'hinoki')
        for u in range(0,ny+1): y=lo[1]+(hi[1]-lo[1])*u/ny;xx=(hi[0]-lo[0])*(.72 if j==0 and u in(0,ny) else .98);box((lo[0]+hi[0])/2,y,z+b+.6,xx,.30,.34,'hinoki')
def build2(k,f,s):
    t=f/24;CL.clear();now_mats();mat('hinoki',(.40,.24,.12),.62,var=.28,scale=6,bump=.25);mat('snow',(.80,.84,.90),.7,bump=.25,var=.05,scale=30);mat('lacq',(.006,.005,.005),.10,coat=1.,var=.2,scale=2.5);mat('goldp',(.95,.60,.17),.30,1.,var=.10,scale=1.2,bump=.03);mat('ash',(.018,.016,.015),.95,bump=1.,var=.6,scale=5.);mat('burnt',(.10,.075,.062),.9,bump=1.,var=.65,scale=3.2)
    if k=='d1b':   # 灰の中から柱が起き上がる
        ground(60,.16,'ash',240,f=.5);r=random.Random(4);L=[]
        for i in range(-5,6):
            for j in range(0,11):
                x,y=i*2.12,j*2.12;L.append((x,y,.05,r.uniform(.95,1.25),r.uniform(.9,1.2),.42,r.uniform(0,3)))
                a0=r.uniform(-1.6,1.6);d=r.uniform(-.25,.35)+j*.05;u=min(1,max(0,(t-.25-d)/1.5));u=u*u*(3-2*u);th=(1-u)*(math.pi/2-.05);h=r.uniform(3.6,5.2)*(.45+.55*u);o=box_obj(.30,.30,h,'burnt' if r.random()<.6 else 'black');o.location=(x+(1-u)*r.uniform(-.8,.8),y+(1-u)*r.uniform(-.8,.8),.22+(1-u)*.12);o.rotation_euler=(th*math.cos(a0),th*math.sin(a0),0)
        rocks(L,'burnt',3,3,.15)
        for i in range(120):
            x,y=r.uniform(-12,12),r.uniform(-2,24);d=r.uniform(0,1.2);u=max(0,t-d);z=.05+max(0,u)**2*2.6;o=box_obj(r.uniform(.06,.16),r.uniform(.4,1.7),r.uniform(.05,.12),'ash');o.location=(x,y,z);o.rotation_euler=(u*r.uniform(-2,2),u*r.uniform(-2,2),r.uniform(0,3))
        mat('em',(1,.2,.02),.9,emit=((1,.22,.03),14.))
        for i in range(200): x,y=r.uniform(-11,11),r.uniform(-1,22);box(x,y,.03+t*r.uniform(0,.9),r.uniform(.02,.06),r.uniform(.02,.06),.03,'em')
        flush();world((.012,.016,.028),(.32,.10,.03),.9);light('f','AREA',(0,30,5),5200,(1,.36,.10),14.,target=(0,4,1));light('k','AREA',(-9,-6,7),420,(.45,.6,1),5.,target=(0,6,1));camera((-.6,-4.4,1.15),(.3,8,1.9),24)
    if k=='d1c':   # 瓦が屋根へ戻る
        r=random.Random(5);mat('tl',(.055,.068,.085),.38,var=.35,scale=5,bump=.15);sl=.52;mesh('pl',[(-9,-1,-.62),(9,-1,-.62),(9,16,16*sl-.12),(-9,16,16*sl-.12)],[(0,1,2,3)],'wood')
        n=10;V=[];F=[]
        for j in range(2):
            for i in range(n+1): a=math.pi*i/n;V.append((-.135*math.cos(a),j*.42-.21,.115*math.sin(a)))
        for i in range(n): F.append((i,i+1,n+1+i+1,n+1+i))
        V+=[(-.30,-.21,.0),(-.12,-.21,-.03),(.12,-.21,-.03),(-.30,.21,.0),(-.12,.21,-.03),(.12,.21,-.03)];b=2*(n+1);F+=[(b,b+1,b+4,b+3),(b+1,b+2,b+5,b+4)];o=mesh('t0',V,F,'tl');me=o.data;D.objects.remove(o);a=math.atan(sl)
        for i in range(-24,25):
            for j in range(0,36):
                x,y=i*.36,-.6+j*.36;z=y*sl;d=.1+(j/36)*1.0+r.uniform(0,.75)+abs(i)*.006;u=(t-d)/.55
                if u>=1: q=0
                else: u=max(u,-1.2);q=(1-u)**2
                inst(me,(x+q*r.uniform(-.7,.7),y+q*r.uniform(-1.6,.2),z+q*r.uniform(.9,2.3)),1.,(a+q*r.uniform(-1.6,1.6),q*r.uniform(-1.6,1.6),q*r.uniform(-1.4,1.4)))
        world((.05,.07,.12),(.70,.30,.12),.8);light('s','SUN',(0,0,0),6.,(1,.50,.20),.03,target=(26,-30,-17));light('k','AREA',(-5,-4,6),260,(.5,.65,1),4.,target=(0,5,2));o=camera((-1.3,-3.2,1.35),(.5,6,3.5),26);dof(o,5.5,2.8)
    if k=='d02':
        top=hill(trees=9000);water(sc=.08,st=.14);world((.16,.22,.42),(1.05,.50,.22),1.);light('s','SUN',(0,0,0),5.5,(1,.52,.22),.015,target=(-46,26,-13));camera((58,-128,top+27),(-3,0,top+23),30)
    if k in('d03',):   # 夜明けの坂。丸太を綱で引く人たちの影
        r=random.Random(6);mat('rope',(.24,.18,.10),.95);sl=.16
        mesh('g',[(-60,-20,-20*sl),(60,-20,-20*sl),(60,90,90*sl),(-60,90,90*sl)],[(0,1,2,3)],'soil');x0=t*.35
        for i in range(12):
            for sg in(-1,1): y=4.6+sg*.75+r.uniform(-.15,.15);x=-1.2+i*1.05+x0+r.uniform(-.12,.12);samurai((x,y,y*sl),-math.pi/2,r.uniform(1.56,1.70),step=round(math.sin(t*4.2+i*1.3+sg)*5)/5,wings=False,bow=.13,arms=((.12,.06,.62),(.05,.17,.60),(-.12,.06,.62),(-.05,.17,.60)),top=(.05,.04,.03),bot=(.04,.035,.03),res=.018,straw=i%4==1,seed=i,hat=i%3==0)
        L=[]
        for y,dx in((4.6,0),):
            o=rocks([(0,0,0,7.6,.95,.92,0)],'hinoki',3,3,.03);o.location=(-6.4+x0,y,y*sl+.78)
            for i in range(9): box(-10+i*1.5,y,y*sl+.02,.24,2.2,.24,'wood')
            for sg in(-1,1): box(3.6+x0,y+sg*.36,y*sl+1.02,13.,.05,.05,'rope')
        for i in range(26): x,y=r.uniform(-30,34),r.uniform(16,44);tree(x,y,y*sl-.3,r.uniform(8,14),r,i%2)
        flush();world((.12,.20,.38),(1.15,.62,.30),1.);light('s','SUN',(0,0,0),5.,(1,.60,.30),.02,target=(-24,-40,-10));camera((-1.6+t*.25,-5.6,.75),(.5+t*.25,6,1.75),30)
    if k in('d04','d04o','d04b'):
        pts=grow(KI,.7)
        if k!='d04b': stonepoly(pts,0,22,.30,1,1.5,face=(0,1,2,7))
        if k=='d04o':
            r=random.Random(3)
            def key(ob,co):
                if not ob.name.startswith('stones'): return 0.
                n=co.shape[0]//56 if co.shape[0]%56==0 else 0;kk=56;c=co.reshape(-1,kk,3).mean(1);z=c[:,2]/22;return np.repeat(np.clip(z*.92+np.random.default_rng(1).uniform(0,.07,len(c)),0.02,.98),kk)
            mesh('g',[(-300,-300,-.05),(300,-300,-.05),(300,300,-.05),(-300,300,-.05)],[(0,1,2,3)],'ground');flush()
            for o in list(D.objects):
                if o.name.startswith('core'): D.objects.remove(o)
            order_pass(key)
        else:
            mesh('g',[(-300,-300,-.05),(300,-300,-.05),(300,300,-.05),(-300,300,-.05)],[(0,1,2,3)],'soil');world((.16,.30,.58),(.85,.80,.74),1.);light('s','SUN',(0,0,0),5.,(1,.80,.56),.015,target=(34,40,-30))
        camera((-22,-39,1.6),(-2.5,-10,11.8),21)
    if k in('d05','d05o','d05b'):
        z=ZS
        if k!='d05b': frame()
        flush();fr=set(o.name for o in D.objects);stonepoly(grow(KI,.7),0,22,.30,1,1.5);mesh('g',[(-400,-400,0),(400,-400,0),(400,400,0),(-400,400,0)],[(0,1,2,3)],'soil')
        slab(grow(KI,.4),z+.02,.3,'hinoki');flush()
        if k=='d05o':
            def key(ob,co):
                if ob.name not in fr: return 0.
                c=co.reshape(-1,8,3).mean(1);h=co.reshape(-1,8,3)[:,0,2];rr=np.random.default_rng(2).uniform(0,.05,len(c));return np.repeat(np.clip((h-ZS)/32*.9+.03+rr,0.02,.98),8)
            order_pass(key)
        else: world((.18,.32,.60),(.95,.82,.66),1.);light('s','SUN',(0,0,0),5.,(1,.76,.48),.015,target=(40,38,-24))
        camera((-46,-86,14),(9,0,27),25)
    if k in('d06','d06n'):   # 断面。正面の壁を外して、各階の部屋を見せる
        z=ZS;w=lambda x,y,zz,a,b,c,m:box(x,y,zz,a,b,c,m)
        FLR=[(-3.2,0,24,'black'),(0,5.6,33,'lacq'),(7.0,4.4,27,'lacq'),(12.2,4.2,20,'lacq'),(17.0,3.6,12,'wood'),(21.8,3.5,9.,'red'),(27.,3.4,6.4,'goldp')];M['lacq'].node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.3
        for i,(a,h,wd,m) in enumerate(FLR):
            h=3.2 if i==0 else h;d=min(wd*.8,18);w(0,d/2,z+a-.25,wd+.8,d,.3,'wood');w(0,d,z+a,wd,.25,h,m)
            for sg in(-1,1): w(sg*wd/2,d/2,z+a,.35,d,h,'black' if i<5 else m)
            k_=max(2,round(wd/4))
            for j in range(k_+1):
                for y in(.2,d*.5): w(-wd/2+wd*j/k_,y,z+a,.32,.32,h,'wood' if i<5 else 'red' if i==5 else 'goldp')
            if i in(1,2,3): 
                for j in range(k_): w(-wd/2+wd*(j+.5)/k_,d*.72,z+a,wd/k_-.5,.08,h*.62,'goldp')
            w(0,d/2,z+a+h,wd+1.6,d,.28,'wood')
            if i in(1,2,3,5,6):
                for sg in(-1,1): e=1.9 if i<4 else 1.4;y0=z+a+h+.2;mesh('ev',[(sg*wd/2,0,y0+1.5),(sg*(wd/2+e),0,y0),(sg*(wd/2+e),d,y0),(sg*wd/2,d,y0+1.5)],[(0,1,2,3)],'tile')
        for sg in(-1,1): mesh('tp',[(0,0,z+33.6),(sg*4.6,0,z+30.7),(sg*4.6,5,z+30.7),(0,5,z+33.6)],[(0,1,2,3)],'tile')
        r=random.Random(3)
        for sg in(-1,1): stonepoly([(sg*a,b) for a,b in ((13,0),(20,0),(20,20),(13,20))][::sg],0,z-.3,.22,9,1.4,cap=True)
        w(0,9,0,27,18,z-3.6,'soil');flush()
        if k=='d06':
            for i,(a,h,wd,m) in enumerate(FLR):
                n=max(1,round(wd/6))
                for j in range(n): x=-wd/2+wd*(j+.5)/n;light('l','POINT',(x,3.,z+a+2.1),95 if i<5 else 60,(1,.62,.28),.25)
            world((.012,.02,.045),(.03,.045,.08),1.)
        else: world((.012,.02,.045),(.03,.045,.08),1.);light('m','SUN',(0,0,0),.5,(.45,.62,1),.05,target=(20,40,-30))
        camera((0,-104,z+11),(0,0,z+13.6),47)
    if k in('d07','d07b'):
        if k=='d07b': mat('lacq',(.030,.017,.009),.30,var=.3,scale=5,bump=.08,coat=.15);mat('oku',(1,.8,.55),.9,emit=((1,.62,.30),7.))
        mesh('fl',[(-40,-8,0),(40,-8,0),(40,70,0),(-40,70,0)],[(0,1,2,3)],'lacq');mesh('ce',[(-40,-8,3.6),(40,-8,3.6),(40,70,3.6),(-40,70,3.6)],[(3,2,1,0)],'black')
        for i in range(-12,13):
            box(i*2.1+1.05,30,3.3,.2,80,.3,'lacq')
            for j in range(0,26): box(i*2.1+1.05,j*2.1-2,0,.32,.32,3.6,'lacq')
        for j in range(26): box(0,j*2.1-2,3.2,60,.2,.2,'lacq')
        flush();world((0,0,0),(0,0,0),0.);light('e','AREA',(0,56,1.6),5200,(1,.70,.36),9.,target=(0,0,1));light('w2','AREA',(20,30,2.),3000,(1,.55,.22),6.,target=(0,20,0));light('k2','AREA',(1.,-6,3.2),130,(1,.66,.34),3.,target=(0,10,1));light('w','AREA',(-24,14,2.),5200,(1,.62,.28),5.,target=(0,14,0));light('b','AREA',(14,2,3.),160,(.45,.6,1),4.,target=(0,8,0));camera(*cam2(k,f))
        if k=='d07b':
            for q in D.objects:
                if q.type=='LIGHT': q.visible_camera=False;q.visible_glossy=False;q.data.energy*=7
            for i in range(-6,7): box(i*2.1,54.,.1,1.8,.05,3.2,'oku')
            for i in range(-5,6): light('p','AREA',(i*4.2,6+3.*(i%3)*2,3.4),700,(1,.60,.28),.8,target=(i*4.2,6+3.*(i%3)*2,0)).visible_camera=False
            flush()
    if k=='d08':
        hill();water(sc=.35,st=.22);world((.14,.24,.44),(1.,.70,.46),1.);light('s','SUN',(0,0,0),4.,(1,.70,.42),.02,target=(46,40,-22))
        V=[];F=[];n=14
        for i in range(n+1):
            u=i/n;w=.95*(1-u**2.6)+.02;z=.55+.75*u**2.4;y=-1.+5.4*u;V+=[(-w,y,z),(-w*.72,y,.12+z*.2),(w*.72,y,.12+z*.2),(w,y,z),(-w-.06,y,z+.07),(w+.06,y,z+.07)]
        for i in range(n):
            a=i*6;b=a+6
            for p,q in((0,1),(1,2),(2,3),(4,0),(3,5)): F.append((a+p,a+q,b+q,b+p))
        o=mesh('bt',V,F,'hinoki');o.location=(-262,-690,-.1);o.rotation_euler=(0,0,-.36);samurai((-261.2,-688.0,.15),-.36,1.7,wings=False,top=(.012,.012,.014),bot=(.012,.012,.014),hat=True,res=.012,seed=3)
        camera((-263.0,-692.6,2.0),(-60,-180,74),34)
    if k in('d09','d09n'):
        tenshu();fireset_surround();flush()
        if k=='d09': world((.16,.32,.64),(.52,.60,.72),1.);light('s','SUN',(0,0,0),6.,(1,.93,.82),.02,target=(26,46,-20))
        else:
            world((.008,.013,.030),(.025,.035,.06),1.);light('m','SUN',(0,0,0),.4,(.45,.62,1),.02,target=(50,40,-40));M['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0
            for x,y in((-2.,-6.8),(2,-6.8),(-6.8,-2),(6.8,-2)): light('f','POINT',(x*.55,y*.55,ZS+28.3),160,(1,.60,.26),.3)
            for x,y in((-2.2,-2.2),(1.8,-2.2),(-2.2,1.5)): light('f','POINT',(x*1.9,y*1.9,ZS+28.2),120,(1,.62,.28),.25)
        if k=='d09': camera((-34,-78,20),(0,0,34),31)
        else: camera((-19,-33,ZS+22.5),(0,0,ZS+28.),42)
    if k=='d11':
        tenshu(base=False);world((.20,.36,.66),(.95,.80,.62),1.);light('s','SUN',(0,0,0),6.,(1,.76,.48),.015,target=(26,36,-20));o=camera((-14.,-21.5,ZS+6.6),(5.,-15.4,ZS+5.6),44);dof(o,12.,3.5)
    if k in('d12','d12y','d12n','d12m'):   # y=翌年。天主は焼けて石垣だけ。町に掟の札
        r=random.Random(12);mat('ita',(.16,.125,.095),.9,var=.4,scale=5,bump=.6);mat('tuti',(.34,.26,.17),.95,var=.2,scale=3,bump=.3)
        for n,c in(('n0',(.30,.035,.03)),('n1',(.035,.07,.22)),('n2',(.55,.50,.42)),('n3',(.42,.26,.05)),('fs',(.32,.36,.40))): mat(n,c,.9,var=.2,scale=20)
        mesh('g',[(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[(0,1,2,3)],'soil')
        NT=k in('d12n','d12m');rn=random.Random(5)
        if NT: mat('akari',(.02,.015,.01) if k=='d12n' else (1,.6,.25),.9,emit=None if k=='d12n' else ((1,.46,.14),1.5))
        def ie(x,y,w,d,h,sg,near):
            box(x,y,0,d,w,h,'tuti')
            for i in range(5): box(x+sg*(d/2+.03),y-w/2+i*w/4,0,.14,.16,h,'wood')
            for i in range(4): box(x+sg*(d/2+.02),y-w/2+(i+.5)*w/4,.1,.06,w/4-.2,h*.62,'black' if not NT or rn.random()<.35 else 'akari')
            if NT and rn.random()<.75: light('ak','POINT',(x+sg*(d/2+1.1),y,1.3),46*(k=='d12m')+1e-4,(1,.50,.18),.25)
            rh=d*.23;D_=d/2+.95;v=[(-D_,-w/2-.35,h-.12),(D_,-w/2-.35,h-.12),(D_,w/2+.35,h-.12),(-D_,w/2+.35,h-.12),(0,-w/2-.35,h+rh),(0,w/2+.35,h+rh)];mesh('r',[(x+a_,y+b_,c_) for a_,b_,c_ in v],[(0,3,5,4),(1,4,5,2),(0,4,1),(2,5,3)],'ita')
            for ss in(-1,1):
                for i in range(4):
                    u=(i+.4)/4;xx=ss*D_*(1-u);zz=h-.12+(rh+.12)*u;box(x+xx,y,zz+.02,.10,w+.6,.09,'wood')
                    for q in range(6): box(x+xx+.05*ss,y-w/2+q*w/5,zz+.08,.17,.21,.10,'stone',r.uniform(0,3))
            c=f'n{r.randrange(4)}'
            for i in range(4): box(x+sg*(d/2+.75),y-w/2+(i+.5)*w/4,h*.60,.03,w/4-.25,h*.26,c)
            if near:   # 店先の台と品物
                box(x+sg*(d/2+1.2),y,.55,1.,w*.8,.07,'hinoki')
                for q in(-.38,0,.38): box(x+sg*(d/2+1.2),y+w*q,0,.8,.08,.55,'wood')
                kd=r.randrange(3);it=[]
                for i in range(16):
                    yy,xx=y+w*r.uniform(-.37,.37),x+sg*(d/2+1.2+r.uniform(-.38,.38))
                    if kd==0: box(xx,yy,.62,.42,.34,r.uniform(.06,.26),f'n{r.randrange(4)}',r.uniform(-.2,.2))
                    elif kd==1: it.append((xx,yy,.66,.36,.11,.07,r.uniform(-.3,.3)))
                    else: it.append((xx,yy,.74,.26,.26,.22,0))
                if it: rocks(it,'fs' if kd==1 else 'black',i,2,.03)
        for col,(x0,sg) in enumerate(((-7.,1),(7.,-1),(-17,1),(17,-1),(-28,1),(28,-1))):
            y=-5
            while y<120: w=r.uniform(5.5,8);ie(x0+r.uniform(-.2,.2),y+w/2,w,r.uniform(7.2,8.4),r.uniform(2.9,3.5),sg,col<2 and y<34 and not NT);y+=w+r.uniform(.4,1.)
        for i in range(0 if NT else 24):
            sg=r.choice((-1,1));y=r.uniform(3.5,42);x=r.uniform(-2.0,2.0);sp=.5*t*sg;c=[(.05,.06,.10),(.13,.06,.04),(.07,.10,.07),(.20,.17,.12),(.12,.05,.09)][i%5];samurai((x,y+sp,0),0 if sg>0 else math.pi,r.uniform(1.5,1.7),step=math.sin(t*6+i*1.7),top=c,bot=tuple(q*.7 for q in c),wings=False,hat=i%4==0,res=.016 if y<14 else .028,seed=i,feet=(.25,.18,.09))
        if k=='d12y':
            kx,ky=.85,3.1;mat('fuda',(.50,.36,.20),.8,var=.18,scale=6,bump=.2)
            for q in(-.62,.62): box(kx+q,ky+.03,0,.08,.08,2.25,'wood')
            box(kx,ky,1.38,1.36,.035,.66,'fuda');[box(kx,ky-.01,z_,1.42,.05,.045,'wood') for z_ in(1.35,2.03)]
            for q in(-1,1): mesh('fr',[(kx-.9,ky+q*.34,2.10),(kx+.9,ky+q*.34,2.10),(kx+.9,ky,2.34),(kx-.9,ky,2.34)],[(0,1,2,3) if q<0 else (3,2,1,0)],'ita')
            for c_ in range(13):
                x_=kx+.58-c_*.092;z_=1.965;e_=1.42+(.0 if c_%4 else .12)*(c_>0)+.16*r.random()
                while z_>e_: h_=r.uniform(.018,.034);box(x_+r.uniform(-.006,.006),ky-.0185,z_-h_,r.uniform(.010,.030),.004,h_*.8,'black',0.);z_-=h_+r.uniform(.006,.014)
        flush();pre=set(D.objects)
        if k=='d12': frame(0.)
        if NT: tenshu(0.,base=False)
        flush();stonepoly(grow(KI,.7),-22,0,.30,1,2.);e=D.objects.new('E',None);C.collection.objects.link(e)
        for o in set(D.objects)-pre-{e}: o.parent=e
        e.location=(34,330,96)
        V=[];F=[];n=60
        for j in range(n+1):
            for i in range(n+1): x,y=-420+840*i/n,140+420*j/n;V.append((x,y,82*math.exp(-(((x-34)/190)**2+((y-330)/120)**2)**.85)-6+5*nz.fractal((x*.02,y*.02,0),1,2,4)))
        for j in range(n):
            for i in range(n): q=j*(n+1)+i;F.append((q,q+1,q+n+2,q+n+1))
        mesh('hl',V,F,'ground',True);P=[leafclump(260,i,.17,f'lf{i%3}') for i in range(4)]
        for i in range(2600):
            x,y=r.uniform(-400,400),r.uniform(150,460);z=82*math.exp(-(((x-34)/190)**2+((y-330)/120)**2)**.85)-6
            if math.hypot(x-34,y-330)<30: continue
            q=r.uniform(5,9);inst(P[i%4],(x,y,z+q*.5),(q*.7,q*.7,q*1.3),(0,0,r.uniform(0,6)))
        world((.22,.38,.68),(.95,.84,.70),1.);light('s','SUN',(0,0,0),5.5,(1,.80,.55),.015,target=(26,30,-34));camera((-.7,-3.6,1.85),(1.9,30,5.2),25)
        if NT:
            for o in list(D.objects):
                if o.type=='LIGHT' and o.data.type=='SUN': D.objects.remove(o)
            world((.010,.016,.040),(.050,.052,.085),1.);light('m','SUN',(0,0,0),.30,(.50,.66,1),.03,target=(26,30,-34));camera((-.4,-9.5,4.9),(3.2,60,9.4),30)
    if k=='d16':
        top=hill();water(sc=.12,st=.10);world((.006,.010,.024),(.018,.024,.042),1.);light('m','SUN',(0,0,0),.12,(.45,.62,1),.02,target=(50,40,-45));M['win'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=26.
        for z,p in((8,9000),(15,8000),(20,7000),(30,9000)):
            for x,y in((-15,-22),(14,-22),(0,-24)): light('f','POINT',(x*(1-z/45),y*(1-z/45),top-3+ZS+z-3),p,(1,.60,.26),2.)
        r=random.Random(2)
        for i in range(60): a=r.uniform(3.7,5.8);d=r.uniform(60,300);light('t','POINT',(d*math.cos(a),d*math.sin(a)*.95,shots1.shots.hill.hz(d*math.cos(a),d*math.sin(a)*.95)+3 if hasattr(shots.hill,'hz') else 30),420,(1,.55,.2),.4)
        camera((-120,-820,9),(0,0,44),40)
    if k=='d17':
        build_road(s)
def box_obj(a,b,h,m): return mesh('bo',[(x*a/2,y*b/2,z*h) for z in(0,1) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def fireset_surround():
    import fireset;fireset.surround()
def cam2(k,f): t=f/24;return (.75,-1.5+t*.75,.70),(-1.6,16,1.7),23
def build_road(s): shots_build0('7b',0,s)
_b1=shots1.build1
shots_build0=None
def pick(k,f,s): (build2 if k[0]=='d' else _b1)(k,f,s)
shots.build=pick;shots1.build1=pick;_c1=shots1.cam1;shots1.cam1=lambda k,f:cam2(k,f) if k[0]=='d' else _c1(k,f)
if __name__=='__main__':
    shots.THR=int(os.environ.get('THR','4'));shots.STEP=int(os.environ.get('STEP','1'));shots.OUT=os.environ.get('OUT','o');K,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]);a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>5 else (0,1)
    for k in K.split(','):
        try: (shots1.runcam(k,w,h,spp,a,b,shots.STEP,shots.OUT,shots.THR) if k in('d07',) else run(k,w,h,spp,a,b))
        except Exception as e: import traceback;traceback.print_exc()
