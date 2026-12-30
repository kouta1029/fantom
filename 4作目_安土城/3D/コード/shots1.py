"""第1章の3D。使い方は shots.py と同じ。いまの安土山と天主台"""
import shots,sys,os
from shots import *
from mathutils import noise as nz
def fine(n,col,col2):
    """いまの石。上を向く面に苔、表面に細かいざらつき"""
    m=mat(n,col,.92,bump=.7,var=.5,scale=3.);t=m.node_tree;N=t.nodes.new;L=t.links.new;b=t.nodes['Principled BSDF'];old=b.inputs['Base Color'].links[0].from_socket;ob=b.inputs['Normal'].links[0].from_socket
    g=N('ShaderNodeNewGeometry');s=N('ShaderNodeSeparateXYZ');L(g.outputs['Normal'],s.inputs[0]);z=N('ShaderNodeTexNoise');z.inputs['Scale'].default_value=1.7;z.inputs['Detail'].default_value=10;z.inputs['Roughness'].default_value=.7;L(g.outputs['Position'],z.inputs['Vector'])
    q=N('ShaderNodeMath');q.operation='MULTIPLY_ADD';L(s.outputs[2],q.inputs[0]);q.inputs[1].default_value=.30;L(z.outputs[0],q.inputs[2]);r=N('ShaderNodeMapRange');L(q.outputs[0],r.inputs[0]);r.inputs[1].default_value=.62;r.inputs[2].default_value=.84;x=N('ShaderNodeMix');x.data_type='RGBA';L(r.outputs[0],x.inputs['Factor']);L(old,x.inputs[6]);x.inputs[7].default_value=(*col2,1)
    z2=N('ShaderNodeTexNoise');z2.inputs['Scale'].default_value=38;z2.inputs['Detail'].default_value=6;L(g.outputs['Position'],z2.inputs['Vector']);k=N('ShaderNodeMapRange');L(z2.outputs[0],k.inputs[0]);k.inputs[1].default_value=.3;k.inputs[2].default_value=.7;k.inputs[3].default_value=.55;k.inputs[4].default_value=1.35;y=N('ShaderNodeVectorMath');y.operation='SCALE';L(x.outputs[2],y.inputs[0]);L(k.outputs[0],y.inputs['Scale']);L(y.outputs[0],b.inputs['Base Color'])
    u=N('ShaderNodeBump');u.inputs['Strength'].default_value=.6;u.inputs['Distance'].default_value=.012;L(z2.outputs[0],u.inputs['Height']);L(ob,u.inputs['Normal']);L(u.outputs[0],b.inputs['Normal']);return m
def now_mats():
    fine('moss',(.125,.120,.095),(.050,.070,.022));mat('soil',(.075,.058,.036),.97,bump=.9,var=.45,scale=3.2);mat('bark',(.050,.036,.026),.95,bump=1.,var=.5,scale=7.)
    mat('dead',(.085,.045,.018),.85,var=.6,scale=9.);mat('grass',(.055,.085,.022),.75,var=.5,scale=2.)
    for n,c in(('lf0',(.030,.060,.014)),('lf1',(.050,.085,.018)),('lf2',(.018,.040,.012))):
        m=mat(n,c,.6,var=.45,scale=2.);b=m.node_tree.nodes['Principled BSDF'];b.inputs['Transmission Weight'].default_value=.0;b.inputs['Subsurface Weight'].default_value=0
