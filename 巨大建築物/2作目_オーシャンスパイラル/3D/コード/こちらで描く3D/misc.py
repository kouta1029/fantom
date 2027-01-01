from human import *
"""単発のカット: 3-9 三角の窓一枚 / 3-11 海底の球体 / 6-11b 引き上げた球 / 5-2b 皿の上の魚"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 32; h=W*9//16; s=reset()
from mathutils import noise as mn
nz=lambda x,y,z=0:mn.noise(V((x,y,z)))
def haze(d,ab,size,loc=(0,0,0),col='#9FD8EE',aniso=.5):
    o=box('haze',size,loc); m=bpy.data.materials.new('haze'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); u=n.new('ShaderNodeOutputMaterial'); a=n.new('ShaderNodeVolumeScatter'); a.inputs['Color'].default_value=srgb(col); a.inputs['Density'].default_value=d; a.inputs['Anisotropy'].default_value=aniso; b=n.new('ShaderNodeVolumeAbsorption'); b.inputs[0].default_value=srgb('#3E9CC4'); b.inputs[1].default_value=ab; c=n.new('ShaderNodeAddShader'); l.new(a.outputs[0],c.inputs[0]); l.new(b.outputs[0],c.inputs[1]); l.new(c.outputs[0],u.inputs[1]); o.data.materials.append(m); s.cycles.volume_bounces=1; s.cycles.volume_step_rate=5; return o
bgn=s.world.node_tree.nodes['Background']; bgn.inputs[1].default_value=0
if K=='3-9':
    S=50.;H_=S*math.sqrt(3)/2; A,B,C=V((-S/2,0,-H_/3)),V((S/2,0,-H_/3)),V((0,0,H_*2/3)); fr=bump(mat('frame','#7E8A90',.5,.2),.8,9,.4,.05,col_var=.3)
    for a,b in((A,B),(B,C),(C,A)): beam('fr',a,b,2.0,4.2,(0,1,0),fr,bev=.25)
    for v in(A,B,C): cyl('fr',2.3,5.0,v,fr,(math.pi/2,0,0),6,smooth=False)
    rb=mat('rib','#A7BCC4',.35); 
    for k in range(1,5):
        f=k/5
        for p,q,r in((A,B,C),(B,C,A),(C,A,B)): beam('rib',p.lerp(q,f)+V((0,-1.4,0)),p.lerp(r,f)+V((0,-1.4,0)),.24,.9,(0,1,0),rb,bev=0)
    # 3mの板。奥の面がほのかに光る
    gm=mat('emi_glow','#06141C',.3,emit='#A9E6F4',es=.55); n,l=nodes(gm); tc=n.new('ShaderNodeTexCoord'); g=n.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=.045; g.inputs['Detail'].default_value=4; l.new(tc.outputs['Object'],g.inputs['Vector']); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.22; mr.inputs['To Max'].default_value=.85; l.new(g.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],n['Principled BSDF'].inputs['Emission Strength'])
    mesh('pane',[A+V((0,1.5,0)),B+V((0,1.5,0)),C+V((0,1.5,0))],[(0,1,2)],gm); mesh('gl',[A+V((0,-1.5,0)),B+V((0,-1.5,0)),C+V((0,-1.5,0))],[(0,1,2)],mat('glass','#CFF2FA',.05,alpha=.08,spec=.8))
    L=light('AREA','glow',(0,-3.4,-2),13000,'#A9E6F4',27,rot=(math.radians(-90),0,0)); L.data.shape='DISK'; L.visible_camera=False; light('SUN','top',(0,0,60),.09,'#4FA8D8',.2,rot=(math.radians(18),math.radians(10),0)); haze(.0042,.004,(420,420,300),(0,-60,0),aniso=.35)
    camera((-46,-88,-15),(3.5,0,2.5),33); camjson('s39'); rlay('s39_glow',W,h,spp,lights=['glow'],aux=True); rlay('s39_top',W,h,spp,lights=['top'])
if K=='3-11':
    R=250.; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=R); fr=mat('frame','#7F8C92',.5,.2); C=V((0,0,R*.90))
    v=[];f=[]
    for e in bm.edges:
        a,b=e.verts[0].co+C,e.verts[1].co+C
        if (a.z+b.z)/2<-6: continue
        d=(b-a).normalized(); u=(a-C).normalized(); x=d.cross(u).normalized(); r=1.5; k=len(v)
        for p in(a,b):
            for q in range(5): t=q/5*math.tau; v.append(p+x*math.cos(t)*r+u*math.sin(t)*r)
        for q in range(5): f.append((k+q,k+(q+1)%5,k+5+(q+1)%5,k+5+q))
    mesh('lat',v,f,fr); bm.free(); RR=random.Random(5); bd=mat('bld','#3A4246',.7); 
    wa,wb=emi('la','#FFC98C',3.2),emi('lb','#FFE2B8',3.0); va=[];fa=[];vb=[];fb=[]
    def win(c,nr,up,w,hh,A_):
        vv,ff=(va,fa) if A_ else (vb,fb); si=up.cross(nr).normalized(); k=len(vv); vv+=[c-si*w-up*hh,c+si*w-up*hh,c+si*w+up*hh,c-si*w+up*hh]; ff.append((k,k+1,k+2,k+3))
    def block(cx,cy,z0,w,d,hh,dens):
        box('bld',(w,d,hh),(cx,cy,z0+hh/2),bd); n=int(hh/4.2)
        for (nx,ny,l,o_) in((0,-1,w,d),(1,0,d,w),(-1,0,d,w)):
            m_=max(1,int(l/3.6))
            for i in range(n):
                for j in range(m_):
                    if RR.random()<dens: t=(j+.5)/m_*l-l/2; c=V((cx+nx*(o_/2+.2)+(t if ny else 0),cy+ny*(o_/2+.2)+(t if nx else 0),z0+2.4+i*4.2)); win(c,V((nx,ny,0)),V((0,0,1)),1.15,.75,RR.random()<.6)
    zc=C.z
    for i,(z,w) in enumerate(((zc-205,64),(zc-60,54),(zc+70,42))): block(0,0,z,w,w,(145,130,96)[i],.34)
    for lv,(z,rr) in enumerate(((zc-118,205),(zc-52,232),(zc+14,236),(zc+86,212))):
        cyl('bld',rr,5,(0,0,z),bd,n=96)
        for _ in range(64):
            a=RR.uniform(math.pi*.98,math.tau*1.01); q=RR.uniform(.38,.93)*rr; hh=RR.uniform(9,40)*(1 if lv<3 else .7)
            if q*q+(hh)**2<(R*.97)**2: block(q*math.cos(a),q*math.sin(a),z+2.5,RR.uniform(12,24),RR.uniform(12,24),hh,.20)
        for i in range(150):
            a=math.pi+i/150*math.pi; c=V((math.cos(a)*(rr+.6),math.sin(a)*(rr+.6),z+.4)); win(c,V((math.cos(a),math.sin(a),0)),V((0,0,1)),1.5,.5,i%2)
    mesh('wa',va,fa,wa); mesh('wb',vb,fb,wb)
    for z,rr in((zc-60,0),(zc+60,0)): light('POINT','la',(-70,-150,z),1.1e6,'#FFC98C',60); light('POINT','lb',(110,-150,z+30),.9e6,'#FFE2B8',60)
    md=bump(mat('mud','#5D5B55',1.,spec=.1),.02,12,.9,3.5,col_var=.3); 
    def fn(u,v): x=(u-.5)*3200;y=-900+v*2400; rr=math.hypot(x,y); return (x,y,14*nz(x*.0032,y*.0032)+4*nz(x*.012,y*.012,3)+1.2*nz(x*.05,y*.05,5)+9*math.exp(-((rr-150)/70)**2))
    cloth('mud',fn,420,320,md); light('SPOT','amb',(-60,-420,330),5.2e7,'#7FB6D4',30,target=(-10,-150,0),spot=80,blend=1); light('SUN','amb',(0,0,900),.20,'#3E88B4',.5,rot=(math.radians(28),math.radians(-24),0)); haze(.00055,.0009,(3600,2600,1100),(0,150,500),aniso=.3)
    camera((-190,-760,52),(34,0,176),26); camjson('s311'); rlay('s311_amb',W,h,spp,lights=['amb'],aux=True); rlay('s311_la',W,h,spp,lights=['la']); rlay('s311_lb',W,h,spp,lights=['lb'])
if K=='6-11b':
    R=.84; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=7,radius=R); me=bpy.data.meshes.new('ball'); bm.to_mesh(me); bm.free(); cm=mat('conc','#8F8C82',.88); n,l=nodes(cm); b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord')
    def tn(sc,de,ro=.6): t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=de; t.inputs['Roughness'].default_value=ro; l.new(tc.outputs['Object'],t.inputs['Vector']); return t
    a=tn(2.2,12,.66); c=tn(14,10); g=tn(60,6); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.30; e[0].color=srgb('#4A463C'); e[1].position=.66; e[1].color=srgb('#A8A498'); q=e.new(.46); q.color=srgb('#7C776A'); l.new(a.outputs[0],r.inputs[0]); r2=n.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.56; r2.color_ramp.elements[1].position=.70; r2.color_ramp.elements[0].color=(0,0,0,1); r2.color_ramp.elements[1].color=(1,1,1,1); l.new(c.outputs[0],r2.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(r2.outputs[0],mx.inputs['Factor']); l.new(r.outputs[0],mx.inputs['A']); mx.inputs['B'].default_value=srgb('#5C6A4C'); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    v=n.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=34; l.new(tc.outputs['Object'],v.inputs['Vector']); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=.22; mr.interpolation_type='SMOOTHSTEP'; l.new(v.outputs['Distance'],mr.inputs['Value']); ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.55; l.new(mr.outputs[0],ad.inputs[0]); l.new(g.outputs[0],ad.inputs[2]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.006; l.new(ad.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    for vv in me.vertices: p=vv.co.normalized(); vv.co*=1+.006*nz(p.x*3,p.y*3,p.z*3)+.0022*nz(p.x*14,p.y*14,p.z*14)
    o=obj('ball',me,cm,(0,0,R+.10),smooth=True); RR=random.Random(9)
    # 赤道の継ぎ目と、こびりついた白い管(ゴカイの巣)、フジツボ
    jm=bump(mat('joint','#3D3B35',.9),30,6,.4,.004); tube('ball',[(math.cos(t/96*math.tau)*(R+.001),math.sin(t/96*math.tau)*(R+.001),R+.10+.02*math.cos(t/96*math.tau)) for t in range(96)],.005,jm,8,closed=True)
    wm=bump(mat('worm','#B9B19C',.9),40,4,.4,.002); 
    for i in range(230):
        th=RR.uniform(-2.9,-.3); ph=RR.uniform(-.5,1.0); p=V((math.cos(th)*math.cos(ph),math.sin(th)*math.cos(ph),math.sin(ph))); t1=p.cross(V((0,0,1))).normalized(); t2=p.cross(t1); a_=RR.uniform(0,6.28); pts=[]; q=p.copy(); L=RR.uniform(3,10)
        for j in range(int(L)): a_+=RR.uniform(-.5,.5); q=(q+(t1*math.cos(a_)+t2*math.sin(a_))*.012).normalized(); pts.append(q*(R+.0035)+V((0,0,R+.10)))
        tube('worm',pts,RR.uniform(.0011,.0025),wm,8)
    bn=bump(mat('barn','#A39D8B',.9),60,5,.5,.002)
    for c_ in range(16):
        th=RR.uniform(-2.7,-.4);ph=RR.uniform(-.4,.9)
        for j in range(RR.randint(4,11)):
            a1,a2=th+RR.gauss(0,.045),ph+RR.gauss(0,.045); p=V((math.cos(a1)*math.cos(a2),math.sin(a1)*math.cos(a2),math.sin(a2))); r_=RR.uniform(.003,.0095); o=lathe('barn',[(r_*1.25,-.001),(r_*.66,r_*.62),(r_*.42,r_*.64),(r_*.30,r_*.25),(0,r_*.2)],bn,12,p*(R+.001)+V((0,0,R+.10))); o.rotation_euler=p.to_track_quat('Z','Y').to_euler()
    ste=bump(mat('deck','#4B4F4C',.55,.5),5,9,.4,.01,rough_var=.25,col_var=.35); box('deck',(9,7,.1),(0,1.2,-.05),ste); wd=bump(mat('wood','#5B4632',.85),12,6,.5,.006); [box('chock',(.9,.16,.20),(0,y,.10),wd,bev=.01) for y in(-.42,.42)]
    rp=bump(mat('rope','#8A7A52',.95),160,3,.8,.004); 
    for a0 in(.5,2.05): tube('rope',[(math.cos(a0)*math.cos(t/60*math.pi-.2)*(R+.014),math.sin(a0)*math.cos(t/60*math.pi-.2)*(R+.014),R+.10+math.sin(t/60*math.pi-.2)*(R+.014)) for t in range(67)],.013,rp,10)
    tube('rope',[(0,0,2*R+.1),(0,0,5)],.016,rp,10); [tube('rail',[(-6,3.6,z),(6,3.6,z)],.022,mat('railm','#C9CDCB',.5,.2)) for z in(.45,.9)]; [tube('rail',[(x,3.6,0),(x,3.6,.9)],.024,mat('railm2','#C9CDCB',.5,.2)) for x in range(-6,7,2)]
    from g_window import world; w=s.world.node_tree; n2=w.nodes; n2.clear(); o_=n2.new('ShaderNodeOutputWorld'); b_=n2.new('ShaderNodeBackground'); tc2=n2.new('ShaderNodeTexCoord'); sp=n2.new('ShaderNodeSeparateXYZ'); rr_=n2.new('ShaderNodeValToRGB'); w.links.new(tc2.outputs['Generated'],sp.inputs[0]); w.links.new(sp.outputs['Z'],rr_.inputs[0]); e=rr_.color_ramp.elements; e[0].position=0; e[0].color=srgb('#2E5C70'); e[1].position=1; e[1].color=srgb('#6FA2CC'); q=e.new(.012); q.color=srgb('#3B6E82'); q=e.new(.02); q.color=srgb('#DCE6E8'); q=e.new(.25); q.color=srgb('#A9C6DA'); w.links.new(rr_.outputs[0],b_.inputs[0]); w.links.new(b_.outputs[0],o_.inputs[0]); b_.inputs[1].default_value=.62
    light('SUN','sun',(0,0,9),4.6,'#FFE9CC',math.radians(.6),rot=(math.radians(52),0,math.radians(-58))); camera((-.62,-2.05,1.42),(-.02,-.3,1.02),42,fstop=4,focus=1.42); camjson('s611'); rlay('s611',W,h,spp,aux=True,transparent=False)
