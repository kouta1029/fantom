import bpy,math,sys,random
from mathutils import Vector
out,mode=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
random.seed(4)
def mat(n,c,r,m):
    x=bpy.data.materials.new(n);x.use_nodes=True;b=x.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
    nt=x.node_tree;no=nt.nodes.new('ShaderNodeTexNoise');no.inputs['Scale'].default_value=3;no.inputs['Detail'].default_value=8
    mx=nt.nodes.new('ShaderNodeMixRGB');mx.blend_type='MULTIPLY';mx.inputs[0].default_value=.45;mx.inputs[1].default_value=(*c,1)
    nt.links.new(no.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],b.inputs['Base Color']);return x
P=mat('panel',(.55,.56,.57),.55,.35);M=mat('membrane',(.80,.78,.73),.8,0);D=mat('dark',(.07,.075,.085),.6,.3);R=mat('rad',(.75,.76,.78),.5,.1)
root=bpy.data.objects.new('root',None);S.collection.objects.link(root)
def add(o,m,bev=.02):
    o.data.materials.append(m);o.parent=root
    if bev:
        b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=2
    return o
def hexp(x,y,z,r,h,m,bev=.03,v=6):
    bpy.ops.mesh.primitive_cylinder_add(vertices=v,radius=r,depth=h,location=(x,y,z));return add(bpy.context.object,m,bev)
def box(x,y,z,sx,sy,sz,rz,m):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=(0,0,rz));o=bpy.context.object;o.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False);return add(o,m,.01)
def module(x,y,z,r,h):
    hexp(x,y,z,r*.93,h,D,0)
    n=3
    for k in range(6):          # 側面パネル
        a=math.radians(30+60*k);d=r*math.cos(math.pi/6)*.97
        for j in range(n):
            zz=z-h/2+h*(j+.5)/n
            box(x+d*math.cos(a),y+d*math.sin(a),zz,.07,r*.93,h/n*.93,a,M if (j==1 and k%2==0) else P)
    for s in(1,-1):
        hexp(x,y,z+s*h/2,r*.98,.1,P); hexp(x,y,z+s*(h/2+.09),r*.55,.12,M if s>0 else D)
module(0,0,0,1.05,3.4)
for k in range(6):
    a=math.radians(60*k+30);module(2.0*math.cos(a),2.0*math.sin(a),0.25*(-1)**k,1.0,2.1)
    hexp(1.1*math.cos(a),1.1*math.sin(a),0,.25,.4,D,0,12)
for s in(1,-1):
    hexp(0,0,s*2.0,.62,.7,P); hexp(0,0,s*2.5,.36,.5,D,.01,16); hexp(0,0,s*2.85,.2,.35,P,.01,16)
for a in(20,200):               # 放熱板
    a=math.radians(a)
    for j in range(3):
        d=3.7+j*.82;box(d*math.cos(a),d*math.sin(a),0,.76,.04,1.5,a,R)
    box(3.9*math.cos(a),3.9*math.sin(a),0,2.6,.07,.07,a,D)
for i in range(46):             # 点検用の突起
    k=random.randrange(6);a=math.radians(60*k+30);t=random.uniform(0,6.28)
    box(2*math.cos(a)+.8*math.cos(t),2*math.sin(a)+.8*math.sin(t),random.choice((1,-1))*1.2+.25*(-1)**k,random.uniform(.08,.22),random.uniform(.08,.2),random.uniform(.08,.25),t,random.choice((P,D,R)))
sun=bpy.data.lights.new('s','SUN');sun.energy=5.5;sun.angle=.01;so=bpy.data.objects.new('s',sun);so.rotation_euler=(math.radians(55),0,math.radians(-48));S.collection.objects.link(so)
f=bpy.data.lights.new('e','SUN');f.energy=.35;f.color=(.55,.72,1);fo=bpy.data.objects.new('e',f);fo.rotation_euler=(math.radians(170),0,0);S.collection.objects.link(fo)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(.03,.035,.045,1)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.lens=56
co.location=(0,-19,-4.2);co.rotation_euler=(Vector((0,0,0))-co.location).to_track_quat('-Z','Y').to_euler()
root.rotation_euler=(0,0,.1);root.keyframe_insert('rotation_euler',frame=1);root.rotation_euler=(0,0,.62);root.keyframe_insert('rotation_euler',frame=140)
S.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in S.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
S.render.film_transparent=True;S.render.resolution_x=1100;S.render.resolution_y=900;S.eevee.taa_render_samples=32
S.view_settings.view_transform='AgX';S.render.image_settings.file_format='PNG';S.render.image_settings.color_mode='RGBA'
S.render.filepath=out
if mode=='still': S.frame_set(60);S.render.filepath=out+'test.png';bpy.ops.render.render(write_still=True)
else: S.frame_start=1;S.frame_end=140;bpy.ops.render.render(animation=True)
