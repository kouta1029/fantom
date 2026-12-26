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
def dirt(g):                              # さび、水あか、海藻。下向きの面と継ぎ目ほど濃い
    P=g.geo('Position');a=g.noise(P,.045,8,.68).ss(.44,.62);b=g.noise(P,.35,7,.70).ss(.42,.66);p=g.sep(P);st=g.noise(g.xyz(p[0]*.9,p[1]*.9,p[2]*.05),.8,4,.6).ss(.50,.72)
    c=g.mixc(b*.85,(.42,.46,.47),(.13,.12,.09));c=g.mixc(a*.80,c,(.055,.085,.035));return g.mixc(st*.55,c,(.20,.095,.045))
frame=material('骨組み',fn=dirt,rough=.62,metal=0,noise=.45,nsc=1.1)
fine=material('細い桟',fn=dirt,rough=.6,noise=0)
L6,Q6=ico(6)                                      # 一辺およそ50mの三角形
def edges(Q):return {tuple(sorted(e)) for q in Q for e in zip(q,q[1:]+q[:1])}
A=Soup()
for a,b in edges(Q6):A.rod(c0+L6[a]*R,c0+L6[b]*R,1.7,6)
for p in L6:
    u=p*R+c0;A.rod(u-p*2.2,u+p*2.6,3.6,10)
A.obj('外の骨組み',frame,C)
ft=Soup()
for a,b in edges(Q6):
    p0,p1=c0+L6[a]*R,c0+L6[b]*R;d=(p1-p0)/np.linalg.norm(p1-p0);n_=(p0+p1)/2-c0;n_/=np.linalg.norm(n_);sd=np.cross(d,n_);Ln=np.linalg.norm(p1-p0)
    for q in np.linspace(.10,.90,7):p=p0+(p1-p0)*(q+random.uniform(-.012,.012));w=random.uniform(1.86,2.02);ft.rod(p-d*.30,p+d*.30,w,8)          # 継ぎ目の輪
    for q in(.10,.90):p=p0+(p1-p0)*q;ft.rod(p-d*1.4,p+d*1.4,2.15,8)
    o_=n_*2.6+sd*.9;ft.rod(p0+d*5+o_,p1-d*5+o_,.10,4);o2=n_*3.2+sd*.9;ft.rod(p0+d*5+o2,p1-d*5+o2,.06,4)                                         # 手すり
    for j in np.arange(5,Ln-5,3.2):ft.rod(p0+d*j+n_*1.5+sd*.9,p0+d*j+o2,.055,3)
    o3=n_*1.2-sd*1.6;ft.rod(p0+d*3+o3,p1-d*3+o3,.24,5)                                                                                          # 配管
    for _ in range(3):ft.box(p0+d*random.uniform(6,Ln-6)+n_*2.0-sd*random.uniform(-.6,.8),(random.uniform(.6,1.8),random.uniform(.6,1.4),random.uniform(.6,1.3)),random.random()*3)
ft.obj('骨組みの部品',frame,C)
wd=Soup()                                 # 垂れ下がる海藻
for a,b in edges(Q6):
    for _ in range(7):
        q=random.random();p=L6[a]*(1-q)+L6[b]*q;p=c0+p/np.linalg.norm(p)*(R*np.linalg.norm(p)+.5);h=random.uniform(1.5,8);d=np.array([random.uniform(-.8,.8),random.uniform(-.8,.8),0]);wd.rod(p,p+d*.6-np.array([0,0,h*.55]),.22,4);wd.rod(p+d*.6-np.array([0,0,h*.55]),p+d*1.6-np.array([0,0,h]),.13,3)
    for _ in range(3):q=random.random();p=L6[a]*(1-q)+L6[b]*q;p=c0+p/np.linalg.norm(p)*(R*np.linalg.norm(p)+1.2);s_=random.uniform(.7,1.7);wd.box(p,(s_,s_*1.2,s_),random.random()*3)
