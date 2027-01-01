from human import *
"""海底のカット: 6-3 輪の一部 / 6-6 止まった機械 / 6-7 壁へ寄る / 6-13a 壁 / 6-12 小さな円柱 / 6-14 闇 / 3-11 底に置かれた球体"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 32; h=W*9//16; s=reset()
from mathutils import noise as mn
nz=lambda x,y,z=0:mn.noise(V((x,y,z)))
s.world.node_tree.nodes['Background'].inputs[1].default_value=0
s.cycles.volume_bounces=1; s.cycles.volume_step_rate=4; s.cycles.max_bounces=6
def mud(size=260,n=420,amp=1.,cx=0,cy=60,near=None,col='#6B675C'):
    """泥の海底。中心へ向かって細かくした格子"""
    m=mat('mud',col,1.,spec=.15); N,l=nodes(m); b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); t1=N.new('ShaderNodeTexNoise'); t1.inputs['Scale'].default_value=.55; t1.inputs['Detail'].default_value=12; t1.inputs['Roughness'].default_value=.62; l.new(tc.outputs['Object'],t1.inputs['Vector']); t2=N.new('ShaderNodeTexNoise'); t2.inputs['Scale'].default_value=9; t2.inputs['Detail'].default_value=9; l.new(tc.outputs['Object'],t2.inputs['Vector']); v=N.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1.5; l.new(tc.outputs['Object'],v.inputs['Vector'])
    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.35; l.new(t2.outputs[0],ad.inputs[0]); l.new(t1.outputs[0],ad.inputs[2]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.75; bp.inputs['Distance'].default_value=.10; l.new(ad.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    r=N.new('ShaderNodeValToRGB'); c=srgb(col)[:3]; r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=tuple(x*.55 for x in c)+(1,); r.color_ramp.elements[1].position=.68; r.color_ramp.elements[1].color=tuple(min(1,x*1.25) for x in c)+(1,); l.new(t1.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color'])
    def g(u): u=u*2-1; return math.copysign(abs(u)**2.2,u)*size
    R=random.Random(3); mounds=[(R.uniform(-60,60),R.uniform(-30,110),R.uniform(.4,1.6),R.uniform(.05,.22)) for _ in range(150)]
    def fn(u,v):
        x=cx+g(u);y=cy+g(v); z=.55*nz(x*.035,y*.035)+.16*nz(x*.16,y*.16,2)+.05*nz(x*.6,y*.6,4)+.018*nz(x*2.1,y*2.1,7); return (x,y,z*amp)
    o=cloth('mud',fn,n,n,m); vs=o.data.vertices
    for mx,my,mr,mh in mounds:
        pass
    a=np.empty(len(vs)*3,np.float32); vs.foreach_get('co',a); a=a.reshape(-1,3)
    for mx,my,mr,mh in mounds: d=((a[:,0]-mx)**2+(a[:,1]-my)**2)/mr**2; a[:,2]+=amp*mh*np.exp(-d*1.6)*(1-1.25*np.exp(-d*26))
    vs.foreach_set('co',a.ravel()); o.data.update(); return o
def rocks(n,cx,cy,sx,sy,rmin=.04,rmax=.22,seed=1):
    R=random.Random(seed); m=bump(mat('nodule','#2A2724',.8),20,6,.5,.02)
    me=[]
    for k in range(5):
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
        for v in bm.verts: v.co*=1+.32*nz(v.co.x*1.3+k*5,v.co.y*1.3,v.co.z*1.3)+.10*nz(v.co.x*4,v.co.y*4+k,v.co.z*4)
        q=bpy.data.meshes.new('nod'); bm.to_mesh(q); bm.free(); q.materials.append(m); q.polygons.foreach_set('use_smooth',[True]*len(q.polygons)); me.append(q)
    for i in range(n):
        x,y=cx+R.gauss(0,sx),cy+R.uniform(-sy,sy); r=rmin*(rmax/rmin)**(R.random()**2.2); o=bpy.data.objects.new('nod',R.choice(me)); bpy.context.scene.collection.objects.link(o); z=.55*nz(x*.035,y*.035)+.16*nz(x*.16,y*.16,2)+.05*nz(x*.6,y*.6,4); o.location=(x,y,z+r*.15); o.scale=(r,r*R.uniform(.7,1.1),r*R.uniform(.45,.75)); o.rotation_euler=(R.uniform(-.3,.3),R.uniform(-.3,.3),R.uniform(0,6.3))
def wallmat(name='wall',col='#8D9294'):
    """樹脂の殻をかぶった壁。継ぎ目、しみ、流れ跡"""
    m=mat(name,col,.52,spec=.45); n,l=nodes(m); b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.16); l.new(tc.outputs['Object'],mp.inputs[0]); a=n.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=.55; a.inputs['Detail'].default_value=11; a.inputs['Roughness'].default_value=.65; l.new(mp.outputs[0],a.inputs['Vector']); c=n.new('ShaderNodeTexNoise'); c.inputs['Scale'].default_value=2.8; c.inputs['Detail'].default_value=10; l.new(tc.outputs['Object'],c.inputs['Vector'])
    r=n.new('ShaderNodeValToRGB'); q=srgb(col)[:3]; e=r.color_ramp.elements; e[0].position=.33; e[0].color=tuple(x*f for x,f in zip(q,(.42,.36,.30)))+(1,); e[1].position=.60; e[1].color=q+(1,); l.new(a.outputs[0],r.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.55; l.new(r.outputs[0],mx.inputs['A']); r2=n.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.38; r2.color_ramp.elements[0].color=(.35,.33,.31,1); r2.color_ramp.elements[1].position=.62; l.new(c.outputs[0],r2.inputs[0]); l.new(r2.outputs[0],mx.inputs['B']); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.05; l.new(c.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); mr=n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.38; mr.inputs['To Max'].default_value=.72; l.new(c.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],b.inputs['Roughness']); return m
RM=750.; RT=19.; HC=17.5
def onring(a,th=0,r=RT,yc=0):
    """aは弧の長さ(m)、thは管の断面の角度(0=手前、90=上)。手前の壁がy=0"""
    p=a/RM; q=RM-r*math.cos(th); return V(((q)*math.sin(p)*1.0,(RM+RT)-(RM+RT-0)*0-(q)*math.cos(p)-0+0,HC+r*math.sin(th)))
def ring(a0=-150,a1=150,step=9.,lights=True,seed=2,big=True):
    """巨大な輪の一部。カメラ側へふくらむ"""
    wm=wallmat(); dk=bump(mat('rib','#4E5558',.5,.4),2,6,.3,.03,rough_var=.15); st=bump(mat('steel','#59605F',.45,.7),6,6,.3,.01,rough_var=.2); R=random.Random(seed)
    # 輪の中心は奥(y=+RM)。手前の壁が見える
    def P(a,th,r=RT): p=a/RM; q=RM+r*math.cos(th); return V((q*math.sin(p),RM+RT-q*math.cos(p),HC+r*math.sin(th)))
    n=int((a1-a0)/3); k=96; v=[];f=[]
    for i in range(n+1):
        for j in range(k): v.append(P(a0+(a1-a0)*i/n,j/k*math.tau))
    for i in range(n):
        for j in range(k): f.append((i*k+j,(i+1)*k+j,(i+1)*k+(j+1)%k,i*k+(j+1)%k))
    mesh('ring',v,f,wm,smooth=True)
    a=a0
    while a<=a1:
        w=1.1; pr=[(-w/2,RT-.1),(-w/2,RT+.75),(-w/2+.15,RT+.9),(w/2-.15,RT+.9),(w/2,RT+.75),(w/2,RT-.1)]; v=[];f=[]
        for j in range(k):
            for da,r in pr: v.append(P(a+da,j/k*math.tau,r))
        m_=len(pr)
        for j in range(k):
            for i in range(m_-1): f.append((j*m_+i,j*m_+i+1,((j+1)%k)*m_+i+1,((j+1)%k)*m_+i))
        o=mesh('rib',v,f,dk); 
        # 継ぎ目の細い溝と、ボルトの列
        a+=step
    for th in (-28,-8,14,37,62): 
        t=math.radians(th); tube('seam',[P(a0+(a1-a0)*i/60,t,RT+.03) for i in range(61)],.055,mat('seam','#1C1F20',.8))
    for th,r,q in((-44,RT+1.9,.62),(-49,RT+3.4,.40),(-38,RT+1.1,.24),(84,RT+1.2,.35)): tube('pipe',[P(a0+(a1-a0)*i/80,math.radians(th),r) for i in range(81)],q,st,16)
    a=a0
    while a<=a1:
        g=P(a,math.radians(-52),RT-.5); e=P(a,math.radians(-40),RT+7.); tube('leg',[P(a,math.radians(-22),RT),V((e.x,e.y,-1.))],.55,dk,12); tube('leg',[P(a,math.radians(-70),RT),V((e.x,e.y,-1.))],.38,dk,12); box('leg',(3.4,3.4,1.0),(e.x,e.y,.1),dk,bev=.15); a+=step*2
    if lights:
        wn=emi('win','#FFD9A0',9.); cd=emi('win2','#CFE9FF',14.)
        a=a0+step/2; i=0
        while a<=a1:
            for th in(-17,3,25):
                for u in(-2.6,0,2.6):
                    if R.random()<.30:
                        t=math.radians(th); c=P(a+u,t,RT+.06); up=(P(a+u,t+.02,RT)-P(a+u,t-.02,RT)).normalized(); si=(P(a+u+.1,t)-P(a+u-.1,t)).normalized(); mesh('win',[c-si*.75-up*.28,c+si*.75-up*.28,c+si*.75+up*.28,c-si*.75+up*.28],[(0,1,2,3)],wn if R.random()<.75 else cd)
            if i%3==1: c=P(a,math.radians(-36),RT+.5); box('lampb',(.5,.4,.3),c,cd); L=light('SPOT','win2',c+V((0,-.4,-.3)),5200,'#D8ECFF',.2,target=c+V((0,-7,-9)),spot=115)
            a+=step; i+=1
    return P
def haze(d=.012,ab=.010,col='#9FD8EE',size=(500,420,130),loc=(0,90,50),aniso=.55):
    o=box('haze',size,loc); m=bpy.data.materials.new('haze'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; n.clear(); u=n.new('ShaderNodeOutputMaterial'); a=n.new('ShaderNodeVolumeScatter'); a.inputs['Color'].default_value=srgb(col); a.inputs['Density'].default_value=d; a.inputs['Anisotropy'].default_value=aniso; b=n.new('ShaderNodeVolumeAbsorption'); b.inputs[0].default_value=srgb('#3E9CC4'); b.inputs[1].default_value=ab; c=n.new('ShaderNodeAddShader'); l.new(a.outputs[0],c.inputs[0]); l.new(b.outputs[0],c.inputs[1]); l.new(c.outputs[0],u.inputs[1]); o.data.materials.append(m); return o
if K=='6-3':
    mud(); P=ring(-190,230); rocks(420,-6,8,26,42); haze(.0062,.008)
    for x,t in((-2.4,(-2,2,9)),(2.4,(16,4,13))): light('SPOT','head',(x-6,-30,5.2),150000,'#E6F2FF',.35,target=(t[0]+6,t[1],t[2]),spot=40,blend=.8)
    light('SPOT','side',(58,-16,3),120000,'#CFE6FF',.5,target=(38,2,14),spot=70,blend=.9)
    camera((-9,-52,3.1),(13,0,14.5),24); camjson('s63')
    rlay('s63_head',W,h,spp,lights=['head'],aux=True); rlay('s63_side',W,h,spp,lights=['side']); rlay('s63_win',W,h,spp,lights=['win'])
if K in('6-7','6-13a'):
    mud(); P=ring(-60,60,lights=False); haze(.0055,.006)
    if K=='6-7':
        for i,(tx,tz) in enumerate(((-4,9),(1.5,12.5),(6,15.5))): light('SPOT','s%d'%i,(3,-27,8),120000,'#EAF3FF',.25,target=(tx,0,tz),spot=34,blend=.75)
        light('AREA','amb',(0,-40,40),900,'#4FA6D0',30,target=(0,0,14)); camera((4.6,-20,9.2),(1.6,0,13.0),30); camjson('s67')
        for i in range(3): rlay('s67_s%d'%i,W,h,spp,lights=['s%d'%i],aux=i==0)
        rlay('s67_amb',W,h,spp,lights=['amb'])
    else:
        light('SPOT','s',(-16,-16,6),90000,'#EAF3FF',.3,target=(6,0,15),spot=60,blend=.9); light('AREA','amb',(0,-40,40),900,'#4FA6D0',30,target=(0,0,14)); camera((-9,-11,5.2),(7,1,17.5),24); camjson('s613'); rlay('s613_s',W,h,spp,lights=['s'],aux=True); rlay('s613_amb',W,h,spp,lights=['amb'])

def machine(x,y,ang=0,on=False):
    """止まったままの採掘機。履帯、腕、削る胴"""
    from mathutils import Matrix as Mx
    bd=bump(mat('mbody','#8C6A2A',.55,.2),3,9,.3,.01,col_var=.35,rough_var=.2); dk=bump(mat('mdark','#23282A',.5,.5),5,8,.3,.01,rough_var=.2); st=bump(mat('msteel','#5E6668',.4,.8),6,8,.3,.01,rough_var=.2); B=[]
    def bx(sz,loc,m,rot=(0,0,0),bev=.05): o=box('mach',sz,loc,m,rot,bev,3); B.append(o); return o
    def cy(r,l,loc,m,rot=(0,math.pi/2,0),n=40): o=cyl('mach',r,l,loc,m,rot,n); B.append(o); return o
    for sx in(-1,1):
        X=sx*1.75; 
        for i in range(7): cy(.40,.62,(X,-2.7+i*.9,.55),st)
        cy(.56,.66,(X,-3.35,.72),st); cy(.56,.66,(X,3.35,.72),st); P=[]
        for i in range(74):
            t=i/74; L=6.7; per=2*L+2*math.pi*.68; d=t*per
            if d<L: p=(-3.35+d,1.40,0)
            elif d<L+math.pi*.68: a=(d-L)/.68; p=(3.35+.68*math.sin(a),.72+.68*math.cos(a),-a)
            elif d<2*L+math.pi*.68: p=(3.35-(d-L-math.pi*.68),.04,math.pi)
            else: a=(d-2*L-math.pi*.68)/.68; p=(-3.35-.68*math.sin(a),.72-.68*math.cos(a),math.pi-a)
            bx((.80,.21,.09),(X,p[0],p[1]),dk,(p[2],0,0),.012)
    bx((2.9,6.2,.7),(0,0,1.25),dk); bx((3.1,4.2,1.5),(0,.7,2.3),bd,bev=.12); bx((2.2,1.7,1.2),(-.35,1.7,3.5),bd,bev=.10); bx((3.3,.14,1.0),(0,2.85,2.3),dk)
    for i in range(7): bx((.05,.10,1.0),(-1.05+i*.35,-1.44,2.3),dk,bev=.01)
    for sx in(-.95,.95): bx((.30,3.9,.42),(sx,-3.0,2.05),bd,(math.radians(17),0,0),.05); B.append(tube('mach',[(sx,-1.2,2.9),(sx,-4.2,1.75)],.085,st,14))
    cy(.62,3.3,(0,-4.95,1.05),dk)
    R=random.Random(2)
    for i in range(110): a=R.uniform(0,6.28); X=-1.55+3.1*(i%22)/21; o=cyl('mach',.055,.26,(X,-4.95+math.cos(a)*.68,1.05+math.sin(a)*.68),st,(0,0,0),6,r2=.012,smooth=False); o.rotation_euler=V((0,math.cos(a),math.sin(a))).to_track_quat('Z','Y').to_euler(); B.append(o)
    B.append(tube('mach',spl([(.8,2.2,3.0),(1.0,3.2,4.4),(1.6,4.6,5.4),(3.0,6.8,5.2),(4.8,9.2,3.4),(5.4,11,1.4),(6.6,13,.5)],14),.20,dk,16))
    for p in((-1.2,-1.35,3.35),(1.2,-1.35,3.35),(0,-1.2,4.35)): cy(.15,.22,p,dk,(math.pi/2,0,0)); o=cyl('mach',.12,.02,(p[0],p[1]-.12,p[2]),mat('lens','#0C1114',.08,spec=1),(math.pi/2,0,0),24); B.append(o)
    bpy.context.view_layer.update(); M=Mx.Translation((x,y,-.12))@Mx.Rotation(ang,4,'Z')
    for o in B: o.matrix_world=M@o.matrix_world
if K=='6-6':
    mud(); P=ring(-90,110,lights=False); rocks(260,4,-22,16,14); haze(.0065,.007); machine(6.4,-16,math.radians(-38))
    light('SPOT','rim',(27,-5,9),52000,'#CFE6FF',.4,target=(7,-15,1.5),spot=44,blend=.9); light('SPOT','key',(-10,-33,3.2),16000,'#DCEBFF',.3,target=(6,-16,2),spot=52,blend=1); light('AREA','amb',(-10,-40,40),1500,'#3F93BE',34,target=(4,0,8))
    camera((-1.6,-34.5,2.0),(2.7,-14,4.6),26); camjson('s66'); [rlay('s66_'+g,W,h,spp,lights=[g],aux=g=='rim') for g in('rim','key','amb')]
if K=='6-12':
    # 泥の上の小さな円柱。直径5cm、長さ10cm
    m=mud(size=3.2,n=520,amp=.0,cx=0,cy=.6,col='#6E6A5F'); vs=m.data.vertices; a=np.empty(len(vs)*3,np.float32); vs.foreach_get('co',a); a=a.reshape(-1,3); 
    for i in range(len(a)): x,y=a[i,0],a[i,1]; a[i,2]=.030*nz(x*1.6,y*1.6)+.012*nz(x*6,y*6,2)+.0045*nz(x*22,y*22,3)+.0016*nz(x*80,y*80,5)+.010*math.exp(-((math.hypot(x-.012,y)-.034)/.011)**2)*(.6+.8*nz(x*30,y*30,8))
    vs.foreach_set('co',a.ravel()); m.data.update(); n,l=nodes(bpy.data.materials['mud']); [q.inputs['Scale'].__setattr__('default_value',q.inputs['Scale'].default_value*26) for q in n if q.type in('TEX_NOISE','TEX_VORONOI')]
    for q in n:
        if q.type=='BUMP': q.inputs['Distance'].default_value=.0035
    mo=bump(mat('mortar','#A9A79D',.9),90,10,.45,.0012,col_var=.22); 
    def cylm(x,y,z,rot,seed):
        v=[];f=[];N=160;M=60;r=.025;L=.10
        for j in range(M+1):
            for i in range(N): t=i/N*math.tau; zz=j/M*L-L/2; e=min(1,(L/2-abs(zz))/.0016); rr=r*(1-.05*(1-e)**2)+.00025*nz(math.cos(t)*4,math.sin(t)*4,zz*120+seed)-.0009*max(0,nz(math.cos(t)*9+seed,math.sin(t)*9,zz*260)-.42)*3; v.append((rr*math.cos(t),rr*math.sin(t),zz))
        for j in range(M):
            for i in range(N): f.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
        k=len(v); v+=[(0,0,-L/2),(0,0,L/2)]; [f.append((k,(i+1)%N,i)) for i in range(N)]; [f.append((k+1,M*N+i,M*N+(i+1)%N)) for i in range(N)]
        o=mesh('mort',v,f,mo,loc=(x,y,z),rot=rot,smooth=True); bm=bmesh.new(); bm.from_mesh(o.data)
        for e in bm.edges:
            if len(e.link_faces)==2 and e.calc_face_angle()>.6: e.smooth=False
        bm.to_mesh(o.data); bm.free()
    cylm(.012,0,.050,(math.radians(3),math.radians(-4),.4),1); cylm(.115,.075,.030,(math.radians(88),0,math.radians(56)),4)
    # 標識のついた籠の一部
    st=bump(mat('cagem','#6C7476',.45,.8),60,6,.3,.001,rough_var=.2); [tube('cagem',[(-.36,y,.012),(.42,y,.030)],.004,st,10) for y in(.22,.40)]; [tube('cagem',[(x,.22,.014),(x,.22,.26),(x,.40,.27),(x,.40,.02)],.004,st,10) for x in(-.33,.02,.38)]; [tube('cagem',[(-.33,y,.26),(.38,y,.27)],.004,st,10) for y in(.22,.40)]
    R=random.Random(4); nm=bump(mat('nodule','#2A2724',.8),300,6,.5,.001)
    for i in range(70): x,y,r=R.uniform(-.5,.6),R.uniform(-.25,1.3),R.choice((.004,.006,.009,.014)); cy=lathe('nod',[(0,-r*.6),(r*.8,-r*.4),(r,0),(r*.75,r*.42),(0,r*.55)],nm,20,(x,y,.030*nz(x*1.6,y*1.6)+.012*nz(x*6,y*6,2)+r*.2))
    light('SPOT','head',(-.42,-.62,.62),14,'#EAF4FF',.018,target=(.03,.03,.02),spot=30,blend=.75); light('SPOT','back',(.75,1.1,.55),9,'#9FD0EE',.05,target=(0,0,.03),spot=50,blend=1); haze(.35,.25,size=(6,6,3),loc=(0,1,1.2))
    camera((-.075,-.47,.115),(.045,.0,.050),45,fstop=5.6,focus=.485); camjson('s612'); rlay('s612_head',W,h,spp,lights=['head'],aux=True); rlay('s612_back',W,h,spp,lights=['back'])
if K=='6-14':
    mud(); rocks(700,0,10,30,46,seed=7); haze(.0075,.008); light('SPOT','s',(2,-30,13),52000,'#E2F0FF',.3,target=(0,2,0),spot=46,blend=1); camera((0,-34,3.4),(0,4,2.6),26); camjson('s614'); rlay('s614_s',W,h,spp,lights=['s'],aux=True)
