"""サムネイル(別構図): 深海の街を画面いっぱいに。Cycles。 th3.py 出力(.pngか.exr) 幅 サンプル  環境変数 P T LENS EXP IN(1=球の中から)"""
import sys,math,random; sys.path.insert(0,'/home/claude/bl/site')
import bpy,os,numpy as np
from mathutils import Vector as V
E=lambda k,d:float(os.environ.get(k,d)); IN=E('IN',1)>0
bpy.ops.wm.open_mainfile(filepath='/home/claude/pc/sets_film/球体_映画2.blend',load_ui=False); s=bpy.context.scene; O=bpy.data.objects
out,W,spp=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
for o in list(O):
    if o.name.startswith(('魚','艇','前照灯','展望','人影','海藻')) or o.name in('灯り.009','灯り.010','街'): o.hide_render=True
CZ=-262.
def nt(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear(); return m,n,m.node_tree.links
def M_(n,l,op,a,b=None,c=None):
    x=n.new('ShaderNodeMath'); x.operation=op
    for i,v in enumerate((a,b,c)):
        if v is None: continue
        if hasattr(v,'links') or hasattr(v,'is_output'): l.new(v,x.inputs[i])
        else: x.inputs[i].default_value=v
    return x.outputs[0]
def ramp(n,l,f,cols):
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(cols): e.new(.5)
    for q,(p,c) in zip(e,cols): q.position=p; q.color=(*c,1)
    l.new(f,r.inputs[0]); return r.outputs[0]
def wn(n,l,vec,dim='3D'):
    w=n.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions=dim; l.new(vec,w.inputs[0]); return w.outputs['Value']
def cxyz(n,l,x,y,z):
    c=n.new('ShaderNodeCombineXYZ')
    for i,v in enumerate((x,y,z)):
        if hasattr(v,'is_output'): l.new(v,c.inputs[i])
        else: c.inputs[i].default_value=v
    return c.outputs[0]
def facade(win=1.):
    """窓: 部屋ごとに明るさと色がちがい、天井の灯りで上が明るく、下に家具の影。面はガラス"""
    m,n,l=nt('外壁'); uv=n.new('ShaderNodeUVMap'); uv.uv_map='UV'; sp=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs[0],sp.inputs[0]); u,v=sp.outputs[0],sp.outputs[1]
    at=n.new('ShaderNodeAttribute'); at.attribute_name='bid'; bid=at.outputs['Fac']; al=n.new('ShaderNodeAttribute'); al.attribute_name='lit'; lit=al.outputs['Fac']
    cu=M_(n,l,'FLOOR',M_(n,l,'DIVIDE',u,1.0)); fl=M_(n,l,'FLOOR',M_(n,l,'DIVIDE',v,2.8)); room=M_(n,l,'FLOOR',M_(n,l,'DIVIDE',u,2.0)); fu=M_(n,l,'FRACT',M_(n,l,'DIVIDE',u,1.0)); fv=M_(n,l,'FRACT',M_(n,l,'DIVIDE',v,2.8)); fr=M_(n,l,'FRACT',M_(n,l,'DIVIDE',u,2.0))
    r1=wn(n,l,cxyz(n,l,room,fl,bid)); r2=wn(n,l,cxyz(n,l,room,fl,M_(n,l,'ADD',bid,77.3))); rf=wn(n,l,cxyz(n,l,fl,bid,3.1)); rc=wn(n,l,cxyz(n,l,cu,fl,M_(n,l,'ADD',bid,11.7)))
    on=M_(n,l,'LESS_THAN',r1,M_(n,l,'ADD',lit,M_(n,l,'MULTIPLY',M_(n,l,'GREATER_THAN',rf,.80),.45)))
    # 部屋の中の明るさ
    ceil=M_(n,l,'POWER',fv,2.2); g=M_(n,l,'ADD',.30,M_(n,l,'MULTIPLY',ceil,1.35)); 
    nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.; nz.inputs['Detail'].default_value=3; l.new(cxyz(n,l,M_(n,l,'MULTIPLY',u,1.7),M_(n,l,'MULTIPLY',v,1.3),bid),nz.inputs['Vector'])
    fur=M_(n,l,'MULTIPLY',M_(n,l,'LESS_THAN',M_(n,l,'ADD',fv,M_(n,l,'MULTIPLY',nz.outputs[0],-.55)),.12),1.); g=M_(n,l,'MULTIPLY',g,M_(n,l,'SUBTRACT',1.,M_(n,l,'MULTIPLY',fur,.72)))
    cur=M_(n,l,'ADD',.35,M_(n,l,'MULTIPLY',M_(n,l,'GREATER_THAN',rc,.22),.65)); br=M_(n,l,'ADD',.16,M_(n,l,'MULTIPLY',M_(n,l,'POWER',r2,3.),3.4))
    fall=M_(n,l,'SUBTRACT',1.,M_(n,l,'MULTIPLY',M_(n,l,'ABSOLUTE',M_(n,l,'SUBTRACT',fr,.5)),.7))
    mull=M_(n,l,'MULTIPLY',M_(n,l,'GREATER_THAN',fu,.05),M_(n,l,'LESS_THAN',fu,.95)); span=M_(n,l,'GREATER_THAN',fv,.10)
    e=on
    for x in(g,cur,br,fall,mull,span): e=M_(n,l,'MULTIPLY',e,x)
    e=M_(n,l,'ADD',M_(n,l,'MULTIPLY',e,E('WIN',1.35)*win),M_(n,l,'MULTIPLY',M_(n,l,'MULTIPLY',mull,span),.012))
    col=ramp(n,l,M_(n,l,'FRACT',M_(n,l,'ADD',M_(n,l,'MULTIPLY',r2,.55),M_(n,l,'MULTIPLY',wn(n,l,cxyz(n,l,bid,5.,1.)),.5))),[(0,(1.,.40,.11)),(.35,(1.,.52,.20)),(.62,(1.,.68,.38)),(.84,(1.,.78,.52)),(.95,(.72,.90,1.)),(1,(.35,.72,1.))])
    b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.10; b.inputs['IOR'].default_value=1.52; l.new(col,b.inputs['Emission Color']); l.new(e,b.inputs['Emission Strength'])
    mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs['A'].default_value=(.16,.17,.18,1); mx.inputs['B'].default_value=(.016,.022,.028,1); l.new(M_(n,l,'MULTIPLY',mull,span),mx.inputs['Factor']); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    o=n.new('ShaderNodeOutputMaterial'); l.new(b.outputs[0],o.inputs[0]); return m