wd.obj('海藻',material('海藻',(.060,.075,.030),.95,0,noise=.5,nsc=.8),C)
B=Soup()
L24,Q24=ico(24)
for a,b in edges(Q24):B.rod(c0+L24[a]*(R-.5),c0+L24[b]*(R-.5),.28,3)
B.obj('細い桟',fine,C)
# ガラス: 板ごとに少し違う反射。向こうが透ける
m=bpy.data.materials.new('ガラス');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();g=G(nt);o=g.n('ShaderNodeOutputMaterial');t=g.n('ShaderNodeBsdfTransparent');t.inputs[0].default_value=(.90,.97,.98,1)
lw=g.n('ShaderNodeLayerWeight');lw.inputs[0].default_value=.5;f=V(g,lw.outputs['Facing'])**2.6
nz=g.sep(g.geo('Normal'))[2];z=g.sep(g.geo('Position'))[2];up=nz.abs()*.5+.5;k=(z/200.).exp()
st=f*(.35+g.attr('rnd')*.9)*up;_,cz,d=inscatter(g);hv=(Vector(SUN)+Vector((.6,.5,.25)).normalized()).normalized();sp=g.vm('DOT_PRODUCT',g.geo('Normal'),tuple(hv)).abs()**14;st=st+sp*.45*g.attr('rnd');fil=g.noise(g.geo('Position'),.06,7,.7).ss(.45,.72);a=(st*.60+.03+fil*.16+g.attr('rnd')*.03)*(d/-VIS).exp()
nt.links.new(g.mixs(a,t.outputs[0],g.emis((.30,.72,.95),k*.75+.02)),o.inputs[0]);m.surface_render_method='BLENDED';m.use_transparency_overlap=True
rn=np.random.rand(len(Q24));mesh('ガラス',c0+L24*(R-.8),Q24,m,C,attrs={'rnd':rn})
# 中の街
def win(cell=2.3,h=3.4,on=.46,warm=1.):              # 部屋ごとに明るさの違う窓
    def e(g):
        P=g.sep(g.geo('Position'));N=g.geo('Normal');n=g.sep(N);u=(P[0]*n[1]*-1.+P[1]*n[0]);iu=(u/cell).floor();iz=(P[2]/h).floor();r=g.rand(g.xyz(iu,iz,g.attr('rnd')*37.))
        w=(u/cell).mod(1.);v=(P[2]/h).mod(1.);mk=w.gt(.14)*w.lt(.86)*v.gt(.24)*v.lt(.82)*n[2].abs().lt(.5)*r.lt(on)*(1.-(w-.42).abs().lt(.10)*v.lt(.66)*g.rand(g.xyz(iu,iz,31.)).lt(.22)*.93);r2=g.rand(g.xyz(iz,iu,4.))**2.6;bl=g.noise(g.xyz(P[0],P[1],P[2]*1.4),.021,3,.6).ss(.34,.62)*.92+.08;flr=g.rand(g.xyz(iz,g.attr('rnd')*91.,8.)).gt(.24)
        return g.mixc(g.rand(g.xyz(iu,iz,9.)).gt(.90),g.mixc(r2,(1.,.42,.13),(1.,.74,.44)),(.55,.82,1.)),mk*(r2*13.+1.1)*bl*(flr*.85+.15)*warm*1.5+n[2].abs().lt(.5)*(bl*.085+.016)
    return e
wall=material('建物',(.30,.31,.32),.6,0,win(),.2,deep=.35);wall2=material('塔',(.36,.38,.40),.5,.1,win(2.6,5.6,.62,1.15),.15,deep=.35);slab=material('床',(.20,.21,.21),.8,0,lambda g:((1.,.62,.30),g.noise(g.geo('Position'),.045,3,.6).ss(.52,.75)*.30+.012),.5,deep=.35)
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
    n=int((r1**2-r0**2)*pi/270);
    for i in range(n):
        a=random.uniform(0,2*pi);r=math.sqrt(random.uniform((r0+12)**2,(r1-12)**2));lim=math.sqrt(max(0,232**2-r*r))+CZ;h=min(random.choice((5,7,9,12,16,24,34))*random.uniform(.8,1.3)*(1.35 if z<CZ-50 else .8),lim-z-6)
        if h<4 or random.random()<.22:continue
        w,d_=random.uniform(6,14),random.uniform(6,14);W.box((r*math.cos(a),r*math.sin(a),z+h/2),(w,d_,h),a);D.box((r*math.cos(a),r*math.sin(a),z+h+.4),(w+1,d_+1,.8),a)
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
for z,e in((CZ-60,1.1e5),(CZ+5,0.9e5),(CZ+90,0.8e5)):
    for k in range(3):a=2*pi*k/3+1.5;light(C,(105*math.cos(a),105*math.sin(a),z),e,(1.,.72,.45),12,330)
