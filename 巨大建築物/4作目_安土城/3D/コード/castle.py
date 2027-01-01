"""安土城 天主（復元イメージ）。記録の階構成をもとに自作した形"""
import bpy,math,numpy as np,random
C=bpy.context;D=bpy.data
def gpu(s):
    """環境変数 GPU=OPTIX/CUDA/HIP/ONEAPI のとき、GPUで描く"""
    import os
    if not os.environ.get('GPU'): return
    p=C.preferences.addons['cycles'].preferences if 'cycles' in C.preferences.addons else None
    if p is None: bpy.ops.preferences.addon_enable(module='cycles');p=C.preferences.addons['cycles'].preferences
    p.compute_device_type=os.environ['GPU'];p.get_devices()
    for d in p.devices: d.use=d.type!='CPU'
    s.cycles.device='GPU'
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=C.scene;s.render.engine='CYCLES';s.cycles.device='CPU';gpu(s);s.cycles.use_denoising=True;s.cycles.max_bounces=5
    s.render.threads_mode='AUTO';s.view_settings.view_transform='Raw' if False else 'Standard'
    s.world=D.worlds.new('w');return s
M={}
def mat(n,col,rough=.6,metal=0,bump=None,emit=None,var=.0,scale=3.,coat=0):
    if n in M and M[n].name in D.materials: return M[n]
    m=D.materials.new(n);m.use_nodes=True;t=m.node_tree;b=t.nodes['Principled BSDF'];N=t.nodes.new;L=t.links.new
    b.inputs['Base Color'].default_value=(*col,1);b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat
    if var or bump:
        g=N('ShaderNodeNewGeometry')
        z=N('ShaderNodeTexNoise');z.inputs['Scale'].default_value=scale;z.inputs['Detail'].default_value=8;L(g.outputs['Position'],z.inputs['Vector'])
        if var:
            r=N('ShaderNodeValToRGB');L(z.outputs['Fac'],r.inputs[0]);r.color_ramp.elements[0].position=.3;r.color_ramp.elements[1].position=.7
            r.color_ramp.elements[0].color=(*[c*(1-var) for c in col],1);r.color_ramp.elements[1].color=(*[min(1,c*(1+var)) for c in col],1);L(r.outputs[0],b.inputs['Base Color'])
            q=N('ShaderNodeMapRange');L(z.outputs['Fac'],q.inputs[0]);q.inputs[3].default_value=max(.05,rough-.18);q.inputs[4].default_value=min(1,rough+.18);L(q.outputs[0],b.inputs['Roughness'])
        if bump:
            u=N('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.05;L(z.outputs['Fac'],u.inputs['Height']);L(u.outputs[0],b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value=(*emit[0],1);b.inputs['Emission Strength'].default_value=emit[1]
    M[n]=m;return m
def mats():
    M.clear()
    mat('stone',(.20,.185,.165),.85,bump=.9,var=.45,scale=1.6)
    mat('black',(.012,.011,.012),.28,var=.3,bump=.08,scale=9,coat=.5)
    mat('white',(.62,.59,.53),.8,var=.12,bump=.1,scale=2)
    mat('tile',(.045,.055,.066),.42,var=.35,scale=5,bump=.15)
    mat('gold',(.95,.60,.17),.27,1,var=.14,scale=7,bump=.10)
    mat('red',(.42,.035,.014),.42,var=.18,scale=6)
    mat('wood',(.055,.032,.02),.6,var=.3,scale=8)
    mat('win',(.01,.008,.006),.5,emit=((1,.42,.10),0.))
    mat('ground',(.035,.04,.02),.95,var=.5,scale=.6,bump=.8)
    mat('leaf',(.018,.034,.012),.8,var=.6,scale=1.2)
    mat('water',(.006,.012,.016),.06,bump=None)
def mesh(n,v,f,m,smooth=False):
    e=D.meshes.new(n);e.from_pydata([tuple(map(float,p)) for p in v],[],f);e.update();o=D.objects.new(n,e);C.collection.objects.link(o)
    e.materials.append(M[m]); 
    if smooth: e.polygons.foreach_set('use_smooth',[True]*len(e.polygons))
    return o
BX={}
def box(x,y,z,sx,sy,sz,m,rot=0):
    """中心x,y 下端z。まとめて1つの網にする"""
    c,s=math.cos(rot),math.sin(rot);V=[]
    for dz in(0,sz):
        for a,b in((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5)):
            p,q=a*sx,b*sy;V.append((x+c*p-s*q,y+s*p+c*q,z+dz))
    L=BX.setdefault(m,([],[]));k=len(L[0]);L[0].extend(V);L[1].extend([tuple(k+i for i in f) for f in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))])
