import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
random.seed(5);S=reset();C=coll('らせん');R=300.;Z0,Z1=-519.,-3560.;TU=8.;A0=.6;ln=math.hypot(2*pi*R*TU,Z1-Z0);print('全長',ln)
def P(u):
    a=A0+2*pi*TU*u;r=R*min(1,.24+u*TU*2.6) if u*TU<.3 else R;return np.array([r*math.cos(a),r*math.sin(a),Z0+(Z1-Z0)*u])
def fr(u):
    a,b=P(max(0,u-1e-4)),P(min(1,u+1e-4));t=(b-a)/np.linalg.norm(b-a);p=P(u);o=np.array([p[0],p[1],0.]);o-=t*(o@t);o/=np.linalg.norm(o);return p,t,o,np.cross(t,o)
def tube(name,rad,off,m,n=20,ds=9.):
    N=int(ln/ds);v=[];f=[];uv=[]
    for i in range(N+1):
        p,t,o,b=fr(i/N);p=p+o*off[0]+b*off[1]
        for j in range(n):q=2*pi*j/n;v.append(p+(o*math.cos(q)+b*math.sin(q))*rad)
    for i in range(N):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));uv+=[(i*ln/N,j/n),(i*ln/N,(j+1)/n),((i+1)*ln/N,(j+1)/n),((i+1)*ln/N,j/n)]
    return mesh(name,v,f,m,C,uv,True)
def em(g):                                   # 帯状の窓と、一定の間隔の灯り
    uvn=g.n('ShaderNodeUVMap');u,v,_=g.sep(uvn.outputs[0]);cell=(u/7.).floor();r=g.rand(g.xyz(cell,(v*20.).floor(),1.));w=(u/7.).mod(1.)
    b=((v-.40).abs().lt(.020)+(v-.50).abs().lt(.020)+(v-.60).abs().lt(.020)+(v-.85).abs().lt(.012)).min(1.)*w.gt(.12)*w.lt(.88)*r.lt(.86)
    gl=((v-.50).abs()/-.085).exp()*.13                     # 窓からこぼれる光
    ring=(u/90.).mod(1.).lt(.018);sec=(u/630.).mod(1.);z_=g.sep(g.geo('Position'))[2];rs=g.rand(g.xyz((u/45.).floor(),3.,1.));dk=1.-(z_+rs*110.).lt(-1440.)*(z_-rs*110.).gt(-2700.)      # 1500〜2650mは灯りの消えた区間
    fl=g.rand(g.xyz((u/22.5).floor(),5.,2.));bay=fl.gt(.16)*(fl*.80+.40)      # 部屋のかたまりごとに明るさが違い、暗い所もある
    return g.mixc(ring,g.mixc(r,(1.,.55,.22),(.95,.86,.70)),g.mixc(dk,(1.,.10,.035),(.35,.80,1.))),ring*(1.-dk)*1.7+(b*(r*5.+2.4)*bay+gl*3.4*bay+ring*4.2)*(dk*.985+.015)
def bc(g):
    uvn=g.n('ShaderNodeUVMap');u,v,_=g.sep(uvn.outputs[0]);j=(u/22.5).mod(1.);k=(v*12.).mod(1.);s=1.-.55*(j.lt(.03)+k.lt(.04)).min(1.);t=g.rand(g.xyz((u/22.5).floor(),(v*12.).floor(),0.))*.22+.78
    Q=g.geo('Position');a=g.noise(Q,.07,7,.68).ss(.42,.62);e=g.noise(Q,.5,6,.7).ss(.45,.68);st=g.noise(g.xyz(u*.35,v*5.,2.),1.,5,.65).ss(.50,.70)
    c=g.mixc(e*.75,g.rgb(s*t*.34,s*t*.39,s*t*.40),(.085,.085,.065));c=g.mixc(a*.80,c,(.040,.060,.032));return g.mixc((st*.75+j.lt(.09)*e).min(1.),c,(.19,.080,.032))
main=material('らせんの管',emit=em,fn=bc,noise=.3,nsc=.03,deep=True,rough=.45);steel=material('鋼',fn=lambda g:g.mixc(g.noise(g.geo('Position'),.16,7,.7).ss(.42,.62),(.20,.23,.24),(.15,.070,.032)),rough=.6,metal=.1,noise=.4,deep=True);lamp=material('航路灯',(1,1,1),emit=lambda g:((.45,.85,1.),14.*(1.-g.sep(g.geo('Position'))[2].lt(-1500.)*g.sep(g.geo('Position'))[2].gt(-2640.))),noise=0);red=material('赤い灯',(1,1,1),emit=lambda g:((1.,.16,.06),12.),noise=0)
tube('主管',15.,(0,0),main,28);tube('副管',4.2,(27,-13),steel,10,14.);tube('副管2',3.2,(25,15),steel,10,14.)
tube('配管1',1.3,(15.2,9),steel,8,11.);tube('配管2',.8,(17.5,5.5),steel,6,11.);tube('配管3',1.0,(-14.6,-9),steel,8,11.)
K=Soup();Lm=Soup();Wd=Soup();Rd=Soup();N=int(ln/45)
for i in range(N+1):
    u=i/N;p,t,o,b=fr(u);q=np.arange(20)*2*pi/20            # 輪状の補強
    for d,rr in((-1.6,17.2),(1.6,17.2)):pass
    v=np.vstack([p+t*d+(np.cos(q)[:,None]*o+np.sin(q)[:,None]*b)*rr for d,rr in((-1.7,14.8),(-1.7,17.),(1.7,17.),(1.7,14.8))]);n=20;K.add(v,[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(3) for k in range(n)])
    s1=p+o*27-b*13;s2=p+o*25+b*15;K.rod(p+o*13,s1,1.,5);K.rod(p+o*13,s2,1.,5);K.rod(s1,s2,.8,5)
    if i<N:
        p2,_,o2,b2=fr((i+1)/N);K.rod(s1,p2+o2*25+b2*15,.6,4);K.rod(s2,p2+o2*27-b2*13,.6,4)
    for _ in range(9):                      # 垂れた海藻とケーブル、箱
        uu=min(1,u+random.random()/N);p3,t3,o3,b3=fr(uu);q3=random.uniform(0,6.28);n3=o3*math.cos(q3)+b3*math.sin(q3);s3=p3+n3*15.;L3=random.uniform(3,15);dr=n3*random.uniform(.5,3)
        Wd.rod(s3,s3+dr-np.array([0,0,L3*.5]),.32,4);Wd.rod(s3+dr-np.array([0,0,L3*.5]),s3+dr*1.7-np.array([0,0,L3]),.18,3)
        if _%2:K.box(p3+n3*15.6,(random.uniform(1.4,4),random.uniform(1.4,3),random.uniform(1.4,3)),random.random()*3)
    if i%2==0:Lm.box(p-o*17.6,(1.6,1.6,1.6))
    if i%14==0:Rd.box(p+o*30,(2.6,2.6,2.6))
Wd.obj('海藻2',material('海藻2',(.050,.060,.028),.95,0,noise=.5,nsc=.6,deep=True),C);K.obj('補強',steel,C);Lm.obj('航路灯',lamp,C);Rd.obj('赤い灯',red,C)
print('POLY',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'));save('らせん_映画2')