# 下端の受け口(らせんへつながる)と、大きさの目印になる潜水艇
J=Soup();
for z,r in((CZ-R-2,60),(CZ-R+9,78),(CZ-R-14,48)):J.disc(z-3,r-7,r,6,72)
for k in range(12):a=pi/6*k;J.rod((55*math.cos(a),55*math.sin(a),CZ-R-14),(92*math.cos(a),92*math.sin(a),CZ-R+18),2.2,8)
J.obj('受け口',frame,C)
SB=coll('潜水艇');hull=material('潜水艇',(.62,.55,.44),.55,.05,noise=.6,nsc=1.6,deep=.5);dk=material('艇の黒',(.05,.055,.06),.5,.2,noise=.2,deep=.5);gls=material('艇の窓',(.02,.03,.04),.1,emit=lambda g:((1.,.60,.28),.35),noise=0);hd=material('艇の前照灯',(1,1,1),emit=lambda g:((.80,.95,1.),60.),noise=0)
def rev(pf,n=28):t=np.arange(n)*2*pi/n;return np.vstack([np.c_[np.full(n,p),q*np.cos(t),q*np.sin(t)] for p,q in pf]),[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pf)-1) for i in range(n)]
root=bpy.data.objects.new('艇',None);SB.objects.link(root)
def pol2(n,r,x):t=np.arange(n)*2*pi/n;return np.c_[np.full(n,x),r*np.cos(t),r*np.sin(t)]
h=Soup();K2=Soup();g_=Soup();l_=Soup()
h.add(*rev([(-8.6,.12),(-8.3,.5),(-7.2,1.15),(-5.6,1.7),(-3.4,2.02),(-3.35,1.98),(-3.25,2.02),(.0,2.08),(.05,2.03),(.15,2.08),(3.4,2.06),(3.45,1.9)],36))                      # 耐圧殻(継ぎ目つき)
for x in(-3.3,.08,3.45):K2.add(*rev([(x-.13,2.05),(x-.13,2.24),(x+.13,2.24),(x+.13,2.05)],36))
g_.add(*rev([(3.45,1.86),(4.2,1.80),(4.9,1.50),(5.4,.98),(5.62,.45),(5.68,.02)],28))
for k in range(6):                         # 前面の窓の枠
    t_=k*pi/3+.26;q_=[(3.5,1.90),(4.2,1.85),(4.9,1.55),(5.4,1.02),(5.62,.5)]
    for (x0,r0),(x1,r1) in zip(q_,q_[1:]):K2.rod((x0,r0*math.cos(t_),r0*math.sin(t_)),(x1,r1*math.cos(t_),r1*math.sin(t_)),.075,6)