def flush():
    for m,(v,f) in BX.items(): mesh('b_'+m,v,f,m)
    BX.clear()
def ringpts(hx,hy,n=4,ch=0):
    return [(-hx,-hy),(hx,-hy),(hx,hy),(-hx,hy)] if n==4 else [(hx*math.cos(math.radians(22.5+45*i-135))/math.cos(math.radians(22.5)),hy*math.sin(math.radians(22.5+45*i-135))/math.cos(math.radians(22.5))) for i in range(8)]
def skirt(outer,inner,z0,z1,lift=.7,cur=.35,pitch=.36,th=.28,m='tile'):
    """軒が反った屋根。outer→inner、z0→z1"""
    n=len(outer);R=12
    for i in range(n):
        a,b=np.array(outer[i]),np.array(outer[(i+1)%n]);c,d=np.array(inner[i]),np.array(inner[(i+1)%n]);l=np.linalg.norm(b-a);K=max(2,int(l/pitch))*6
        V=[];F=[]
        for j in range(R+1):
            v=j/R;h=v**(1+cur)
            for k in range(K+1):
                u=k/K;s=abs(2*u-1);p=(a*(1-u)+b*u)*(1-v)+(c*(1-u)+d*u)*v
                x=(k%6)/6;rib=.085*max(0,math.cos((x-.0)*2*math.pi))**1
                V.append((p[0],p[1],z0+(z1-z0)*h+lift*s**4*(1-v)**2+rib))
        w=K+1
        for j in range(R):
            for k in range(K): q=j*w+k;F.append((q,q+1,q+w+1,q+w))
        mesh('roof',V,F,m,True)
        # 軒の厚みと金の瓦先
        V2=[];F2=[]
        for k in range(0,K+1,3):
            u=k/K;s=abs(2*u-1);p=a*(1-u)+b*u;z=z0+lift*s**4;V2+= [(p[0],p[1],z+.02),(p[0],p[1],z-th)];q=len(V2)
            if k: F2.append((q-4,q-2,q-1,q-3))
        mesh('eave',V2,F2,'wood')
        dr=(b-a)/l;nx=np.array([dr[1],-dr[0]]);ang=math.atan2(dr[1],dr[0])
        for k in range(0,K+1,6):
            u=k/K;s=abs(2*u-1);p=a*(1-u)+b*u+nx*.03;box(p[0],p[1],z0+lift*s**4-.05,.2,.08,.2,'gold',ang)
        # 裏板と垂木
        cc,dd=a*.0+c,d;V3=[];F3=[];Q=24
        for k in range(Q+1):
            u=k/Q;s=abs(2*u-1);p=a*(1-u)+b*u;r=c*(1-u)+d*u;V3+=[(p[0],p[1],z0+lift*s**4-th),(r[0],r[1],z0+.35-th)]
            if k: q=len(V3);F3.append((q-4,q-3,q-1,q-2))
        mesh('soffit',V3,F3,'wood')
        for k in range(int(l/.55)+1):
            u=k*.55/l;s=abs(2*u-1)
            if u>1: break
            p=a*(1-u)+b*u;r=c*(1-u)+d*u;e=p*.97+r*.03;g=(p+r)/2*1;L=np.linalg.norm(g-e);mi=(e+g)/2;box(mi[0],mi[1],z0+lift*s**4*.75-th-.13+.1,.12,L,.14,'wood',math.atan2((g-e)[1],(g-e)[0])-math.pi/2)
        # 隅棟（ひと続きの断面）
        V4=[];F4=[];dg=(c-a)/np.linalg.norm(c-a);nn2=np.array([-dg[1],dg[0]]);sec=((-.20,-.1),(-.20,.26),(-.11,.42),(.11,.42),(.20,.26),(.20,-.1))
        for j in range(25):
            v=j/24*1.02-.02;p=a*(1-v)+c*v;vv=max(0,v);z=z0+(z1-z0)*vv**(1+cur)+lift*(1-vv)**2+(.10 if j==0 else 0)
            for q,h in sec: V4.append((p[0]+nn2[0]*q,p[1]+nn2[1]*q,z+h))
        for j in range(24):
            for q in range(5): e=j*6+q;F4.append((e,e+6,e+7,e+1))
        F4.append(tuple(range(6)));mesh('sumi',V4,F4,'tile')