def redstone(n='redst',z1=1.0,amt=1.):
    """下ほど赤く焼けた石。ひびは細い黒い線"""
    m=mat(n,(.17,.155,.135),.9,bump=1.,var=.4,scale=5.);t=m.node_tree;N=t.nodes.new;L=t.links.new;b=t.nodes['Principled BSDF'];old=b.inputs['Base Color'].links[0].from_socket
    g=N('ShaderNodeNewGeometry');s=N('ShaderNodeSeparateXYZ');L(g.outputs['Position'],s.inputs[0]);z=N('ShaderNodeTexNoise');z.inputs['Scale'].default_value=2.3;z.inputs['Detail'].default_value=7;L(g.outputs['Position'],z.inputs['Vector'])
    q=N('ShaderNodeMath');q.operation='MULTIPLY_ADD';L(z.outputs[0],q.inputs[0]);q.inputs[1].default_value=-1.5;L(s.outputs[2],q.inputs[2]);r=N('ShaderNodeMapRange');L(q.outputs[0],r.inputs[0]);r.inputs[1].default_value=z1-.95;r.inputs[2].default_value=z1-.45;r.inputs[3].default_value=amt;r.inputs[4].default_value=0
    c2=N('ShaderNodeValToRGB');L(z.outputs[0],c2.inputs[0]);c2.color_ramp.elements[0].position=.34;c2.color_ramp.elements[0].color=(.085,.048,.038,1);c2.color_ramp.elements[1].position=.62;c2.color_ramp.elements[1].color=(.255,.118,.080,1)
    mx=N('ShaderNodeMix');mx.data_type='RGBA';L(r.outputs[0],mx.inputs['Factor']);L(old,mx.inputs[6]);L(c2.outputs[0],mx.inputs[7])
    v=N('ShaderNodeTexVoronoi');v.feature='DISTANCE_TO_EDGE';v.inputs['Scale'].default_value=5.5;w=N('ShaderNodeTexNoise');w.inputs['Scale'].default_value=9;L(g.outputs['Position'],w.inputs['Vector']);a=N('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';L(w.outputs[1],a.inputs[0]);a.inputs[1].default_value=(.16,.16,.16);L(g.outputs['Position'],a.inputs[2]);L(a.outputs[0],v.inputs['Vector'])
    k=N('ShaderNodeMapRange');L(v.outputs[0],k.inputs[0]);k.inputs[1].default_value=.0015;k.inputs[2].default_value=.011;k.inputs[3].default_value=.22;k.inputs[4].default_value=1.
    ml=N('ShaderNodeMix');ml.data_type='RGBA';ml.blend_type='MULTIPLY';cm=N('ShaderNodeMapRange');cn=N('ShaderNodeTexNoise');cn.inputs['Scale'].default_value=3.1;cn.inputs['Detail'].default_value=3;L(g.outputs['Position'],cn.inputs['Vector']);L(cn.outputs[0],cm.inputs[0]);cm.inputs[1].default_value=.46;cm.inputs[2].default_value=.62;L(cm.outputs[0],ml.inputs['Factor']);L(mx.outputs[2],ml.inputs[6]);L(k.outputs[0],ml.inputs[7]);
    z3=N('ShaderNodeTexNoise');z3.inputs['Scale'].default_value=34;z3.inputs['Detail'].default_value=7;L(g.outputs['Position'],z3.inputs['Vector']);e=N('ShaderNodeMapRange');L(z3.outputs[0],e.inputs[0]);e.inputs[1].default_value=.3;e.inputs[2].default_value=.7;e.inputs[3].default_value=.5;e.inputs[4].default_value=1.4;y=N('ShaderNodeVectorMath');y.operation='SCALE';L(ml.outputs[2],y.inputs[0]);L(e.outputs[0],y.inputs['Scale']);L(y.outputs[0],b.inputs['Base Color'])
    ob=b.inputs['Normal'].links[0].from_socket;u=N('ShaderNodeBump');u.inputs['Strength'].default_value=.7;u.inputs['Distance'].default_value=.014;L(z3.outputs[0],u.inputs['Height']);L(ob,u.inputs['Normal']);L(u.outputs[0],b.inputs['Normal']);return m
def rocks(L,m,seed=1,sub=3,rough=.10):
    """L: (x,y,z,幅,奥行,高さ,回転)。丸みのある石をまとめて作る"""
    import bmesh
    b=bmesh.new();bmesh.ops.create_cube(b,size=1);bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=sub*2,use_grid_fill=True);b.verts.ensure_lookup_table();cv=[v.co.copy() for v in b.verts];cf=[tuple(v.index for v in f.verts) for f in b.faces];b.free();V=[];F=[]
    for i,(x,y,z,sx,sy,sz,ro) in enumerate(L):
        c,s=math.cos(ro),math.sin(ro);k=len(V)
        for q in cv:
            p=q*.66+q.normalized()*.5*.40;d=1+rough*nz.fractal((p.x*2.6+i*7.3+seed,p.y*2.6,p.z*2.6),1,2,4);a,e,h=p.x*sx*d,p.y*sy*d,p.z*sz*d;V.append((x+c*a-s*e,y+s*a+c*e,z+h))
        F.extend([tuple(k+j for j in f) for f in cf])
    return mesh('rk',V,F,m,True)