K2.add(*rev([(5.55,.62),(5.68,.62),(5.68,.44),(5.55,.44)],20))
h.box((-1.2,0,2.55),(5.6,1.9,.9));h.box((-.6,0,3.25),(2.6,1.3,.75));K2.rod((-.6,0,3.6),(-.6,0,3.95),.5,16)                                                                      # 背中の浮力材とハッチ
for x in np.linspace(-3.7,1.3,7):K2.box((x,0,3.02),(.06,1.95,.05))
for s_ in(1,-1):
    v,f=rev([(-4.6,.05),(-4.4,.42),(-3.9,.60),(1.7,.60),(2.2,.42),(2.4,.05)],18);h.add(v+np.array([0,s_*1.95,-1.75]),f)                                                             # 浮力タンク
    for x in(-3.2,-1.,1.2):K2.add(rev([(x-.07,.66),(x+.07,.66)],18)[0]+np.array([0,s_*1.95,-1.75]),rev([(x-.07,.66),(x+.07,.66)],18)[1]);K2.rod((x,s_*1.6,-1.2),(x,s_*1.2,-1.65),.09,6)
    for z_ in(-2.75,):K2.rod((-4.8,s_*1.75,z_),(3.2,s_*1.75,z_),.13,8);K2.rod((3.2,s_*1.75,z_),(4.0,s_*1.75,z_+.55),.13,8)                                                             # そり
    for x in(-4,-1.8,.4,2.6):K2.rod((x,s_*1.75,-2.75),(x,s_*1.95,-2.2),.09,6)
    for x_,y_,z_ in((-6.6,2.35,.1),(1.9,2.75,.9)):                                                                                                                                  # 推進器: 筒と羽根
        n=20;c=np.array([x_,s_*y_,z_]);v,f=rev([(-.55,.62),(-.55,.74),(.45,.80),(.55,.70),(.45,.62),(-.55,.62)],n);h.add(v+c,f);K2.rod(c-np.array([.5,0,0]),c+np.array([.35,0,0]),.17,10);K2.rod(c-np.array([0,s_*.75,0]),(x_,s_*(1.2 if x_<0 else 2.),z_),.11,6)
        for k in range(4):t_=k*pi/2+.4;K2.box(c+np.array([0,.36*math.cos(t_),.36*math.sin(t_)]),(.09,.30,.52),0)
    h.box((-7.6,s_*1.25,0),(1.5,2.0,.12));K2.rod((2.6,s_*1.2,2.0),(4.4,s_*1.35,2.35),.07,6)
    for x_,z_ in((4.4,2.35),(4.1,-2.2)):K2.box((x_-.12,s_*1.35,z_),(.36,.44,.34));l_.box((x_+.08,s_*1.35,z_),(.05,.32,.24))
    for x in(-2.4,-.9,1.7):K2.add(rev([(-.05,.42),(.05,.42),(.05,.29),(-.05,.29)],16)[0][:,[1,0,2]]*np.array([1,1,1])+np.array([x,s_*2.05,.35]),rev([(-.05,.42),(.05,.42),(.05,.29),(-.05,.29)],16)[1]);g_.box((x,s_*2.03,.35),(.5,.05,.5))
    v=[(3.0,s_*1.0,-2.2),(4.6,s_*1.3,-1.75),(5.7,s_*.85,-2.2),(6.1,s_*.75,-2.1)]                                                                                                 # 作業腕
    for p0,p1 in zip(v,v[1:]):K2.rod(p0,p1,.10,8)
    for _ in range(9):x=random.uniform(-4.5,2.5);y=s_*random.uniform(1.0,1.5);K2.box((x,y,math.sqrt(max(0,2.1**2-y*y))+.08),(random.uniform(.15,.6),random.uniform(.12,.3),random.uniform(.1,.3)))
h.box((-7.6,0,1.0),(1.5,.12,2.2));K2.rod((-.2,.35,3.6),(-.35,.35,5.0),.035,5);K2.rod((-1.6,-.3,3.6),(-1.6,-.3,4.5),.05,5)
for so,n,m in((h,'艇体',hull),(K2,'艇の部品',dk),(g_,'艇の窓',gls),(l_,'前照灯',hd)):o=so.obj(n,m,SB,n in('艇の窓',));o.parent=root
sp=light(SB,(4.7,0,2.2),1.6e4,(.8,.95,1.),.5,160,kind='SPOT');sp.data.spot_size=.75;sp.data.spot_blend=.6;sp.rotation_euler=Vector((-1,0,.12)).to_track_quat('Z','Y').to_euler();sp.parent=root
FS=coll('魚');fm=material('魚',(.44,.52,.56),.34,.35,noise=.25,nsc=1.,deep=.6,emit=lambda g:((.35,.62,.70),.035+g.sep(g.geo('Normal'))[2].max(0.)*.09));v,f=rev([(-1.,.02),(-.7,.07),(-.2,.20),(.4,.24),(.8,.14),(1.,.02)],8);v[:,1]*=.45;v=np.vstack([v,[(-.92,0,0),(-1.35,0,.36),(-1.35,0,-.36),(-1.12,0,0)]]);n=len(v)-4;f=f+[(n,n+1,n+3),(n,n+3,n+2)];me=None
for i in range(420):
    if me is None:o=mesh('魚',v,f,fm,FS,smooth=True);me=o.data
    else:o=bpy.data.objects.new('魚',me);FS.objects.link(o)
    s_=random.uniform(.6,1.1);o.scale=(s_*1.1,s_*.8,s_*.85);o['a']=random.uniform(0,6.28);o['r']=random.gauss(0,1);o['h']=random.gauss(0,1);o['v']=random.uniform(.7,1.2)
