from human import *
from hand import handmesh,skin,nails
"""皿の上の魚(5-2b) と 渡されるコップ(5-7)"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 32; h=W*9//16; s=reset()
from mathutils import noise as mn
nz=lambda x,y,z=0:mn.noise(V((x,y,z)))
s.world.node_tree.nodes['Background'].inputs[1].default_value=0
if K=='5-2b':
    exec(open('/home/claude/bl/room.py').read().split("def wood(")[1].join(["def wood(",""]).split("def fabric(")[0])
    tb=wood('tb','#4A3020',1.2,.34); box('table',(2.4,1.8,.04),(0,.3,-.02),tb,bev=.004)
    # 皿
    gl=mat('plate','#3A3A36',.30,spec=.5,coat=.35); bump(gl,7,6,.12,.003,col_var=.35,rough_var=.08); lathe('plate',[(0,.004),(.060,.004),(.064,.0),(.070,.0),(.074,.006),(.120,.014),(.158,.026),(.160,.0285),(.157,.0295),(.118,.0185),(.076,.0115),(0,.0105)],gl,160)
    # 魚: 横に寝かせる。頭が左。体の断面をつないで作る
    L=.235; prof=[(0,.004),(.02,.017),(.05,.030),(.10,.044),(.17,.057),(.25,.066),(.34,.0705),(.44,.069),(.54,.062),(.64,.050),(.74,.036),(.82,.024),(.88,.0165),(.93,.0145),(1,.015)]
    def HH(u): 
        for (a,p),(b,q) in zip(prof,prof[1:]):
            if u<=b: t=(u-a)/(b-a); return p+(q-p)*t
        return prof[-1][1]
    N=150;M=96;v=[];f=[]
    for i in range(N+1):
        u=i/N; q=sum(HH(min(1,max(0,u+d*.012))) for d in(-2,-1,0,1,2))/5; th=q*.36*(1-.35*u); x=-L/2+u*L; bend=.010*math.sin(u*3.0)
        for j in range(M):
            t=j/M*math.tau; c,s_=math.cos(t),math.sin(t); y=(q/2)*c*(1.0); z=(th/2)*math.copysign(abs(s_)**.82,s_); cut=0
            if s_>0:
                for cx,sl in((-.028,.55),(.020,.55)): 
                    dd=abs((x-cx)-sl*y)/.0016; 
                    if abs(y)<q*.30: cut=max(cut,math.exp(-dd*dd)*(1-(abs(y)/(q*.30))**4))
            z-=cut*.0032; r=.0006*nz(x*60,y*60,z*60)+.0011*nz(x*22,y*22,1)*max(0,s_); v.append((x,y+bend+(0 if u<.02 else .001),z*(1+0)+r+.0225))
    for i in range(N):
        for j in range(M): f.append((i*M+j,(i+1)*M+j,(i+1)*M+(j+1)%M,i*M+(j+1)%M))
    fm=mat('fish','#B9A98C',.40,spec=.55,coat=.35); n,l=nodes(fm); b=n['Principled BSDF']; b.inputs['Coat Roughness'].default_value=.25; tc=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['Object'],sp.inputs[0]); mr=n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=-.030; mr.inputs['From Max'].default_value=.036; l.new(sp.outputs['Y'],mr.inputs['Value']); r=n.new('ShaderNodeValToRGB'); l.new(mr.outputs[0],r.inputs[0]); e=r.color_ramp.elements; e[0].position=0; e[0].color=srgb('#D8C8A4'); e[1].position=1; e[1].color=srgb('#3E3A33'); q=e.new(.45); q.color=srgb('#B08E5C'); q=e.new(.72); q.color=srgb('#77593A')
    t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=28; t.inputs['Detail'].default_value=10; t.inputs['Roughness'].default_value=.68; l.new(tc.outputs['Object'],t.inputs['Vector']); r2=n.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position=.47; r2.color_ramp.elements[0].color=(0,0,0,1); r2.color_ramp.elements[1].position=.62; r2.color_ramp.elements[1].color=(1,1,1,1); l.new(t.outputs[0],r2.inputs[0]); mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; l.new(r2.outputs[0],mx.inputs['Factor']); l.new(r.outputs[0],mx.inputs['A']); mx.inputs['B'].default_value=srgb('#1C120B'); l.new(mx.outputs['Result'],b.inputs['Base Color'])
    vo=n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=420; mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1.5,1); l.new(tc.outputs['Object'],mp.inputs[0]); l.new(mp.outputs[0],vo.inputs['Vector']); ad=n.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=1.6; l.new(t.outputs[0],ad.inputs[0]); l.new(vo.outputs['Distance'],ad.inputs[2]); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.0009; l.new(ad.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal'])
    mesh('fish',v,f,fm,smooth=True); fin=bump(mat('fin','#5A4630',.7),160,6,.6,.001,col_var=.5)
    def fan(p,a0,a1,l0,l1,z=.0225,n_=22,th=.0012):
        vv=[(p[0],p[1],z)];g=[]
        for i in range(n_+1): a=math.radians(a0+(a1-a0)*i/n_); q=l0+(l1-l0)*abs(math.sin(i/n_*math.pi*1.0-0))**.6*0+(l0 if False else (l0+(l1-l0)*(2*abs(i/n_-.5))**1.3)); q*=1+.07*nz(i*.9,2); vv.append((p[0]+math.cos(a)*q,p[1]+math.sin(a)*q,z+.0015*math.sin(i*1.7)+.003*nz(i*.3,7)))
        for i in range(n_): g.append((0,i+1,i+2))
        o=mesh('fin',vv,g,fin); m_=o.modifiers.new('s','SOLIDIFY'); m_.thickness=th; m_.offset=0
    fan((L/2-.006,.003),-42,42,.030,.056); fan((-.03,.028),35,150,.026,.022); fan((.035,-.020),-120,-40,.022,.016)
    lathe('eye',[(.0043,-.001),(.0038,.0010),(.0022,.0021),(0,.0025)],mat('eye','#8E8672',.25,spec=.7),32,(-L/2+.026,.0080,.0300)); lathe('eye',[(.0021,.0),(.0014,.0006),(0,.0008)],mat('pup','#14110D',.15),24,(-L/2+.026,.0080,.0320)); tube('gill',[(-L/2+.047+.007*math.cos(a_),.001+.022*math.sin(a_),.0335-.006*abs(math.sin(a_))) for a_ in [x_*.12-1.25 for x_ in range(22)]],.0007,mat('gillm','#2A1C12',.8),6)
    R=random.Random(3); sm=mat('salt','#F4F1EA',.3); 
    for i in range(130): x,y=R.uniform(-.10,.09),R.uniform(-.022,.028); r_=R.uniform(.00035,.0009); box('salt',(r_,r_,r_),(x,y*.72,.0225+HH(min(.95,max(.05,(x+L/2)/L)))*.18*(1-.35*(x+L/2)/L)*math.sqrt(max(.05,1-(y*.72/(HH(min(.95,max(.05,(x+L/2)/L)))/2))**2))+.0012),sm,(R.random()*3,R.random()*3,0))
    # 大根おろし、かぼすの半分、はじかみ
    dm=mat('dai','#EEF0E8',.35); dm.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.4; bump(dm,220,8,.9,.0018); lathe('dai',[(.021,0),(.020,.007),(.014,.017),(.006,.023),(0,.0245)],dm,64,(.082,-.050,.013)); kb=bump(mat('kab','#3F6B2A',.4),240,4,.4,.0006); lathe('kab',[(0,-.017),(.010,-.0155),(.0165,-.008),(.018,0)],kb,64,(.046,-.066,.031)); lathe('kabi',[(0,.0002),(.0168,.0002),(.018,0)],mat('kabi','#D9DE9A',.25,spec=.7),64,(.046,-.066,.031))
    for i in range(9): a=i/9*math.tau; tube('kabr',[(.046,-.066,.0315),(.046+.0155*math.cos(a),-.066+.0155*math.sin(a),.0315)],.0004,mat('kabr','#F0F2D8',.4),6)
    # 箸、小皿、椀、奥の杯
    hs=mat('hashi','#1A0E0A',.18,coat=.8); [tube('hashi',[(-.235+i*.010,-.165,.0075),(.02+i*.008,-.158-.004*i,.0070)],.0032,hs,12) for i in(0,1)]; lathe('oki',[(0,0),(.012,0),(.013,.006),(0,.0065)],gl,32,(-.21,-.162,0)); bw=mat('bowl','#5C1A14',.12,coat=1); lathe('bowl',[(0,.004),(.024,.004),(.025,0),(.028,0),(.030,.008),(.052,.030),(.059,.058),(.0575,.0585),(.050,.031),(.028,.012),(0,.0115)],bw,96,(.235,.045,0)); lathe('sou',[(0,.0),(.052,.0),(.0565,.0)],mat('soup','#5A3A1C',.06,spec=.8),64,(.235,.045,.050))
    g=glassm('cupg'); lathe('cup',[(0,0),(.024,0),(.026,.003),(.030,.074),(.0288,.074),(.0248,.007),(0,.006)],g,96,(-.20,.13,0)); lathe('cupw',[(0,.0058),(.0249,.0068),(.0276,.050),(0,.050)],glassm('cupwa','#F2FBFF',1.333),96,(-.20,.13,0))
    light('AREA','lamp',(-.28,.55,.62),9.5,'#FFB878',.16,target=(0,0,0)); light('AREA','lamp',(.9,-.1,.55),1.3,'#FFC898',.4,target=(0,0,0)); light('AREA','sea',(.3,1.6,.8),3.2,'#2F8AC0',1.6,target=(0,.1,0))
    lathe('lampb',[(.05,.36),(.10,.26)],mat('emi_lamp','#FFE2B8',.8,emit='#FFB368',es=5),64,(-.52,1.05,0)); box('back',(6,.1,3),(0,2.6,1),mat('bk','#0A141C',.8)); 
    camera((-.055,-.41,.245),(.004,.0,.012),58,fstop=2.6,focus=.478); camjson('s52b'); rlay('s52b_lamp',W,h,spp,lights=['lamp'],aux=True,transparent=False); rlay('s52b_sea',W,h,spp,lights=['sea'],transparent=False)
if K=='5-7':
    # 手袋の手がコップを握って差し出す。奥は駅の灯りと太い管(ぼける)
    g=glassm('cupg'); wa=glassm('wat','#F2FBFF',1.333); r=.0335;H_=.112; lathe('cup',[(0,.0),(r*.86,0),(r*.90,.002),(r,H_),(r-.0006,H_+.0009),(r-.0018,H_),(r*.90-.0020,.011),(r*.6,.0085),(0,.008)],g,128); wl=.090; rr=lambda z:(r*.90-.0020)+(r-.0018-(r*.90-.0020))*(z-.011)/(H_-.011); lathe('cup',[(0,.0078),(r*.6,.0083),(rr(.011)+.0001,.0108),(rr(wl)+.0001,wl+.0011),(rr(wl)-.0012,wl+.0003),(rr(wl)-.004,wl),(0,wl)],wa,128)
    # 指がコップを回り込む。手は右から。手のひらは右側面(+x)
    fg=[];fr=[]; Q=r+.0098
    for i,(z,a_) in enumerate(((.0540,(-62,-112,-152,-180)),(.0345,(-58,-110,-153,-184)),(.0150,(-60,-110,-152,-181)),(-.0050,(-70,-118,-150,-172)))):
        p=[]
        for j,a in enumerate(a_): q=Q+(.0135,.0035,.0012,.0008)[j]; t=math.radians(a+28); p.append((q*math.cos(t),q*math.sin(t),z+(.004,.002,0,-.001)[j]))
        fg.append(p); w=(.0100,.0102,.0098,.0088)[i]; fr.append([w*1.12,w*1.03,w*.97,w*.86])
    th=[(.052,.012,.020),(.046,.038,.036),(.022,.0405,.050),(-.003,.0425,.058)]; fg.append(th); fr.append([.0165,.0138,.0122,.0100])
    pl=[((.050,-.020,.056),(.078,-.004,.046),.0125,.0170),((.050,-.022,.036),(.080,-.002,.032),.0128,.0175),((.049,-.022,.017),(.080,-.001,.020),.0125,.0170),((.047,-.018,-.003),(.078,.002,.010),.0112,.0160),((.052,.012,.020),(.084,.006,.022),.0165,.0190),((.080,.0,.032),(.135,.014,.016),.0240,.0225),((.135,.014,.016),(.30,.060,-.020),.0235,.036)]
    gv=bump(mat('glove','#2B3034',.62),260,6,.45,.0009,col_var=.25); handmesh('hand',dict(palm=pl,f=fg,r=fr),k=.0085,res=.0011,m=gv,noise=.00016); cf=bump(mat('cuff','#B4532A',.8),300,4,.3,.001); solid('sleeve',[(0,.150,.018,.011,.32,.066,-.026,.034,.050,0),(0,.147,.0175,.012,.160,.021,.008,.0365,.0365,0)],.004,.0022,cf,noise=.0010,ns=60)
    con=bump(mat('con','#4E5355',.85),1.6,9,.45,.02,col_var=.3); big=mat('big','#7F8A8C',.4,.25); stl=mat('stl','#626C70',.36,.85); box('wall',(12,.2,6),(0,3.0,1),con); o=cyl('pipe',.55,12,(0,2.3,.35),big,(0,math.pi/2,0),96); [cyl('pipe',.78,.12,(x,2.3,.35),stl,(0,math.pi/2,0),64) for x in(-1.4,1.9)]; cyl('pipe',.14,12,(0,2.5,1.35),mat('org','#B4532A',.5),(0,math.pi/2,0),48)
    for x,y,z,e_ in((-.40,1.35,.36,30),(.80,1.8,.62,40),(-1.7,1.9,.75,40)): em=emi('lamp','#FFC88C',30); lathe('bulb',[(0,-.05),(.04,-.045),(.055,0),(.04,.05),(0,.055)],em,32,(x,y,z)); light('POINT','lamp',(x,y-.09,z),e_,'#FFC88C',.06)
    light('AREA','lamp',(-.55,.30,.42),7.5,'#FFD0A0',.16,target=(.01,0,.05)); light('AREA','lamp',(-.42,-.62,.40),1.5,'#FFD3A8',.25,target=(.03,0,.03)); light('AREA','fill',(.45,-.75,.35),1.4,'#5FA8D0',.5,target=(.05,0,.03))
    camera((-.09,-.62,.150),(.028,0,.050),62,fstop=2.8,focus=.615); camjson('s57'); rlay('s57_fg',W,h,spp,lights=['lamp','fill'],aux=True,transparent=False); rlay('s57_bg',W,h,spp,lights=['lamp','fill'],hide=['hand','sleeve','cup'],transparent=False); rlay('s57_al',W,h,8,lights=[],hide=['wall','pipe','bulb'])
if K=='5-7t':
    # 盆にのせたコップが、右から差し出される。冷たい水なので、外側に細かい水滴がつく
    g=glassm('cupg'); wa=glassm('wat','#F2FBFF',1.333); r=.0335;H_=.112; lathe('cup',[(0,.0),(r*.86,0),(r*.90,.002),(r,H_),(r-.0006,H_+.0009),(r-.0018,H_),(r*.90-.0020,.011),(r*.6,.0085),(0,.008)],g,128); wl=.084; rr=lambda z:(r*.90-.0020)+(r-.0018-(r*.90-.0020))*(z-.011)/(H_-.011); lathe('cup',[(0,.0078),(r*.6,.0083),(rr(.011)+.0001,.0108),(rr(wl)+.0001,wl+.0011),(rr(wl)-.0012,wl+.0003),(rr(wl)-.004,wl),(0,wl)],wa,128)
    import bmesh; q=np.random.default_rng(5); bm=bmesh.new(); n=0
    while n<330:
        z=q.uniform(.006,wl*1.02); a=q.uniform(0,2*math.pi); d=min(.0019,.00035+q.exponential(.00038))*(1.15 if z<wl*.8 else .7); R=(r*.90+(r-r*.90)*(z-.002)/(H_-.002)); st=1+.5*(d>.0012)
        M=__import__('mathutils').Matrix; bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1,matrix=M.Translation((R*math.cos(a),R*math.sin(a),z))@M.Rotation(a,4,'Z')@M.Diagonal((d*.55,d,d*st,1))); n+=1
    me=bpy.data.meshes.new('drops'); bm.to_mesh(me); bm.free(); [setattr(p,'use_smooth',True) for p in me.polygons]; o=bpy.data.objects.new('cup_drops',me); o.data.materials.append(wa); s.collection.objects.link(o)
    ts=bump(mat('tray','#7E878D',.36,.95),2,420,.10,.0004,rough_var=.10); X0=-.112;X1=.70;Y0=-.118;Y1=.135; cx=(X0+X1)/2;cy=(Y0+Y1)/2; box('tray',(X1-X0,Y1-Y0,.0035),(cx,cy,-.0060),ts,bev=.0012)
    for sz,lo in(((X1-X0,.0030,.0150),(cx,Y0,-.0005)),((X1-X0,.0030,.0150),(cx,Y1,-.0005)),((.0030,Y1-Y0,.0150),(X0,cy,-.0005))): box('tray',sz,lo,ts,bev=.0013)
    lathe('tray',[(0,-.0042),(.0475,-.0042),(.0488,-.0034),(.0488,-.0010),(.0478,0),(0,0)],bump(mat('felt','#16303E',.92),900,3,.35,.0006,col_var=.25),96)
    con=bump(mat('con','#4E5355',.85),1.6,9,.45,.02,col_var=.3); big=mat('big','#7F8A8C',.4,.25); stl=mat('stl','#626C70',.36,.85); box('wall',(12,.2,6),(0,3.0,1),con); o=cyl('pipe',.55,12,(0,2.3,.35),big,(0,math.pi/2,0),96); [cyl('pipe',.78,.12,(x,2.3,.35),stl,(0,math.pi/2,0),64) for x in(-1.4,1.9)]; cyl('pipe',.14,12,(0,2.5,1.35),mat('org','#B4532A',.5),(0,math.pi/2,0),48)
    for x,y,z,e_ in((-.40,1.35,.36,30),(.80,1.8,.62,40),(-1.7,1.9,.75,40)): em=emi('lamp','#FFC88C',30); lathe('bulb',[(0,-.05),(.04,-.045),(.055,0),(.04,.05),(0,.055)],em,32,(x,y,z)); light('POINT','lamp',(x,y-.09,z),e_,'#FFC88C',.06)
    light('AREA','lamp',(-.50,.34,.40),6.5,'#FFD0A0',.16,target=(.01,0,.05)); light('AREA','lamp',(-.42,-.62,.40),1.2,'#FFD3A8',.25,target=(.03,0,.03)); light('AREA','fill',(.45,-.75,.35),1.2,'#5FA8D0',.5,target=(.05,0,.03)); light('AREA','lamp',(.30,.70,.55),1.5,'#FFE0BC',.40,target=(.05,0,0))
    camera((-.135,-.56,.165),(-.005,0,.040),58,fstop=2.8,focus=.575); camjson('s57t'); rlay('s57t_fg',W,h,spp,lights=['lamp','fill'],aux=True,transparent=False); rlay('s57t_bg',W,h,spp,lights=['lamp','fill'],hide=['tray','cup'],transparent=False); rlay('s57t_al',W,h,8,lights=[],hide=['wall','pipe','bulb'])
