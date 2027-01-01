"""予告編の各カットの3D。 python3 shots.py 名前 幅 高さ サンプル [始め 終わり]  -> o/名前_コマ.exr"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from castle import *
import sdf
from sdf import solid
from mathutils import Vector
rn=random.Random(1)
def pbr(n,**k): return mat(n,**k)
def samurai(loc,rot=0,h=1.68,step=0.,top=(.02,.022,.03),bot=(.03,.03,.035),wings=True,arms=None,res=.012,hat=False,straw=False,bow=0.,seed=1,feet=(.7,.66,.58)):
    """後ろ姿と影のための人。step=-1..1 歩幅"""
    c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0);e=lambda a,r:(1,*a,0,0,0,*r);cone=lambda z0,z1,r0,r1,f,y=0:(2,0,y,z0,0,y*.4,z1,r0,r1,f)
    S=dict(loc=loc,rot=rot,scale=h);s=step*.12
    sk=mat('skin',(.42,.25,.17),.55);hr=mat('hair',(.012,.01,.009),.4);T=mat(f'top{top}',top,.8,var=.25,scale=30);B=mat(f'bot{bot}',bot,.85,var=.25,scale=30);F=mat(f'ft{feet}',feet,.8)
    H=(0,.02+bow,.925-bow*.4);solid('hd',[e(H,(.042,.052,.062)),c((0,0,.82),(H[0],H[1]-.01,H[2]-.04),.03,.027)],.02,res*.7,sk,**S)
    solid('hr',[e((0,H[1]-.012,H[2]+.008),(.047,.053,.056)),c((0,H[1]-.046,H[2]+.046),(0,H[1]+.006,H[2]+.066),.0085,.0095)],.016,res*.6,hr,**S)
    if hat: solid('hat',[(2,0,H[1],H[2]+.025,0,H[1],H[2]+.105,.155,.012,1.)],.01,res,mat('straw',(.35,.26,.13),.9,var=.3,scale=60,bump=.5),noise=.002,ns=60,**S)
    A=arms or ((.12,-.01,.64),(.10,.05,.53),(-.12,-.01,.64),(-.10,.05,.53))
    body=[e((0,0,.735),(.092,.062,.09)),cone(.52,.78,.088,.098,.68),c((0,0,.822),(.10,0,.775),.034,.04),c((0,0,.822),(-.10,0,.775),.034,.04)]
    for q in(0,2): sg=1 if q==0 else -1;body+=[c((sg*.10,0,.775),A[q],.042,.05),c(A[q],A[q+1],.05,.058)]
    solid('bd',body,.03,res*.8,T,noise=.0022,ns=30,seed=seed,**S)
    if wings: 
        for sg in(1,-1):
            v=[(sg*.03,-.05,.83),(sg*.205,-.035,.80),(sg*.19,-.045,.755),(sg*.06,-.068,.56),(sg*.03,.05,.83),(sg*.205,.02,.80),(sg*.19,.03,.755),(sg*.06,.068,.56)];o=mesh('w',[tuple(q*h for q in p) for p in v],[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5)],'black');o.data.materials[0]=T;o.location=loc;o.rotation_euler=(0,0,rot)
    if straw: solid('st',[cone(.44,.83,.20,.075,.8)],.01,res,mat('straw',(.35,.26,.13),.9,var=.3,scale=60,bump=.5),noise=.004,ns=55,seed=seed,**S)
    solid('hk',[c((.045,0,.54),(.062,s,.155),.072,.074),c((-.045,0,.54),(-.062,-s,.155),.072,.074),e((0,0,.53),(.095,.066,.05))],.03,res*.8,B,noise=.0018,ns=30,seed=seed+2,**S)
    solid('ft',[c((.062,s-.03,.03),(.06,s*.9-.03,.2),.026,.034),c((-.062,-s-.03,.03),(-.06,-s*.9-.03,.2),.026,.034),c((.062,s-.03,.028+max(0,-s)*.35),(.066,s+.07,.018),.024,.022),c((-.062,-s-.03,.028+max(0,s)*.35),(-.066,-s+.07,.018),.024,.022)],.01,res*.6,F,**S)
def ground(size,amp,m,n=140,seed=2,f=.25,z=0):
    from mathutils import noise as nz
    V=[];F=[]
    for j in range(n+1):
        for i in range(n+1): x,y=(i/n-.5)*size,(j/n-.5)*size;V.append((x,y,z+amp*nz.fractal((x*f+seed,y*f,0),1,2,5)))
    for j in range(n):
        for i in range(n): q=j*(n+1)+i;F.append((q,q+1,q+n+2,q+n+1))
    return mesh('gd',V,F,m,True)
def water(m='water',size=9000,sc=.25,st=.35):
    M[m].node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.33
    t=M[m].node_tree;N=t.nodes.new;L=t.links.new;g=N('ShaderNodeNewGeometry');mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=(1,2.6,1);z=N('ShaderNodeTexNoise');z.inputs['Scale'].default_value=sc;z.inputs['Detail'].default_value=9;z.inputs['Roughness'].default_value=.62;b=N('ShaderNodeBump');b.inputs['Strength'].default_value=st;b.inputs['Distance'].default_value=1.
    L(g.outputs['Position'],mp.inputs[0]);L(mp.outputs[0],z.inputs['Vector']);L(z.outputs[0],b.inputs['Height']);L(b.outputs[0],t.nodes['Principled BSDF'].inputs['Normal']);mesh('wt',[(-size,-size,0),(size,-size,0),(size,size,0),(-size,size,0)],[(0,1,2,3)],m)
def hill(H=112,R=330,trees=5200,seed=3,castle=True):
    """湖に面した山。頂上に天主"""
    from mathutils import noise as nz
    def hz(x,y):
        d=math.hypot(x*.82,y*1.05);h=H*math.exp(-(d/R*1.9)**1.7)*1.02;h+=26*math.exp(-(((x+330)/210)**2+((y-60)/160)**2))+34*math.exp(-(((x-360)/230)**2+((y-90)/170)**2));e=1-math.exp(-(max(0,d-30)/90)**2)
        return h+e*13*nz.fractal((x*.012+7,y*.012,0),1,2,5)-12+7*min(1,h/12)
    n=190;S=1700;V=[];F=[]
    for j in range(n+1):
        for i in range(n+1): x,y=(i/n-.5)*S,(j/n-.5)*S;V.append((x,y,hz(x,y)))
    for j in range(n):
        for i in range(n): q=j*(n+1)+i;F.append((q,q+1,q+n+2,q+n+1))
    mesh('hill',V,F,'ground',True)
    top=hz(0,0);r=random.Random(seed);P=[]
    for k in range(4):
        v=[];f=[]
        for i in range(260):
            t=r.random()**.75;rr=(1-t)*.33+.05;q=r.uniform(0,6.28);c=np.array([rr*math.cos(q)*r.random()**.4,rr*math.sin(q)*r.random()**.4,.12+t*.88]);a=np.array([r.gauss(0,1) for _ in range(3)])*.05;b=np.array([r.gauss(0,1) for _ in range(3)])*.05;m=len(v);v+=[c-a,c+b,c+a,c-b];f.append((m,m+1,m+2,m+3))
        o=mesh('tree',v,f,'leaf');P.append(o.data);D.objects.remove(o)
    k=0
    while k<trees:
        x,y=r.uniform(-640,640),r.uniform(-420,420);h=hz(x,y)
        if h<1 or math.hypot(x,y)<34: continue
        o=D.objects.new('t',P[k%4]);s=r.uniform(8,15);o.location=(x,y,h-.5);o.scale=(s,s,s*r.uniform(.9,1.3));o.rotation_euler=(0,0,r.uniform(0,6));C.collection.objects.link(o);k+=1
    hill.hz=hz
    if not castle: return top
    pre=set(D.objects);tenshu();flush();e=D.objects.new('E',None);C.collection.objects.link(e);e.location=(0,0,top-3)
    for o in set(D.objects)-pre-{e}: o.parent=e
    # 下の曲輪の屋根
    for i in range(16):
        a=r.uniform(3.6,5.9);d=r.uniform(60,230);x,y=d*math.cos(a),d*math.sin(a);z=hz(x,y);w,q=r.uniform(8,16),r.uniform(6,9);rot=r.uniform(-.3,.3);box(x,y,z-3,w,q,7,'white',rot);house(x,y,z+4,w*1.15,q*1.25,3.4,rot)
    flush();return top
def house(x,y,z,w,d,h,rot=0,m='tile'):
    c,s=math.cos(rot),math.sin(rot);v=[(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0),(-w/2,0,h),(w/2,0,h)];mesh('hs',[(x+c*a-s*b,y+s*a+c*b,z+e) for a,b,e in v],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0)],m)
def coin(loc,rot,r=.0122,o0=None):
    if o0 is None:
        n=48;V=[];F=[];pr=[]
        def ring(f,z):
            k=len(V);V.extend([(f(i)[0],f(i)[1],z) for i in range(n)]);return k
        cir=lambda R:(lambda i:(R*math.cos(2*math.pi*i/n),R*math.sin(2*math.pi*i/n)))
        def sq(a):
            def g(i): t=2*math.pi*i/n;x,y=math.cos(t),math.sin(t);m=max(abs(x),abs(y));return a*x/m,a*y/m
            return g
        L=[(sq(.24),-.05),(sq(.24),.05),(sq(.30),.05),(sq(.31),.028),(cir(.80),.028),(cir(.84),.052),(cir(.98),.052),(cir(1.),.04),(cir(1.),-.04),(cir(.98),-.05)];K=[ring(f,z) for f,z in L]
        for a,b in zip(K,K[1:]+K[:1]):
            for i in range(n): F.append((a+i,a+(i+1)%n,b+(i+1)%n,b+i))
        o0=mesh('coin',V,F,'bronze');o0.data.shade_smooth() if False else None
        for a in range(4):   # 文字のような盛り上がり（読めない形）
            r0=random.Random(a);b=a*math.pi/2;vv=[];ff=[]
            for k in range(7):
                cx,cy=.555+r0.uniform(-.15,.15),r0.uniform(-.17,.17);w,h=(r0.uniform(.10,.19),.022) if k%2 else (.022,r0.uniform(.10,.19));m=len(vv)
                for zz in(.02,.044): vv+= [(cx-w,cy-h,zz),(cx+w,cy-h,zz),(cx+w,cy+h,zz),(cx-w,cy+h,zz)]
                ff+= [(m+4,m+5,m+6,m+7),(m,m+1,m+5,m+4),(m+1,m+2,m+6,m+5),(m+2,m+3,m+7,m+6),(m+3,m,m+4,m+7)]
            g=mesh('gl',[(x*math.cos(b)-y*math.sin(b),x*math.sin(b)+y*math.cos(b),z) for x,y,z in vv],ff,'bronze');g.parent=o0
        o0['kids']=1
    q=o0.copy();C.collection.objects.link(q);q.location=loc;q.rotation_euler=rot;q.scale=(r,)*3
    for ch in [c for c in o0.children]: k=ch.copy();C.collection.objects.link(k);k.parent=q
    return q,o0
def bronze(): mat('bronze',(.30,.17,.075),.42,.9,var=.45,scale=260,bump=.35);M['bronze'].node_tree.nodes
def dof(o,dist,f): o.data.dof.use_dof=True;o.data.dof.focus_distance=dist;o.data.dof.aperture_fstop=f
def corridor(L=16,W=2.6,H=2.7,open_end=True):
    mesh('fl',[(-W/2,-2,0),(W/2,-2,0),(W/2,L,0),(-W/2,L,0)],[(0,1,2,3)],'lacq');mesh('ce',[(-W/2,-2,H),(W/2,-2,H),(W/2,L,H),(-W/2,L,H)],[(3,2,1,0)],'black')
    for sg in(-1,1):
        box(sg*(W/2+.05),L/2-1,0,.1,L+2,H,'black')
        for i in range(int(L/1.6)+1): box(sg*(W/2-.05),-1.+i*1.6,0,.2,.2,H,'lacq');
        for z in(.02,2.05): box(sg*(W/2-.03),L/2-1,z,.12,L+2,.1,'lacq')
        for i in range(int(L/1.6)): box(sg*(W/2-.0),-.2+i*1.6,.14,.02,1.36,1.86,'goldp')
    for i in range(int(L/1.6)+1): box(0,-1+i*1.6,H-.2,W,.16,.2,'lacq')
    flush()
def build(k,f,s):
    """fはコマ(0-) """
    t=f/24
    mat('lacq',(.006,.005,.005),.10,coat=1.,var=.2,scale=2.5);mat('goldp',(.55,.33,.09),.42,1.,var=.4,scale=3.);mat('snow',(.80,.84,.90),.7,bump=.25,var=.05,scale=30);mat('ash',(.018,.016,.015),.95,bump=1.,var=.6,scale=5.);mat('burnt',(.10,.075,.062),.9,bump=1.,var=.65,scale=3.2);bronze()
    if k=='1a':
        hill();water(sc=.08,st=.12);world((.16,.24,.40),(1.,.62,.36),1.);light('s','SUN',(0,0,0),3.2,(1,.62,.34),.02,target=(60,-34,-17));camera((-250,-1150,16),(20,0,78),62)
    if k=='1b':
        tenshu();world((.10,.16,.30),(1.0,.55,.28),.8);light('s','SUN',(0,0,0),6.5,(1,.62,.30),.02,target=(45,40,-16));camera((-15,-21,50.6),(0,0,52.3),40)
    if k=='2a':
        for i in range(9):
            for j in range(-3,4): box(j*2.1,i*2.1,0,.30,.30,3.2,'lacq')
        box(0,8,-.1,24,30,.1,'lacq');box(0,8,3.2,24,30,.1,'black')
        for i in range(9): box(0,i*2.1,2.9,24,.2,.26,'lacq')
        for j in range(-6,7): box(j*2.1,18.6,.0,1.98,.05,2.6,'goldp')
        flush();world((0,0,0),(0,0,0),0);light('a2','AREA',(-9.5,3,1.6),160,(1,.70,.40),2.4,target=(0,4,1));light('a','AREA',(9.5,6,1.5),900,(1,.72,.42),2.4,target=(0,8,1));light('b','AREA',(2,17,2.4),130,(1,.66,.3),2.,target=(0,18.6,1.));light('c','AREA',(-2.5,-2.2,2.8),45,(.5,.65,1),2.,target=(0,6,1));camera((.95,-2.6+t*.45,1.25),(.35,10,1.45),26)
    if k=='2b':
        P=ringpts(3.3,3.3,8);M.pop('goldp',None);mat('goldp',(.95,.60,.17),.30,1.,var=.10,scale=1.2,bump=.03);mat('red2',(.55,.045,.015),.30,coat=.6,var=.12,scale=4)
        slab(ringpts(3.6,3.6,8),0,.1,'lacq');slab(ringpts(3.6,3.6,8),3.15,.05,'goldp')
        for i in range(8):
            a,b=np.array(P[i]),np.array(P[(i+1)%8]);m=(a+b)/2;l=np.linalg.norm(b-a);an=math.atan2(*(b-a)[::-1]);box(*a,0,.26,.26,3.2,'red2',an+.39);box(*m,2.55,l,.16,.2,'red2',an);box(*m,.0,l,.18,.16,'red2',an);box(*m,2.75,l,.06,.4,'goldp',an)
            if i in(1,5): 
                for q in range(-3,4): d=(b-a)/l;box(*(m+d*q*.3),.16,.035,.05,2.4,'red2',an)
            else: box(*(m*1.02),.16,l,.04,2.4,'goldp',an)
            box(*(a*.5),3.0,.16,3.3,.16,'red2',math.atan2(a[1],a[0])-math.pi/2)
        flush();world((.3,.4,.6),(1,.75,.5),1.);light('b','AREA',(-1.6,-1.6,1.9),60,(1,.80,.52),1.6,target=(1,3,1.4));light('a','AREA',(0,0,2.9),60,(1,.70,.40),1.2,target=(0,0,0));light('s','SUN',(0,0,0),6,(1,.75,.45),.03,target=(-40,42,-26));camera((-.5,-2.75+t*.2,1.35),(.25,3,1.62),19)
    if k=='3a':
        corridor();mat('sh',(1,.8,.5),.9,emit=((1,.62,.30),1.6));mesh('sh',[(-1.3,13.9,.1),(1.3,13.9,.1),(1.3,13.9,2.2),(-1.3,13.9,2.2)],[(0,1,2,3)],'sh');world((0,0,0),(0,0,0),0);y=1.25+t*.72;ph=math.sin(t*math.pi*1.25);samurai((.12,y,0),0,1.7,step=ph*1.25,wings=False,bot=(.05,.05,.07),res=.009)
        light('a','AREA',(0,12,1.6),260,(1,.68,.36),1.6,target=(0,0,.4));light('c','POINT',(-.9,y+1.3,.7),14,(1,.5,.16),.06);light('d','AREA',(-1.1,-.6,1.6),5,(.5,.65,1),.8,target=(0,y,0));o=camera((-.40,-.45,.15),(-.02,y,.27),32);dof(o,y+.3,3.2)
    if k=='3b':
        corridor(20);samurai((0,4.4,0),0,1.74,step=.25,bot=(.03,.03,.035),res=.007);mat('sh',(1,.8,.5),.9,emit=((1,.70,.38),5.));mesh('sh',[(-1.25,17.9,.12),(1.25,17.9,.12),(1.25,17.9,2.1),(-1.25,17.9,2.1)],[(0,1,2,3)],'sh')
        for i in range(9): box(-1.25+i*.3125,17.85,.1,.03,.04,2.,'black')
        for i in range(8): box(0,17.85,.12+i*.28,2.5,.04,.03,'black')
        flush();world((0,0,0),(0,0,0),0);light('a','AREA',(0,17.5,1.3),240,(1,.70,.38),2.,target=(0,0,1.));light('k','AREA',(-1.,2.,2.4),6,(.5,.65,1),.8,target=(0,4.4,1.2));camera((.10,-.6+t*.35,1.30),(0,8,1.36),40)
    if k=='4a':
        import fireset;tenshu();fireset.surround();flush();world((.10,.12,.26),(1.25,.42,.14),1.);light('s','SUN',(0,0,0),5.5,(1,.42,.14),.02,target=(48,40,-9));camera((-48,-72,8),(0,0,31),29)
    if k in('5','5z'):
        top=hill();water(sc=.05,st=.10);world((.006,.010,.024),(.020,.026,.044),1.);light('m','SUN',(0,0,0),.10,(.45,.62,1),.02,target=(50,40,-45))
        for z in(28,36,45,54): 
            for x,y in((-15,-20),(14,-20)): light('f','POINT',(x*(1-z/60),y*(1-z/60),top+z-3),26000,(1,.34,.07),4.)
        light('f2','POINT',(0,0,top+87),160000,(1,.36,.08),12.);camera((-210,-900,24),(0,0,92),50) if k=='5' else camera((-210,-900,24),(0,0,143),190)
    if k=='6a':
        ground(40,.16,'ash',220,f=.5);r=random.Random(4)
        from mathutils import noise as nz
        for i in range(-4,5):
            for j in range(0,9):
                if i==0 and j==3: continue   # 中央の1つだけ石がない（記録のとおり）
                n=26;V=[];F=[];w=r.uniform(.42,.62);q=[1+r.uniform(-.14,.14) for _ in range(n)]
                for kk,(rr,zz) in enumerate(((1.06,-.1),(1.04,.10),(.97,.19),(.86,.215),(.45,.22),(.02,.222))):
                    for a in range(n): u=a/n*2*math.pi;x,y=rr*w*q[a]*math.cos(u)*1.1,rr*w*q[a]*math.sin(u);V.append((i*2.12+x,j*2.12+y,zz+.03*nz.noise((x*3+i,y*3+j,0))))
                for a in range(5):
                    for b in range(n): F.append((a*n+b,a*n+(b+1)%n,(a+1)*n+(b+1)%n,(a+1)*n+b))
                mesh('ss',V,F,'burnt',True)
        for i in range(70): x,y=r.uniform(-9,9),r.uniform(-1,18);box(x,y,.02,r.uniform(.05,.14),r.uniform(.3,1.6),r.uniform(.05,.12),'ash',r.uniform(0,3.1))
        mat('em',(1,.2,.02),.9,emit=((1,.22,.03),14.))
        for i in range(240): x,y=r.uniform(-9,9),r.uniform(-1,18);a=r.uniform(.008,.022);box(x,y,.1+.0*a,a,a,a,'em',r.uniform(0,3))
        flush();world((.05,.06,.08),(.30,.27,.27),.9);light('s','SUN',(0,0,0),2.2,(1,.72,.50),.03,target=(-30,-34,-13));camera((-2.9,-3.6,1.55),(.5,7,-.25),30)
    if k=='7a':   # 雪に残る足跡と、その先を行く人たち
        from mathutils import noise as nz
        r=random.Random(3);P=[]
        for tr,(x0,dr) in enumerate(((-.42,.02),(.10,-.015),(.62,.01),(-1.05,.03),(1.25,-.03),(-1.8,.05),(2.0,-.05))):
            for i in range(44): y=-1.2+i*.36+r.uniform(-.04,.04)+tr*.13;P.append((x0+dr*y*2+(.085 if i%2 else -.085)+r.uniform(-.02,.02),y,r.uniform(-.12,.12)+(.1 if i%2 else -.1)))
        P=np.array(P);xs=np.concatenate([np.linspace(-9,-2.2,60),np.linspace(-2.2,2.2,420)[1:-1],np.linspace(2.2,9,60)]);ys=np.concatenate([np.linspace(-1.6,6,760),np.linspace(6,40,160)[1:]]);XX,YY=np.meshgrid(xs,ys);ZZ=np.array([[.05*nz.fractal((x*.8,y*.8,3),1,2,4)+.006*nz.fractal((x*9,y*9,1),1,2,3) for x in xs] for y in ys])
        for px,py,an in P:
            m=(np.abs(XX-px)<.3)&(np.abs(YY-py)<.36);dx,dy=XX[m]-px,YY[m]-py;c,q=math.cos(an),math.sin(an);u,v=c*dx+q*dy,-q*dx+c*dy;w=.054+.010*np.clip(v/.13,-1,1);d=np.sqrt((u/w)**2+(v/.135)**2);ZZ[m]+=-.085/(1+np.exp((d-1)*16))+.022*np.exp(-((d-1.28)/.16)**2)+np.where(d<.95,.004*np.sin(v*190),0)
        n,mm=len(xs),len(ys);V=np.stack([XX,YY,ZZ],-1).reshape(-1,3);F=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(mm-1) for i in range(n-1)];mesh('sn',V,F,'snow',True)
        for i in range(12):
            y=7.2+i*.95+t*.62;x=(-.45,.15,.7,-1.1,1.35)[i%5]+r.uniform(-.1,.1);samurai((x,y,0),r.uniform(-.06,.06),r.uniform(1.58,1.72),step=math.sin(t*6.5+i*1.7),top=[(.03,.035,.05),(.06,.035,.03),(.035,.05,.04)][i%3],bot=(.03,.03,.035),res=.016,hat=i%2==0,straw=i%3==1,wings=False,seed=i,feet=(.25,.18,.09))
        for sg in(-1,1):
            for i in range(26): box(sg*(3.6+r.uniform(-.06,.06)),2+i*1.3,-.3,1.3,1.36,1.5+r.uniform(-.12,.12),'stone',r.uniform(-.05,.05));box(sg*3.6,2+i*1.3,1.2,1.4,1.4,.10,'snow')
        flush();world((.35,.45,.62),(.75,.80,.88),.42);light('s','SUN',(0,0,0),4.2,(1,.82,.60),.02,target=(-16,-42,-10));o=camera((-.10,-1.05,.40),(.06,2.6,.24),32);dof(o,1.9,3.2)
    if k=='7b':
        r=random.Random(9)
        for i in range(64): box(0,i*.62,i*.20-.4,8.4,.70,.6,'stone');box(0,i*.62-.02,i*.20+.2,8.2,.56,.035,'snow')
        for sg in(-1,1):
            for i in range(30): zb=i*1.3*.323;box(sg*(5.1+r.uniform(-.1,.1)),i*1.3,zb-1.5,1.6,1.35,3.0+r.uniform(-.2,.2),'stone',r.uniform(-.05,.05));box(sg*5.1,i*1.3,zb+1.6,1.7,1.4,.10,'snow')
        flush()
        for i in range(40):
            yy=2.4+i*.72+r.uniform(-.2,.2);y=yy+t*.30;x=r.choice((-2.,-1.,0,1.,2.))+r.uniform(-.3,.3);z=math.floor(y/.62+.6)*.20+.24;c=[(.03,.035,.05),(.06,.035,.03),(.035,.05,.04),(.08,.07,.055)][i%4];samurai((x,y,z),r.uniform(-.08,.08),r.uniform(1.55,1.72),step=math.sin(t*7+i)*.6,top=c,bot=(.03,.03,.035),res=.022 if i>7 else .014,hat=i%3==0,straw=i%4==1,wings=i%2==0,seed=i)
        world((.42,.52,.70),(.85,.90,.98),.8);light('s','SUN',(0,0,0),1.0,(1,.9,.75),.1,target=(-30,30,-24));camera((-.4,-3.6,2.7),(.1,14,6.2),32)
    if k=='8a':
        r=random.Random(6);o0=None;mesh('tb',[(-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)],[(0,1,2,3)],'lacq')
        for i in range(230): a=r.uniform(0,6.28);d=abs(r.gauss(0,.045));z=.0012+max(0,.030*(1-d/.085))*r.random();q,o0=coin((d*math.cos(a)*1.4,d*math.sin(a),z),(r.gauss(0,.22),r.gauss(0,.22),r.uniform(0,6)),o0=o0)
        for i in range(16):
            t0=i*.11-.2;x,y=r.gauss(0,.022),r.gauss(0,.012);w=(r.uniform(4,11),r.uniform(3,9));z1=.034;tf=t0+.22;q=t-tf
            z=z1+4.9*max(0,-q)*(1.35-q*.0)*.5 if q<0 else z1-.004+max(0,.012*math.sin(min(1,q/.13)*math.pi));rot=(w[0]*q,w[1]*q,i) if q<0 else (r.gauss(0,.2),r.gauss(0,.2),i);coin((x+max(0,min(q,.2))*r.uniform(-.1,.1),y,z),rot,o0=o0)
        o0.location=(5,5,-5);world((.02,.025,.04),(.05,.045,.04),1.);light('a','AREA',(-.25,.32,.22),5.,(1,.66,.34),.12,target=(0,0,.02));light('b','AREA',(.35,.1,.3),1.3,(.55,.7,1),.2,target=(0,0,.02));o=camera((.03,-.225,.085),(0,0,.030),58);dof(o,.225,5.)
    if k=='8b':
        J,kn=sdf.flat(1.25);P=[(0,*a,*b,r1,r2,0) for a,b,r1,r2 in J['palm']]
        for f_,r_ in zip(J['f'],J['r']):
            for i in range(3): P.append((0,*f_[i],*f_[i+1],r_[i],r_[i+1],0))
        sk=mat('skh',(.40,.225,.145),  .5,var=.12,scale=50,bump=.10);sk.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.12
        rot=(-math.pi/2+.10,0,.35)   # 手のひらを上へ
        h=solid('hand',P+kn,.010,.0013,sk,noise=.00008,ns=300,rot=(math.pi/2+.0,0,0));h.rotation_euler=(math.pi/2-.12+math.pi*0,0,-.5)
        sl=solid('sl',[(0,.004,-.036,-.115,.004,-.075,-.34,.050,.085,0)],.004,.003,mat('slv',(.022,.028,.05),.9,var=.3,scale=90,bump=.3),noise=.0022,ns=60);sl.rotation_euler=h.rotation_euler
        r=random.Random(3);o0=None;C.view_layer.update();mw=h.matrix_world;nrm=(mw.to_3x3()@Vector((0,1,0))).normalized();print('掌の向き',nrm)
        for i in range(12):
            p=mw@Vector((r.gauss(0,.013),.0035+i*.0006,.066+r.gauss(0,.014)));q,o0=coin(p,(r.gauss(0,.16)-.12,r.gauss(0,.16),r.uniform(0,6)),o0=o0)
        for i in range(5):
            tf=.25+i*.32;q=t-tf;p=mw@Vector((r.gauss(0,.008),.013,.068))
            if q<0: coin((p.x,p.y,p.z+4.9*q*q*.35+.0),(9*q,5*q,i),o0=o0)
            else: coin(p,(-.12+r.gauss(0,.15),r.gauss(0,.15),i),o0=o0)
        o0.location=(5,5,-5);world((.004,.005,.008),(.008,.007,.007),1.);light('a','AREA',(-.35,.35,.32),7.,(1,.66,.34),.14,target=(0,-.05,0));light('b','AREA',(.4,-.1,.35),1.6,(.55,.7,1),.25,target=(0,-.05,0));C.view_layer.update();ct=mw@Vector((-.012,.0,.072));o=camera((ct.x+.06,ct.y-.36,ct.z+.23),ct,46);dof(o,.43,5.)
    if k=='9a':
        water(sc=.35,st=.9,size=6000);mat('hull',(.055,.030,.018),.6,var=.4,scale=2.5,bump=.4);mat('sail',(.62,.53,.40),.9,var=.18,scale=.8)
        sh=lambda x:(5.0*max(0,1-abs((x+1)/15.5)**2.6)**.6);deck=lambda x:3.2+3.8*max(0,(-x-4)/11)**1.3+2.4*max(0,(x-7)/7)**1.2
        V=[];F=[];nx,nz_=44,14
        for i in range(nx+1):
            x=-15+30*i/nx
            for j in range(nz_*2+1): u=(j-nz_)/nz_;a=abs(u);z=-1.6+(deck(x)+1.6)*a**1.15;y=math.copysign(sh(x)*min(1,a*1.9)**.7*(1-.18*max(0,a-.55)),u);V.append((x+ (max(0,z)*.22 if x>10 else 0),y,z))
        w=nz_*2+1
        for i in range(nx):
            for j in range(w-1): q=i*w+j;F.append((q,q+1,q+w+1,q+w))
        mesh('hull',V,F,'hull',True);mesh('dk',[p for i in range(nx+1) for p in((-15+30*i/nx,-sh(-15+30*i/nx)*.85,deck(-15+30*i/nx)-.8),(-15+30*i/nx,sh(-15+30*i/nx)*.85,deck(-15+30*i/nx)-.8))],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(nx)],'hull')
        def pole(a,b,r0): 
            a,b=Vector(a),Vector(b);m=[];q=(b-a).to_track_quat('Z','Y')
            for e_,rr in((a,r0),(b,r0*.6)):
                for i in range(10): m.append(e_+q@Vector((rr*math.cos(i*.628),rr*math.sin(i*.628),0)))
            mesh('p',m,[(i,(i+1)%10,(i+1)%10+10,i+10) for i in range(10)],'hull')
        def sail(x,z0,z1,w0,w1,bel):
            n=16;v=[];f=[]
            for j in range(n+1):
                for i in range(n+1): a,b=i/n*2-1,j/n;hw=w0*(1-b)+w1*b;v.append((x+bel*(1-a*a)*math.sin(math.pi*(.15+.8*b))+.4,a*hw*(1-.05*math.sin(math.pi*b)),z0+(z1-z0)*b+.5*(a*a)*(1-b)*-.6))
            for j in range(n):
                for i in range(n): q=j*(n+1)+i;f.append((q,q+1,q+n+2,q+n+1))
            mesh('sail',v,f,'sail',True);pole((x+.3,-w1*1.08,z1+.1),(x+.3,w1*1.08,z1+.1),.16)
        for x,h_ in((7.5,24),(-1,29),(-10,21)): pole((x,0,2),(x,0,h_),.34)
        sail(7.5,6.5,15.,6.6,5.6,2.6);sail(7.5,15.6,21.,4.9,3.3,1.8);sail(-1,5.5,16.5,7.8,6.6,3.);sail(-1,17.2,25.,5.8,3.9,2.1);mesh('lat',[(-15.5,-1,6.6),(-5.5,1,8.5),(-12.5,0,20.)],[(0,1,2)],'sail');pole((13,0,5.6),(22,0,11.5),.26)
        for x,h_ in((7.5,23),(-1,28),(-10,20)):
            for q in(-3,-1.5,0,1.5,3):
                for sg in(-1,1): pole((x+q,sg*4.3*sh(x)/5,deck(x)-.3),(x,0,h_-3),.035)
        pole((22,0,11.5),(7.5,0,23),.04);pole((7.5,0,23.5),(-1,0,27),.04)
        world((.12,.16,.30),(1.4,.60,.22),1.);light('s','SUN',(0,0,0),5,(1,.5,.2),.02,target=(-50,-62,-8));camera((-62,-58,4.),(2,0,12.),36)
    if k=='9b':
        q=min(1,max(0,(t-.15)/1.7));q=q*q*(3-2*q);ang=math.radians(24+61*q);mat('leafg',(.90,.58,.17),.34,1.,var=.22,scale=9,bump=.12);W=.62;H=1.72;x=-3*W*math.cos(ang)*1.;y=0
        for i in range(6):
            sg=1 if i%2==0 else -1;x2,y2=x+W*math.cos(ang),y+sg*W*math.sin(ang);a=np.array([x,y]);b=np.array([x2,y2]);an=math.atan2(y2-y,x2-x);m=(a+b)/2;box(*m,.05,W,.018,H,'leafg',an)
            for zz in(.03,H+.03): box(*m,zz,W+.01,.034,.05,'lacq',an)
            for p in(a,b): e=p*.985+m*.015;box(*e,.03,.03,.034,H+.05,'lacq',an)
            x,y=x2,y2
        mesh('f',[(-9,-6,0),(9,-6,0),(9,9,0),(-9,9,0)],[(0,1,2,3)],'lacq');flush();world((.004,.005,.008),(.008,.008,.010),1.);light('a','AREA',(-2.2,-2.3,2.4),95,(1,.72,.38),.7,target=(0,0,.8));light('b','AREA',(2.6,.9,2.2),26,(.5,.65,1),.6,target=(0,0,.9));camera((.25,-4.3,1.28),(0,0,.86),44)
    if k=='10a':
        mesh('f',[(-60,-60,0),(60,-60,0),(60,60,0),(-60,60,0)],[(0,1,2,3)],'lacq');samurai((-.95,5.6,0),.75,1.74,step=.35,res=.007,wings=False);samurai((.95,5.6,0),-.35+math.pi*0,1.66,step=-.2,res=.007,seed=7,wings=False,top=(.03,.02,.02));world((.01,.012,.02),(.55,.22,.09),.55);q_=light('a','AREA',(0,15,3.),2600,(1,.46,.16),5.,target=(0,5,1.));q_.visible_camera=False;q_.visible_glossy=False;camera((0,-1.3+t*.2,1.15),(0,6,1.28),36)
    if k=='10b':   # 通りに沿った町家。奥の一軒が燃える
        r=random.Random(12);mat('ita',(.075,.060,.046),.9,var=.4,scale=5,bump=.6);mat('tuti',(.20,.15,.10),.95,var=.2,scale=3,bump=.3);mat('hi',(1,.6,.25),.9,emit=((1,.50,.16),2.2));mesh('g',[(-900,-900,0),(900,-900,0),(900,900,0),(-900,900,0)],[(0,1,2,3)],'ground')
        def machiya(x,y,w,d,h,sg):   # 通りへ軒を向けた板ぶきの家。sg=通りの向き
            box(x,y,0,d,w,h,'tuti')
            for i in range(5): box(x+sg*(d/2+.03),y-w/2+i*w/4,0,.14,.16,h,'wood')
            box(x+sg*(d/2+.04),y,h*.62,.1,w,.14,'wood');lit=r.random()<.35
            for i in range(4):
                if i==1: box(x+sg*(d/2+.02),y-w/2+(i+.5)*w/4,.1,.06,w/4-.2,h*.58,'black')
                else:
                    box(x+sg*(d/2+.01),y-w/2+(i+.5)*w/4,h*.28,.06,w/4-.24,h*.32,'hi' if lit else 'black')
                    for q in range(6): box(x+sg*(d/2+.06),y-w/2+(i+.12+q*.15)*w/4,h*.27,.05,.05,h*.34,'wood')
            rh=d*.23;D_=d/2+.95;v=[(-D_,-w/2-.35,h-.12),(D_,-w/2-.35,h-.12),(D_,w/2+.35,h-.12),(-D_,w/2+.35,h-.12),(0,-w/2-.35,h+rh),(0,w/2+.35,h+rh)];f=[(0,3,5,4),(1,4,5,2),(0,4,1),(2,5,3)];mesh('r',[(x+a_,y+b_,c_) for a_,b_,c_ in v],f,'ita')
            sl=math.atan2(rh+.12,D_)
            for ss in(-1,1):
                for i in range(4):
                    u=(i+.4)/4;xx=ss*D_*(1-u);zz=h-.12+(rh+.12)*u;box(x+xx,y,zz+.02,.10,w+.6,.09,'wood')
                    for q in range(6): box(x+xx+.05*ss,y-w/2+q*w/5,zz+.08,.17,.21,.10,'stone',r.uniform(0,3))
            box(x,y,h+rh-.02,.30,w+.75,.18,'wood')
        for col,(x0,sg) in enumerate(((-6.4,1),(6.4,-1),(-15.5,-1),(15.5,1),(-28,1),(28,-1),(-37,-1),(37,1))):
            y=-6
            while y<150: w=r.uniform(5.5,8);machiya(x0+r.uniform(-.2,.2),y+w/2,w,r.uniform(7.2,8.4),r.uniform(2.9,3.6),sg);y+=w+r.uniform(.5,1.1)
        flush();world((.007,.012,.028),(.022,.030,.050),1.);light('m','SUN',(0,0,0),1.1,(.45,.62,1),.02,target=(45,30,-34));light('f','POINT',(7,44,8.5),6500,(1,.36,.08),1.6);light('f3','POINT',(1.2,43,3),1500,(1,.4,.1),1.);light('f4','POINT',(7,38,7),2200,(1,.4,.1),1.);camera((-.55,-7,2.3),(.75,40,5.6),27)
    if k=='12a':
        mat('pole',(.10,.06,.035),.85,var=.4,scale=40,bump=.8);c=lambda a,b,r1,r2:(0,*a,*b,r1,r2,0);solid('tp',[c((.10,.02,-.62),(0,0,0),.017,.021)]+[c((.012*math.cos(a)-.0,.012*math.sin(a),-.14),(.045*math.cos(a*1.7),.045*math.sin(a),.03+.02*math.sin(a*3)),.012,.010) for a in np.arange(0,6.2,.55)],.008,.0035,M['pole'],noise=.0015,ns=80)
        solid('fs',[c((.055,.0,-.33),(.10,.045,-.33),.030,.034)]+[c((.03,-.028,-.305-i*.024),(.09,-.03,-.310-i*.024),.012,.012) for i in range(4)]+[c((.10,.045,-.34),(.24,.09,-.48),.034,.048)],.012,.004,mat('skh',(.40,.225,.145),.5,var=.2,scale=70,bump=.35));solid('sv',[c((.19,.075,-.43),(.42,.12,-.70),.075,.13)],.01,.007,mat('slv',(.022,.028,.05),.9,var=.3,scale=90,bump=.3),noise=.005,ns=30)
        world((.004,.006,.012),(.010,.010,.014),1.);light('f','POINT',(0,-.06,.16),9.,(1,.42,.11),.07);light('f2','POINT',(0,.10,.26),6.,(1,.42,.11),.07);camera((-.12,-1.45,-.18),(.03,0,.03),36)
    if k=='12b':
        mat('paper',(.75,.62,.42),.9,var=.06,scale=3.);
        for i in range(4): box(-2.7+i*1.8,0,.08,1.72,.03,2.0,'paper');[box(-2.7+i*1.8+s_*.86,-.02,.05,.05,.05,2.06,'lacq') for s_ in(-1,1)];[box(-2.7+i*1.8,-.02,z_,1.78,.05,.05,'lacq') for z_ in(.05,2.07)];box(-2.7+i*1.8+(.6 if i%2==0 else -.6),-.025,1.,.07,.02,.07,'gold')
        box(0,.0,2.14,8,.2,1.,'black');mesh('f',[(-9,-9,0),(9,-9,0),(9,1,0),(-9,1,0)],[(0,1,2,3)],'lacq');flush();fl=.8+.2*math.sin(t*23)*math.sin(t*9.1);x=1.4-t*.45
        pre=set(D.objects);[box(-3.2+i*1.55,-2.6,0,.13,.13,3.,'lacq') for i in range(6)];box(0,-2.6,2.3,9,.1,.12,'lacq');flush()
        for o_ in set(D.objects)-pre: o_.visible_camera=False;o_.visible_glossy=False
        world((.002,.003,.006),(.004,.004,.006),1.);light('t','POINT',(2.6-t*2.3+math.sin(t*31)*.03,-4.6+t*.5,1.15+math.sin(t*19)*.05),(380+t*330)*fl/620*620,(1,.40,.10),.05);o=camera((-.2,-7.6,1.25),(-.15,0,1.25),52)
BORDER={}   # 動く所だけを描き直す範囲（左,右,下,上 0-1）
def run(k,w,h,spp,a,b):
    s=reset();s.render.threads_mode='FIXED';s.render.threads=THR
    for f in range(a,b,STEP):
        if os.path.exists(f'{OUT}/{k}_{f:03d}.exr'): continue
        s=reset();s.render.threads_mode='FIXED';s.render.threads=THR;M.clear();mats();random.seed(1);build(k,f,s);flush();s.view_layers[0].use_pass_z=True;s.render.film_transparent=False
        s.render.image_settings.media_type='MULTI_LAYER_IMAGE';s.render.image_settings.file_format='OPEN_EXR_MULTILAYER';s.render.image_settings.color_depth='16';s.render.image_settings.exr_codec=os.environ.get('CODEC','ZIP');s.render.resolution_x=w;s.render.resolution_y=h;s.cycles.samples=spp;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.04;s.cycles.max_bounces=4;s.cycles.caustics_reflective=False;s.cycles.caustics_refractive=False;s.render.filepath=f'{OUT}/{k}_{f:03d}.exr';s.render.use_border=k in BORDER and f>0;s.render.use_crop_to_border=False
        if s.render.use_border: b_=BORDER[k];s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=b_
        bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    THR=int(os.environ.get('THR','4'));STEP=int(os.environ.get('STEP','1'));OUT=os.environ.get('OUT','o');K,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]);a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>5 else (0,1)
    for k in K.split(','):
        try: run(k,w,h,spp,a,b)
        except Exception as e: import traceback;traceback.print_exc()
