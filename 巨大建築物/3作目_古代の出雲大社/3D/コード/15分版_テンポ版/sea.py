"""霧の海に、流れ着く大木。 sea.py 始め 終わり おき スレッド [小]"""
import bpy,math,random,sys,os,time; import numpy as np; from mathutils import Vector as V,Matrix; T0=time.time()
SM=len(sys.argv)>5; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.samples=10; c.adaptive_threshold=0; S.render.use_persistent_data=True; S.view_settings.view_transform='Standard'
lin=lambda h:tuple(((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in[int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)])+(1,)
def mat(n_,col,r,ns,c2,bs,wet=0):
    m=bpy.data.materials.new(n_); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=r; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=ns; l.new(tc.outputs['Object'],mp.inputs[0]); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=1; t.inputs['Detail'].default_value=6; l.new(mp.outputs[0],t.inputs['Vector']); q=n.new('ShaderNodeValToRGB'); e=q.color_ramp.elements; e[0].position=.35; e[1].position=.68; e[0].color=lin(col); e[1].color=lin(c2); l.new(t.outputs[0],q.inputs[0]); l.new(q.outputs[0],b.inputs['Base Color']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bs; bp.inputs['Distance'].default_value=.06; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
SEA=mat('海','#0B2028',.10,(1.6,1.6,1.6),'#12303A',.25); WD=mat('流木','#1E1711',.42,(.5,5,5),'#5B4937',.9)
me=bpy.data.meshes.new('海'); me.from_pydata([(0,0,0)],[],[]); OC=bpy.data.objects.new('海',me); S.collection.objects.link(OC); mo=OC.modifiers.new('o','OCEAN'); mo.geometry_mode='GENERATE'; mo.repeat_x=mo.repeat_y=5; mo.resolution=mo.viewport_resolution=11; mo.spatial_size=60; mo.size=1; mo.wave_scale=.62; mo.choppiness=1.15; mo.wind_velocity=6.5; mo.wave_scale_min=.02; mo.wave_alignment=.6; mo.wave_direction=.9; me.materials.append(SEA); OC.location=(-150,-60,0)
def tree(k,L_,r0):
    r=random.Random(k); v=[];f=[]; n,s=22,26
    for j in range(s+1):
        t=j/s; R=r0*(1-.42*t)*(1+(.55*max(0,1-t/.07)**2)); 
        for i in range(n): a=i/n*math.tau; q=R*(1+.05*math.sin(3*a+k+t*9)+.035*math.sin(7*a-t*14)); v.append(((t-.5)*L_,q*math.cos(a),q*math.sin(a)+.25*math.sin(t*3+k)))
    for j in range(s):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f+=[tuple(range(n)),tuple(reversed(range(s*n,s*n+n)))]
    for b in range(16):      # 折れた枝の根元
        t=r.uniform(.2,.97); a=r.uniform(0,6.28); R=r0*(1-.42*t); p=V(((t-.5)*L_,R*.8*math.cos(a),R*.8*math.sin(a)+.25*math.sin(t*3+k))); d=(V((r.uniform(.2,.9),math.cos(a),math.sin(a)))).normalized(); l_=r.uniform(.35,1.7); x=d.orthogonal().normalized(); y=d.cross(x); o=len(v); w=r.uniform(.06,.14)
        for q,e in((0,1),(1,.55)): v+=[tuple(p+d*l_*q+(x*math.cos(i/7*6.283)+y*math.sin(i/7*6.283))*w*e) for i in range(7)]
        f+=[(o+i,o+(i+1)%7,o+7+(i+1)%7,o+7+i) for i in range(7)]+[tuple(range(o+7,o+14))]
    me=bpy.data.meshes.new('木'); me.from_pydata([tuple(p) for p in v],[],f); me.materials.append(WD); me.polygons.foreach_set('use_smooth',[len(p.vertices)==4 for p in me.polygons]); return me
M_=[tree(k,30,.78+.06*k) for k in range(3)]; LG=[]; r=random.Random(8)
for i,(x,y,a) in enumerate([(4.,17.,.40),(-12,33,-.25),(19,42,.15),(-4,58,.55),(-34,66,-.1),(32,78,-.4),(5,98,.2),(-26,112,.35),(48,120,.1),(-60,95,.3),(24,150,-.2),(-10,165,.1)]): o=bpy.data.objects.new('木',M_[i%3]); S.collection.objects.link(o); LG.append((o,x,y,a,r.uniform(0,6.28)))
w=bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True; n,l=w.node_tree.nodes,w.node_tree.links; bg=n['Background']; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=lin('#D9CDB8'); e[1].position=.6; e[1].color=lin('#6E8798'); l.new(sp.outputs['Z'],rp.inputs[0]); l.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75
sl=bpy.data.lights.new('日','SUN'); sl.energy=2.2; sl.angle=.06; sl.color=lin('#FFD9A8')[:3]; so=bpy.data.objects.new('日',sl); so.rotation_euler=V((.25,.95,.22)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); S.collection.objects.link(co); S.camera=co; cd.sensor_width=36; cd.clip_start=.05; cd.clip_end=5000
S.render.film_transparent=True; S.render.resolution_x,S.render.resolution_y=(640,360) if SM else (1280,720); S.view_layers[0].use_pass_z=True; S.render.threads_mode='FIXED'; S.render.threads=int(sys.argv[4])
S.render.image_settings.media_type='MULTI_LAYER_IMAGE'; S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='16'
for f in range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])):
    p=('o/' if SM else 'r/')+f's{f:03d}.exr'
    if os.path.exists(p) and not SM: continue
    if time.time()-T0>1500: break
    u=f/24; mo.time=1+u*1.05
    for i,(o,x,y,a,ph) in enumerate(LG): o.location=(x-.35*u,y-.75*u,.30+.16*math.sin(u*1.25+ph)); o.rotation_euler=(.12*math.sin(u*.9+ph),.030*math.sin(u*1.1+ph*2),a+.03*math.sin(u*.5+ph))
    co.location=(0,-1+.55*u,3.1+.12*math.sin(u*1.2)); d=V((-.5,40,2.2))-co.location; co.rotation_euler=(d.to_track_quat('-Z','Y')@__import__('mathutils').Quaternion((0,0,1),.014*math.sin(u*1.05+1))).to_euler(); cd.lens=27
    S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),round(time.time()-T0,1),flush=True)