def gable(hx,hy,z0,z1,over=1.0,axis='x',lift=.5,pitch=.36,deco=True,face='black'):
    """切妻の上半分。棟はaxis方向"""
    T=(lambda x,y:(x,y)) if axis=='x' else (lambda x,y:(-y,x))
    R=14;K=int(2*(hx+over)/pitch)*6
    f=lambda v:z0+(z1-z0)*(v**1.32)
    for sg in(-1,1):
        V=[];F=[]
        for j in range(R+1):
            v=j/R
            for k in range(K+1):
                x=-(hx+over)+2*(hx+over)*k/K;s=abs(x)/(hx+over);y=sg*hy*(1-v);p=T(x,y);V.append((p[0],p[1],f(v)+lift*s**6*.6+.085*max(0,math.cos((k%6)/6*2*math.pi))))
        w=K+1
        for j in range(R):
            for k in range(K): q=j*w+k;F.append((q,q+1,q+w+1,q+w) if sg<0 else (q+w,q+w+1,q+1,q))
        mesh('gr',V,F,'tile',True)
    for e in(-1,1):   # 妻壁と破風板
        x=e*(hx+.0);V=[];n=R
        pts=[(-hy*(1-j/n)*.93,f(j/n)-.25) for j in range(n+1)];pts+= [(-a,b) for a,b in pts[::-1][1:]]
        V=[(*T(x,a),b) for a,b in pts];mesh('gf',V,[tuple(range(len(V)))],face)
        for sg in(-1,1):
            for j in range(n):
                a,b=j/n,(j+1)/n;xx=e*(hx+over+.02);y0,y1=sg*hy*(1-a),sg*hy*(1-b);za,zb=f(a)+lift*.6,f(b)+lift*.6
                for off,dp,mm in((.10,.55,'black'),(.14,.12,'gold')):
                    xa=e*(hx+over+off-.08);V=[(*T(xa,y0),za+.05),(*T(xa,y1),zb+.05),(*T(xa,y1),zb-dp),(*T(xa,y0),za-dp)];mesh('hafu',V,[(0,1,2,3)],mm)
        if deco:
            p=T(e*(hx+over+.12),0);box(p[0],p[1],z1-1.5*(z1-z0)/4-.2,*((.12,.7) if axis=='x' else (.7,.12)),1.1*(z1-z0)/4+.1,'gold')
            for i in range(-5,6):
                y=i*hy*.14;zt=f(1-abs(y)/hy)-.7
                if zt>z0+.2: p=T(e*(hx+.06),y);box(p[0],p[1],z0+.05,*((.1,.12) if axis=='x' else (.12,.1)),zt-z0-.05,'gold' if i==0 else 'wood')
    L=2*(hx+over);sx,sy=(L,.55) if axis=='x' else (.55,L);box(0,0,z1-.1,sx,sy,.65,'tile');
    for i in range(int(L/.7)):
        q=T(-L/2+.35+i*.7,0);box(q[0],q[1],z1+.5,*( (.3,.62) if axis=='x' else (.62,.3)),.12,'gold')
def shachi(x,y,z,s,d):
    V=[];F=[];n=12
    for i in range(n+1):
        t=i/n;cx=d*(-.15+.95*math.sin(t*2.2)*.6)*s*-1;cz=(t*1.7)*s;r=(.32*(1-t)**.7+.05)*s
        for a in range(8): q=a/8*2*math.pi;V.append((x+cx+r*math.cos(q)*1.2,y+r*math.sin(q)*.8,z+cz))
    for i in range(n):
        for a in range(8): F.append((i*8+a,i*8+(a+1)%8,(i+1)*8+(a+1)%8,(i+1)*8+a))
    mesh('sh',V,F,'gold',True)
    tx=x+d*(-.15+.95*math.sin(2.2)*.6)*s*-1
    for q in(-.5,0,.5): mesh('tail',[(tx,y-.05,z+1.6*s),(tx,y+.05,z+1.6*s),(tx+q*s,y,z+2.4*s)],[(0,1,2)],'gold')
