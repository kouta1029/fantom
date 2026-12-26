import bpy,math,sys
out,mode=sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
bpy.ops.mesh.primitive_plane_add();o=bpy.context.object
m=o.modifiers.new('o','OCEAN');m.geometry_mode='GENERATE';m.repeat_x=m.repeat_y=7;m.resolution=m.viewport_resolution=14;m.spatial_size=60;m.size=1
m.wave_scale=.9;m.wind_velocity=7;m.choppiness=.9;m.wave_alignment=.3
m.time=1;m.keyframe_insert('time',frame=1);m.time=1+260/24*.75;m.keyframe_insert('time',frame=261)
for l in (o.modifiers['o'].id_data.animation_data.action.layers[0].strips[0].channelbags[0].fcurves if hasattr(o.animation_data.action,'layers') else o.animation_data.action.fcurves):
    for k in l.keyframe_points:k.interpolation='LINEAR'
bpy.ops.object.shade_smooth()
x=bpy.data.materials.new('w');x.use_nodes=True;nt=x.node_tree;b=nt.nodes['Principled BSDF']
b.inputs['Base Color'].default_value=(.006,.035,.06,1);b.inputs['Roughness'].default_value=.12;b.inputs['IOR'].default_value=1.33
n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=2.2;n.inputs['Detail'].default_value=7
tc=nt.nodes.new('ShaderNodeTexCoord');nt.links.new(tc.outputs['Object'],n.inputs[0]);bp=nt.nodes.new('ShaderNodeBump');bp.inputs['Strength'].default_value=.16
nt.links.new(n.outputs[0],bp.inputs['Height']);nt.links.new(bp.outputs[0],b.inputs['Normal'])
# 遠景を空気に溶かす
cd=nt.nodes.new('ShaderNodeCameraData');mr=nt.nodes.new('ShaderNodeMapRange');mr.inputs[1].default_value=60;mr.inputs[2].default_value=330;mr.inputs[4].default_value=.8
em=nt.nodes.new('ShaderNodeEmission');em.inputs[0].default_value=(.30,.42,.50,1);mx=nt.nodes.new('ShaderNodeMixShader')
nt.links.new(cd.outputs['View Distance'],mr.inputs[0]);nt.links.new(mr.outputs[0],mx.inputs[0]);nt.links.new(b.outputs[0],mx.inputs[1]);nt.links.new(em.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],nt.nodes['Material Output'].inputs[0])
o.data.materials.append(x)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;wn=w.node_tree;tg=wn.nodes.new('ShaderNodeTexCoord');sp=wn.nodes.new('ShaderNodeSeparateXYZ');cr=wn.nodes.new('ShaderNodeValToRGB')
wn.links.new(tg.outputs['Generated'],sp.inputs[0]);wn.links.new(sp.outputs[2],cr.inputs[0]);wn.links.new(cr.outputs[0],wn.nodes['Background'].inputs[0])
e=cr.color_ramp.elements;e[0].position=0;e[0].color=(.42,.55,.62,1);e[1].position=.7;e[1].color=(.07,.17,.30,1);k=cr.color_ramp.elements.new(.12);k.color=(.28,.44,.56,1)
sun=bpy.data.lights.new('s','SUN');sun.energy=2;sun.angle=.02;so=bpy.data.objects.new('s',sun);so.rotation_euler=(math.radians(50),0,math.radians(25));S.collection.objects.link(so)
c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;c.lens=32;c.clip_end=3000
co.location=(210,15,11);co.rotation_euler=(math.radians(82),0,0)
S.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in S.render.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
S.render.resolution_x=1920;S.render.resolution_y=1080;S.eevee.taa_render_samples=12;S.view_settings.view_transform='AgX'
S.render.image_settings.file_format='JPEG';S.render.image_settings.quality=95
if mode=='still': S.frame_set(60);S.render.filepath=out+'test.jpg';bpy.ops.render.render(write_still=True);print('BOUNDS',[tuple(v) for v in (o.bound_box[0],o.bound_box[6])])
else: S.frame_start=1;S.frame_end=250;S.render.filepath=out;bpy.ops.render.render(animation=True)
