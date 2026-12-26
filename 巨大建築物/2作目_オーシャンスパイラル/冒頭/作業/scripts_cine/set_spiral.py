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
    ring=(u/90.).mod(1.).lt(.018);sec=(u/630.).mod(1.)
    return g.mixc(ring,g.mixc(r,(1.,.55,.22),(.95,.86,.70)),(.35,.80,1.)),b*(r*5.+3.)+gl*2.4+ring*5.
def bc(g):
    uvn=g.n('ShaderNodeUVMap');u,v,_=g.sep(uvn.outputs[0]);j=(u/22.5).mod(1.);k=(v*12.).mod(1.);s=1.-.55*(j.lt(.03)+k.lt(.04)).min(1.);t=g.rand(g.xyz((u/22.5).floor(),(v*12.).floor(),0.))*.22+.78
    return g.rgb(s*t*.60,s*t*.64,s*t*.67)
main=material('らせんの管',emit=em,fn=bc,noise=.3,nsc=.03,deep=True,rough=.45);steel=material('鋼',(.42,.46,.50),.45,.2,noise=.3,deep=True);lamp=material('航路灯',(1,1,1),emit=lambda g:((.45,.85,1.),14.),noise=0);red=material('赤い灯',(1,1,1),emit=lambda g:((1.,.16,.06),12.),noise=0)
tube('主管',15.,(0,0),main,28);tube('副管',4.2,(27,-13),steel,10,14.);tube('副管2',3.2,(25,15),steel,10,14.)
K=Soup();Lm=Soup();Rd=Soup();N=int(ln/45)
for i in range(N+1):
    u=i/N;p,t,o,b=fr(u);q=np.arange(20)*2*pi/20            # 輪状の補強
    for d,rr in((-1.6,17.2),(1.6,17.2)):pass
    v=np.vstack([p+t*d+(np.cos(q)[:,None]*o+np.sin(q)[:,None]*b)*rr for d,rr in((-1.7,14.8),(-1.7,17.),(1.7,17.),(1.7,14.8))]);n=20;K.add(v,[(j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k) for j in range(3) for k in range(n)])
    s1=p+o*27-b*13;s2=p+o*25+b*15;K.rod(p+o*13,s1,1.,5);K.rod(p+o*13,s2,1.,5);K.rod(s1,s2,.8,5)
    if i<N:
        p2,_,o2,b2=fr((i+1)/N);K.rod(s1,p2+o2*25+b2*15,.6,4);K.rod(s2,p2+o2*27-b2*13,.6,4)
    if i%2==0:Lm.box(p-o*17.6,(1.6,1.6,1.6))
    if i%14==0:Rd.box(p+o*30,(2.6,2.6,2.6))
K.obj('補強',steel,C);Lm.obj('航路灯',lamp,C);Rd.obj('赤い灯',red,C)
print('POLY',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'));save('らせん')