def now_hill():
    for n,c in(('ground',(.030,.050,.014)),('leaf',(.040,.075,.018))): M.pop(n,None);mat(n,c,.9,var=.6,scale=.5 if n=='ground' else .05,bump=.6)
def leafclump(n,seed,size,m):
    r=random.Random(seed);V=[];F=[]
    for i in range(n):
        while True:
            c=np.array([r.uniform(-1,1) for _ in range(3)])
            if c@c<1: break
        c=c*np.array([1.,1.,.55]);u=np.array([r.gauss(0,1) for _ in range(3)]);u/=np.linalg.norm(u);v=np.cross(u,[r.gauss(0,1) for _ in range(3)]);v/=np.linalg.norm(v);s=size*r.uniform(.6,1.3);k=len(V);V+=[c-u*s,c+v*s*.42,c+u*s,c-v*s*.42];F.append((k,k+1,k+2,k+3))
    o=mesh('cl',V,F,m);d=o.data;D.objects.remove(o);return d
def inst(d,loc,s,rot): o=D.objects.new('i',d);o.location=loc;o.scale=s if hasattr(s,'__len__') else (s,)*3;o.rotation_euler=rot;C.collection.objects.link(o);return o
CL=[]
def tree(x,y,z,h,r,kind=0,tr=.22):
    """幹と、葉の小さなかたまりをたくさん付けた木"""
    if not CL: CL.extend([leafclump(420,i,.115,f'lf{i%3}') for i in range(6)])
    n=9;V=[];F=[];K=7;bx,by=r.uniform(-.03,.03),r.uniform(-.03,.03)
    for j in range(K+1):
        u=j/K;rr=tr*(1-u*.8)*(1.35 if j==0 else 1)
        for i in range(n): a=i/n*6.283;w=1+.16*math.sin(a*3+j);V.append((x+bx*u*h+rr*w*math.cos(a),y+by*u*h+rr*w*math.sin(a),z-.3+u*h*.94))
    for j in range(K):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    mesh('tk',V,F,'bark',True)
    for i in range(34 if kind==0 else 26):
        u=r.uniform(.34,1.02) if kind==0 else r.uniform(.45,1.);R=(h*.16*(1.15-u)*1.7 if kind==0 else h*.27*math.sqrt(max(.05,1-((u-.72)/.34)**2)));a=r.uniform(0,6.283);q=math.sqrt(r.random());s=h*.085*r.uniform(.8,1.35);inst(CL[r.randrange(6)],(x+bx*u*h+R*q*math.cos(a),y+by*u*h+R*q*math.sin(a),z+u*h),(s,s,s*.9),(r.uniform(-.3,.3),r.uniform(-.3,.3),r.uniform(0,6.3)))
def scatter(n,fn,r,m='dead',s=.05):
    """落ち葉"""
    V=[];F=[]
    for i in range(n):
        x,y,z=fn(r);a=r.uniform(0,6.3);t=r.uniform(-.5,.5);q=s*r.uniform(.6,1.4);u=np.array([math.cos(a),math.sin(a),t*.5]);v=np.array([-math.sin(a),math.cos(a),r.uniform(-.4,.4)]);c=np.array([x,y,z+.012]);k=len(V);up=np.array([0,0,q*r.uniform(.0,.35)]);V+=[c-u*q,c-u*q*.35+v*q*.42+up,c+u*q*.45+v*q*.34+up,c+u*q*1.1,c+u*q*.45-v*q*.34+up*.4,c-u*q*.35-v*q*.42+up];F.append((k,k+1,k+2,k+3));F.append((k,k+3,k+4,k+5))
    mesh('sc',V,F,m)
def tufts(n,fn,r,h=.14):
    V=[];F=[]
    for i in range(n):
        x,y,z=fn(r)
        for j in range(7): a=r.uniform(0,6.3);q=h*r.uniform(.5,1.4);b=r.uniform(.15,.6);w=.006;k=len(V);dx,dy=math.cos(a),math.sin(a);V+=[(x-dy*w,y+dx*w,z),(x+dy*w,y-dx*w,z),(x+dx*b*q,y+dy*b*q,z+q)];F.append((k,k+1,k+2))
    mesh('gr',V,F,'grass')
