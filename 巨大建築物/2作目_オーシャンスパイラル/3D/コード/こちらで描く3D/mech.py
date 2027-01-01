from human import *
"""機械室とゴンドラ: 4-6/4-7/4-5a 発電室 / 5-4 駅の管と圧力計 / win ゴンドラの窓"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 32; h=W*9//16; s=reset()
s.world.node_tree.nodes['Background'].inputs[1].default_value=0
def paint(name,col,ro=.45,metal=0,wear=.35):
    m=mat(name,col,ro,metal); n,l=nodes(m); b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=3.2; t.inputs['Detail'].default_value=12; t.inputs['Roughness'].default_value=.68; l.new(tc.outputs['Object'],t.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); c=srgb(col)[:3]; e=r.color_ramp.elements; e[0].position=.36; e[0].color=tuple(x*(1-wear)*.7 for x in c)+(1,); e[1].position=.58; e[1].color=c+(1,); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); mr=n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=min(1,ro+.25); mr.inputs['To Max'].default_value=max(.08,ro-.12); l.new(t.outputs[0],mr.inputs['Value']); l.new(mr.outputs[0],b.inputs['Roughness']); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.01; l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
def pipe(pts,r,m,bend=None,name='pipe'):
    """角を丸めた管"""
    P=[V(p) for p in pts]; bend=bend or r*2.2; o=[P[0]]
    for i in range(1,len(P)-1):
        a=(P[i-1]-P[i]).normalized(); b=(P[i+1]-P[i]).normalized(); q0=P[i]+a*bend; q1=P[i]+b*bend
        for k in range(13): t=k/12; o.append(q0.lerp(P[i],t).lerp(P[i].lerp(q1,t),t))
    o.append(P[-1]); return tube(name,o,r,m,24)
def flange(p,ax,r,m,t=.07,n=12,name='pipe'):
    ax=V(ax).normalized(); e=ax.to_track_quat('Z','Y'); 
    for sg in(-.53,.53): cyl(name,r*1.42,t,V(p)+ax*t*sg*1.05,m,e.to_euler(),64)
    for i in range(n): a=i/n*math.tau; q=e@V((math.cos(a)*r*1.24,math.sin(a)*r*1.24,0)); cyl(name,r*.075+.006,t*2.9,V(p)+q,m,e.to_euler(),6,smooth=False)
def wheel(p,ax,r,m,name='pipe'):
    e=V(ax).to_track_quat('Z','Y'); pts=[V(p)+e@V((math.cos(i/48*math.tau)*r,math.sin(i/48*math.tau)*r,0)) for i in range(48)]; tube(name,pts,r*.07,m,8,closed=True)
    for i in range(3): a=i/3*math.tau; tube(name,[V(p),V(p)+e@V((math.cos(a)*r,math.sin(a)*r,0))],r*.05,m,8)
    cyl(name,r*.12,r*.22,p,m,e.to_euler(),24)
def cagelamp(p,name,e,col='#FFC98A',r=.075,d=(0,0,-1),dk=None,spot=None):
    dk=dk or mat('cage','#15181A',.4,.8); q=(-V(d)).to_track_quat('Z','Y'); em=emi(name,col,22); cyl('lampbase',r*1.15,.09,V(p)-V(d)*(-.02),dk,q.to_euler(),32); lathe('bulb',[(0,-r*1.5),(r*.62,-r*1.25),(r*.86,-r*.5),(r*.86,.0),(0,0)],em,32,V(p)); o=bpy.context.scene.objects[-1]; o.rotation_euler=q.to_euler()
    for i in range(6): a=i/6*math.tau; tube('cage',[V(p)+q@V((math.cos(a)*r*1.1,math.sin(a)*r*1.1,0)),V(p)+q@V((math.cos(a)*r*1.1,math.sin(a)*r*1.1,-r*1.4)),V(p)+q@V((math.cos(a)*r*.4,math.sin(a)*r*.4,-r*1.95))],.004,dk,6)
    return light('POINT',name,V(p)+V(d)*r*2.6,e,col,r*.8)
def gauge(p,r=.32,m=None,txt=True,needle=None,name='gauge'):
    """手前(-y)を向いた圧力計"""
    m=m or paint('brass','#8A6B38',.3,1); x,y,z=p; o=lathe(name,[(0,.10),(r*1.02,.10),(r*1.08,.06),(r*1.08,-.02),(r*1.0,-.045),(r*.95,-.03),(r*.95,.0),(0,.0)],m,96,p); o.rotation_euler=(-math.pi/2,0,0)
    f=mat('dial','#E6E2D6',.6); cyl(name,r*.95,.004,(x,y+.0,z),f,(math.pi/2,0,0),96); bk=mat('ink','#14161A',.6); rd_=mat('red','#A62A1E',.6); Y=y-.004
    def seg(a,r0,r1,w,mm): 
        c,q=math.sin(a),math.cos(a); n=(q,-c); mesh(name,[(x+c*r0+n[0]*w,Y,z+q*r0+n[1]*w),(x+c*r1+n[0]*w,Y,z+q*r1+n[1]*w),(x+c*r1-n[0]*w,Y,z+q*r1-n[1]*w),(x+c*r0-n[0]*w,Y,z+q*r0-n[1]*w)],[(0,1,2,3)],mm)
    A=lambda v:math.radians(-135+270*v/400)
    for v in range(0,401,10): seg(A(v),r*(.78 if v%50 else .72),r*.86,r*(.006 if v%50 else .012),bk)
    for i in range(30): 
        a0,a1=A(320+80*i/30),A(320+80*(i+1)/30); mesh(name,[(x+math.sin(a)*q*r,Y,z+math.cos(a)*q*r) for a,q in((a0,.88),(a1,.88),(a1,.93),(a0,.93))],[(0,1,2,3)],rd_)
    if txt:
        ft=bpy.data.fonts.load('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc') if os.path.exists('/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc') else None
        def T(t,px,pz,sz):
            c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=sz; c.align_x='CENTER'; c.align_y='CENTER'; 
            if ft: c.font=ft
            c.materials.append(bk); q=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(q); q.location=(px,Y-.001,pz); q.rotation_euler=(math.pi/2,0,0)
        for v in range(0,401,50): T(str(v),x+math.sin(A(v))*r*.585,z+math.cos(A(v))*r*.585,r*.135)
        T('気圧',x,z-r*.36,r*.13)
    if needle is not None:
        a=A(needle); nd=mat('needle','#101214',.4); c,q=math.sin(a),math.cos(a); n=(q,-c); Y2=y-.016; mesh('needle',[(x-c*r*.2+n[0]*r*.03,Y2,z-q*r*.2+n[1]*r*.03),(x+c*r*.76,Y2,z+q*r*.76),(x-c*r*.2-n[0]*r*.03,Y2,z-q*r*.2-n[1]*r*.03)],[(0,1,2)],nd); cyl('needle',r*.06,.012,(x,y-.014,z),m,(math.pi/2,0,0),32)
def grate(x0,x1,y0,y1,z,m):
    for i in range(int((x1-x0)/.055)): box('grate',(.006,y1-y0,.035),(x0+i*.055,(y0+y1)/2,z),m)
    for i in range(int((y1-y0)/.35)): box('grate',(x1-x0,.008,.02),((x0+x1)/2,y0+i*.35,z),m)
def rotor(p,R,n=19,m=None,hub=.30):
    """正面(-y)を向いた羽根車。原点まわりにyで回す"""
    v=[];f=[]; ns=14
    for b in range(n):
        a0=b/n*math.tau
        for i in range(ns+1):
            u=i/ns; r=R*(hub+(1-hub)*u); tw=math.radians(28+30*u); ch=R*(.30-.05*u); sw=.10*math.sin(u*2.4)
            for j in range(7):
                q=j/6-.5; th=a0+sw+q*ch*math.cos(tw)/r; y=q*ch*math.sin(tw)+.018*R*math.cos(q*math.pi); v.append((r*math.sin(th),y,r*math.cos(th)))
        base=b*(ns+1)*7
        for i in range(ns):
            for j in range(6): a=base+i*7+j; f.append((a,a+1,a+8,a+7))
    o=mesh('rotor',v,f,m,smooth=True); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=R*.012; o.location=p
    c=lathe('rotor',[(0,-R*.42),(R*.07,-R*.405),(R*.16,-R*.33),(R*.25,-R*.18),(R*hub*1.0,-R*.02),(R*hub*1.03,R*.10),(R*hub,R*.2),(0,R*.2)],m,96); 
    for vv in c.data.vertices: x,y,z=vv.co; vv.co=(x,z,y)
    c.data.flip_normals(); c.location=p; c.parent=None; 
    # 回っているのが分かる白い印
    mk=mat('mark','#D8D4C8',.6); mesh('rotor',[(math.sin(a)*r,-R*.42+(r/(R*.25))**2*R*.235-.012,math.cos(a)*r) for a,r in((-.16,R*.06),(.16,R*.06),(.10,R*.19),(-.10,R*.19))],[(0,1,2,3)],mk).location=p; return o
if K in('4-6','4-7','4-5a','rot','rot45'):
    con=bump(mat('con','#5C6062',.85),1.4,9,.4,.02,col_var=.3); stl=paint('stl','#5E686C',.38,.85); org=paint('org','#B4532A',.5); blu=paint('blu','#2B6C96',.45); dk=paint('dk','#23292C',.45,.6); wh=paint('case','#8E9696',.42,.2); lag=bump(mat('lag','#9A968C',.7),9,4,.3,.01,col_var=.2)
    box('wall',(16,.4,8),(0,4.2,3.2),con); box('wall',(.4,14,8),(-6.4,-2.6,3.2),con); box('wall',(.4,14,8),(6.6,-2.6,3.2),con); box('ceil',(16,14,.4),(0,-2.6,6.3),con); fl=paint('fl','#2C3235',.22,.3); box('floor',(16,14,.3),(0,-2.6,-.15),fl)
    C=V((0,0,2.75)); R=1.72; b=[(R*1.02,1.5),(R*1.02,-.18),(R*1.10,-.42),(R*1.24,-.55),(R*1.34,-.50),(R*1.36,-.30),(R*1.36,.0),(R*1.22,.05),(R*1.22,1.5)]
    c=lathe('case',b,wh,128); 
    for vv in c.data.vertices: x,y,z=vv.co; vv.co=(x,z,y)
    c.data.flip_normals(); c.location=C
    for i in range(28): a=i/28*math.tau; cyl('case',.045,.09,C+V((math.sin(a)*R*1.30,-.53,math.cos(a)*R*1.30)),stl,(math.pi/2,0,0),6,smooth=False)
    lathe_in=cyl('case',R*1.02,.05,C+V((0,1.45,0)),dk,(math.pi/2,0,0),96); em=emi('inner','#8FD8FF',1.6); 
    for i in range(12): a=i/12*math.tau+.1; cyl('innerl',.05,.02,C+V((math.sin(a)*R*.86,1.40,math.cos(a)*R*.86)),em,(math.pi/2,0,0),16)
    il=light('AREA','inner',C+V((0,1.35,0)),260,'#8FD0F2',3.0,rot=(math.radians(90),0,0)); il.data.shape='DISK'
    rotor(C,R*.985,19,paint('blade','#9AA3A6',.28,.95,.2))
    for sx in(-1,1):
        for q in range(2): box('case',(.34,.9,1.3),C+V((sx*1.5,.5-0*q,-2.1)),dk,(0,sx*.25,0),.04)
    box('case',(4.4,2.2,.32),C+V((0,.6,-2.6)),dk,bev=.03)
    pipe([(-6.3,1.4,4.6),(-3.6,1.4,4.6),(-3.6,1.4,.0)],.52,lag); flange((-3.6,1.4,2.2),(0,0,1),.52,stl); flange((-4.6,1.4,4.6),(1,0,0),.52,stl); cyl('pipe',.535,.16,(-3.6,1.4,3.1),org,n=64)
    pipe([(6.5,1.5,4.9),(3.7,1.5,4.9),(3.7,1.5,.0)],.58,lag); flange((3.7,1.5,2.0),(0,0,1),.58,stl); flange((4.8,1.5,4.9),(1,0,0),.58,stl); cyl('pipe',.595,.16,(3.7,1.5,2.95),blu,n=64)
    pipe([(-6.3,-1.6,1.1),(-4.7,-1.6,1.1),(-4.7,3.9,1.1)],.20,org); pipe([(-6.3,-1.2,.62),(-4.3,-1.2,.62),(-4.3,3.9,.62)],.13,blu); wheel((-4.7,-1.0,1.62),(0,0,1),.24,org); cyl('pipe',.03,.4,(-4.7,-1.0,1.42),stl)
    for i,x in enumerate((4.9,5.3,5.6)): pipe([(x,3.9,.35+i*.25),(x,-6,.35+i*.25)],.09,(stl,blu,org)[i])
    for x in(-6.1,6.3): pipe([(x,-7,5.6),(x,3.9,5.6)],.14,stl)
    for y in(-4.6,-1.4,1.8): box('beam',(13,.26,.34),(0,y,5.92),dk,bev=.02)
    for x in(-2.9,2.9): tube('rail',[(x,-6,1.05),(x,-1.15,1.05)],.028,stl); tube('rail',[(x,-6,.55),(x,-1.15,.55)],.02,stl); [tube('rail',[(x,-6+i*1.2,0),(x,-6+i*1.2,1.05)],.024,stl) for i in range(5)]
    tube('rail',[(-2.9,-1.15,1.05),(2.9,-1.15,1.05)],.028,stl); tube('rail',[(-2.9,-1.15,.55),(2.9,-1.15,.55)],.02,stl); [tube('rail',[(-2.9+i*1.16,-1.15,0),(-2.9+i*1.16,-1.15,1.05)],.024,stl) for i in range(6)]
    # 右の壁の丸窓(外は闇)と時計
    lathe('port',[(.52,-.02),(.74,-.02),(.78,.05),(.74,.12),(.54,.12),(.50,.04)],stl,64,(0,0,0)); o=bpy.context.scene.objects[-1]; o.rotation_euler=(0,-math.pi/2,0); o.location=(6.39,-1.9,2.5); g=mat('void','#010203',.04,spec=.8); cyl('port',.52,.02,(6.385,-1.9,2.5),g,(0,math.pi/2,0),64)
    cagelamp((-2.6,-1.4,5.72),'key',150); cagelamp((2.7,-1.4,5.72),'key',150); cagelamp((-6.15,-3.4,3.4),'sub',46,d=(1,0,-.2)); cagelamp((6.1,-4.6,3.5),'sub',42,d=(-1,0,-.2)); cagelamp((0,1.9,5.72),'sub',90); cagelamp((-4.95,2.6,3.9),'one',58,'#FFC488',d=(0,-1,-.1))
    if K in('4-6','rot','rot45'):
        r45=K=='rot45'
        if r45: camera((-1.4,-6.0,2.1),(1.2,1.0,2.7),25); camjson('s45'); rlay('s45_bg',W,h,int(spp*2.6),hide=['rotor'],lights=['inner','key','sub','one'])
        else: camera((.9,-7.6,1.62),(-.12,0,2.72),27); camjson('s46')
        if K=='4-6': rlay('s46_in',W,h,spp,hide=['rotor'],lights=['inner'],aux=True); rlay('s46_key',W,h,spp,hide=['rotor'],lights=['key']); rlay('s46_sub',W,h,spp,hide=['rotor'],lights=['sub','one'])
        else:
            ro=[o for o in s.objects if o.name.startswith('rotor')]; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; N=12; tot=3*math.tau/19; sold=[o.name for o in s.objects if o.type in('MESH','CURVE') and not o.name.startswith('rotor')]
            for o in ro:
                o.rotation_mode='XYZ'
                for fr,a in((0,0),(N,tot)): o.rotation_euler=(0,a,0); o.keyframe_insert('rotation_euler',frame=fr)
                ad=o.animation_data.action
                try: fcs=ad.fcurves
                except Exception: fcs=[fc for ly in ad.layers for st in ly.strips for cb in st.channelbags for fc in cb.fcurves]
                for fc in fcs:
                    fc.extrapolation='LINEAR'
                    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
            s.render.use_border=True; s.render.use_crop_to_border=False; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=(.17,.71,.02,.98) if r45 else (.26,.74,.18,.98)
            for i in range(N): s.frame_set(i); rlay(f's4{5 if r45 else 6}_r{i:02d}',W,h,spp,holdout=sold)
    if K=='4-7': camera((-2.0,-6.6,1.5),(-2.6,1.5,2.9),26); camjson('s47'); [rlay('s47_'+g_,W,h,spp,lights=[g_],aux=g_=='one') for g_ in('one','key','sub','inner')]
    if K=='4-5a': camera((-1.4,-6.0,2.1),(1.2,1.0,2.7),25); camjson('s45'); rlay('s45_all',W,h,spp,lights=['inner','key','sub','one'],aux=True)
if K=='5-4':
    con=bump(mat('con','#4E5355',.85),1.6,9,.45,.02,col_var=.3); stl=paint('stl','#626C70',.36,.85); big=paint('big','#7F8A8C',.40,.25); org=paint('org','#B4532A',.5); blu=paint('blu','#2B6C96',.45); dk=paint('dk','#1E2427',.45,.6)
    box('wall',(20,.3,6),(0,1.6,2),con); box('floor',(20,5,.2),(0,-.6,-.6),paint('fl','#2A3032',.25,.3))
    pipe([(-10,.55,1.35),(10,.55,1.35)],.72,big); [flange((x,.55,1.35),(1,0,0),.72,stl,.10,20) for x in(-5.2,-1.75,1.75,5.2)]; [cyl('pipe',.735,.12,(x,.55,1.35),blu,(0,math.pi/2,0),96) for x in(-3.4,3.5)]
    pipe([(-10,.9,3.0),(10,.9,3.0)],.18,org); pipe([(-10,1.0,3.5),(10,1.0,3.5)],.13,stl); pipe([(-10,.5,.12),(10,.5,.12)],.10,stl)
    pipe([(0,.1,1.35),(0,-.42,1.35),(0,-.42,1.78)],.055,stl,name='gauge'); cyl('gauge',.10,.10,(0,-.13,1.35),stl,(math.pi/2,0,0),6,smooth=False); gauge((0,-.44,2.02),.27,needle=None)
    pipe([(-1.0,.3,2.0),(-1.0,.3,3.0)],.07,stl); wheel((-1.0,.02,2.36),(0,-1,0),.17,org,name='gauge'); cyl('gauge',.02,.3,(-1.0,.16,2.36),stl,(math.pi/2,0,0)); [box('brk',(.10,1.1,.16),(x,1.05,.30),dk) for x in(-4.6,-2.6,-.6,1.2,3.4,5.6)]
    cagelamp((1.35,.6,3.02),'key',60,'#FFC88C',r=.08); cagelamp((-3.3,.6,3.02),'key',40,'#FFC88C',r=.08); cagelamp((6.2,.6,3.02),'key',40,'#FFC88C',r=.08); light('AREA','fill',(0,-5,3.6),40,'#3D7FA6',4,target=(0,0,1.2)); light('SPOT','key',(-1.5,-3.6,3.3),150,'#FFD6A6',.12,target=(.1,-.2,1.7),spot=62,blend=1)
    camera((.42,-2.75,1.80),(.42,0,1.80),15); camjson('s54'); H2=W*9//16//2; rlay('s54_gkey',W,H2,spp,lights=['key'],holdout=['wall','floor','pipe','brk','lampbase','bulb','cage'],aux=True); rlay('s54_gfill',W,H2,spp,lights=['fill'],holdout=['wall','floor','pipe','brk','lampbase','bulb','cage']); [setattr(o,'visible_camera',False) for o in s.objects if o.name.startswith(('gauge','dial','needle'))]; rlay('s54_key',W,H2,spp,lights=['key'],aux=True); rlay('s54_fill',W,H2,spp,lights=['fill'])
