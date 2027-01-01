import sys; sys.path.insert(0,'/home/claude/w/h')
from human import *
def start(film=True,threads=4):
    s=reset(); s.render.film_transparent=film; s.render.threads_mode='FIXED'; s.render.threads=threads; return s
def world(col,e):
    b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=srgb(col); b.inputs[1].default_value=e
def png(path,w,spp,exp=0,look=None):
    s=bpy.context.scene; s.render.resolution_x=w; s.render.resolution_y=w*9//16; s.cycles.samples=spp; s.view_settings.exposure=exp
    if look: s.view_settings.look=look
    i=s.render.image_settings; i.file_format='PNG'; i.color_mode='RGBA'; i.color_depth='8'; i.compression=15; s.render.filepath=path
    t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',path,round(time.time()-t,1),flush=True)
def imgmat(name,path,emit=0,rough=.8):
    m=mat(name,'#808080',rough); n,l=nodes(m); t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); b=n['Principled BSDF']; l.new(t.outputs[0],b.inputs['Base Color']); return m,t
TX='/home/claude/w/tex/'
def earth(R,loc,rot,cloud=True):
    m,t=imgmat('earth',TX+'package/example/img/earth-blue-marble.jpg',rough=.75); n,l=nodes(m); b=n['Principled BSDF']; w=n.new('ShaderNodeTexImage'); w.image=bpy.data.images.load(TX+'package/example/img/earth-water.png'); w.image.colorspace_settings.name='Non-Color'
    mr=n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.85; mr.inputs['To Max'].default_value=.33; l.new(w.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],b.inputs['Roughness'])
    h=n.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=1.25; h.inputs['Value'].default_value=1.7; l.new(t.outputs[0],h.inputs['Color']); l.new(h.outputs[0],b.inputs['Base Color'])
    tp=n.new('ShaderNodeTexImage'); tp.image=bpy.data.images.load(TX+'package/example/img/earth-topology.png'); tp.image.colorspace_settings.name='Non-Color'; bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=R*.01; l.new(tp.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    def sph(nm,r,m):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=192,ring_count=96,radius=r,location=loc); o=bpy.context.object; o.name=nm; o.rotation_euler=rot; bpy.ops.object.shade_smooth(); o.data.materials.append(m); return o
    e=sph('earth',R,m)
    if cloud:
        c,t=imgmat('cloud',TX+'earth_clouds_1024.png'); n,l=nodes(c); b=n['Principled BSDF']; [l.remove(q) for q in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(1,1,1,1); t.interpolation='Cubic'
        nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=26/R; nz.inputs['Detail'].default_value=12; tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],nz.inputs['Vector']); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=1.5; mu.inputs[2].default_value=.22; l.new(nz.outputs[0],mu.inputs[0]); m2=n.new('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.use_clamp=True; l.new(mu.outputs[0],m2.inputs[0]); l.new(t.outputs['Alpha'],m2.inputs[1]); l.new(m2.outputs[0],b.inputs['Alpha']); sph('cloud',R*1.006,c)
    # 大気: 縁で青く光る
    a=bpy.data.materials.new('air'); a.use_nodes=True; n,l=nodes(a); n.clear(); o=n.new('ShaderNodeOutputMaterial'); lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; r=n.new('ShaderNodeValToRGB'); E=r.color_ramp.elements; E[0].position=.45; E[0].color=(0,0,0,1); E[1].position=.93; E[1].color=(1,1,1,1); z=E.new(1.); z.color=(0,0,0,1); l.new(lw.outputs['Facing'],r.inputs[0]); em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=srgb('#4FA8FF'); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=1.6; l.new(r.outputs[0],mu.inputs[0]); l.new(mu.outputs[0],em.inputs[1]); t=n.new('ShaderNodeBsdfTransparent'); ad=n.new('ShaderNodeAddShader'); l.new(em.outputs[0],ad.inputs[0]); l.new(t.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],o.inputs[0]); sph('air',R*1.03,a); return e
