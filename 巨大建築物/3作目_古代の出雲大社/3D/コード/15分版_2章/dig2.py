"""第2章の、土の中の新しい絵。M:勾玉と土器 / S:詰め石 / W:年輪 / N:釘 / B:鉄の帯。 dig.py 秒数の上限 スレッド 場面… | t=場面:秒"""
import sys,os,time,json; T0=time.time(); ARG=sys.argv[:]; os.chdir('/root/iz2'); sys.path[:0]=['/root/iz2']; sys.argv=['x']
from actors import *
te=[a[2:] for a in ARG[3:] if a[:2]=='t=']; CS=[a.split(':')[0] for a in te] or ARG[3:]
LEN={'M':182,'S':140,'W':104,'N':96,'B':96}; STEP={'M':8,'S':1,'W':8,'N':2,'B':4}
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a)))); lp=lambda a,b,k:tuple(x+(y-x)*k for x,y in zip(a,b))
S.cycles.transparent_max_bounces=8; full=lambda p:np.ones_like(p['X'])
def area(name,p,q,e,size,col):
    l=bpy.data.lights.new(name,'AREA'); l.energy=e; l.size=size; l.color=lin(col)[:3]; o=bpy.data.objects.new(name,l); S.collection.objects.link(o); o.location=p; o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler(); return l,o
def rust():
    m=bpy.data.materials.new('さび'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; ge=n.new('ShaderNodeNewGeometry'); t=nd(n,'ShaderNodeTexNoise',Scale=60,Detail=9,Roughness=.72); t2=nd(n,'ShaderNodeTexNoise',Scale=14,Detail=5); [l.new(ge.outputs['Position'],x.inputs['Vector']) for x in(t,t2)]; r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.32; e[0].color=lin('#1C1412'); e[1].position=.72; e[1].color=lin('#6B4029'); x=e.new(.5); x.color=lin('#38241B'); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Metallic'].default_value=.55; q=nd(n,'ShaderNodeMapRange',From_Min=.35,From_Max=.65,To_Min=.35,To_Max=.8); l.new(t2.outputs[0],q.inputs['Value']); l.new(q.outputs[0],b.inputs['Roughness']); a=n.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.5; l.new(t.outputs[0],a.inputs[0]); l.new(t2.outputs[0],a.inputs[2]); bp=nd(n,'ShaderNodeBump',Strength=.9,Distance=.006); l.new(a.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
if set(CS)&{'M','S','W'}: Gd=Ground()
if 'M' in CS:
    MC=np.array([.55,-1.5]); pz=Gd.p[0]; i0=np.argmin(np.hypot(pz['X']-MC[0],pz['Y']-MC[1])); GZ=float(pz['Z'][i0])
    jd=bpy.data.materials.new('ひすい'); jd.use_nodes=True; b=jd.node_tree.nodes['Principled BSDF']; n,l=jd.node_tree.nodes,jd.node_tree.links; t=nd(n,'ShaderNodeTexNoise',Scale=70,Detail=4); tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],t.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.35; e[0].color=lin('#0F3F2A'); e[1].position=.7; e[1].color=lin('#4E9A6E'); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.20; b.inputs['Emission Color'].default_value=lin('#2FA468'); b.inputs['Emission Strength'].default_value=.02
    c=[]; pr=None
    for i in range(15):
        t_=i/14; a=math.radians(200-215*t_); R_=.0125; p=V((R_*math.cos(a),R_*math.sin(a),0)); rr=.0088*(1-t_)**.55+.0030
        if pr: c.append((pr[0],p,pr[1],rr))
        pr=(p,rr)
    mg=fuse('勾玉',c,.0007,jd,8); cu=bpy.data.meshes.new('孔'); import bmesh; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=.0023,radius2=.0019,depth=.06); bm.to_mesh(cu); bm.free(); co_=bpy.data.objects.new('孔',cu); S.collection.objects.link(co_); a=math.radians(200); co_.location=(.0125*math.cos(a),.0125*math.sin(a),0); co_.hide_render=True; m_=mg.modifiers.new('b','BOOLEAN'); m_.object=co_; m_.operation='DIFFERENCE'; co_.parent=mg
    mg.location=(MC[0],MC[1],GZ+.006); mg.scale=(1.5,1.5,1.4); mg.rotation_euler=(.30,-.22,.6)
    pot=flat('土器','#4A3022',.9,0,40,.06,'#7E5A3E',0.); r=np.random.default_rng(4)
    for i,(dx,dy,s_) in enumerate(((-.17,.10,.085),(.15,.17,.075),(-.05,.27,.10),(.27,.02,.06),(-.28,-.03,.055),(.06,.42,.09),(-.24,.36,.08))):
        k=22; v=[(0,0,0)]; ang=np.arange(k)/k*6.283; rad=s_*(1+.32*np.sin(ang*3+i)+.18*r.normal(0,1,k).cumsum()/3*0+.16*np.sign(np.sin(ang*5+i*2))); vv=[]; ff=[]
        for q in range(1,7): vv+=[(rad[j]*q/6*math.cos(ang[j]),rad[j]*q/6*math.sin(ang[j]),-(rad[j]*q/6*math.cos(ang[j]+i))**2/.16*.6) for j in range(k)]
        v+=vv; ff=[(0,1+j,1+(j+1)%k) for j in range(k)]+[(1+q*k+j,1+(q+1)*k+j,1+(q+1)*k+(j+1)%k,1+q*k+(j+1)%k) for q in range(5) for j in range(k)]; me=bpy.data.meshes.new('土器片'); me.from_pydata(v,[],ff); me.materials.append(pot); me.polygons.foreach_set('use_smooth',[True]*len(ff)); o=bpy.data.objects.new('土器片',me); S.collection.objects.link(o); so_=o.modifiers.new('s','SOLIDIFY'); so_.thickness=.008; j=np.argmin(np.hypot(pz['X']-MC[0]-dx,pz['Y']-MC[1]-dy)); o.location=(MC[0]+dx,MC[1]+dy,float(pz['Z'][j])+.012); o.rotation_euler=(r.uniform(-.35,.35),r.uniform(-.35,.35),r.uniform(0,6))
    area('勾玉の灯',(MC[0]-.5,MC[1]+.5,GZ+.55),(MC[0],MC[1],GZ),6,.18,'#FFE0B0')
