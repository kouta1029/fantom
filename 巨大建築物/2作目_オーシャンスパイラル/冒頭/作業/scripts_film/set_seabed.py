import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from common import *
random.seed(9);S=reset();C=coll('海底');ZB=-3560.;RR=735.
rg=np.random.default_rng(2)
def vn(x,y,s,sd):                          # なめらかな乱数
    r=np.random.default_rng(sd).random((256,256));u=x/s;v=y/s;i=np.floor(u).astype(int);j=np.floor(v).astype(int);f=u-i;h=v-j;f=f*f*(3-2*f);h=h*h*(3-2*h);q=lambda a,b:r[a%256,b%256];return (q(i,j)*(1-f)+q(i+1,j)*f)*(1-h)+(q(i,j+1)*(1-f)+q(i+1,j+1)*f)*h-.5
def H(x,y):
    r=np.hypot(x,y);z=vn(x,y,620,1)*46+vn(x,y,230,2)*20+vn(x,y,80,3)*7+vn(x,y,27,4)*2.6+vn(x,y,9,5)*1.;fl=np.clip(abs(r-RR)/170-.35,0,1);return ZB+z*(.10+.90*fl)
r=np.concatenate([np.linspace(0,1100,330),np.linspace(1110,4200,110)]);a=np.arange(900)*2*pi/900;x=(r[:,None]*np.cos(a)).ravel();y=(r[:,None]*np.sin(a)).ravel();n=900
F=[(i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n) for i in range(len(r)-1) for j in range(n)]
def gc(g):
    P=g.geo('Position');k=g.noise(P,.11,8,.68);q=g.noise(P,.012,4);rp=g.noise(g.xyz(g.sep(P)[0]*.5,g.sep(P)[1]*1.6,0.),.55,4,.6);k=k*(rp*.9+.45);return g.mixc(q.ss(.35,.65),g.rgb(k*.62,k*.57,k*.47),g.rgb(k*.30,k*.31,k*.29))
mesh('海底の地面',np.c_[x,y,H(x,y)],F,material('泥と岩',fn=gc,rough=.95,noise=.4,nsc=.6,deep=True),C,smooth=True)
def OFF(g):
    v=g.n('ShaderNodeValue');v.name='消灯';v.outputs[0].default_value=-1.;return g.attr('rnd').gt(V(g,v.outputs[0]))
def win(g):
    P=g.sep(g.geo('Position'));an=g.math('ARCTAN2',P[1],P[0])*RR;z=P[2]-ZB;iu=(an/4.6).floor();iz=(z/5.2).floor();r=g.rand(g.xyz(iu,iz,2.));u=(an/4.6).mod(1.);v=(z/5.2).mod(1.);n=g.sep(g.geo('Normal'))[2].abs().lt(.35);mk=u.gt(.16)*u.lt(.84)*v.gt(.34)*v.lt(.74)*r.lt(.50)*n*z.gt(6.)
    return g.mixc(r*2.,(1.,.55,.22),(.95,.88,.72)),mk*(r*4.+1.2)*OFF(g)
body=material('輪の外板',(.26,.28,.27),.5,.2,win,.4,.06,deep=True);dark=material('輪の骨',fn=lambda g:g.mixc(g.noise(g.geo('Position'),.14,7,.7).ss(.42,.62),(.15,.17,.175),(.15,.065,.028)),rough=.65,metal=.1,noise=.4,deep=True)
lamp=material('投光器',(1,1,1),emit=lambda g:((1.,.86,.62),OFF(g)*16.),noise=0);blue=material('青い灯',(1,1,1),emit=lambda g:((.35,.80,1.),OFF(g)*9.),noise=0)
B=Soup();D=Soup();L=Soup();U=Soup();NM=96;order=list(range(12));random.shuffle(order)
def pol(r,a,z):return np.array([r*math.cos(a),r*math.sin(a),ZB+z])
ZC,TR=47.,36.                              # 主役は太い輪の管。らせんと同じ作り
def tor(r0,m,name,off=(0,0),n=40,N=1440):
    A_=np.arange(N)*2*pi/N;q=np.arange(n)*2*pi/n;R_=RR+off[0]-np.cos(q)*r0;v=np.stack([R_*np.cos(A_)[:,None],R_*np.sin(A_)[:,None],np.broadcast_to(ZB+ZC+off[1]+np.sin(q)*r0,(N,n))],-1).reshape(-1,3);f=[];uv=[];rd=[];c=2*pi*RR
    for i in range(N):
        for j in range(n):f.append((i*n+j,i*n+(j+1)%n,((i+1)%N)*n+(j+1)%n,((i+1)%N)*n+j));uv+=[(i*c/N,j/n),(i*c/N,(j+1)/n),((i+1)*c/N,(j+1)/n),((i+1)*c/N,j/n)];rd.append(order[int(i*NM/N)%12]/12+.04)
    return mesh(name,v,f,m,C,uv,True,{'rnd':rd})
