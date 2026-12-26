import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
random.seed(3);np.random.seed(3);S=reset();C=coll('球体');R=250.;CZ=-262.
def ico(F):
    p=(1+5**.5)/2;v=np.array([(-1,p,0),(1,p,0),(-1,-p,0),(1,-p,0),(0,-1,p),(0,1,p),(0,-1,-p),(0,1,-p),(p,0,-1),(p,0,1),(-p,0,-1),(-p,0,1)],float);v/=np.linalg.norm(v[0])
    T=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    P={};L=[];Q=[]
    def ad(x):
        x=x/np.linalg.norm(x);k=tuple(np.round(x,5)+0.)
        if k not in P:P[k]=len(L);L.append(x)
        return P[k]
    for a,b,c in T:
        g={(i,j):ad(v[a]*(F-i-j)+v[b]*i+v[c]*j) for i in range(F+1) for j in range(F+1-i)}
        for i in range(F):
            for j in range(F-i):
                Q.append((g[i,j],g[i+1,j],g[i,j+1]))
                if i+j<F-1:Q.append((g[i+1,j],g[i+1,j+1],g[i,j+1]))
    return np.array(L),Q
c0=np.array([0,0,CZ])
frame=material('骨組み',(.78,.82,.84),.4,.1,noise=.2,emit=lambda g:((.35,.75,1.),.10*g.attr('rnd')))
fine=material('細い桟',(.55,.62,.66),.4,.1,noise=0,emit=lambda g:((.35,.75,1.),.03))
L6,Q6=ico(6)                                      # 一辺およそ50mの三角形
def edges(Q):return {tuple(sorted(e)) for q in Q for e in zip(q,q[1:]+q[:1])}
A=Soup()
for a,b in edges(Q6):A.rod(c0+L6[a]*R,c0+L6[b]*R,1.7,6)
for p in L6:
    u=p*R+c0;A.rod(u-p*2.2,u+p*2.6,3.6,10)