PIT=[(-12.4,-11.6),(-12.8,9.8),(-9.6,12.6),(10.2,12.9),(13.,9.4),(12.6,-10.6),(9.0,-13.),(-9.4,-12.8)]   # 内側を向く石垣（右回り）
def dai(hole=True,person=False,fog=0,near=False,trees=70):
    """天主台のくぼ地。礎石は10列×10列、中央の1か所だけ石がなく、90個"""
    r=random.Random(12)
    g=ground(30,.10,'soil',260,f=.7,z=.0);HX,HY=1.06,1.06
    if hole:
        me=g.data
        for v in me.vertices:
            d=math.hypot(v.co.x-HX,v.co.y-HY);d+=.05*math.sin(5*math.atan2(v.co.y-HY,v.co.x-HX))
            if d<.62: v.co.z-=1.1/(1+math.exp((d-.42)*26))
    stonepoly(PIT,0,2.7,.16,5,.95,mt='moss',cap=False)
    V=[];F=[];n=len(PIT);RR=[grow(PIT,-o) for o in(.4,3.,9.,22.,60.)]   # 右回りなので負が外
    for j,(R_,z) in enumerate(zip(RR,(2.62,2.75,2.5,.6,-9.))): V+=[(x,y,z) for x,y in R_]
    for j in range(len(RR)-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)[::-1])
    mat('turf',(.060,.070,.028),.95,var=.6,scale=1.1,bump=.8);mesh('rim',V,F,'turf',True)
    tufts(9000,lambda q:(lambda a,d:(d*math.cos(a),d*math.sin(a),2.62))(q.uniform(0,6.283),q.uniform(14.6,20)),r,.24)
    miss={(1,1)}|{(-4,-4),(5,-4),(-4,5),(5,5),(5,4),(4,5),(-3,-4),(5,-3),(-4,4)};L=[]
    for i in range(-4,6):
        for j in range(-4,6):
            if (i,j) in miss: continue
            L.append(((i-.5)*2.12+r.uniform(-.06,.06),(j-.5)*2.12+r.uniform(-.06,.06),.06,r.uniform(.8,1.2),r.uniform(.75,1.1),r.uniform(.34,.46),r.gauss(0,.22)))
    st=redstone('sose',.72,.30);rocks(L,'sose',4,4 if near else 3,.16);dai.L=L
    ins=lambda q:(q.uniform(-11.6,11.6),q.uniform(-11.6,11.6),.0)
    def fz(q):
        x,y,_=ins(q);return x,y,.10*nz.fractal((x*.7+2,y*.7,0),1,2,5)
    fz2=lambda q:next(p for p in iter(lambda:fz(q),None) if math.hypot(p[0]-HX,p[1]-HY)>.75)
    tufts(11000,fz2,r,.13);scatter(15000,fz2,r,s=.036)
    mat('turf',(.060,.070,.028),.95,var=.6,scale=1.1,bump=.8)
    for i in range(trees):
        a=r.uniform(0,6.283);d=r.uniform(17.5,38);x,y=d*math.cos(a),d*math.sin(a)
        if y<-14 and abs(x)<11: continue
        tree(x,y,1.6 if d<24 else .2,r.uniform(9,15),r,i%2)
    if person:
        import bmesh
        mat('coat',(.05,.10,.20),.8);mat('hr2',(.02,.015,.012),.6);b=bmesh.new();bmesh.ops.create_uvsphere(b,u_segments=20,v_segments=12,radius=1);me=D.meshes.new('sp');b.to_mesh(me);b.free()
        for loc,sc,m in(((-2.0,-2.1,1.18),(.25,.17,.36),'coat'),((-2.0,-2.1,1.62),(.10,.115,.13),'hr2'),((-2.28,-2.06,1.12),(.07,.08,.34),'coat'),((-1.72,-2.06,1.12),(.07,.08,.34),'coat'),((-2.1,-2.1,.45),(.09,.10,.48),'black'),((-1.9,-2.05,.45),(.09,.10,.48),'black')): d=me.copy();d.materials.append(M[m]);o=inst(d,loc,sc,(0,0,0));d.polygons.foreach_set('use_smooth',[True]*len(d.polygons))