def tw(g):
    u,v,_=g.sep(g.n('ShaderNodeUVMap').outputs[0]);v=(v+.5).mod(1.)-.5;c=(u/5.).floor();w=(u/5.).mod(1.);r=g.rand(g.xyz(c,(v*36.+90.).floor(),1.));b=((v-.0).abs().lt(.0085)+(v-.055).abs().lt(.0085)+(v+.055).abs().lt(.0085)+(v-.115).abs().lt(.007)+(v+.115).abs().lt(.007)).min(1.)*w.gt(.12)*w.lt(.88)*r.lt(.55)*(g.rand(g.xyz((u/26.).floor(),(v*9.+90.).floor(),7.)).gt(.36))
    line=(v-.165).abs().lt(.0032);return g.mixc(line,g.mixc(r,(1.,.55,.22),(1.,.86,.66)),(.35,.80,1.)),(b*(r*4.+1.5)+line*5.+(v.abs()/-.05).exp()*.05)*OFF(g)
def tc(g):
    u,v,_=g.sep(g.n('ShaderNodeUVMap').outputs[0]);j=(u/16.).mod(1.);k=(v*24.).mod(1.);t=g.rand(g.xyz((u/16.).floor(),(v*24.).floor(),0.))*.35+.65;s=1.-.6*(j.lt(.02)+k.lt(.03)).min(1.);Q=g.geo('Position');a=g.noise(Q,.05,7,.68).ss(.42,.62);e=g.noise(Q,.35,6,.7).ss(.45,.68);st=g.noise(g.xyz(u*.42,v*3.5,2.),1.,6,.65).ss(.49,.68);sl=g.sep(g.geo('Normal'))[2].ss(.35,.85)*g.noise(Q,.09,5).ss(.30,.55)
    c=g.mixc(e*.7,g.rgb(s*t*.30,s*t*.34,s*t*.35),(.090,.090,.070));c=g.mixc(a*.70,c,(.050,.060,.040));c=g.mixc((st*.80+j.lt(.07)*e).min(1.),c,(.17,.070,.028));return g.mixc(sl*.8,c,(.20,.185,.15))      # さびの垂れ、上には積もった泥
tor(TR,material('輪の管',emit=tw,fn=tc,noise=.4,nsc=.05,deep=True,rough=.45),'輪の管')
for i in range(NM):
    a=2*pi*(i+.5)/NM;o=order[i%12]/12+.04;e=np.array([math.cos(a),math.sin(a),0]);tn=np.array([-e[1],e[0],0]);cc=pol(RR,a,ZC);q=np.arange(28)*2*pi/28
    for da in(-.5,0.):                      # 輪を締める太い枠
        a2=a+da*2*pi/NM;e2=np.array([math.cos(a2),math.sin(a2),0]);t2=np.array([-e2[1],e2[0],0]);c2=pol(RR,a2,ZC);h=2.6 if da else 1.1;ro=TR+(4.5 if da else 2.)
        D.add(np.vstack([c2+t2*d+(np.cos(q)[:,None]*e2+np.sin(q)[:,None]*np.array([0,0,1.]))*rr for d,rr in((-h,TR-1),(-h,ro),(h,ro),(h,TR-1))]),[(j*28+k,j*28+(k+1)%28,(j+1)*28+(k+1)%28,(j+1)*28+k) for j in range(3) for k in range(28)])
        if da:U.box(c2-e2*(ro+.6)*math.cos(.95)+np.array([0,0,(ro+.6)*math.sin(.95)]),(1.7,1.7,1.7),a2,o)
    for s in(1,-1):                         # 脚と基礎
        f=pol(RR+s*46,a,-1);D.rod(f,cc+e*s*31-np.array([0,0,20.]),2.4,8);D.rod(f,cc+e*s*12-np.array([0,0,35.]),1.7,8);B.box(f+np.array([0,0,3.]),(13,13,7),a,o)
        L.box(cc+e*s*36.5-np.array([0,0,17.]),(1.8,9,1.6),a,o)
    if i%4==0:                              # 上に立つ塔と信号灯
        t0=cc+np.array([0,0,TR]);B.box(t0+np.array([0,0,7.]),(20,26,16),a,o);D.box(t0+np.array([0,0,15.8]),(23,29,1.6),a,o);D.rod(t0,t0+np.array([0,0,48.]),1.1,6);D.rod(t0+e*9,t0+np.array([0,0,40.]),.5,5);D.rod(t0-e*9,t0+np.array([0,0,40.]),.5,5);U.box(t0+np.array([0,0,49.]),(2.4,2.4,2.4),a,o)