def plain(name,c,r=.6,em=None,es=0,metal=0,nz=0):
    m,n,l=nt(name); b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=metal
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    if nz:
        g=n.new('ShaderNodeNewGeometry'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=nz; t.inputs['Detail'].default_value=9; t.inputs['Roughness'].default_value=.65; l.new(g.outputs['Position'],t.inputs['Vector']); l.new(ramp(n,l,t.outputs[0],[(.3,tuple(x*.45 for x in c)),(.7,tuple(x*1.35 for x in c))]),b.inputs['Base Color'])
    o=n.new('ShaderNodeOutputMaterial'); l.new(b.outputs[0],o.inputs[0]); return m
class Q:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.bid=[];s.lit=[]
    def prism(s,P,z0,z1,bid=0,lit=0,cap=True,u0=0):
        n=len(P); b=len(s.v); s.v+=[(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P]; u=u0
        for i in range(n):
            j=(i+1)%n; d=math.dist(P[i],P[j]); s.f.append((b+i,b+j,b+n+j,b+n+i)); s.uv+=[(u,z0-Z_),(u+d,z0-Z_),(u+d,z1-Z_),(u,z1-Z_)]; s.bid.append(bid); s.lit.append(lit); u+=d
        if cap: s.f.append(tuple(b+n+i for i in range(n))); s.uv+=[(0,0)]*n; s.bid.append(bid); s.lit.append(0); s.f.append(tuple(b+i for i in reversed(range(n)))); s.uv+=[(0,0)]*n; s.bid.append(bid); s.lit.append(0)
    def make(s,name,m):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); 
        l=me.uv_layers.new(name='UV'); l.data.foreach_set('uv',np.array(s.uv,np.float32).ravel())
        for k in('bid','lit'): a=me.attributes.new(k,'FLOAT','FACE'); a.data.foreach_set('value',np.array(getattr(s,k),np.float32))
        me.materials.append(m); me.update(); o=O.new(name,me); s_=bpy.context.scene.collection.objects.link(o); return o
Z_=0.
def poly(cx,cy,a,b,rot,kind,k=1.,off=0.):
    if kind=='box': P=[(-a,-b),(a,-b),(a,b),(-a,b)]
    elif kind=='cut': c=min(a,b)*.32; P=[(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
    else: P=[(a*math.cos(t),b*math.sin(t)) for t in np.linspace(0,math.tau,28,endpoint=False)]
    c,q=math.cos(rot),math.sin(rot); r=[]
    for x,y in P: h=math.hypot(x,y); x*=k*(1+off/h); y*=k*(1+off/h); r.append((cx+c*x-q*y,cy+q*x+c*y))
    return r
R=random.Random(int(E('SEED',4))); glass,slab,roof,red,crown=Q(),Q(),Q(),Q(),Q(); placed=[]; bid=0
def tower(cx,cy,z,a,b,h,rot):
    global bid,Z_
    bid+=1; Z_=z; kind=R.choice(['box','box','cut','cut','round']) if h>60 else R.choice(['box','box','cut']); lit=R.uniform(.30,.72); nt_=1 if h<45 else R.choice([1,2,3]) if h<100 else R.choice([2,3,3,4]); zc=z; k=1.
    fin=R.random()<.45
    for i in range(nt_):
        hh=h*([1],[.62,.38],[.5,.3,.2],[.42,.27,.19,.12])[nt_-1][i]; hh=max(1,round(hh/2.8))*2.8; P=poly(cx,cy,a,b,rot,kind,k); glass.prism(P,zc,zc+hh,bid,lit)
        for j in range(int(round(hh/2.8))+1): slab.prism(poly(cx,cy,a,b,rot,kind,k,.38 if j%6 else .62),zc+j*2.8-.15,zc+j*2.8+.12)
        if fin and kind!='round':
            n=len(P)
            for q in range(n):
                p0,p1=P[q],P[(q+1)%n]; d=math.dist(p0,p1); m=max(1,int(d/4.5))
                for w in range(m+1):
                    t=w/m; x=p0[0]+(p1[0]-p0[0])*t; y=p0[1]+(p1[1]-p0[1])*t; slab.prism(poly(x,y,.22,.5,math.atan2(p1[1]-p0[1],p1[0]-p0[0]),'box'),zc,zc+hh+.8,cap=False)
        zc+=hh; roof.prism(poly(cx,cy,a,b,rot,kind,k,.4),zc,zc+1.3); 
        if R.random()<.5 and h>50: crown.prism(poly(cx,cy,a,b,rot,kind,k,.5),zc+.2,zc+.65,cap=False)
        k*=R.uniform(.68,.82)
    for _ in range(R.randint(2,5)): x,y=R.uniform(-.5,.5)*a*k,R.uniform(-.5,.5)*b*k; roof.prism(poly(cx+x,cy+y,R.uniform(1,2.6),R.uniform(1,2.6),rot,'box'),zc+1,zc+R.uniform(2.5,5))
    if h>85: t=R.uniform(12,24); roof.prism(poly(cx,cy,.35,.35,rot,'box'),zc,zc+t); red.prism(poly(cx,cy,.7,.7,rot,'box'),zc+t,zc+t+1.2)
def fill(z,r0,r1,n,hf,gap=5.,smin=6.5,smax=13.):
    for _ in range(n*30):
        r=math.sqrt(R.uniform(r0*r0,r1*r1)); t=R.uniform(0,math.tau); x,y=r*math.cos(t),r*math.sin(t); a,b=R.uniform(smin,smax),R.uniform(smin,smax); rad=math.hypot(a,b)
        if r-rad*.8<r0 or r+rad*.8>r1: continue
        if any(abs(((t-q*math.tau/6+math.pi)%math.tau)-math.pi)*r<b*.9+5 and True for q in range(6)): continue
        if any(pz==z and math.hypot(x-px,y-py)<rad*.80+pr*.80+gap for px,py,pr,pz in placed): continue
        placed.append((x,y,rad,z)); tower(x,y,z,a,b,hf(r),t+R.choice([0,0,0,.2]))
        if len([1 for q in placed if q[3]==z])>=n: break
B0=E('HB',1.)
Hh=lambda r:max(24,(225-r*1.0)*R.uniform(.55,1.12))
fill(-357,46,120,70,Hh,gap=3,smin=8,smax=15)
fill(-357,112,196,150,lambda r:max(16,(150-r*.62)*R.uniform(.5,1.35)),gap=3,smin=6,smax=12)
FM=facade(); glass.make('新しい街',FM); slab.make('床板',plain('床板',(.30,.30,.29),.55,nz=.15)); roof.make('屋上',plain('屋上',(.20,.21,.21),.8,nz=.4)); red.make('赤い灯',plain('赤い灯',(.1,0,0),.5,(1,.05,.02),60)); crown.make('屋上の光',plain('屋上の光',(.3,.3,.3),.5,(1.,.80,.52),E('CROWN',9)))
# 中央の塔も、細かい窓に
Q2=Q(); t=O['塔']; t.hide_render=True; Z_=-485.4; bid=999
prof=[(-486,30),(-440,34),(-357,36),(-300,36),(-250,34),(-210,30.5),(-175,25),(-148,18),(-126,10.5),(-110,4.5),(-104,2)]
sl=Q(); z=-485.4
while z<-104:
    r=float(np.interp(z,[p[0] for p in prof],[p[1] for p in prof])); P=[((r+1.1*math.cos(a*8))*math.cos(a),(r+1.1*math.cos(a*8))*math.sin(a)) for a in np.linspace(0,math.tau,96,endpoint=False)]; Q2.prism(P,z,z+2.8,999,.74,cap=False); f=lambda o:[(x*(1+o/r),y*(1+o/r)) for x,y in P]; sl.prism(f(.9 if int(z)%5 else 1.7),z-.25,z+.2); z+=2.8
Q2.make('中央の塔',FM); sl.make('中央の塔の床',bpy.data.materials['床板'])
# 広場と床: 石とコンクリート。下から見た天井には線の照明
def deckmat():
    m,n,l=nt('広場'); g=n.new('ShaderNodeNewGeometry'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Position'],sp.inputs[0]); ns=n.new('ShaderNodeSeparateXYZ'); l.new(g.outputs['Normal'],ns.inputs[0]); x,y=sp.outputs[0],sp.outputs[1]
    r=M_(n,l,'SQRT',M_(n,l,'ADD',M_(n,l,'MULTIPLY',x,x),M_(n,l,'MULTIPLY',y,y))); a=M_(n,l,'ARCTAN2',y,x); fr=M_(n,l,'FRACT',M_(n,l,'DIVIDE',r,9.)); fa=M_(n,l,'FRACT',M_(n,l,'MULTIPLY',a,60/math.tau))
    b=n.new('ShaderNodeBsdfPrincipled'); b.inputs['Roughness'].default_value=.42; t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=.12; t.inputs['Detail'].default_value=10; l.new(g.outputs['Position'],t.inputs['Vector'])
    ed=M_(n,l,'MULTIPLY',M_(n,l,'GREATER_THAN',fr,.02),M_(n,l,'GREATER_THAN',fa,.012)); c=n.new('ShaderNodeMix'); c.data_type='RGBA'; c.inputs['A'].default_value=(.05,.05,.05,1); l.new(ramp(n,l,t.outputs[0],[(.3,(.17,.165,.155)),(.7,(.33,.32,.30))]),c.inputs['B']); l.new(ed,c.inputs['Factor']); l.new(c.outputs['Result'],b.inputs['Base Color'])
    dn=M_(n,l,'LESS_THAN',ns.outputs[2],-.7); st=M_(n,l,'MULTIPLY',M_(n,l,'LESS_THAN',M_(n,l,'ABSOLUTE',M_(n,l,'SUBTRACT',fr,.5)),.018),M_(n,l,'GREATER_THAN',M_(n,l,'FRACT',M_(n,l,'MULTIPLY',a,120/math.tau)),.35)); b.inputs['Emission Color'].default_value=(1,.80,.55,1); l.new(M_(n,l,'MULTIPLY',M_(n,l,'MULTIPLY',dn,st),E('STR',10)),b.inputs['Emission Strength'])
    o=n.new('ShaderNodeOutputMaterial'); l.new(b.outputs[0],o.inputs[0]); return m
def setm(o,m): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
me=O['床と橋'].data; import bmesh
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z>-352 or f.calc_center_median().z<-400],context='FACES'); bm.to_mesh(me)
for k in('木々','街灯','縁の灯'):
    bm=bmesh.new(); bm.from_mesh(O[k].data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z>-325],context='FACES'); bm.to_mesh(O[k].data)
setm(O['床と橋'],deckmat()); st=plain('鋼',(.17,.18,.19),.38,metal=.55,nz=.25)
for k in('外の骨組み','骨組みの部品','受け口','細い桟'): O[k].hide_render=True
def struts(name,k,r,rad,nr=0,sd=8):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bm.free()
    import numpy as np
    f=(1+5**.5)/2; IV=np.array([(-1,f,0),(1,f,0),(-1,-f,0),(1,-f,0),(0,-1,f),(0,1,f),(0,-1,-f),(0,1,-f),(f,0,-1),(f,0,1),(-f,0,-1),(-f,0,1)],float); IF=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]; ed=set(); P={}
    key=lambda p:tuple(np.round(p/np.linalg.norm(p),5))
    for a,b,c in IF:
        g=lambda i,j:(IV[a]*(k-i-j)+IV[b]*i+IV[c]*j)/k
        for i in range(k):
            for j in range(k-i):
                q=[key(g(i,j)),key(g(i+1,j)),key(g(i,j+1))]
                for u,w_ in((0,1),(1,2),(2,0)): ed.add(tuple(sorted((q[u],q[w_]))))
    v=[];fc=[]
    def tube(p0,p1,r):
        d=(p1-p0).normalized(); up=((p0+p1)*.5-V((0,0,CZ))).normalized(); sdv=d.cross(up); b=len(v); 
        for p in(p0,p1):
            for t in range(sd): an=t*math.tau/sd; v.append(p+sdv*math.cos(an)*r*.8+up*math.sin(an)*r*1.25)
        for t in range(sd): fc.append((b+t,b+(t+1)%sd,b+sd+(t+1)%sd,b+sd+t))
    for a,b in ed: tube(V(a)*rad+V((0,0,CZ)),V(b)*rad+V((0,0,CZ)),r)
    if nr:
        for a in {x for e in ed for x in e}: n_=V(a); 
        for a in {x for e in ed for x in e}: n_=V(a); c_=n_*rad+V((0,0,CZ)); t1=n_.cross(V((.013,.017,1))).normalized(); t2=n_.cross(t1); b=len(v); [v.append(c_+n_*h+(t1*math.cos(q*math.tau/12)+t2*math.sin(q*math.tau/12))*nr) for h in(-1.6,1.9) for q in range(12)]; [fc.append((b+q,b+(q+1)%12,b+12+(q+1)%12,b+12+q)) for q in range(12)]; fc.append(tuple(b+12+q for q in range(12))); fc.append(tuple(b+11-q for q in range(12)))
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],fc); me.materials.append(st); o=O.new(name,me); s.collection.objects.link(o)
struts('大きい骨',int(E('KF',6)),E('RR',1.25),250,3.4)
if E('FINE',0): struts('細い骨',int(E('KF',6))*3,.20,249.3,0,5)
setm(O['木々'],plain('緑',(.045,.095,.03),.8,nz=1.2)); setm(O['街灯'],plain('街灯',(.2,.2,.2),.5,(1,.72,.40),E('LAMP',30))); setm(O['縁の灯'],plain('縁の灯',(.2,.2,.2),.5,(.75,.92,1),E('EDGE',10)))
def dome():
    m,n,l=nt('アクリル'); f=n.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.33; t=n.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.90,.97,.99,1); g=n.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.03; mx=n.new('ShaderNodeMixShader'); l.new(M_(n,l,'MULTIPLY',f.outputs[0],.30),mx.inputs[0]); l.new(t.outputs[0],mx.inputs[1]); l.new(g.outputs[0],mx.inputs[2]); o=n.new('ShaderNodeOutputMaterial'); l.new(mx.outputs[0],o.inputs[0]); return m