def build1(k,f,s):
    CL.clear();now_mats();t=f/24
    day=lambda st=1.:world((.30,.44,.66),(.80,.80,.76),st)
    if k=='c01':
        (now_hill(),hill(castle=False,trees=15000))[1];water(sc=.08,st=.12);world((.16,.24,.40),(1.,.50,.30),1.);light('s','SUN',(0,0,0),3.2,(1,.52,.26),.02,target=(60,-34,-14));camera((-250,-1150,16),(20,0,66),62)
    if k=='c02':
        r=random.Random(8);L=[]
        for i in range(-3,46):
            x=-3.4
            while x<3.3: w=r.uniform(.7,1.5);L.append((x+w/2,i*.62+r.uniform(-.05,.05),i*.20-.08+r.uniform(-.02,.02),w*1.03,.74,.34,r.uniform(-.04,.04)));x+=w
        rocks(L,'moss',2,3,.13)
        mesh('u',[(-16,-6,-2.6),(16,-6,-2.6),(16,40,12.0),(-16,40,12.0)],[(0,1,2,3)],'soil')
        for sg in(-1,1):
            Q=[]
            for i in range(60): Q.append((sg*(3.9+r.uniform(-.1,.2)),-1.6+i*.52,i*.168-.1+r.uniform(0,.35),r.uniform(.7,1.1),r.uniform(.6,.95),r.uniform(.7,1.15),r.uniform(0,3)))
            rocks(Q,'moss',5+sg,3,.16)
            V=[];F=[]
            for j in range(26):
                for i in range(12): x=sg*(4.2+i*1.1);y=-2+j*1.6;V.append((x,y,y*.323+.55+i*.22+.35*nz.fractal((x*.4,y*.4,sg),1,2,4)))
            for j in range(25):
                for i in range(11): q=j*12+i;F.append((q,q+1,q+13,q+12) if sg>0 else (q+12,q+13,q+1,q))
            mesh('bk',V,F,'soil',True);tufts(3500,lambda q:(lambda x,y:(sg*x,y,y*.323+.55+(x-4.2)/1.1*.22+.35*nz.fractal((sg*x*.4,y*.4,sg),1,2,4)))(q.uniform(4.2,9),q.uniform(-1,22)),r,.28)
            for i in range(58): x,y=sg*r.uniform(4.9,16)**(1.),r.uniform(-1,42);tree(x,y,y*.323+.6,r.uniform(9,15),r,i%2)
        for i in range(16): x,y=r.uniform(-6,6),r.uniform(33,46);tree(x,y,9.,r.uniform(10,15),r,1)
        scatter(5200,lambda q:(lambda x,y:(x,y,math.floor(y/.62+.5)*.20+.10))(q.uniform(-3.3,3.3),q.uniform(-1,20)),r,s=.045)
        day(1.1);light('s','SUN',(0,0,0),11.,(1,.84,.60),.01,target=(-9,-26,-34));camera(*cam1(k,f))
    if k in('c03','c04','c05a','c05b','c06','c07','c08'):
        dai(person=k=='c04',near=k in('c05a','c05b','c06','c08'),trees=80 if k!='c04' else 60);flush()
        if k=='c03': world((.42,.52,.66),(.92,.88,.80),.85);light('s','SUN',(0,0,0),3.,(1,.80,.55),.03,target=(30,-26,-22));camera((-3.5,-21.5,5.6),(.4,4,.6),27)
        elif k=='c04': day(.9);light('s','SUN',(0,0,0),4.5,(1,.82,.58),.015,target=(16,14,-34));camera((.4,-1.5,31),(.4,.2,0),30)
        elif k=='c05a': world((.30,.42,.62),(.9,.72,.5),.45);light('s','SUN',(0,0,0),7.5,(1,.70,.38),.012,target=(40,14,-17.));camera((-9.6,-7.6,1.0),(1.5,1.5,-.2),30)
        elif k=='c05b': world((.30,.42,.62),(.55,.58,.62),.45);camera((-9.6,-7.6,1.0),(1.5,1.5,-.2),30)
        elif k=='c06': day(.7);light('s','SUN',(0,0,0),5.,(1,.80,.55),.015,target=(34,20,-19));camera(*cam1(k,f))
        elif k=='c07': day(.7);light('s','SUN',(0,0,0),4.5,(1,.80,.55),.02,target=(18,14,-30));camera((.25,-1.5,2.5),(1.06,1.0,-.55),32)
        else:
            x,y,*_=min(dai.L,key=lambda q:math.hypot(q[0]-1.06,q[1]+1.06));day(.32);light('s','SUN',(0,0,0),6.5,(1,.74,.46),.012,target=(20,16,-22));o=camera((x-1.15,y-1.35,.95),(x+.02,y,.20),44);dof(o,1.9,5.)
    if k in('c09','c10','c10n'):
        redstone('redst',1.05,1.);stonepoly([(0,0),(9,0),(9,9),(0,9)],0,4.2,.20,21,.62,face=(0,3),mt='redst',cap=False);ground(24,.05,'soil',200,f=1.4,z=-.02);r=random.Random(5)
        fn=lambda q:(q.uniform(-4,4),q.uniform(-5,-.9),.02);scatter(500,fn,r,s=.03);L=[(q.uniform(-3.4,3.5),q.uniform(-2.6,-1.05),.0,(w:=q.uniform(.03,.16)),w*q.uniform(.6,1),w*.6,q.uniform(0,3)) for q in [r] for _ in range(170)];rocks(L,'redst',9,1,.2)
        if k=='c09':
            mat('hd',(.30,.17,.075),.5,var=.3,scale=30);mat('br',(.10,.075,.045),.9);u=math.sin(t*3.76991);bx,by,bz=-.62+u*.17,-1.20+.03*u,.07;tl=.28*math.cos(t*3.76991)
            V=[];F=[];q=random.Random(2)
            for i in range(1500): a,b=q.uniform(-.055,.055),q.uniform(-.014,.014);w=.0011;z0=bz+q.uniform(-.006,.006);k0=len(V);sx=-tl*.055;V+=[(bx+a*1.12+sx-w,by+b*1.5,z0),(bx+a*1.12+sx+w,by+b*1.5,z0),(bx+a+w+tl*.02,by+b-.012,bz+.085),(bx+a-w+tl*.02,by+b-.012,bz+.085)];F.append((k0,k0+1,k0+2,k0+3))
            mesh('bris',V,F,'br');o=rocks([(0,0,.0,.125,.036,.05,0)],'win',1,3,.02);o.location=(bx+tl*.02,by-.014,bz+.10);o2=rocks([(0,0,.16,.030,.020,.30,0)],'hd',1,3,.02);o2.location=(bx+tl*.02,by-.014,bz+.10);o2.rotation_euler=(.55,tl*.4,0)
            day(.55);light('s','SUN',(0,0,0),4.8,(1,.84,.62),.015,target=(20,26,-24));o=camera((-1.95,-2.75,.82),(-.42,-.8,.46),34);dof(o,2.1,4.)
        elif k=='c10': day(.35);light('s','SUN',(0,0,0),7.,(1,.80,.56),.012,target=(36,14,-16));o=camera((-.2,-2.35,.78),(.62,-.75,.52),44)
        else: world((.02,.03,.05),(.04,.045,.06),1.);light('f','POINT',(.6,-1.6,.25),70,(1,.30,.06),.3);o=camera((-.2,-2.35,.78),(.62,-.75,.52),44)
    if k in('c12','c12n'):
        (now_hill(),hill(castle=False,trees=15000))[1];r=random.Random(2);top=hill.hz(0,0);mesh('wt',[(-9000,-9000,0),(9000,-9000,0),(9000,9000,0),(-9000,9000,0)],[(0,1,2,3)],'water');mesh('sq',[(-13,-12,top+1),(13,-12,top+1),(13,12,top+1),(-13,12,top+1)],[(0,1,2,3)],'soil')
        day(1.);light('s','SUN',(0,0,0),4.2,(1,.84,.62),.02,target=(30,24,-26));camera((0,-60,1500),(0,10,0),60)
    if k in('c14a','c14b'):
        r=random.Random(3);redstone('redst',3.2,1.)
        for m,sg,ps in(('moss',-1,[(-2.6,-6),(-2.6,14),(-9,14),(-9,-6)]),('redst',1,[(2.6,14),(2.6,-6),(9,-6),(9,14)])): stonepoly(ps[::1] if sg>0 else ps[::1],0,3.0,.10,8+sg,.95,mt=m,cap=False)
        rocks([((-1.7+j*1.15)+r.uniform(-.08,.08),-5+i*.78,i*.09-.02,1.2,.84,.3,r.uniform(-.05,.05)) for i in range(24) for j in range(4)],'moss',3,3,.13);mesh('u',[(-9,-9,-.6),(9,-9,-.6),(9,40,4.2),(-9,40,4.2)],[(0,1,2,3)],'soil')
        for i in range(40): x,y=r.choice((-1,1))*r.uniform(1. if i>25 else 4.4,13),r.uniform(16,36) if i>25 else r.uniform(0,14);tree(x,y,2.8 if y<15 else 1.6,r.uniform(8,13),r,i%2)
        for sg in(-1,1): mesh('tp',[(sg*2.8,-6,2.95),(sg*14,-6,3.4),(sg*14,14,3.4),(sg*2.8,14,2.95)],[(0,1,2,3)],'soil');tufts(1800,lambda q:(sg*q.uniform(2.9,6),q.uniform(-4,14),3.),r,.3)
        scatter(2600,lambda q:(lambda y:(q.uniform(-2.2,2.2),y,(y+5)/.78*.09+.13))(q.uniform(-4,13)),r)
        if k=='c14a': day(.75);light('s','SUN',(0,0,0),5.5,(1,.84,.60),.015,target=(8,24,-26))
        else: world((.02,.03,.05),(.04,.045,.06),1.);light('f','POINT',(1.4,6,1.),900,(1,.30,.06),.6);light('f','POINT',(1.7,1,.6),420,(1,.30,.06),.6)
        camera((-.1,-6.8,1.75),(.25,6,1.55),27)
    if k=='c15':
        (now_hill(),hill(castle=False,trees=15000))[1];water(sc=.08,st=.12);day(1.);light('s','SUN',(0,0,0),4.6,(1,.86,.66),.02,target=(40,30,-26));camera((-120,-520,120),(10,0,52),40)
    if k=='c16':
        top=(now_hill(),hill(castle=False,trees=15000))[1];water(sc=.05,st=.10);world((.008,.013,.030),(.030,.040,.066),1.);light('m','SUN',(0,0,0),.22,(.45,.62,1),.02,target=(50,40,-45))
        for x,y in((-9,-14),(9,-14),(0,-4),(0,12)): light('f','POINT',(x,y,top+9),52000,(1,.30,.06),3.)
        camera((-120,-520,120),(10,0,52),40)