if 'S' in CS:
    fr=(oldwood('新しい頭',False,True),oldwood('新しい横',True,True)); PL_=[mklog(0,k,2.2,fr) for k in range(3)]; ST=stones(0); co0=np.empty(len(ST.data.vertices)*3,np.float32); ST.data.vertices.foreach_get('co',co0); co0=co0.reshape(-1,3); NV=642; NS_=len(co0)//NV; cen=co0.reshape(NS_,NV,3).mean(1); r=np.random.default_rng(3); od=np.argsort(np.hypot(cen[:,0],cen[:,1])*.5+r.uniform(0,1.6,NS_)); T_=np.empty(NS_); T_[od]=.25+np.linspace(0,1,NS_)**.85*2.35
if 'W' in CS and 'S' not in CS: LG=[mklog(0,k) for k in range(3)]; SW=stones(0)
if set(CS)&{'N','B'}:
    RU=rust(); BS=(60.,0.,0.); base_=mesh('黒い台',np.c_[(lambda g:(g[0]+60,g[1],0*g[0]))(grid(np.linspace(-2,2,3),np.linspace(-2,2,3)))[0],grid(np.linspace(-2,2,3),np.linspace(-2,2,3))[1],np.zeros(9)],grid(np.linspace(-2,2,3),np.linspace(-2,2,3))[2],flat('黒い台','#0A0A0B',.92,0,300,.05))
    def bar(name,cs,mat):
        """四角い断面をつないだ棒。cs:(中心,幅ベクトル,厚みベクトル)"""
        v=[];f=[]
        for c_,a,b in cs: c_,a,b=map(np.array,(c_,a,b)); v+=[c_-a-b,c_+a-b,c_+a+b,c_-a+b]
        n_=len(cs)
        for i in range(n_-1): f+=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for j in range(4)]
        f+=[(3,2,1,0),tuple(range((n_-1)*4,n_*4))]; me=bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v],[],f); me.materials.append(mat); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); q=o.modifiers.new('b','BEVEL'); q.width=.0016; q.segments=2; q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=3; q.subdivision_type='SIMPLE'; tx=bpy.data.textures.new(name,'CLOUDS'); tx.noise_scale=.02; q=o.modifiers.new('d','DISPLACE'); q.texture=tx; q.strength=.0045; return o
    r=np.random.default_rng(9); L_=.44; cs=[]
    for i in range(23): t=i/22; w=.0105*(1-.80*t**1.7); cs.append(((60-.22+L_*t,.010*math.sin(t*3.0),.012+.004*math.sin(t*5)),(0,w,0),(0,0,w*.9)))
    NA=[bar('釘',cs,RU),bar('釘の頭',[((60-.222,-.024,.024),(.009,0,0),(0,0,.006)),((60-.226,0,.027),(.012,0,0),(0,0,.008)),((60-.222,.024,.022),(.009,0,0),(0,0,.006))],RU)]
    cs=[]
    for i in range(41): a=math.radians(58+64*i/40); R_=.62; e=1+.10*math.sin(i*1.9)*(i in(0,1,39,40)); cs.append(((60+R_*math.cos(a),R_*math.sin(a)-.56,.052),(.0045*math.cos(a),.0045*math.sin(a),0),(0,0,.047*e)))
    BA=[bar('帯',cs[::-1],RU)]
    for a in(70,92,112): a=math.radians(a); q=B('鋲',RU); q.log((60+.622*math.cos(a),.622*math.sin(a)-.56,.055),(60+.640*math.cos(a),.640*math.sin(a)-.56,.055),.013,.009,14,2); BA.append(q.done())
    SW_,SWO=area('走る光',(60,0,1),(60,0,0),30,.22,'#FFF0D8'); area('ふち',(60.2,1.6,.7),(60,0,0),3.2,.4,'#8FB4E6')
