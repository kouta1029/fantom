# サムネイル用の静止画。blender -b -P thumb.py -- A|B|C 出力.png [標本] [縮小%]   文字も深度計も入れない
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import common;common.VIS=1100.;from common import *
import seamesh as M
A=sys.argv[sys.argv.index('--')+1:];K=A[0];OUT=A[1];SMP=int(A[2]) if len(A)>2 else 96;PC=int(A[3]) if len(A)>3 else 100
S=reset()
def app(n,keep=None):
    with bpy.data.libraries.load(SETS+n+'.blend') as (a,b):b.collections=[c for c in a.collections if keep is None or c in keep];b.worlds=list(a.worlds)
    for c in b.collections:
        if c and not any(c.name in p.children for p in bpy.data.collections):S.collection.children.link(c)
app('海面');app('球体_映画2',('球体',));ob=bpy.data.objects
CFG={'A':dict(cx=.75,cy=.36,dia=.72,dist=1500,el=3),'B':dict(cx=.77,cy=.21,dia=.31,dist=2600,el=2),'C':dict(cx=.73,cy=.54,dia=1.03,dist=1250,el=6)}[K]
W,H=1920,1080;D=CFG['dist'];R=256.;C0=Vector((0,0,-262));el=math.radians(CFG['el']);az=math.radians(200)
f=CFG['dia']*H/2/math.tan(math.asin(R/D));cd=bpy.data.cameras.new('c');cam=ob.new('c',cd);S.collection.objects.link(cam);S.camera=cam;cd.sensor_width=36;cd.lens=f/W*36;cd.clip_end=30000;cd.clip_start=1
P=C0+Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))*D;P.z=min(P.z,-14.);cam.location=P;cam.rotation_mode='QUATERNION';cam.rotation_quaternion=(C0-P).to_track_quat('-Z','Y');cd.shift_x=.5-CFG['cx'];cd.shift_y=(CFG['cy']-.5)*H/W
S.world=bpy.data.worlds['空_昼'];S.world.node_tree.nodes['Background'].inputs[1].default_value=.35
print('カメラ',P,'焦点',cd.lens)
def mats():return [m for m in bpy.data.materials if m.node_tree]
# 水のかすみを弱める: 距離の減衰(-300)を伸ばす
for m in mats():
    for n in m.node_tree.nodes:
        if n.type=='MATH' and n.operation=='DIVIDE' and not n.inputs[1].is_linked and abs(n.inputs[1].default_value+300)<.5:n.inputs[1].default_value=-2600.
        if n.name.startswith('時刻'):n.outputs[0].default_value=13.
        if n.name.startswith('濁り'):n.outputs[0].default_value=.5
def boost(n,k):
    x=bpy.data.materials.get(n)
    if x:
        for q in x.node_tree.nodes:
            if q.name.startswith('点灯'):q.outputs[0].default_value=k
for n,k in(('建物',1.25),('塔',1.45),('灯',1.1),('白い灯',1.1),('床',2.4)):boost(n,k)
# 輪郭: 外の骨組みを、縁ほど青白く光らせる
for n in('骨組み','細い桟'):
    m=bpy.data.materials[n];g=G(m.node_tree);b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED');N=g.vm('NORMALIZE',g.vm('SUBTRACT',g.geo('Position'),(0,0,-262.)));rim=(1.-g.vm('DOT_PRODUCT',N,g.geo('Incoming')).abs()).max(0.)**2.4;g.put(b.inputs['Emission Color'],(.26,.72,.92));g.put(b.inputs['Emission Strength'],rim*(1.1 if n=='骨組み' else .30)+.02)
sea=ob['海面'];v,J=M.surface(P.x,P.y,13,M.waves());sea.data.vertices.foreach_set('co',v.ravel());sea.data.attributes['foam'].data.foreach_set('value',J);sea.data.update();ob['水の奥'].location=P
for o in ob:
    if o.type=='LIGHT':
        if o.name.startswith('太陽'):o.data.energy*=.8
        else:o.data.energy*=2.5
