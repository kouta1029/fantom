"""2作目サムネイル(新規): 海の中の巨大なガラス球を外から。 city.py 出力.exr 幅 サンプル / 環境変数 P T LENS SEED"""
import bpy,sys,os,math,random,numpy as np
from mathutils import Vector as V
out,W,SPP=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); E=lambda k,d:float(os.environ.get(k,d)); L=lambda k,d:[float(x) for x in os.environ.get(k,d).split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; O=bpy.data.objects; R=random.Random(int(E('SEED',7)))
class N:
    def __init__(q,name):
        q.m=bpy.data.materials.new(name); q.m.use_nodes=True; q.t=q.m.node_tree; q.n=q.t.nodes; q.n.clear(); q.l=q.t.links
    def a(q,t,**k):
        x=q.n.new('ShaderNode'+t)
        for a,b in k.items(): setattr(x,a,b)
        return x
    def set(q,i,v):
        if hasattr(v,'is_output'): q.l.new(v,i)
        else: i.default_value=v
    def M(q,op,*v):
        x=q.a('Math',operation=op); [q.set(x.inputs[i],b) for i,b in enumerate(v)]; return x.outputs[0]
    def xyz(q,*v):
        x=q.a('CombineXYZ'); [q.set(x.inputs[i],b) for i,b in enumerate(v)]; return x.outputs[0]
    def wn(q,*v):
        x=q.a('TexWhiteNoise'); q.l.new(q.xyz(*v),x.inputs[0]); return x.outputs['Value']
    def ramp(q,f,c):
        r=q.a('ValToRGB'); e=r.color_ramp.elements
        while len(e)<len(c): e.new(.5)
        for i,(p,k) in enumerate(c): e[i].position=p; e[i].color=(*k,1)
        q.l.new(f,r.inputs[0]); return r.outputs[0]
    def out(q,sh): o=q.a('OutputMaterial'); q.l.new(sh,o.inputs[0]); return q.m
def plain(name,c,r=.5,em=None,es=0,me=0):
    q=N(name); b=q.a('BsdfPrincipled'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    return q.out(b.outputs[0])
def facade():
    q=N('壁'); M=q.M; uv=q.a('UVMap',uv_map='UV'); sp=q.a('SeparateXYZ'); q.l.new(uv.outputs[0],sp.inputs[0]); u,v=sp.outputs[0],sp.outputs[1]
    at=lambda k:(lambda x:(setattr(x,'attribute_name',k),x.outputs['Fac'])[1])(q.a('Attribute')); bid,lit,sty=at('bid'),at('lit'),at('sty')
    ww=M('ADD',1.0,M('MULTIPLY',sty,1.3)); cu=M('DIVIDE',u,ww); fl=M('DIVIDE',v,2.4); iu,iv=M('FLOOR',cu),M('FLOOR',fl); fu,fv=M('FRACT',cu),M('FRACT',fl)
    r1=q.wn(iu,iv,bid); r2=q.wn(iu,iv,M('ADD',bid,31.7)); rf=q.wn(iv,bid,5.5); rg=q.wn(M('FLOOR',M('DIVIDE',iu,4.)),iv,M('ADD',bid,9.1))
    p=M('ADD',lit,M('MULTIPLY',M('GREATER_THAN',rf,.72),.35)); on=M('LESS_THAN',M('ADD',M('MULTIPLY',r1,.45),M('MULTIPLY',rg,.55)),p)
    mask=M('MULTIPLY',M('MULTIPLY',M('GREATER_THAN',fu,.10),M('LESS_THAN',fu,.90)),M('GREATER_THAN',fv,.26))
    br=M('ADD',.45,M('MULTIPLY',M('POWER',r2,2.),1.7)); br=M('MULTIPLY',br,M('ADD',.55,M('MULTIPLY',fv,.7)))
    e=M('MULTIPLY',M('MULTIPLY',M('ADD',M('MULTIPLY',on,br),.03),mask),E('WIN',1.5))
    h=M('FRACT',M('ADD',M('MULTIPLY',r2,.28),M('MULTIPLY',q.wn(bid,2.,3.),.72)))
    col=q.ramp(h,[(0,(1,.27,.05)),(.4,(1,.38,.10)),(.72,(1,.55,.22)),(.93,(1,.84,.60)),(1,(1,.92,.80))])
    b=q.a('BsdfPrincipled'); q.l.new(col,b.inputs['Emission Color']); q.l.new(e,b.inputs['Emission Strength'])
    mx=q.a('Mix',data_type='RGBA'); q.l.new(q.ramp(q.wn(bid,8.,1.),[(0,(.10,.12,.14)),(.5,(.22,.22,.21)),(1,(.40,.38,.34))]),mx.inputs['A']); mx.inputs['B'].default_value=(.02,.035,.05,1); q.l.new(mask,mx.inputs['Factor']); q.l.new(mx.outputs['Result'],b.inputs['Base Color'])
    q.l.new(M('SUBTRACT',.6,M('MULTIPLY',mask,.48)),b.inputs['Roughness']); return q.out(b.outputs[0])
class Q:
    def __init__(s): s.v=[];s.f=[];s.uv=[];s.at=[]
    def prism(s,P,z0,z1,at=(0,0,0),cap=True,P1=None):
        n=len(P); b=len(s.v); s.v+=[(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in (P1 or P)]; u=0
        for i in range(n):
            j=(i+1)%n; d=math.dist(P[i],P[j]); s.f.append((b+i,b+j,b+n+j,b+n+i)); s.uv+=[(u,z0),(u+d,z0),(u+d,z1),(u,z1)]; s.at.append(at); u+=d
        if cap: s.f.append(tuple(range(b+n,b+2*n))); s.uv+=[(0,0)]*n; s.at.append((at[0],-1,0))
    def make(s,name,m,smooth=False):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); l=me.uv_layers.new(name='UV'); l.data.foreach_set('uv',np.array(s.uv,np.float32).ravel())
        A=np.array(s.at,np.float32)
        for i,k in enumerate(('bid','lit','sty')): a=me.attributes.new(k,'FLOAT','FACE'); a.data.foreach_set('value',A[:,i])
        me.materials.append(m); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update(); o=O.new(name,me); s_=bpy.context.scene.collection.objects.link(o); return o
def shp(cx,cy,a,b,rot,kind,k=1,off=0):
    a=a*k+off; b=b*k+off
    if kind=='box': P=[(-a,-b),(a,-b),(a,b),(-a,b)]
    elif kind=='cut': c=min(a,b)*.35; P=[(-a+c,-b),(a-c,-b),(a,-b+c),(a,b-c),(a-c,b),(-a+c,b),(-a,b-c),(-a,-b+c)]
    else: P=[(a*math.cos(t),b*math.sin(t)) for t in np.linspace(0,math.tau,36,endpoint=False)]
    c,q=math.cos(rot),math.sin(rot); return [(cx+c*x-q*y,cy+q*x+c*y) for x,y in P]
G,SL,RF,CR,RD=Q(),Q(),Q(),Q(),Q(); bid=0; RS=250.
def tower(x,y,a,b,h,rot,kind=None):
    global bid; bid+=1; at=(bid,R.uniform(.34,.66),R.random()); kind=kind or R.choice(['box','box','cut','cut','round'] if h>55 else ['box','box','cut'])
    n=1 if h<40 else R.choice([1,2,3]) if h<100 else R.choice([3,4]); fr=[[1],[.64,.36],[.5,.3,.2],[.42,.28,.18,.12]][n-1]; z=0; k=1
    for i in range(n):
        z1=z+max(1,round(h*fr[i]/3.6))*3.6; G.prism(shp(x,y,a,b,rot,kind,k),z,z1,at)
        for zz in np.arange(z+3.6*6,z1-1,3.6*6): SL.prism(shp(x,y,a,b,rot,kind,k,.5),zz-.3,zz+.5)
        SL.prism(shp(x,y,a,b,rot,kind,k,.7),z1-.2,z1+1.2)
        if h>45 and R.random()<.55: CR.prism(shp(x,y,a,b,rot,kind,k,.85),z1+.1,z1+.75,cap=False)
        z=z1; k*=R.uniform(.68,.82)
    for _ in range(R.randint(1,4)): RF.prism(shp(x+R.uniform(-.4,.4)*a*k,y+R.uniform(-.4,.4)*b*k,R.uniform(1,3),R.uniform(1,3),rot,'box'),z+1,z+R.uniform(3,6))
    if h>125: t=R.uniform(12,24); RF.prism(shp(x,y,.45,.45,rot,'box'),z,z+t); RD.prism(shp(x,y,.8,.8,rot,'box'),z+t,z+t+1.5)
# 中央の塔: なめらかに細くなる
prof=[(0,30),(40,28),(90,24.5),(135,19),(170,12.5),(195,6.5),(210,2.2)]; rr=lambda z:float(np.interp(z,*zip(*prof)))
def star(r,z,o=0): return [((r+o)*(1+.07*math.cos(8*a))*math.cos(a+z*.0045),(r+o)*(1+.07*math.cos(8*a))*math.sin(a+z*.0045)) for a in np.linspace(0,math.tau,96,endpoint=False)]
bid=500
for i in range(58):
    z=i*3.6; G.prism(star(rr(z),z),z,z+3.6,(500,.80,.25),cap=False,P1=star(rr(z+3.6),z+3.6)); SL.prism(star(rr(z),z,.55),z-.22,z+.32)
RF.prism(shp(0,0,.6,.6,0,'box'),205,232); RD.prism(shp(0,0,1.3,1.3,0,'box'),232,235)
# 街区: 放射と環の道。外へ行くほど低い
rings=[(38,56),(62,80),(86,104),(110,127),(133,150),(156,172),(178,194),(200,216)]; pl=[]
for ri,(r0,r1) in enumerate(rings):
    rm=(r0+r1)/2; n=int(math.tau*rm/[23,22,22,21,21,20,20,19][ri]); 
    for i in range(n):
        t=(i+.5)/n*math.tau; 
        if abs(((t+math.pi/2-0.12+math.pi)%math.tau)-math.pi)*rm<9: continue  # 手前の大通り
        if R.random()<.07: continue
        a=math.tau*rm/n*.5*R.uniform(.62,.84); b=(r1-r0)/2*R.uniform(.72,.95)
        hm=[165,150,120,96,70,46,30,18][ri]; h=max(9,hm*R.choice([.45,.65,.8,.95,1.1,1.3])*R.uniform(.88,1.08)); h=min(h,math.sqrt(max(100,240**2-(rm+14)**2))-28)
        tower(rm*math.cos(t),rm*math.sin(t),b,a,h,t); 
G.make('建物',facade()); SL.make('床',plain('床板',(.33,.34,.35),.45)); RF.make('屋上',plain('屋上',(.2,.21,.22),.7)); CR.make('光の帯',plain('光の帯',(.1,.1,.1),.5,(1,.74,.42),E('CR',7))); RD.make('赤灯',plain('赤灯',(.1,0,0),.5,(1,.04,.02),40))
# 地面: 道の灯り、公園
def ground():
    q=N('地面'); M=q.M; g=q.a('NewGeometry'); sp=q.a('SeparateXYZ'); q.l.new(g.outputs['Position'],sp.inputs[0]); x,y=sp.outputs[0],sp.outputs[1]; r=M('SQRT',M('ADD',M('MULTIPLY',x,x),M('MULTIPLY',y,y)))
    road=0.
    for c in(34,59,83,107,130,153,175,197,221): road=M('MAXIMUM',road,M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',r,float(c))),2.6))
    ax=M('ADD',M('MULTIPLY',x,math.cos(.12)),M('MULTIPLY',y,math.sin(.12))); road=M('MAXIMUM',road,M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',ax),6.),M('LESS_THAN',y,0.)))
    t=q.a('TexNoise'); t.inputs['Scale'].default_value=.35; t.inputs['Detail'].default_value=6; q.l.new(g.outputs['Position'],t.inputs['Vector'])
    b=q.a('BsdfPrincipled'); mx=q.a('Mix',data_type='RGBA'); mx.inputs['A'].default_value=(.05,.085,.045,1); mx.inputs['B'].default_value=(.13,.12,.11,1); q.l.new(road,mx.inputs['Factor']); q.l.new(mx.outputs['Result'],b.inputs['Base Color'])
    b.inputs['Emission Color'].default_value=(1,.50,.17,1); q.l.new(M('MULTIPLY',road,M('MULTIPLY',M('POWER',t.outputs[0],1.5),E('ROAD',4.))),b.inputs['Emission Strength']); b.inputs['Roughness'].default_value=.5; return q.out(b.outputs[0])
D=Q(); D.prism(shp(0,0,236,236,0,'round'),-6,0); d=D.make('地盤',ground()); ED=Q(); ED.prism(shp(0,0,236.5,236.5,0,'round'),-2.6,-1,cap=False); ED.make('縁',plain('縁灯',(.1,.1,.1),.5,(1,.72,.4),9))
# 街灯と木
import bmesh
tb=bmesh.new(); lb=Q()
for c in(34,59,83,107,130,153,175,197,221):
    for i in range(int(math.tau*c/13)):
        t=i*13/c; 
        for o in(-4.2,4.2): lb.prism(shp((c+o)*math.cos(t),(c+o)*math.sin(t),.5,.5,0,'box'),5,6)
        if R.random()<.6:
            for _ in range(3):
                h=R.uniform(3,5.5); vs=bmesh.ops.create_icosphere(tb,subdivisions=1,radius=h*.45)['verts']; q=V(((c+5.5)*math.cos(t+.03)+R.uniform(-1.5,1.5),(c+5.5)*math.sin(t+.03)+R.uniform(-1.5,1.5),h*.8))
                for v in vs: v.co=q+v.co*R.uniform(.75,1.2)
lb.make('街灯',plain('街灯',(.1,.1,.1),.5,(1,.66,.32),60)); tm=bpy.data.meshes.new('木'); tb.to_mesh(tm); tm.materials.append(plain('葉',(.06,.12,.04),.8)); s.collection.objects.link(O.new('木',tm))
# 球: 骨とガラス
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=int(E('SUB',3)),radius=RS); fm=bpy.data.meshes.new('骨'); bm.to_mesh(fm); fo=O.new('骨',fm); s.collection.objects.link(fo); mo=fo.modifiers.new('w','WIREFRAME'); mo.thickness=E('FR',2.0); mo.use_even_offset=False; fm.materials.append(plain('骨',(.42,.50,.55),.3,me=.6))
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=7,radius=RS+1); gm=bpy.data.meshes.new('ガラス'); bm.to_mesh(gm); gm.polygons.foreach_set('use_smooth',[True]*len(gm.polygons)); go=O.new('ガラス',gm); s.collection.objects.link(go)
q=N('ガラス'); lw=q.a('LayerWeight'); lw.inputs[0].default_value=.5; f=lw.outputs['Facing']; tr=q.a('BsdfTransparent'); tr.inputs[0].default_value=(.93,.98,1,1); gl=q.a('BsdfGlossy'); gl.inputs['Roughness'].default_value=.04; mx=q.a('MixShader'); bf=q.a('NewGeometry').outputs['Backfacing']; fr=q.M('SUBTRACT',1.,bf)
q.l.new(q.M('MULTIPLY',fr,q.M('ADD',.025,q.M('MULTIPLY',q.M('POWER',f,4.),.55))),mx.inputs[0]); q.l.new(tr.outputs[0],mx.inputs[1]); q.l.new(gl.outputs[0],mx.inputs[2])
em=q.a('Emission'); em.inputs[0].default_value=(.10,.55,.95,1); q.l.new(q.M('MULTIPLY',fr,q.M('MULTIPLY',q.M('POWER',f,5.),E('RIM',1.5))),em.inputs[1]); ad=q.a('AddShader'); q.l.new(mx.outputs[0],ad.inputs[0]); q.l.new(em.outputs[0],ad.inputs[1]); gm.materials.append(q.out(ad.outputs[0])); go.visible_shadow=False
# 海
w=bpy.data.worlds.new('海'); s.world=w; w.use_nodes=True; q=N('x'); q.t=w.node_tree; q.n=q.t.nodes; q.l=q.t.links; q.n.clear(); tc=q.a('TexCoord'); sp=q.a('SeparateXYZ'); q.l.new(tc.outputs['Generated'],sp.inputs[0]); z=sp.outputs[2]
c=q.ramp(q.M('MULTIPLY_ADD',z,.5,.5),[(0,(.0003,.003,.012)),(.45,(.001,.012,.04)),(.58,(.004,.06,.15)),(.75,(.015,.22,.42)),(1,(.10,.62,.85))]); bg=q.a('Background'); q.l.new(c,bg.inputs[0]); bg.inputs[1].default_value=E('SEA',1.); o=q.a('OutputWorld'); q.l.new(bg.outputs[0],o.inputs[0])
ld=bpy.data.lights.new('上','SUN'); ld.energy=E('SUN',1.6); ld.color=(.35,.75,1); ld.angle=.35; lo=O.new('上',ld); lo.visible_glossy=False; lo.rotation_euler=(math.radians(28),math.radians(-24),0); s.collection.objects.link(lo)
# 潜水艇(約13m)。頭が+x
def sub(loc,yaw,pitch,k):
    P=[]; sec=[(-6.5,.35),(-5.5,.75),(-4,1.25),(-2,1.6),(1,1.7),(3,1.6),(4.4,1.35)]; S=Q()
    def lathe(sec,m,name,cap=True,sg=40):
        v=[];f=[]
        for x,r in sec: v+=[(x,r*math.cos(t),r*math.sin(t)) for t in np.linspace(0,math.tau,sg,endpoint=False)]
        for i in range(len(sec)-1):
            for j in range(sg): f.append((i*sg+j,i*sg+(j+1)%sg,(i+1)*sg+(j+1)%sg,(i+1)*sg+j))
        f+= [tuple(range(sg)),tuple(range((len(sec)-1)*sg,len(sec)*sg))]; me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=O.new(name,me); s.collection.objects.link(o); return o
    yl=plain('艇の黄',(.62,.24,.015),.28); dk=plain('艇の黒',(.03,.035,.04),.4,me=.5); wa=plain('艇の窓',(.1,.1,.1),.1,(1,.72,.38),9); hl=plain('前灯',(.1,.1,.1),.2,(.85,.95,1),260)
    xs=np.linspace(-6.5,4.4,40); hull=[(x,float(np.interp(x,*zip(*sec)))) for x in xs]; ob=[lathe(hull,yl,'艇'),lathe([(4.4+1.3*math.sin(a),1.33*math.cos(a)) for a in np.linspace(0,1.5,10)],wa,'前の窓'),lathe([(4.25,1.45),(4.6,1.45)],dk,'枠'),lathe([(-7.4,1.05),(-6.3,1.15)],dk,'後ろの輪')]
    def bx(c,d,m,n):
        b=Q(); b.prism([(c[0]-d[0],c[1]-d[1]),(c[0]+d[0],c[1]-d[1]),(c[0]+d[0],c[1]+d[1]),(c[0]-d[0],c[1]+d[1])],c[2]-d[2],c[2]+d[2]); o=b.make(n,m); mo=o.modifiers.new('b','BEVEL'); mo.width=min(d)*.5; mo.segments=3; ob.append(o)
    bx((-.3,0,2.2),(1.7,.75,.9),yl,'塔'); bx((-5.2,0,0),(.8,2.4,.10),yl,'ひれ'); bx((-5.2,0,.6),(.8,.10,2.0),yl,'舵'); bx((.5,1.4,-1.75),(3.2,.28,.28),dk,'脚'); bx((.5,-1.4,-1.75),(3.2,.28,.28),dk,'脚2')
    for y in(-1.,1.): bx((4.3,y,-1.6),(.25,.3,.3),hl,'灯')
    for x in(-1.5,.3,2.1):
        for sg in(-1,1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.42,location=(x,sg*1.52,.35)); o=bpy.context.object; o.scale=(1,.35,1); o.data.materials.append(wa); ob.append(o)
    e=O.new('艇の親',None); s.collection.objects.link(e)
    for o in ob: o.parent=e
    # 光の筋
    v=[(4.6,0,-1.5)]+[(4.6+48,8*math.cos(t),-5+8*math.sin(t)) for t in np.linspace(0,math.tau,48,endpoint=False)]; me=bpy.data.meshes.new('筋'); me.from_pydata(v,[],[(0,i+1,(i+1)%48+1) for i in range(48)]); me.polygons.foreach_set('use_smooth',[True]*48)
    q=N('筋'); tc=q.a('TexCoord'); sp=q.a('SeparateXYZ'); q.l.new(tc.outputs['Object'],sp.inputs[0]); fx=q.M('DIVIDE',q.M('SUBTRACT',sp.outputs[0],4.6),48.); lw=q.a('LayerWeight'); lw.inputs[0].default_value=.5; em=q.a('Emission'); em.inputs[0].default_value=(.6,.88,1,1)
    q.l.new(q.M('MULTIPLY',q.M('MULTIPLY',q.M('POWER',q.M('MAXIMUM',q.M('SUBTRACT',1.,fx),0.),2.2),q.M('POWER',q.M('SUBTRACT',1.,lw.outputs['Facing']),1.5)),E('BEAM',.45)),em.inputs[1]); tr=q.a('BsdfTransparent'); ad=q.a('AddShader'); q.l.new(tr.outputs[0],ad.inputs[0]); q.l.new(em.outputs[0],ad.inputs[1]); me.materials.append(q.out(ad.outputs[0])); o=O.new('筋',me); o.visible_shadow=False; s.collection.objects.link(o); o.parent=e
    kl=bpy.data.lights.new('艇の光','AREA'); kl.energy=E('KEY',5000)*k*k; kl.size=8; kl.color=(.6,.85,1); ko=O.new('艇の光',kl); s.collection.objects.link(ko); ko.parent=e; ko.location=(3,0,14)
    e.location=loc; e.rotation_euler=(0,math.radians(pitch),math.radians(yaw)); e.scale=(k,)*3
cd=bpy.data.cameras.new('c'); cam=O.new('c',cd); s.collection.objects.link(cam); s.camera=cam; p,T=V(L('P','0,-560,150')),V(L('T','0,0,105')); cam.location=p; cam.rotation_euler=(T-p).to_track_quat('-Z','Y').to_euler(); cd.lens=E('LENS',30); cd.clip_start=1; cd.clip_end=6000; bpy.context.view_layer.update()
sx,sy,ds,yaw,pit,k=L('SB','.13,.60,150,38,4,1'); d=(cam.matrix_world.to_3x3()@V(((sx-.5)*36,(.5-sy)*20.25,-cd.lens))).normalized(); sub(p+d*ds,yaw,pit,k)
s.render.engine='CYCLES'; c=s.cycles; c.samples=SPP; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=True; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transparent_max_bounces=16; c.sample_clamp_indirect=4
s.render.resolution_x=W; s.render.resolution_y=W*9//16; s.view_layers[0].use_pass_z=True; im=s.render.image_settings; im.media_type='MULTI_LAYER_IMAGE'; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='32'; s.render.filepath=out
bpy.ops.render.render(write_still=True); print('面',sum(len(o.data.polygons) for o in O if o.type=='MESH'))