A.obj('外の骨組み',frame,C)
B=Soup()
L24,Q24=ico(24)
for a,b in edges(Q24):B.rod(c0+L24[a]*(R-.5),c0+L24[b]*(R-.5),.28,3)
B.obj('細い桟',fine,C)
# ガラス: 板ごとに少し違う反射。向こうが透ける
m=bpy.data.materials.new('ガラス');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();g=G(nt);o=g.n('ShaderNodeOutputMaterial');t=g.n('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.90,.97,.98,1)
lw=g.n('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;f=V(g,lw.outputs['Facing'])**2.6
nz=g.sep(g.geo('Normal'))[2];z=g.sep(g.geo('Position'))[2];up=nz.abs()*.5+.5;k=(z/200.).exp()
st=f*(.35+g.attr('rnd')*.9)*up;_,cz,d=inscatter(g);hv=(Vector(SUN)+Vector((.6,.5,.25)).normalized()).normalized();sp=g.vm('DOT_PRODUCT',g.geo('Normal'),tuple(hv)).abs()**14;st=st+sp*.45*g.attr('rnd');a=(st*.85+.05+g.attr('rnd')*.035)*(d/-VIS).exp()
nt.links.new(g.mixs(a,t.outputs[0],g.emis((.30,.72,.95),k*1.25+.03)),o.inputs[0]);m.surface_render_method='BLENDED';m.use_transparency_overlap=True
rn=np.random.rand(len(Q24));mesh('ガラス',c0+L24*(R-.8),Q24,m,C,attrs={'rnd':rn})
# 中の街
def win(cell=3.6,h=4.4,on=.55,warm=1.):              # 部屋ごとに明るさの違う窓
    def e(g):
        P=g.sep(g.geo('Position'));N=g.geo('Normal');n=g.sep(N);u=(P[0]*n[1]*-1.+P[1]*n[0]);iu=(u/cell).floor();iz=(P[2]/h).floor();r=g.rand(g.xyz(iu,iz,g.attr('rnd')*37.))
        w=(u/cell).mod(1.);v=(P[2]/h).mod(1.);mk=w.gt(.14)*w.lt(.86)*v.gt(.24)*v.lt(.82)*n[2].abs().lt(.5)*r.lt(on);r2=g.rand(g.xyz(iz,iu,4.))**1.6
        return g.mixc(r2,(1.,.50,.20),(1.,.80,.55)),mk*(r2*7.+1.6)*warm
    return e
wall=material('建物',(.30,.31,.32),.6,0,win(),.2,deep=.35);wall2=material('塔',(.36,.38,.40),.5,.1,win(4.2,5.6,.72,1.25),.15,deep=.35);slab=material('床',(.34,.35,.34),.6,0,lambda g:((1.,.72,.42),.10),.2,deep=.35)
green=material('緑',(.07,.22,.05),.9,0,lambda g:((.10,.30,.06),.10),.6,.12,deep=.35);lamp=material('灯',(1,1,1),.5,0,lambda g:((1.,.74,.42),9.),0);cool=material('白い灯',(1,1,1),.5,0,lambda g:((.62,.88,1.),6.),0)
W=Soup();T=Soup();D=Soup();N_=Soup();K=Soup();H=Soup()
def cyl(s,r,z0,z1,n=48,x=0,y=0,r2=None):
    t=np.arange(n)*2*pi/n;r2=r if r2 is None else r2;s.add(np.vstack([np.c_[x+r*np.cos(t),y+r*np.sin(t),np.full(n,z0)],np.c_[x+r2*np.cos(t),y+r2*np.sin(t),np.full(n,z1)]]),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],0.)
top,bot=CZ+215,CZ-225                                # 中央の塔: 三つ葉の平面、75階
for z in np.arange(bot,top,5.6):
    u=(z-bot)/(top-bot);q=1-.35*abs(u-.45)**1.5*2
    cyl(T,23*q,z,z+5.0,36)
    for k in range(3):
        a=2*pi*k/3+.5;e=26*q;cyl(T,17*q,z,z+5.0,28,e*math.cos(a),e*math.sin(a))
        t=np.arange(28)*2*pi/28
    for k in range(3):
        a=2*pi*k/3+.5;e=26*q;n=28;t=np.arange(n)*2*pi/n;x,y=e*math.cos(a),e*math.sin(a);rr=19*q;D.add(np.vstack([np.c_[x+rr*np.cos(t),y+rr*np.sin(t),np.full(n,z+zz)] for zz in(4.9,5.6)]),[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n)),tuple(range(n))[::-1]])
for z,r0,r1 in((CZ-95,46,196),(CZ-20,150,214),(CZ+62,130,192),(CZ+130,60,128)):   # 段々の広場
    D.disc(z-4,r0,r1,4,144);D.disc(z,r1-1.2,r1,3,144);N_.disc(z+.1,r0+2,r1-4,.5,144) if r1-r0>70 else None
    n=int(2*pi*r1/9)
    for i in range(n):a=2*pi*i/n;K.box((r1*math.cos(a)*.996,r1*math.sin(a)*.996,z-3.2),(1.1,2.8,.8),a)
    n=int((r1**2-r0**2)*pi/420);
    for i in range(n):
        a=random.uniform(0,2*pi);r=math.sqrt(random.uniform((r0+12)**2,(r1-12)**2));lim=math.sqrt(max(0,232**2-r*r))+CZ;h=min(random.choice((6,9,13,18,27))*random.uniform(.8,1.3)*(1.35 if z<CZ-50 else .8),lim-z-6)
        if h<4 or random.random()<.22:continue
        w,d_=random.uniform(9,17),random.uniform(9,17);W.box((r*math.cos(a),r*math.sin(a),z+h/2),(w,d_,h),a);D.box((r*math.cos(a),r*math.sin(a),z+h+.4),(w+1,d_+1,.8),a)
    for i in range(int(n*2.2)):
        a=random.uniform(0,2*pi);r=random.uniform(r0+4,r1-5);h=random.uniform(3,7);x,y=r*math.cos(a),r*math.sin(a);n2=6;t=np.arange(n2)*pi/3
        N_.add(np.vstack([np.c_[x+h*.45*np.cos(t),y+h*.45*np.sin(t),np.full(n2,z+h*.35)],[[x,y,z+h*1.3]],[[x,y,z]]]),[(j,(j+1)%n2,n2) for j in range(n2)]+[((j+1)%n2,j,n2+1) for j in range(n2)])
    for i in range(int(n*.8)):a=random.uniform(0,2*pi);r=random.uniform(r0+4,r1-4);H.box((r*math.cos(a),r*math.sin(a),z+4),(.9,.9,.9),a)