setm(O['ガラス'],dome())
if E('THIN',0): O['細い桟'].hide_render=True
# 海: 上ほど明るい青。光の筋は、真上へ集まる
w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; n=w.node_tree.nodes; l=w.node_tree.links; n.clear(); tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); z=sp.outputs[2]
base=ramp(n,l,M_(n,l,'MULTIPLY_ADD',z,.5,.5),[(0,(.0004,.003,.010)),(.42,(.0015,.013,.034)),(.60,(.005,.050,.105)),(.80,(.018,.17,.29)),(1,(.09,.46,.62))])
az=cxyz(n,l,M_(n,l,'DIVIDE',sp.outputs[0],M_(n,l,'ADD',M_(n,l,'ABSOLUTE',z),.22)),M_(n,l,'DIVIDE',sp.outputs[1],M_(n,l,'ADD',M_(n,l,'ABSOLUTE',z),.22)),0.); at=M_(n,l,'ARCTAN2',M_(n,l,'ADD',sp.outputs[1],.25),M_(n,l,'ADD',sp.outputs[0],.12)); 
tn=n.new('ShaderNodeTexNoise'); tn.inputs['Scale'].default_value=1.; tn.inputs['Detail'].default_value=5; tn.inputs['Roughness'].default_value=.6; l.new(cxyz(n,l,M_(n,l,'MULTIPLY',at,9.),M_(n,l,'MULTIPLY',z,.6),0.),tn.inputs['Vector'])
ray=M_(n,l,'MULTIPLY',M_(n,l,'POWER',M_(n,l,'MAXIMUM',M_(n,l,'SUBTRACT',tn.outputs[0],.40),0.),1.5),M_(n,l,'MAXIMUM',M_(n,l,'ADD',z,.05),0.))
mul=n.new('ShaderNodeVectorMath'); mul.operation='SCALE'; l.new(base,mul.inputs[0]); l.new(M_(n,l,'ADD',1.,M_(n,l,'MULTIPLY',ray,E('RAY',45))),mul.inputs['Scale']); bg=n.new('ShaderNodeBackground'); l.new(mul.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=E('SEA',.75); ow=n.new('ShaderNodeOutputWorld'); l.new(bg.outputs[0],ow.inputs[0])
for o in O:
    if o.type=='LIGHT' and not o.hide_render: o.data.energy*=E('PT',1.); o.data.color=(1,.72,.42); o.data.shadow_soft_size=6; o.visible_glossy=False
sub=O['艇'];
for q in O:
    if q.name.startswith(('艇','前照灯')): q.animation_data_clear()
sp_=[float(x) for x in os.environ.get('SUB','-34,-318,-338,-62,-6').split(',')]
for q in O:
    if q.name.startswith(('艇','前照灯')): q.hide_render=False
sub.location=sp_[:3]; sub.rotation_mode='XYZ'; sub.rotation_euler=(0,math.radians(sp_[4]),math.radians(sp_[3])); sub.scale=(E('SS',1),)*3
for q in ('艇体','艇の部品','艇の窓','前照灯'):
    w_=[O[q].matrix_world@V(c_) for c_ in O[q].bound_box]; print(q,'parent',O[q].parent and O[q].parent.name,[tuple(round(f(x[i] for x in w_),1) for i in range(3)) for f in(min,max)],[tuple(round(f(c_[i] for c_ in O[q].bound_box),1) for i in range(3)) for f in(min,max)])
setm(O['艇体'],plain('艇体',(.62,.40,.05),.35,nz=1.5)); setm(O['艇の部品'],plain('艇部品',(.06,.07,.08),.4,metal=.5)); setm(O['艇の窓'],plain('艇窓',(.1,.1,.1),.2,(1,.75,.42),14)); setm(O['前照灯'],plain('前照',(.1,.1,.1),.2,(.85,.95,1),220))
# 木: 葉のかたまり
O['木々'].hide_render=True; tb=bmesh.new(); rr=random.Random(5)
for _ in range(150):
    r=rr.choice([rr.uniform(197,209),rr.uniform(60,195)]); a=rr.uniform(0,math.tau); x,y=r*math.cos(a),r*math.sin(a)
    if any(math.hypot(x-p[0],y-p[1])<p[2]*.85+2 for p in placed): continue
    h=rr.uniform(5,9)
    for q in range(6):
        g=bmesh.ops.create_icosphere(tb,subdivisions=2,radius=h*rr.uniform(.20,.32))['verts']; c_=V((x+rr.uniform(-.25,.25)*h,y+rr.uniform(-.25,.25)*h,-357+h*rr.uniform(.45,.85)))
        for v_ in g: v_.co=c_+v_.co*rr.uniform(.72,1.25)
tm=bpy.data.meshes.new('t'); tb.to_mesh(tm); tm.materials.append(plain('葉',(.05,.10,.035),.8,nz=1.6)); s.collection.objects.link(O.new('木2',tm))
# クジラ(シロナガスクジラ、約28m)。頭が+x
def whale(name,loc,rot,k=1.):
    v=[];f=[];N=32
    sec=[(14,.25,.15,.1),(13.2,1.0,.55,.05),(11.5,1.75,1.05,0),(9,2.2,1.55,-.1),(6,2.45,1.95,-.15),(2.5,2.5,2.1,-.1),(-1,2.2,1.95,0),(-4.5,1.65,1.5,.12),(-7.5,1.05,1.05,.25),(-10,.55,.68,.38),(-12,.28,.42,.45),(-13.2,.16,.2,.48)]
    xs=np.linspace(14,-13.2,70); S=np.array(sec)[::-1]
    from numpy import interp
    bend=lambda x:.010*(x-2)**2*(-1 if x<2 else -.25)
    for x in xs:
        w_,h_,z_=[float(interp(x,S[:,0],S[:,i])) for i in(1,2,3)]
        for q in range(N): t=q*math.tau/N; v.append((x,w_*math.cos(t),z_+bend(x)+h_*math.sin(t)))
    for i in range(len(xs)-1):
        for q in range(N): f.append((i*N+q,i*N+(q+1)%N,(i+1)*N+(q+1)%N,(i+1)*N+q))
    f.append(tuple(range(N))); f.append(tuple((len(xs)-1)*N+q for q in reversed(range(N))))
    def fin(P,th):
        b=len(v); n_=len(P); [v.append((p[0],p[1],p[2]+d)) for d in(th,-th) for p in P]; f.append(tuple(b+i for i in range(n_))); f.append(tuple(b+n_+i for i in reversed(range(n_)))); [f.append((b+i,b+n_+i,b+n_+(i+1)%n_,b+(i+1)%n_)) for i in range(n_)]
    zb=.48+bend(-13)
    for q in(1,-1):
        fin([(-12.2,0,zb),(-12.9,1.2*q,zb),(-14.2,2.8*q,zb+.15),(-15.4,3.7*q,zb+.3),(-14.9,2.3*q,zb+.15),(-14.3,1.*q,zb),(-14.0,0,zb)],.07)
        fin([(7.4,2.0*q,-1.1),(6.4,3.3*q,-1.9),(4.8,4.6*q,-2.7),(3.6,5.0*q,-3.0),(4.5,3.6*q,-2.3),(5.5,2.0*q,-1.3)],.10)
    b=len(v); zf=lambda x:.35+bend(x)+.9; v+=[(-6.8,.06,zf(-6.8)),(-8.2,.04,zf(-8.2)+.55),(-8.3,.05,zf(-8.2)-.2),(-6.8,-.06,zf(-6.8)),(-8.2,-.04,zf(-8.2)+.55),(-8.3,-.05,zf(-8.2)-.2)]; f+=[(b,b+1,b+2),(b+5,b+4,b+3),(b,b+3,b+4,b+1),(b+1,b+4,b+5,b+2)]
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); m,n,l=nt(name)
    b_=n.new('ShaderNodeBsdfPrincipled'); b_.inputs['Roughness'].default_value=.55; tc=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1.4; t.inputs['Detail'].default_value=8; l.new(tc.outputs['Object'],t.inputs['Vector']); l.new(ramp(n,l,t.outputs[0],[(.35,(.012,.022,.03)),(.65,(.04,.065,.075))]),b_.inputs['Base Color']); o_=n.new('ShaderNodeOutputMaterial'); l.new(b_.outputs[0],o_.inputs[0])
    me.materials.append(m); o=O.new(name,me); s.collection.objects.link(o); o.location=loc; o.rotation_euler=[math.radians(a) for a in rot]; o.scale=(k,)*3
