"""1-8 の後半: 石畳の下の土。カメラの前の土の壁を、下へ降りていく。 soil.py 秒数の上限 [コマ...]"""
import sys,os,time; T0=time.time()
from base import *
from plan import *
bpy.ops.object.select_all(action='DESELECT'); S.world.node_tree.nodes['Background'].inputs[1].default_value=.02; sl_.energy=0
r=np.random.default_rng(8)
m=bpy.data.materials.new('土'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); se=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],se.inputs[0])
nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.4; nz.inputs['Detail'].default_value=5; l.new(tc.outputs['Object'],nz.inputs['Vector']); ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=.22; l.new(nz.outputs[0],ma.inputs[0]); l.new(se.outputs['Z'],ma.inputs[2])
mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-1.9; mr.inputs['From Max'].default_value=.1; l.new(ma.outputs[0],mr.inputs['Value']); cr=n.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; cr.color_ramp.interpolation='EASE'
cols=((0,'#1C1A17'),(.22,'#2A2824'),(.34,'#4A443A'),(.46,'#33291F'),(.58,'#5B4B37'),(.70,'#403020'),(.82,'#6B583F'),(1,'#3A2D20')); e[0].position=0; e[0].color=lin(cols[0][1]); e[1].position=1; e[1].color=lin(cols[-1][1])
for p,q in cols[1:-1]: x=e.new(p); x.color=lin(q)
l.new(mr.outputs[0],cr.inputs[0]); n2=n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=38; n2.inputs['Detail'].default_value=8; n2.inputs['Roughness'].default_value=.75; l.new(tc.outputs['Object'],n2.inputs['Vector']); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.85; m2=n.new('ShaderNodeMapRange'); m2.inputs['From Min'].default_value=.3; m2.inputs['From Max'].default_value=.7; m2.inputs['To Min'].default_value=.45; m2.inputs['To Max'].default_value=1.45; l.new(n2.outputs[0],m2.inputs['Value']); l.new(cr.outputs[0],mx.inputs['A']); l.new(m2.outputs[0],mx.inputs['B']); l.new(mx.outputs['Result'],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.62
bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.012; l.new(n2.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
xs=np.linspace(-2.4,2.4,420); zs=np.linspace(-2.6,.02,230); v=[(x,.05*MN.fractal(V((x*2.2,1,z*3)),1,2,5)+.012*MN.noise(V((x*17,3,z*17))),z) for x in xs for z in zs]; M_=len(zs); f=[(i*M_+j,(i+1)*M_+j,(i+1)*M_+j+1,i*M_+j+1) for i in range(len(xs)-1) for j in range(M_-1)]
me=bpy.data.meshes.new('壁'); me.from_pydata(v,[],f); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(f)); S.collection.objects.link(bpy.data.objects.new('壁',me))
PB=flat('小石','#4A4034',.6,0,2.2,.10,'#8A7A62'); import bmesh
peb=[]
for k in range(5):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    for q in bm.verts: q.co*=1+.22*MN.noise(q.co*.9+V((k*9,0,0))); q.co.z*=.6; q.co.x*=1.15
    me=bpy.data.meshes.new(f'石{k}'); bm.to_mesh(me); bm.free(); me.materials.append(PB); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); peb.append(me)
for _ in range(1500):
    z=-abs(r.beta(1.2,1.5))*2.5; big=r.random()<.05 or (-.95<z<-.78 and r.random()<.6); s=r.uniform(.03,.075) if big else r.uniform(.006,.022); o=bpy.data.objects.new('石',peb[r.integers(5)]); x_=r.uniform(-2,2); o.location=(x_,.05*MN.fractal(V((x_*2.2,1,z*3)),1,2,5)+s*r.uniform(-.25,.45),z); o.scale=(s,s,s); o.rotation_euler=(r.normal(0,.35),r.normal(0,.35),r.uniform(0,6)); S.collection.objects.link(o)
st_=B('石畳',flat('石','#77736A',.7,0,8,.5,'#A8A397')); [st_.box((-2.4+i*1.2,-.3,-.03),(1.18,.75,.16)) for i in range(5)]; st_.done()
rt=B('根',flat('根','#4A3422',.8))
for _ in range(26):
    p=V((r.uniform(-1.8,1.8),-.02,-.12)); 
    for j in range(7): q=p+V((r.normal(0,.05),r.normal(0,.008),-r.uniform(.03,.10))); rt.log(p,q,.0055*(1-j/8),.0055*(1-(j+1)/8),6,1); p=q
rt.done()
la=bpy.data.lights.new('灯','AREA'); la.size=.5; la.color=(1,.80,.58); L_=bpy.data.objects.new('灯',la); S.collection.objects.link(L_); tl=bpy.data.lights.new('上','AREA'); tl.size=3.; tl.energy=26; tl.color=(.75,.86,1); T_=bpy.data.objects.new('上',tl); T_.location=(0,-1.1,.9); S.collection.objects.link(T_)
S0=CUT['1-8'][0]+round(SOIL*24); S1=CUT['1-8'][1]
def setc(f):
    u=(f-S0)/24; T=(S1-S0)/24; h=u/T; h=h*(1.7-.7*h); z=-.12-1.18*h; co.location=(.05*math.sin(u),-1.25,z+.06); co.rotation_euler=(math.radians(90-3-5*h),0,0); cd.lens=30; L_.location=(-.75,-1.05,z+.55); L_.rotation_euler=(V((.1,0,z-.1))-L_.location).to_track_quat('-Z','Y').to_euler(); la.energy=9*min(1,u/.6)*(1-.93*max(0,min(1,(u-T+1.1)/1.0)))
    setfog(co.location,den=0.,base=0.)
S.cycles.samples=6; S.cycles.adaptive_threshold=0; S.render.resolution_x=1280; S.render.resolution_y=720; S.render.image_settings.file_format='OPEN_EXR'
if __name__=='__main__':
    os.makedirs('s',exist_ok=True)
    for f in ([int(a) for a in sys.argv[2:]] or range(S0,S1)):
        p=f's/{f:04d}.exr'
        if os.path.exists(p): continue
        if time.time()-T0>float(sys.argv[1]): break
        setc(f); S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',f,round(time.time()-q,1),flush=True)