for z in(CZ-95,CZ-20,CZ+62,CZ+130):                  # 塔と外殻を結ぶ橋
    for k in range(6):
        a=pi/3*k+.5;r=math.sqrt(237**2-(z-CZ)**2);D.rod((30*math.cos(a),30*math.sin(a),z-7),(r*math.cos(a),r*math.sin(a),z-7),2.4,8);
        for j in np.arange(42,r,9):K.box((j*math.cos(a),j*math.sin(a),z-9.6),(2.4,.8,.5),a)
for k in range(12):
    a=pi/6*k
    D.rod((205*math.cos(a),205*math.sin(a),CZ-99),(60*math.cos(a),60*math.sin(a),CZ-205),1.8,8)
W.obj('街',wall,C);T.obj('塔',wall2,C);D.obj('床と橋',slab,C);N_.obj('木々',green,C);K.obj('縁の灯',cool,C);H.obj('街灯',lamp,C)
for z,e in((CZ-60,1.5e5),(CZ+5,1.2e5),(CZ+90,1.0e5)):
    for k in range(3):a=2*pi*k/3+1.5;light(C,(105*math.cos(a),105*math.sin(a),z),e,(1.,.72,.45),12,330)
# 下端の受け口(らせんへつながる)と、大きさの目印になる潜水艇
J=Soup();
for z,r in((CZ-R-2,60),(CZ-R+9,78),(CZ-R-14,48)):J.disc(z-3,r-7,r,6,72)
for k in range(12):a=pi/6*k;J.rod((55*math.cos(a),55*math.sin(a),CZ-R-14),(92*math.cos(a),92*math.sin(a),CZ-R+18),2.2,8)
J.obj('受け口',frame,C)
hull=material('潜水艇',(.85,.72,.22),.4,.1,noise=.1,emit=lambda g:((1,.8,.4),.10))
SB=coll('潜水艇')
for i,(x,y,z,a) in enumerate(((215,235,-205,2.2),(150,300,-300,1.6),(300,120,-150,2.7),(260,200,-330,.4))):
    s=Soup();n=14;t=np.arange(n)*2*pi/n;pf=[(-9,.2),(-7.5,1.5),(-4,2.3),(3,2.4),(6.5,1.9),(8.2,.3)];vv=np.vstack([np.c_[np.full(n,p),q*np.cos(t),q*np.sin(t)] for p,q in pf]);ca,sa=math.cos(a),math.sin(a);Rm=np.array([[ca,sa,0],[-sa,ca,0],[0,0,1]])
    s.add(vv@Rm,[(j*n+i_,j*n+(i_+1)%n,(j+1)*n+(i_+1)%n,(j+1)*n+i_) for j in range(5) for i_ in range(n)]);s.box((0,0,2.8),(4,1.6,1.8),a);s.box((-7.5*ca,-7.5*sa,1.6),(2,.4,3),a);o=s.obj(f'艇{i}',hull,SB,True);o.location=(x,y,z)
    q=Soup();q.box((8.4*ca,8.4*sa,-.4),(.5,1.6,.7),a);q.box((1*ca,1*sa,1.3),(6,4.9,.5),a);l=q.obj(f'艇{i}灯',lamp,SB);l.parent=o
print('POLY',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'));save('球体')