def em(name,c,s,rim=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;m.node_tree.nodes.clear();g=G(m.node_tree);o=g.n('ShaderNodeOutputMaterial');m.node_tree.links.new(g.emis(c,s),o.inputs[0]);return m
if K in'AB':                                 # 縮尺を変えた引きの図: らせんを太く短く、海底は暗い地面
    C_=coll('引きのらせん');Z0,Z1=-522.,-1425.;TU=5.5;R1=200.
    if K=='A':Z1=-1350.;TU=7.2;R1=205.
    def pp(u):a=.4+2*pi*TU*u;r=R1*min(1,.25+u*TU*1.6);return np.array([r*math.cos(a),r*math.sin(a),Z0+(Z1-Z0)*u])
    m=bpy.data.materials.new('引きの管');m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();g=G(nt);o=g.n('ShaderNodeOutputMaterial');uvn=g.n('ShaderNodeUVMap');u,w,_=g.sep(uvn.outputs[0]);cell=(u/9.).floor();r=g.rand(g.xyz(cell,(w*8.).floor(),1.));lit=(w*8.).mod(1.).gt(.50)*(u/9.).mod(1.).gt(.22)*r.gt(.22);rib=(u/72.).mod(1.).lt(.05);nt.links.new(g.emis(g.mixc(rib,g.mixc(lit,(.045,.13,.17),(1.,.40,.11)),(.10,.32,.40)),lit*(r*1.5+.7)+.8),o.inputs[0])
    v=[];fc=[];uv=[];n=16;NN=1600;ln=2*pi*R1*TU
    for i in range(NN+1):
        p=pp(i/NN);t=pp(min(1,i/NN+1e-3))-pp(max(0,i/NN-1e-3));t/=np.linalg.norm(t);e=np.array([p[0],p[1],0.]);e-=t*(e@t);e/=np.linalg.norm(e);b=np.cross(t,e)
        for j in range(n):q=2*pi*j/n;v.append(p+(e*math.cos(q)+b*math.sin(q))*(13 if K=='B' else 15))
    for i in range(NN):
        for j in range(n):fc.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j));uv+=[(i*ln/NN,j/n),(i*ln/NN,(j+1)/n),((i+1)*ln/NN,(j+1)/n),((i+1)*ln/NN,j/n)]
    mesh('引きの管',v,fc,m,C_,uv,True)
    if K=='B':
        rg=np.random.default_rng(3);xs=np.linspace(-3600,3600,260);X,Y=np.meshgrid(xs,xs);Zg=np.full_like(X,Z1-14.)
        for l,h in((1500,46),(600,24),(230,11),(90,5)):
            for _ in range(5):a=rg.uniform(0,6.28);Zg+=h*.5*np.sin((X*math.cos(a)+Y*math.sin(a))*6.283/l+rg.uniform(0,6.28))
        Zg=np.where(np.hypot(X,Y)<420,np.minimum(Zg,Z1-6),Zg);k=260;mesh('引きの海底',np.c_[X.ravel(),Y.ravel(),Zg.ravel()],[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(k-1) for j in range(k-1)],material('引きの泥',(.20,.21,.19),.95,0,noise=.5,nsc=.02,deep=True),C_,smooth=True)
        for i in range(14):a=2*pi*i/14;light(C_,(330*math.cos(a),330*math.sin(a),Z1+45),9e5,(.62,.88,1.),6,900)
        light(C_,(0,0,Z1+120),2.5e6,(1.,.70,.40),20,1200)
R_=S.render;R_.engine='BLENDER_EEVEE';R_.resolution_x,R_.resolution_y=W,H;R_.resolution_percentage=PC;S.eevee.taa_render_samples=SMP;S.eevee.use_shadows=False;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';i_=R_.image_settings;i_.file_format='PNG';i_.color_depth='16';R_.filepath=OUT;bpy.ops.render.render(write_still=True);print('できた',OUT)