def walls(poly,z0,z1,style,win=1.9,sill=.35,hw=.45):
    n=len(poly);h=z1-z0
    for i in range(n):
        a,b=np.array(poly[i]),np.array(poly[(i+1)%n]);l=np.linalg.norm(b-a);d=(b-a)/l;nn=np.array([d[1],-d[0]]);an=math.atan2(d[1],d[0]);
        def put(u,off,z,w,t,hh,m): p=a+d*u+nn*off;box(p[0],p[1],z,w,t,hh,m,an)
        body={'black':'black','red':'red','gold':'gold'}[style];put(l/2,-.3,z0,l,.6,h,body if style!='black' else 'white')
        if style=='black':
            put(l/2,.04,z0,l,.12,h*.62,'black')
            for k in range(int(l/.5)+1): put(min(l,k*.5),.11,z0,.07,.06,h*.62,'black')
            put(l/2,.13,z0+h*.62,l,.12,.14,'black')
        P={'black':2.1,'red':1.5,'gold':1.6}[style];k=max(1,round(l/P));
        for j in range(k+1): put(j*l/k,.06,z0,.26,.26,h,{'black':'wood','red':'red','gold':'black'}[style])
        for j in range(k):
            u=(j+.5)*l/k
            if style=='black' and j%2 and k>4: continue
            w=l/k*.62;zs=z0+h*sill;hh=h*hw;put(u,.10,zs,w,.10,hh,'win')
            for q in range(6): put(u-w/2+w*(q+.5)/6,.18,zs,w*.055,.07,hh,'black' if style!='gold' else 'gold')
            for zz in(zs-.08,zs+hh): put(u,.17,zz,w+.2,.14,.09,'gold' if style!='black' else 'black')
        put(l/2,.12,z1-.3,l+.2,.2,.3,'gold' if style!='black' else 'wood')
def rail(poly,z,m='red',h=.95):
    n=len(poly);c=[(x,y) for x,y in poly]
    for i in range(n):
        a,b=np.array(c[i]),np.array(c[(i+1)%n]);l=np.linalg.norm(b-a);d=(b-a)/l;an=math.atan2(d[1],d[0]);m0=(a+b)/2
        for zz,t in((.25,.08),(.58,.08),(h-.1,.13)): box(m0[0],m0[1],z+zz,l+.5,t,t,m,an)
        k=max(2,round(l/1.1))
        for j in range(k): p=a+(b-a)*j/k;box(p[0],p[1],z,.13,.13,h+(.12 if j else .3),m,an); 
        box(a[0],a[1],z+h+.3,.2,.2,.24,'gold',an)
def slab(poly,z,t,m='wood'):
    n=len(poly);V=[(*p,z) for p in poly]+[(*p,z-t) for p in poly];mesh('sl',V,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],m)
def stones(hx,hy,z0,z1,fl=.38,seed=1,size=1.25):
    """野面積みの石垣。石を1つずつ置く"""
    r=random.Random(seed);H=z1-z0;V=[];F=[]
    core=[];
    off=lambda z:(1-(z-z0)/H)**1.25*H*fl
    for z in(z0-.5,z1): o=off(max(z,z0))-.45;core+= [(s*(hx+o),t*(hy+o),z) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]
    mesh('core',core,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'wood')
    ico=[];import bmesh
    b=bmesh.new();bmesh.ops.create_cube(b,size=1);bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=2,use_grid_fill=True);b.verts.ensure_lookup_table();
    cv=[v.co.copy() for v in b.verts];cf=[tuple(v.index for v in f.verts) for f in b.faces];b.free()
    for side in range(4):
        W=hx if side%2==0 else hy;z=z0-.3
        while z<z1-.1:
            h=min(size*r.uniform(.55,1.0),z1-z+.02);o=off(max(z0,z+h/2));L=2*(W+o);u=-L/2
            while u<L/2:
                w=size*r.uniform(.8,1.9);w=min(w,L/2-u+.3);cx=u+w/2;dep=(hy if side%2==0 else hx)+o;jx=[r.uniform(-.13,.13) for _ in range(27*3)]
                k=len(V);pu=r.uniform(-.08,.14)
                for i,c in enumerate(cv):
                    q=c.normalized()*.5 if c.length else c;p=c*.62+q*.42;s=1+.35*jx[i%70]
                    x=cx+p.x*w*1.04*s;y=-(dep+pu)+p.y*1.1*s;zz=z+h/2+p.z*h*1.06*s
                    X,Y=[(x,y),(-y,x),(-x,-y),(y,-x)][side];V.append((X,Y,zz))
                F.extend([tuple(k+i for i in f) for f in cf]);u+=w
            z+=h*.97
    mesh('stones',V,F,'stone',True)