def setc(k,u):
    T=LEN[k]/24; h=u/T; fg=dict(den=0.,base=.0006,glow=0.); S.cycles.samples=6
    if k=='M': world(.32,'#B9CADB'); sun(150,30,4.6,'#FFDDB0',1.); e=ss(-.6,T+.4,u); aim(lp((MC[0]+.34,MC[1]-.52,GZ+.36),(MC[0]+.10,MC[1]-.225,GZ+.155),e),lp((MC[0]-.02,MC[1]+.10,GZ),(MC[0],MC[1]+.004,GZ+.006),e),42)
    if k=='S':
        if u<=0 or not getattr(Gd,'dug',0): Gd.dig(0,full); Gd.dug=1
        world(.34,'#B9CADB'); sun(-128,40,5.4,'#FFE4BE',1.); dt=u-T_; z=np.maximum(0,2.6-4.9*np.maximum(dt,0)**2); tb=math.sqrt(2.6/4.9); d2=dt-tb; z=np.where(d2>0,np.maximum(0,.55*d2-4.9*d2*d2)*1.,z); z=np.where(dt<0,60,z); c_=co0.reshape(NS_,NV,3).copy(); c_[...,2]+=z[:,None]; setz(ST,c_.reshape(-1,3)); e=ss(-.4,T+.4,u); aim(lp((-3.0,-3.35,.62),(-2.3,-3.0,.10),e),lp((.0,.1,-.75),(-.05,0,-1.05),e),27)
    if k=='W':
        if not getattr(Gd,'dug',0): Gd.dig(0,full); Gd.dug=1
        world(.16,'#A9BCD0'); sun(12,17,6.2,'#FFDCAE',.8); c_=np.array(logs(0)[0]); e=ss(-.5,T+.3,u); aim((c_[0]+.03-.03*e,c_[1]-.16+.10*e,lp((-.05,),(-.86,),e)[0]),(c_[0]+.02,c_[1]+.02,TOPZ),34,.25*e)
    if k in 'NB':
        world(.015,'#8FA6C4'); sun(0,50,0,'#FFFFFF'); [setattr(o,'hide_render',k!='N') for o in NA]; [setattr(o,'hide_render',k!='B') for o in BA]; x=60-.75+1.5*ss(-.1,T*.8,u); SWO.location=(x,-.35,.42); SWO.rotation_euler=(V((60+(x-60)*.55,0,.02))-SWO.location).to_track_quat('-Z','Y').to_euler()
        if k=='N': SW_.energy=9; aim(lp((60-.05,-.50,.44),(60.03,-.47,.40),h),(60.0,.03,.0),40)
        else: SW_.energy=14; aim(lp((60-.20,-.72,.40),(60.10,-.74,.36),h),(60.,-.02,.04),38)
    setfog(co.location,**fg)
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=co.location[i]
S.render.resolution_x,S.render.resolution_y=(640,360) if te else (1280,720); S.render.threads_mode='FIXED'; S.render.threads=int(ARG[2]); S.view_layers[0].use_pass_z=True; S.cycles.adaptive_threshold=0
S.render.image_settings.media_type='MULTI_LAYER_IMAGE'; S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='16'
def shoot(p): S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),round(time.time()-T0,1),flush=True)
if te:
    for a in te: k,u=a.split(':'); setc(k,float(u)); bpy.context.view_layer.update(); shoot(f'/root/iz7/o/{k}{u}.exr')
else:
    for k in CS:
        for f in reversed(sorted(set(list(range(0,LEN[k],STEP[k]))+[LEN[k]-1])) if k!='S' else list(range(0,88))+list(range(88,140,4))+[139]):
            p=f'/root/iz7/k/{k}{f:04d}.exr'
            if os.path.exists(p): continue
            if time.time()-T0>float(ARG[1]): break
            setc(k,f/24); bpy.context.view_layer.update(); json.dump([[list(r) for r in co.matrix_world],cd.lens],open(p[:-3]+'json','w')); shoot(p)