s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=16; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False
s.render.resolution_x=W; s.render.resolution_y=W*9//16; s.render.resolution_percentage=100; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=E('EXP',0)
cd=bpy.data.cameras.new('c'); cam=O.new('c',cd); s.collection.objects.link(cam); s.camera=cam; cd.lens=E('LENS',17); cd.clip_end=5000; cd.clip_start=.3; cd.shift_y=E('SY',0)
p=V([float(x) for x in os.environ.get('P','40,-215,-300').split(',')]); T=V([float(x) for x in os.environ.get('T','0,0,-250').split(',')]); cam.location=p; cam.rotation_euler=(T-p).to_track_quat('-Z','Y').to_euler()
bpy.context.view_layer.update()
def at(sx,sy,out_=14):
    a=cam.matrix_world.to_3x3(); d=(a@V(((sx-.5)*36,(.5-sy)*36*9/16+cd.shift_y*36,-cd.lens))).normalized(); q=p-V((0,0,CZ)); b=q.dot(d); r_=250+out_; t=-b+math.sqrt(b*b-q.dot(q)+r_*r_); return p+d*t,t
for i,(sx,sy,rz,k_) in enumerate([(.185,.20,24,E('WK',3.9)),(.352,.135,30,E('WK',3.9)*.46)]):
    L_,t_=at(sx,sy,16); print('クジラまで',round(t_)); whale('クジラ%d'%i,L_,(10,-8,rz),k_)
if out.endswith('.exr'):
    s.view_layers[0].use_pass_z=True; s.render.image_settings.media_type='MULTI_LAYER_IMAGE'; s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth='32'
s.render.filepath=out
if out.endswith('.png'): s.render.image_settings.color_depth='16'
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=os.environ['SAVE'])
if not os.environ.get('NOR'): bpy.ops.render.render(write_still=True)
print('建物',len(placed),'面',sum(len(o.data.polygons) for o in O if o.type=='MESH'))