KI=[(-17.4,-8.2),(-11.2,-14.6),(8.6,-15.1),(17.6,-9.4),(18.0,6.4),(11.4,14.9),(-8.8,14.2),(-17.0,7.4)]   # 1階。記録の約36×31mに収まる不等辺の八角形
def grow(P,o):
    """多角形を外へoだけ広げる"""
    n=len(P);R=[]
    for i in range(n):
        p,a,b=np.array(P[i],float),np.array(P[i-1],float),np.array(P[(i+1)%n],float);u=(p-a)/np.linalg.norm(p-a);v=(b-p)/np.linalg.norm(b-p);n1=np.array([u[1],-u[0]]);n2=np.array([v[1],-v[0]]);m=(n1+n2);m/=np.linalg.norm(m);R.append(tuple(p+m*o/max(.35,m@n1)))
    return R
def stonepoly(P,z0,z1,fl=.34,seed=1,size=1.25,face=None,mt="stone",cap=True):
    """多角形の野面積み。石を1つずつ置く。角には長い石を交互に入れる"""
    import bmesh
    r=random.Random(seed);H=z1-z0;n=len(P);V=[];F=[];off=lambda z:(1-min(1,max(0,(z-z0)/H)))**1.25*H*fl
    lo,hi=grow(P,off(z0)-.5),grow(P,-.5);core=[(*p,z0-.5) for p in lo]+[(*p,z1) for p in hi];mesh('core',core,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+([tuple(range(n,2*n))] if cap else []),"wood")
    b=bmesh.new();bmesh.ops.create_cube(b,size=1);bmesh.ops.subdivide_edges(b,edges=b.edges[:],cuts=2,use_grid_fill=True);b.verts.ensure_lookup_table();cv=[v.co.copy() for v in b.verts];cf=[tuple(v.index for v in f.verts) for f in b.faces];b.free()
    for i in range(n):
        if face and i not in face: continue
        z=z0-.3;row=0
        while z<z1-.08:
            h=min(size*r.uniform(.55,1.),z1-z+.02);G=grow(P,off(z+h/2));a,c=np.array(G[i]),np.array(G[(i+1)%n]);L=np.linalg.norm(c-a);d=(c-a)/L;nn=np.array([d[1],-d[0]]);u=0.;first=True
            while u<L-.05:
                w=size*r.uniform(.8,1.9);w=size*(2.1 if (row+i)%2 else 1.1) if first else w;w=L-u if L-u-w<.55 else w;first=False;jx=[r.uniform(-.13,.13) for _ in range(70)];k=len(V);pu=r.uniform(-.08,.14);m=a+d*(u+w/2)
                for j,q0 in enumerate(cv):
                    q=q0.normalized()*.5 if q0.length else q0;p=q0*.62+q*.42;sc=1+.35*jx[j%70];x=p.x*w*1.04*sc;y=pu-.0-p.y*1.1*sc;V.append((m[0]+d[0]*x+nn[0]*y,m[1]+d[1]*x+nn[1]*y,z+h/2+p.z*h*1.06*sc))
                F.extend([tuple(k+e for e in f) for f in cf]);u+=w
            z+=h*.97;row+=1
    mesh('stones',V,F,mt,True)
