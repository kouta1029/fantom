from human import *
"""船の甲板 / 球体の底の乗り場 / 久米島の取水の浜"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 32; h=W*9//16; s=reset(); bg=s.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=0
def sund(name,e,el,az,size=1.): 
    e_,a=math.radians(el),math.radians(az); d=V((math.sin(a)*math.cos(e_),math.cos(a)*math.cos(e_),math.sin(e_))); return light('SUN',name,d*50,e,'#FFFFFF',math.radians(size),rot=(-d).to_track_quat('-Z','Y').to_euler())
if K=='deck':
    wd=bump(mat('wood','#6B4A2E',.42),14,6,.25,.004,col_var=.3,rough_var=.1); wh=bump(mat('white','#C9CCC8',.35),20,4,.1,.002,rough_var=.1); st=mat('steel','#8A9094',.3,.9)
    y=3.0; box('rail',(9,.10,.045),(0,y,1.09),wd,bev=.018,seg=3); [tube('rail',[(-4.5,y,z),(4.5,y,z)],.014 if z>.2 else .02,st,12) for z in(.18,.40,.62,.84)]
    for x in np.arange(-4.1,4.3,1.38): cyl('rail',.026,1.07,(x,y,.535),wh,n=20); cyl('rail',.055,.05,(x,y,.02),wh,n=20)
    box('dk',(12,8,.1),(0,0,-.05),wd); box('dk',(12,.18,.12),(0,y+.12,.05),wh,bev=.02)
    # 救命浮環
    v=lathe('ringb',[(.29+.055*math.cos(t),.055*math.sin(t)) for t in np.linspace(0,math.tau,20)],bump(mat('lb','#C8542A',.5),30,3,.1,.002),64); v.rotation_euler=(math.pi/2,0,0); v.location=(-1.86,y-.06,.56)
    human((.80,y-.42,0),1.71,.06,'man','#20282E','#14181B',seed=2,name='man',pose=dict(el=(.158,.03,.665),wr=(.125,.185,.655),el2=(-.158,.03,.665),wr2=(-.105,.190,.655),head=(-.004,.020,.924)))
    camera((0,0,1.62),(0,100,1.62+4.7),42); camjson('deck'); sund('back',2.4,6,3,1.2); sund('day',3.2,46,-140,.6)
    rlay('deck_key',W,h,spp,lights=['back'],aux=True); rlay('deck_day',W,h,spp,lights=['day']); rlay('deck_fill',W,h,spp,lights=['zz'],world=.6)
if K=='station':
    pn=bump(mat('panel','#8E9694',.5),2.,8,.1,.006,col_var=.16,rough_var=.12); st=bump(mat('steel','#7A8488',.33,.85),7,8,.12,.002,rough_var=.12); dk=bump(mat('dark','#1D2427',.5,.3),10,6,.15,.003,rough_var=.12); fl=bump(mat('floor','#39424400'[:7],.38),2.4,8,.12,.004,col_var=.22,rough_var=.14); RH=3.7
    lathe('in',[(RH,0),(10.4,0)],fl,128,smooth=False); lathe('in',[(10.2,0),(10.2,5.6)],pn,64); lathe('in',[(10.2,5.6),(3.0,6.5),(0.01,6.5)],dk,64)
    lathe('in',[(RH+.42,0),(RH+.42,.20),(RH+.38,.24),(RH+.05,.24),(RH,.20),(RH,-.55),(RH+.14,-.60)],st,160); lathe('in',[(RH-.012,.05),(RH-.012,-.02)],emi('ring','#BFEFFF',7.),160)
    for k in range(36): t=k/36*math.tau; cyl('in',.028,.03,(math.cos(t)*(RH+.22),math.sin(t)*(RH+.22),.25),dk,n=6,smooth=False)
    # 足元の窓を支える梁
    for k in range(3): t=k/3*math.pi+.35; beam('in',(math.cos(t)*RH,math.sin(t)*RH,-.40),(-math.cos(t)*RH,-math.sin(t)*RH,-.40),.10,.34,(0,0,1),st,bev=.015)
    lathe('in',[(1.35,-.26),(1.35,-.54),(1.47,-.54),(1.47,-.26),(1.35,-.26)],st,96)
    rr=RH+.85; [tube('in',[(math.cos(t)*rr,math.sin(t)*rr,z) for t in np.linspace(0,math.tau,120,endpoint=False)],r,st,12,closed=True) for z,r in((1.08,.026),(.72,.012),(.38,.012))]
    for k in range(20): t=(k+.5)/20*math.tau; cyl('in',.020,1.08,(math.cos(t)*rr,math.sin(t)*rr,.54),st,n=16)
    for k in range(12): t=(k+.5)/12*math.tau; beam('in',(math.cos(t)*10.05,math.sin(t)*10.05,0),(math.cos(t)*10.05,math.sin(t)*10.05,5.7),.34,.42,(math.cos(t),math.sin(t),0),st,bev=.04); beam('in',(math.cos(t)*10.,math.sin(t)*10.,5.55),(math.cos(t)*2.9,math.sin(t)*2.9,6.45),.26,.34,(0,0,1),st,bev=.03)
    lathe('in',[(9.6,5.42),(9.2,5.42)],emi('lamp','#FFC58A',5.5),96); lathe('in',[(3.2,6.40),(2.7,6.40)],emi('lamp','#FFC58A',4.),96)
    # ゴンドラの乗り口
    box('in',(2.5,.5,3.3),(0,9.9,1.65),dk,bev=.05); box('gn',(1.52,.10,2.36),(0,9.63,1.20),emi('gond','#FFB978',.9)); [box('in',(.16,.35,2.6),(x,9.55,1.3),st,bev=.03) for x in(-.84,.84)]; box('in',(1.84,.35,.18),(0,9.55,2.56),st,bev=.03); box('gn',(1.1,.05,.06),(0,9.40,2.86),emi('gond','#8FE8C0',5.))
    box('gn',(1.2,.02,.50),(0,9.56,.36),bump(mat('seat','#5A3826',.7),40,3,.1,.003)); box('gn',(.5,.02,.8),(.30,9.57,1.55),mat('pic','#0B1A24',.3))
    human((2.95,-3.55,0),1.72,.72,'man','#2A343A','#171C20',seed=2,name='man',pose=dict(head=(0,.034,.915),el=(.150,.02,.660),wr=(.105,.170,.640),el2=(-.150,.02,.660),wr2=(-.110,.170,.640))); human((-4.0,3.6,0),1.63,-2.3,'woman','#5A3A34','#22282E',seed=3,name='man')
    light('AREA','lamp',(0,0,6.3),130,'#FFC58A',5,rot=(0,0,0)); light('AREA','lamp',(0,-7.5,5.2),60,'#FFC58A',4,rot=(math.radians(20),0,0),size_y=.6); light('AREA','gond',(0,9.3,1.4),55,'#FFB978',1.3,rot=(math.radians(90),0,0),size_y=2.2)
    camera((-1.45,-6.75,5.35),(.12,1.05,-.75),20.5); camjson('stnt'); sol=['zz']
    mir=mat('mirror','#FFFFFF',.02,1); p=lathe('pane',[(RH-.01,.02),(.001,.02)],mir,96,smooth=False)
    rlay('stnt_lamp',W,h,spp,lights=['lamp'],hide=['pane'],aux=True); rlay('stnt_ring',W,h,spp,lights=['ring'],hide=['pane']); rlay('stnt_gond',W,h,spp,lights=['gond'],hide=['pane']); p.visible_shadow=False; rlay('stnt_refl',W,h,spp,lights=['lamp','gond'],holdout=['in','man','gn'])
if K=='pipe':
    from mathutils import noise as mn
    nz=lambda x,y,z=0:mn.noise(V((x,y,z)))
    co=bump(mat('conc','#9A968C',.85),5,9,.35,.01,col_var=.30); bk=bump(mat('hdpe','#15181A',.38),30,4,.06,.002,rough_var=.12); sd=bump(mat('sand','#C2AE8A',.95),22,8,.4,.01,col_var=.22); rk=bump(mat('rock','#4A443E',.9),4,9,.8,.06,col_var=.4); st=bump(mat('galv','#8D9496',.45,.8),12,6,.15,.002,rough_var=.15)
    # 浜: 手前のコンクリートから砂、岩、波打ちぎわへ
    n=220; v=[];f=[]
    for j in range(n+1):
        y=1.6+34*(j/n)**1.6
        for i in range(n+1): x=-26+52*i/n; z=.34-.42*min(1,max(0,(y-2)/24))**.8+.10*nz(x*.35,y*.3)+.035*nz(x*1.4,y*1.2,3)-.10*max(0,(y-24)/10); v.append((x,y,z))
    f=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]; mesh('ground',v,f,sd,smooth=True)
    R=random.Random(4)
    for _ in range(170):
        y=R.uniform(7,25); x=R.gauss(-9 if R.random()<.55 else 10,4.2); r=R.uniform(.12,.75)*(1.25 if y>16 else .8); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r); o_=R.uniform(0,99)
        for q in bm.verts: k=1+.55*nz(*(q.co*(1.5/r)+V((o_,0,0))))+.2*nz(*(q.co*(4/r)+V((0,o_,0)))); q.co=V((q.co.x*k*1.25,q.co.y*k,q.co.z*k*.62))
        me=bpy.data.meshes.new('rock'); bm.to_mesh(me); bm.free(); obj('rock',me,rk,loc=(x,y,.30-.42*min(1,max(0,(y-2)/24))**.8),rot=(0,0,R.uniform(0,6)),smooth=True)
    box('ground',(30,4.6,.5),(0,-.6,.10),co,bev=.03)
    # 水槽
    cx,cy,lx,ly,zt,th=-1.18,.55,2.5,1.5,1.02,.16
    for a,b_,c,d in((lx,th,cx,cy-ly/2),(lx,th,cx,cy+ly/2),(th,ly,cx-lx/2,cy),(th,ly,cx+lx/2,cy)): box('tank',(a+(th if b_==th else 0),b_,zt-.3),(c,d,.3+(zt-.3)/2),co,bev=.018)
    box('tank',(lx,ly,.06),(cx,cy,.36),mat('bed','#1F3A3A',.9)); w_=bump(mat('tankw','#0E3B44',.03,spec=.9),7,3,.28,.02); box('water',(lx-.1,ly-.1,.02),(cx,cy,.80),w_)
    # 取水管: 沖から浜を上がり、水槽の上で口を開ける
    p=[(-.30,.62,1.52),(.25,.62,1.56),(.95,.64,1.56),(1.55,.80,1.50),(2.0,1.35,1.30),(2.25,2.3,1.02),(2.45,4,.78),(2.9,8,.62),(3.6,14,.42),(4.6,22,.14),(5.4,28,-.12),(6.2,36,-.6)]; P=spl(p,80) if 'spl' in globals() else p
    tube('pipe',P,.225,bk,40); t0=V(P[0]);t1=(V(P[1])-t0).normalized(); q=t1.to_track_quat('Z','Y').to_euler(); cyl('pipe',.262,.07,t0+t1*.06,st,q,40); cyl('pipe',.262,.05,t0+t1*.17,st,q,40); [cyl('pipe',.018,.16,t0+t1*.11+(t1.to_track_quat('Z','Y')@V((math.cos(a)*.245,math.sin(a)*.245,0))),st,q,8) for a in np.linspace(0,math.tau,12,endpoint=False)]; cyl('hole',.205,.02,t0+t1*.022,mat('hole','#030506',.3),q,40)
    for x in(.62,1.42):
        i=min(range(len(P)),key=lambda j:abs(P[j][0]-x)+(9 if P[j][1]>1.2 else 0)); a=P[i]
        for d in(-.34,.34): box('sup',(.09,.09,a[2]-.05),(a[0],a[1]+d,(a[2]-.05)/2),st,bev=.008)
        box('sup',(.10,.86,.09),(a[0],a[1],a[2]-.27),st,bev=.008); box('sup',(.62,1.1,.14),(a[0],a[1],.38),co,bev=.02)
    for k in(.36,.46,.57,.69,.82): i=int(k*(len(P)-1)); a=P[i]; z0=.30-.42*min(1,max(0,(a[1]-2)/24))**.8; box('sup',(.66,.30,max(.10,a[2]-.16-z0+.2)),(a[0],a[1],(a[2]-.16+z0-.2)/2),co,bev=.02)
    camera((-.62,-3.75,2.42),(1.05,8,.55),26); camjson('pipe'); sund('sun',4.2,42,62,.55)
    rlay('pipe_sun',W,h,spp,lights=['sun'],aux=True); rlay('pipe_sky',W,h,spp,lights=['zz'],world=1.)