def cam1(k,f):
    t=f/24
    if k=='c02': y=-2.2+t*.42;b=abs(math.sin(t*3.0))*.035;return (.12*math.sin(t*1.5),y,y*.323+1.32+b),(0,y+6,y*.323+2.75+b*.6),28
    u=min(1,t/6.2);u=u*u*(3-2*u);return (-8.4+u*7.6,-2.6+u*1.0,1.55),(-4.6+u*5.7,-.4+u*1.5,0),30
shots.build=build1;shots.BORDER['c09']=(.33,.78,0.,.56)
def runcam(k,w,h,spp,a,b,step,out,thr):
    """カメラだけが動くカット。場面は1回だけ作り、視点を変えて続けて描く（毎回作り直すより速い）"""
    import time;s=reset();s.render.threads_mode='FIXED';s.render.threads=thr;M.clear();mats();random.seed(1);t0=time.time();build1(k,0,s);flush();print('場面',time.time()-t0,flush=True);s.view_layers[0].use_pass_z=True;s.render.use_persistent_data=True;i=s.render.image_settings;i.media_type='MULTI_LAYER_IMAGE';i.file_format='OPEN_EXR_MULTILAYER';i.color_depth='16';i.exr_codec=os.environ.get('CODEC','ZIP');s.render.resolution_x=w;s.render.resolution_y=h;c=s.cycles;c.samples=spp;c.use_adaptive_sampling=True;c.adaptive_threshold=.10;c.max_bounces=3;c.caustics_reflective=False;c.caustics_refractive=False;o=s.camera
    for f in range(a,b,step):
        p=f'{out}/{k}_{f:03d}.exr'
        if os.path.exists(p): continue
        l,g,_=cam1(k,f);o.location=l;o.rotation_euler=(Vector(g)-Vector(l)).to_track_quat('-Z','Y').to_euler();s.render.filepath=p;t0=time.time();bpy.ops.render.render(write_still=True);print(k,f,round(time.time()-t0,1),flush=True)
if __name__=='__main__':
    shots.THR=int(os.environ.get('THR','4'));shots.STEP=int(os.environ.get('STEP','1'));shots.OUT=os.environ.get('OUT','o');K,w,h,spp=sys.argv[1],*map(int,sys.argv[2:5]);a,b=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>5 else (0,1)
    for k in K.split(','):
        try: (runcam(k,w,h,spp,a,b,shots.STEP,shots.OUT,shots.THR) if k in('c02','c06') else run(k,w,h,spp,a,b))
        except Exception as e: import traceback;traceback.print_exc()