ZS=22.   # 石垣の高さ。記録の約22m（下の段の石垣と天主台を合わせた高さとして作る）
def tenshu(z=ZS,base=True):
    P=ringpts
    if base:
        lowp=grow(KI,9.5);lowp=[(x*1.06-1.5,y*1.02-1) for x,y in lowp];stonepoly(lowp,z-22,z-11.5,.30,3,1.5);slab(grow(lowp,-.2),z-11.45,.4,'ground');stonepoly(grow(KI,.7),z-11.5,z,.32,1)
    slab(grow(KI,.4),z+.02,.3,'wood');walls(KI,z,z+5,'black')
    rc=[(max(-14.6,min(14.6,x*.95)),max(-11.6,min(11.6,y*.95))) for x,y in KI];rc[0]=(-14.6,-8.4);rc[1]=(-12.4,-11.6);rc[2]=(12.4,-11.6);rc[3]=(14.6,-8.8);rc[4]=(14.6,8.8);rc[5]=(12.4,11.6);rc[6]=(-12.4,11.6);rc[7]=(-14.6,8.8)
    skirt(grow(KI,2.4),rc,z+4.9,z+7.3,lift=.8)
    walls(P(14.3,11.3),z+7,z+11,'black')
    skirt(P(16.6,13.6),P(10.8,8.6),z+10.9,z+13.4,lift=.85)
    walls(P(10.6,8.4),z+13.2,z+16.4,'black')
    skirt(P(13.0,10.8),P(6.7,7.0),z+16.3,z+18.3,lift=.8)
    gable(7.0,7.6,z+17.9,z+22.6,over=1.3,axis='y')        # 大入母屋。妻は正面
    o=P(4.9,4.9,8);slab(P(6.1,6.1,8),z+21.6,.3,'red');box(0,0,z+18,9,9,3.6,'black')
    rail(P(5.95,5.95,8),z+21.6);walls(P(4.4,4.4,8),z+21.6,z+24.9,'red',sill=.2,hw=.55)
    skirt(P(6.7,6.7,8),P(3.0,3.0,8),z+24.8,z+26.7,lift=.45)
    slab(P(4.5,4.5),z+26.9,.3,'red');box(0,0,z+25.5,6.8,6.8,1.3,'black');rail(P(4.35,4.35),z+26.9)
    walls(P(3.2,3.2),z+26.9,z+30.1,'gold',sill=.2,hw=.55)
    skirt(P(5.3,5.3),P(3.0,2.7),z+30,z+31.4,lift=.6)
    gable(2.5,2.9,z+31.2,z+33.1,over=.6,axis='x',face='gold')
    for d in(-1,1): shachi(d*2.7,0,z+33.6,.75,d)
    for x in(-1,1):
        for y in(-1,1): box(x*5.15,y*5.15,z+29.6,.22,.22,.55,'gold')
    flush()
def light(n,kind,loc,power,col,size=1.,rot=None,target=None):
    l=D.lights.new(n,kind);l.energy=power;l.color=col
    if kind=='SUN': l.angle=size
    elif kind=='AREA': l.size=size
    else: l.shadow_soft_size=size
    o=D.objects.new(n,l);o.location=loc;C.collection.objects.link(o)
    if target: from mathutils import Vector;o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def camera(loc,tgt,lens,roll=0):
    from mathutils import Vector
    c=D.cameras.new('c');c.lens=lens;c.clip_end=20000;o=D.objects.new('c',c);C.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler();C.scene.camera=o;return o
def world(top,hor,st=1.):
    w=C.scene.world;w.use_nodes=True;t=w.node_tree;t.nodes.clear();N=t.nodes.new;L=t.links.new
    g=N('ShaderNodeTexCoord');s=N('ShaderNodeSeparateXYZ');r=N('ShaderNodeValToRGB');b=N('ShaderNodeBackground');o=N('ShaderNodeOutputWorld')
    L(g.outputs['Generated'],s.inputs[0]);L(s.outputs[2],r.inputs[0]);L(r.outputs[0],b.inputs[0]);L(b.outputs[0],o.inputs[0]);b.inputs[1].default_value=st
    r.color_ramp.elements[0].color=(*hor,1);r.color_ramp.elements[1].color=(*top,1);r.color_ramp.elements[1].position=.45
def shoot(path,w=1280,h=720,spp=48,exr=True):
    s=C.scene;s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.cycles.samples=spp;s.cycles.use_adaptive_sampling=True
    im=s.render.image_settings
    if exr: im.file_format='OPEN_EXR';im.color_mode='RGBA';im.color_depth='16'
    else: im.file_format='PNG'
    s.render.filepath=path;bpy.ops.render.render(write_still=True)
