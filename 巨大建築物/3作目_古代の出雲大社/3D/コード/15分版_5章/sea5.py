"""霧の海に、流れ着く大木。 sea.py 始め 終わり おき スレッド [小]"""
import bpy,math,random,sys,os,time; import numpy as np; from mathutils import Vector as V,Matrix; T0=time.time()
KD=sys.argv[1]; LIM=float(sys.argv[2]); TS=[float(a[2:]) for a in sys.argv[4:]]; SM=bool(TS); import json; bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles; c.device='CPU'; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.samples=10; c.adaptive_threshold=0; S.render.use_persistent_data=True; S.view_settings.view_transform='Standard'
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
if KD=='W':
    q=[]; t_=0
    while len(q)<96 and t_<9000:
        t_+=1; y=26+300*r.random()**1.15; x=r.uniform(-1,1)*(18+y*.62); a=r.gauss(.12,.30)
        if all(math.hypot((x-x2)*.34,y-y2)>5.6+y*.012 for x2,y2,_ in q): q.append((x,y,a))
    for i,(x,y,a) in enumerate(q): o=bpy.data.objects.new('木',M_[i%3]); S.collection.objects.link(o); LG.append((o,x,y,a,r.uniform(0,6.28)))
else:
    mo.wave_scale=.34; SD=mat('砂','#6E5B45',.75,(.9,2.4,1),'#A08A6A',.35); xs=np.linspace(-130,130,261); ys=np.linspace(-30,40,141); X,Y=np.meshgrid(xs,ys,indexing='ij'); Z=1.55-.085*(Y+6)+.10*np.sin(X*.21+Y*.13)*np.cos(Y*.31-X*.05)+.05*np.sin(X*.9+2*np.sin(Y*.4)); v=np.c_[X.ravel(),Y.ravel(),Z.ravel()]; m_=len(ys); f=[(i*m_+j,(i+1)*m_+j,(i+1)*m_+j+1,i*m_+j+1) for i in range(len(xs)-1) for j in range(m_-1)]; me=bpy.data.meshes.new('砂'); me.from_pydata(v.tolist(),[],f); me.materials.append(SD); me.polygons.foreach_set('use_smooth',[True]*len(f)); S.collection.objects.link(bpy.data.objects.new('砂',me)); gz=lambda x,y:1.55-.085*(y+6)
    for i,(x,y,a) in enumerate([(5,4.5,.18),(-24,8,-.12),(33,9,.10),(-6,11.5,.05),(-52,12.5,.14),(60,14,-.10),(18,16,-.06),(-32,17.5,.09),(46,20.5,.05),(-70,21,-.08),(2,22.,.13),(80,24,.03),(-14,31,.2),(30,36,-.15),(-46,42,.1),(8,52,.3),(-20,66,-.2),(44,60,.2)]): o=bpy.data.objects.new('木',M_[i%3]); S.collection.objects.link(o); o.location=(x,y,(gz(x,y)+.62) if y<25 else .3); o.rotation_euler=(r.uniform(0,6),0 if y>=25 else 0,a)
    act=open('/root/iz2/actors.py').read(); a=act.index('def fuse'); b=act.index('def cloth'); exec(act[a:b]); CL=[mat('麻%d'%k,h_,.95,(9,9,9),h2,.2) for k,(h_,h2) in enumerate((('#8A7C62','#6E654F'),('#6E654F','#544C3C'),('#9A8E78','#7C725E')))]
    def man(k,x,y,rz,up=0.):
        q=random.Random(k); c_=[]; c_+=[((s*.10,0,.86),(s*.12,-.02*s,.45),.10,.08) for s in(-1,1)]+[((s*.12,-.02*s,.45),(s*.13,.02,.06),.075,.055) for s in(-1,1)]+[((0,0,.88),(0,.0,1.30),.15,.17),((-.17,0,1.35),(.17,0,1.35),.08,.08),((0,0,1.4),(0,0,1.5),.06,.06)]
        for s in(-1,1): e=(s*.27,-.10,1.12); h_=(s*.20,-.36,1.36) if (up and s>0) else (s*.25,-.10,.84); c_+=[((s*.19,0,1.35),e,.06,.05),(e,h_,.047,.04)]
        o=fuse('人',c_,.022,CL[k%3],5,[((0,-.01,1.62),(.095,.11,.13))]); o.location=(x,y,gz(x,y)-.02); o.rotation_euler=(0,0,rz); s_=q.uniform(.93,1.03); o.scale=(s_,)*3
    for k,(x,y,rz,up) in enumerate(((-1.2,-1.6,3.0,0),(-2.3,-1.2,2.8,1),(9.5,.6,3.5,0),(10.6,1.0,2.7,0),(-15,3.4,3.3,0),(-17,4.4,.8,0),(24,5.6,3.1,1),(3.6,8.6,3.0,0),(-31,12.4,3.1,0),(40,13.4,2.9,0),(12,12.6,2.4,0))): man(k,x,y,rz,up)
w=bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True; n,l=w.node_tree.nodes,w.node_tree.links; bg=n['Background']; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Generated'],sp.inputs[0]); rp=n.new('ShaderNodeValToRGB'); e=rp.color_ramp.elements; e[0].color=lin('#D9CDB8'); e[1].position=.6; e[1].color=lin('#6E8798'); l.new(sp.outputs['Z'],rp.inputs[0]); l.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.75
sl=bpy.data.lights.new('日','SUN'); sl.energy=2.2; sl.angle=.06; sl.color=lin('#FFD9A8')[:3]; so=bpy.data.objects.new('日',sl); so.rotation_euler=V((.25,.95,.22)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
cd=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cd); S.collection.objects.link(co); S.camera=co; cd.sensor_width=36; cd.clip_start=.05; cd.clip_end=5000
S.render.film_transparent=True; S.render.resolution_x,S.render.resolution_y=(640,360) if SM else (1280,720); S.view_layers[0].use_pass_z=True; S.render.threads_mode='FIXED'; S.render.threads=int(sys.argv[3])
S.render.image_settings.media_type='MULTI_LAYER_IMAGE'; S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='16'
N={'W':131,'V':152}[KD]; fs=[int(t*24) for t in TS] or sorted(set(range(0,N,{'W':4,'V':8}[KD]))|{N-1})
for f in fs:
    p=('o/' if SM else 'k/')+f'{KD}{f:04d}.exr'
    if os.path.exists(p) and not SM: continue
    if time.time()-T0>LIM: break
    u=f/24
    if KD=='W':
        mo.time=1+u*.55
        for i,(o,x,y,a,ph) in enumerate(LG): o.location=(x-.25*u,y-.55*u,.30+.10*math.sin(u*.8+ph)); o.rotation_euler=(.05*math.sin(u*.6+ph),.018*math.sin(u*.8+ph*2),a+.01*math.sin(u*.5+ph))
        e=u/5.5; co.location=(-6+5*e,-6+3*e,8.5+7.5*(e*e*(3-2*e))); d=V((0,78,2))-co.location; cd.lens=25
    else:
        mo.time=3+u*.5; e=u/6.4; co.location=(-6.2+4.4*e,-12.5+1.6*e,3.35+.25*e); d=V((4.5,24,2.6))-co.location; cd.lens=25
    co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); bpy.context.view_layer.update(); json.dump([[list(q) for q in co.matrix_world],cd.lens],open(p[:-3]+'json','w'))
    S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),round(time.time()-T0,1),flush=True)