# 展望室: 殻から海へ張り出した、明るい部屋。人が立って外を見ている
from path import GAL,GA,GR,GZ
GC=coll('展望室');GC2=np.array([0,0,GZ]);A0_,A1_=GA-.085,GA+.085;HH=3.7
def gp(r,a,z):return np.array([r*math.cos(a),r*math.sin(a),GZ+z])
room=material('展望室の奥',(.5,.42,.34),.8,0,lambda g:((1.,.60,.27),g.noise(g.geo('Position'),.35,3).ss(.3,.75)*1.1+.55),.3,.3,deep=True);man=material('人影',(.012,.011,.010),.9,0,noise=0,deep=True)
Bk=Soup();Fr=Soup();Pp=Soup();Lp=Soup();ns=18;aa=np.linspace(A0_,A1_,ns+1)
for a,b in zip(aa,aa[1:]):
    p0,p1=gp(GR-4.6,a,-HH/2),gp(GR-4.6,b,-HH/2);Bk.add([gp(GR-4.6,a,-HH/2+.03),gp(GR+.7,a,-HH/2+.03),gp(GR+.7,b,-HH/2+.03),gp(GR-4.6,b,-HH/2+.03)],[(0,1,2,3)]);h_=np.array([0,0,HH]);Bk.add([p0,p1,p1+h_,p0+h_],[(0,1,2,3)])
    for z0,z1 in((-HH/2-1.6,-HH/2),(HH/2,HH/2+1.3)):
        v=[gp(r,q,z) for q in(a,b) for r,z in((GR-13,z0),(GR+1.6,z0),(GR+1.6,z1),(GR-16,z1))];Fr.add(v,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    for z in(-HH/2+.25,):Fr.rod(gp(GR+.8,a,z),gp(GR+.8,b,z),.07,5)
    Lp.box(gp(GR-3,(a+b)/2,HH/2-.12),(1.6,.35,.12),(a+b)/2)
for i,a in enumerate(aa):Fr.rod(gp(GR+.8,a,-HH/2),gp(GR+.8,a,HH/2),.08 if i%3 else .22,6)
for a in(A0_,A1_):Fr.add([gp(r,a+e,z) for e in(-.002,.002) for r,z in((GR-16,-HH/2-1.6),(GR+1.6,-HH/2-1.6),(GR+1.6,HH/2+1.3),(GR-16,HH/2+1.3))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3)])
for a in np.linspace(A0_+.01,A1_-.01,6):Fr.rod(gp(GR-2,a,-HH/2-1.6),gp(GR-22,a,-HH/2-13),.55,8)
def person(a,r,h,arm,lean):
    f=gp(r,a,-HH/2);o=np.array([math.cos(a),math.sin(a),0.]);s_=np.array([-o[1],o[0],0.]);U=np.array([0,0,h]);hip=f+U*.50+o*lean*.3;nk=f+U*.83+o*lean
    for k in(-1,1):Pp.rod(f+s_*k*.13*h/1.7,hip+s_*k*.08,.085,7);Pp.rod(nk+s_*k*.21-U*.02,(nk+s_*k*.30-U*.30+o*.05) if not(arm and k==arm) else nk+s_*k*.62+U*.12+o*.35,.055,6)
    for q0,q1,w0 in((0,.35,.17),(.3,.75,.185),(.7,1.,.15)):Pp.rod(hip+(nk-hip)*q0,hip+(nk-hip)*q1,w0*h/1.7,9)
    c=nk+U*.10
    for dz,rr in((-.10,.075),(-.02,.115),(.06,.10)):Pp.rod(c+np.array([0,0,dz-.05]),c+np.array([0,0,dz+.05]),rr*h/1.7,10)
rq=random.Random(12);a=A0_+.010
while a<A1_-.006:
    kid=rq.random()<.25;person(a,GR-rq.uniform(.1,1.6),rq.uniform(1.05,1.3) if kid else rq.uniform(1.58,1.84),rq.choice((0,0,0,1,-1)),rq.uniform(0,.12));a+=rq.choice((.0032,.0036,.0095,.014))*rq.uniform(.85,1.2)
Bk.obj('展望室の奥',room,GC);Fr.obj('展望室の枠',frame,GC);Pp.obj('人影',man,GC);Lp.obj('展望室の灯',lamp,GC)
light(GC,tuple(gp(GR+7,GA,1)),4.5e4,(1.,.66,.36),5,80)
print('POLY',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'));save('球体_映画2')