for r,z,t in((RR-72,5,3.4),(RR-82,4,2.2),(RR+74,5,3.),(RR-300,5,2.6)):      # 並走する配管
    for i in range(288):a=2*pi*i/288;b=2*pi*(i+1)/288;D.rod(pol(r,a,z),pol(r,b,z),t,8)
    for i in range(72):D.box(pol(r,2*pi*i/72,1.),(5,3,8),2*pi*i/72)
for k in range(12):                        # 中心へ延びる管
    a=2*pi*(k+.5)/12;D.rod(pol(95,a,9),pol(RR-30,a,9),4.6,12)
    for j in range(8):q=140+j*72;D.box(pol(q,a,2),(5,14,14),a);U.box(pol(q,a,15),(1.3,1.3,1.3),a,order[k]/12+.04)
for z,rr in((6,92),(16,74),(26,56)):D.disc(ZB+z-9,0.5,rr,9,72)
B.obj('輪',body,C);D.obj('輪の骨と管',dark,C);L.obj('投光器',lamp,C);U.obj('青い灯',blue,C)
for i in range(36):                        # 地面を照らす光の輪
    a=2*pi*(i+.5)/36;m=int(a/(2*pi)*NM);o=order[m%12]/12+.04
    for s,e in((-1,6e4),(1,4.5e4)):
        l=light(C,pol(RR+s*78,a,48),e,(.80,.94,1.),3,260);l['消える順']=o
# 投光の筋: 縁のぼけた円すい。灯りと一緒に消える
m=bpy.data.materials.new('投光の筋');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();g=G(nt);o=g.n('ShaderNodeOutputMaterial');u,v,_=g.sep(g.n('ShaderNodeUVMap').outputs[0]);tm=g.n('ShaderNodeValue');tm.name='時刻';T=V(g,tm.outputs[0])
fc=g.vm('DOT_PRODUCT',g.geo('Incoming'),g.geo('Normal')).abs()**2.2;P=g.sep(g.geo('Position'));nz=g.noise(g.xyz(P[0]*.05+T*.05,P[1]*.05,P[2]*.05-T*.03),1.,5,.62).ss(.25,.80)*.9+.25;st=fc*((1.-v).max(0.)**1.7)*nz*OFF(g)
tr=g.n('ShaderNodeBsdfTransparent');nt.links.new(g.adds(tr.outputs[0],g.emis((.62,.86,.92),st*.34)),o.inputs[0]);m.surface_render_method='BLENDED';m.use_transparency_overlap=True
v=[];f=[];uv=[];rd=[];rb=random.Random(4)
for i in range(NM):
    a=2*pi*(i+.5)/NM;o_=order[i%12]/12+.04;e=np.array([math.cos(a),math.sin(a),0]);tn=np.array([-e[1],e[0],0])
    for s_ in(1,-1):
        if s_==1 and i%2:continue
        p0=pol(RR,a,ZC)+e*s_*37.5-np.array([0,0,17.5]);dr=e*s_*rb.uniform(.9,1.2)-np.array([0,0,rb.uniform(.42,.62)])+tn*rb.uniform(-.25,.25);dr/=np.linalg.norm(dr);L_=rb.uniform(62,84);x_=np.cross(dr,[0,0,1.]);x_/=np.linalg.norm(x_);y_=np.cross(x_,dr);q=np.arange(24)*2*pi/24;b0=len(v)
        for w_,r_ in((0,1.3),(.35,7.),(1.,20.)):v+=list(p0+dr*L_*w_+(np.cos(q)[:,None]*x_+np.sin(q)[:,None]*y_)*r_)
        for j,(w0,w1) in enumerate(((0,.35),(.35,1.))):
            for k in range(24):f.append((b0+j*24+k,b0+j*24+(k+1)%24,b0+(j+1)*24+(k+1)%24,b0+(j+1)*24+k));uv+=[(k/24,w0),((k+1)/24,w0),((k+1)/24,w1),(k/24,w1)];rd.append(o_)
o=mesh('投光の筋',v,f,m,C,uv,True,{'rnd':rd});o.visible_shadow=False
save('海底_映画2')
