from human import *
"""6-8: 有人潜水船が、コンクリートの梁と試験の装置を運ぶ。前が-y、単位m"""
K=sys.argv[1]; W=int(sys.argv[2]) if len(sys.argv)>2 else 640; spp=int(sys.argv[3]) if len(sys.argv)>3 else 20; h=W*9//16; s=reset(); bgn=s.world.node_tree.nodes['Background']; bgn.inputs[1].default_value=0; bgn.inputs[0].default_value=(.30,.72,1,1)
wh=bump(mat('white','#D3D6D1',.34,coat=.35),1.6,9,.05,.02,rough_var=.12,col_var=.10); og=bump(mat('orange','#C8401A',.38,coat=.3),2.2,8,.05,.01,rough_var=.1,col_var=.12); dk=bump(mat('dark','#15191B',.5,.3),12,6,.2,.004,rough_var=.1); st=bump(mat('steel','#A3ABAE',.28,.95),20,8,.12,.001,rough_var=.12); ti=bump(mat('ti','#8C9296',.36,.9),5,8,.08,.003,rough_var=.1); yl=bump(mat('yel','#C08A1C',.42),22,8,.2,.001,col_var=.2,rough_var=.14); rb=mat('rubber','#0C0E0F',.62); blk=mat('gap','#020303',1.); co=bump(mat('conc','#97928A',.88),60,10,.5,.002,col_var=.22); sy=bump(mat('syn','#C9A73A',.6),9,8,.2,.004,col_var=.12)
def loft(name,sec,m,na=72,cap=True,n2=None):
    """超だ円の断面をつなぐ。sec=[(y,半幅,半高,z,角ばり)]"""
    v=[];f=[]
    for y,a,b,z,e in sec:
        for i in range(na): t=i/na*math.tau; c,q=math.cos(t),math.sin(t); v.append((a*math.copysign(abs(c)**(2/e),c),y,z+b*math.copysign(abs(q)**(2/e),q)))
    for j in range(len(sec)-1):
        for i in range(na): k=(i+1)%na; f.append((j*na+i,j*na+k,(j+1)*na+k,(j+1)*na+i))
    if cap: f.append(tuple(range(na))[::-1]); f.append(tuple((len(sec)-1)*na+i for i in range(na)))
    o=mesh(name,v,f,m,smooth=True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); [setattr(e,'smooth',False) for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle()>.55]; bm.to_mesh(o.data); bm.free(); return o
def smo(sec,n=5): 
    P=np.array(sec,float); o=[]; Q=np.concatenate([[2*P[0]-P[1]],P,[2*P[-1]-P[-2]]])
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for k in range(n): t=k/n; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return [tuple(x) for x in o+[P[-1]]]
S=[(-4.62,.40,.62,.22,2.2),(-4.52,.74,.92,.16,2.5),(-4.25,.98,1.14,.09,2.9),(-3.7,1.12,1.28,.05,3.3),(-2.6,1.18,1.34,.04,3.7),(0,1.18,1.34,.04,3.9),(2.2,1.12,1.28,.05,3.7),(3.4,.92,1.06,.10,3.1),(4.3,.56,.72,.18,2.6),(4.95,.15,.25,.25,2.2)]
hull=loft('sub',smo(S),wh,96); sol=hull.modifiers.new('s','SOLIDIFY'); sol.thickness=.05; sol.offset=-1
# 前の下をくり抜いて、中のチタンの球と丸い窓を見せる
c1=cyl('cut',1.10,3.2,(0,-4.7,-.46),None,(math.pi/2,0,0),72); c2=box('cut',(2.7,2.9,1.4),(0,-4.55,-1.28)); 
for c in(c1,c2): c.hide_render=True; c.display_type='WIRE'; b=hull.modifiers.new('c','BOOLEAN'); b.object=c; b.operation='DIFFERENCE'; b.solver='EXACT'
be=hull.modifiers.new('b','BEVEL'); be.width=.018; be.segments=2; be.limit_method='ANGLE'; be.angle_limit=.7
SC=V((0,-3.22,-.44)); SR=1.02; o=lathe('sub',[(SR*math.sin(a),SR*math.cos(a)) for a in np.linspace(0.001,math.pi-.001,90)],ti,128,tuple(SC)); 
box('sub',(2.2,.1,2.4),(0,-2.35,-.2),blk)
wins=[]
for az,el,r in((0,-12,.17),(-50,-10,.145),(50,-10,.145)):
    a,e=math.radians(az),math.radians(el); d=V((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e))); q=d.to_track_quat('Z','Y'); P=SC+d*SR; M=Matrix.Translation(P)@q.to_matrix().to_4x4(); wins.append((P,d))
    for pr,m in(([(r*1.75,-.10),(r*1.75,.05),(r*1.62,.085),(r*1.12,.095),(r*1.0,.06),(r*.92,-.02)],st),([(r*1.0,-.16),(.0005,-.16)],mat('emi_cab','#0A0C0C',.5,emit='#FFB066',es=1.9)),([(r*1.02,-.16),(r*1.0,-.02)],dk),([(r*1.02,.012),(.0005,.02)],glassm('vg','#DDEBEA'))): o=lathe('sub',pr,m,64); o.matrix_world=M
    hd=cyl('sub',.01,.01); bpy.data.objects.remove(hd); bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r*.40); hd=bpy.context.object; hd.name='sub_head'; hd.data.materials.append(blk); hd.matrix_world=M@Matrix.Translation(((.18 if az else -.10)*r,-.05*r,-.10))@Matrix.Diagonal((.85,1.12,.6,1)); hd.data.polygons.foreach_set('use_smooth',[True]*len(hd.data.polygons)); bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r*.8); hd=bpy.context.object; hd.name='sub_body'; hd.data.materials.append(blk); hd.matrix_world=M@Matrix.Translation(((.18 if az else -.10)*r,-1.02*r,-.11))@Matrix.Diagonal((.95,.72,.3,1))
    for i in range(12): t=i/12*math.tau; o=cyl('sub',.018,.03,(0,0,0),st,n=6,smooth=False); o.matrix_world=M@Matrix.Translation((math.cos(t)*r*1.40,math.sin(t)*r*1.40,.10))
# 継ぎ目の線
def ring(y,k=1.004):
    A=np.array(smo(S)); w=[np.interp(y,A[:,0],A[:,j]) for j in range(1,5)]; return [(w[0]*k*math.copysign(abs(math.cos(t))**(2/w[3]),math.cos(t)),y,w[2]+w[1]*k*math.copysign(abs(math.sin(t))**(2/w[3]),math.sin(t))) for t in np.linspace(0,math.tau,97)[:-1]]
for y in(-3.05,-1.7,-.2,1.35,2.75): tube('sub',ring(y),.0075,blk,8,closed=True)
A_=np.array(smo(S)); 
for sx in(-1,1):
    for zz in(.46,-.62): tube('sub',[(sx*(np.interp(y,A_[:,0],A_[:,1])*(1-abs((zz-np.interp(y,A_[:,0],A_[:,3]))/np.interp(y,A_[:,0],A_[:,2]))**np.interp(y,A_[:,0],A_[:,4]))**(1/np.interp(y,A_[:,0],A_[:,4])))*1.004,y,zz) for y in np.linspace(-3.4 if zz>0 else -2.9,3.6,40)],.0065,blk,8)
# 塔、尾びれ、つり具
loft('sub',smo([(-2.35,.10,.20,1.52,2.2),(-2.15,.30,.34,1.50,2.6),(-1.6,.40,.38,1.50,3),(-.7,.40,.38,1.50,3),(-.2,.26,.32,1.48,2.6),(.05,.06,.18,1.46,2.2)]),og,48)
v=[(-.07,2.5,1.2),(.07,2.5,1.2),(.07,4.65,1.0),(-.07,4.65,1.0),(-.035,3.55,2.55),(.035,3.55,2.55),(.035,4.75,2.55),(-.035,4.75,2.55)]; o=mesh('sub',v,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],og); b=o.modifiers.new('b','BEVEL'); b.width=.03; b.segments=3
for x in(-1,1): box('sub',(1.05,.75,.07),(x*1.0,4.2,.2),wh,bev=.025,seg=3)
tube('sub',[(0,-2.62,1.36),(0,-2.62,1.86),(0,-2.5,1.95),(0,-2.32,1.9)],.03,og,10)
# 横の推進器
for x in(-1,1):
    lathe('sub',[(.30,-.13),(.34,-.12),(.36,0),(.34,.12),(.30,.13),(.285,0),(.30,-.13)],og,48).matrix_world=Matrix.Translation((x*1.46,.9,.15))@Matrix.Rotation(math.pi/2,4,'X'); cyl('sub',.09,.30,(x*1.46,.9,.15),dk,(math.pi/2,0,0),24); box('sub',(.30,.14,.05),(x*1.30,.9,.15),wh,bev=.01); [box('sub',(.05,.012,.52),(x*1.46,.9,.15),st,rot=(0,a,0)) for a in(.3,1.35,2.4)]
# 灯りの枠
LP=[]
bar=[(x,-4.72-.10*(1-(x/1.25)**2),1.02) for x in np.linspace(-1.25,1.25,15)]; tube('sub',bar,.028,st,10); [tube('sub',[(x,-4.75,1.02),(x*.8,-4.1,1.16)],.02,st,8) for x in(-.9,-.3,.3,.9)]
def lamp(P,D,r=.085,k=1.):
    P=V(P);D=V(D).normalized(); M=Matrix.Translation(P)@D.to_track_quat('Z','Y').to_matrix().to_4x4()
    for pr,m in(([(.0005,-.17),(r*.62,-.17),(r*.9,-.12),(r,-.02),(r,.05),(r*.86,.05),(r*.82,.0)],dk),([(r*.82,.012),(.0005,.02)],mat('emi_disc','#000000',.3,emit='#EFF8FF',es=26.*k))): lathe('sub',pr,m,40).matrix_world=M
    LP.append((tuple(P+D*.08),tuple(D),k))
for x in(-1.12,-.70,-.26,.26,.70,1.12): lamp((x,-4.86-.08*(1-(x/1.25)**2),.93),(x*.10,-1,-.42 if abs(x)>.5 else -.55))
for x in(-1,1): tube('sub',spl([(x*1.12,-3.9,-.3),(x*1.42,-4.35,-.12),(x*1.50,-4.75,-.10)],8),.030,st,10); lamp((x*1.50,-4.85,-.12),(-x*.22,-1,-.30),.095,1.2)
for x,z in((-.46,.62),(.50,.66)): box('sub',(.16,.26,.16),(x,-4.86,z),dk,bev=.02); cyl('sub',.055,.03,(x,-5.0,z),glassm('lens','#223038'),(math.pi/2,0,0),32); cyl('sub',.035,.35,(x,-4.75,z+.16),st,n=20)
# うで
def seg(a,b,r,m,r2=None): a,b=V(a),V(b); o=cyl('sub',r,(b-a).length,tuple((a+b)/2),m,(b-a).to_track_quat('Z','Y').to_euler(),28,r2)
def arm(P,claw=.0,sgn=1):
    for i,(a,b) in enumerate(zip(P[:-1],P[1:])): r=(.075,.062,.050,.042)[i]; seg(a,b,r,ti if i%2==0 else dk); a,b=V(a),V(b); u=(b-a).normalized(); w=u.orthogonal().normalized(); seg(a+w*.085+u*.08,b+w*.06-u*.10,.022,st); seg(a+w*.085+u*.08,a+w*.075+(b-a)*.55,.034,dk)
    for i,p in enumerate(P[:-1]): cyl('sub',(.115,.10,.085,.07)[i],.20-.02*i,p,dk,(0,math.pi/2,0),32); cyl('sub',(.05,.045,.04,.03)[i],.22-.02*i,p,st,(0,math.pi/2,0),6,smooth=False)
    a,b=V(P[-2]),V(P[-1]); u=(b-a).normalized(); w=u.cross(V((0,0,1))).normalized(); cyl('sub',.055,.10,tuple(b),st,u.to_track_quat('Z','Y').to_euler(),28)
    for k in(-1,1): q=[b+u*.03+w*k*.045,b+u*.12+w*k*(.085+claw),b+u*.23+w*k*(.055+claw),b+u*.30+w*k*(.020+claw)]; [beam('sub',tuple(x),tuple(y),.030,.05,(0,0,1),st,bev=.005,ext=.01) for x,y in zip(q[:-1],q[1:])]
    for k in(-1,0,1): tube('sub',spl([V(P[0])+V((k*.04,.25,.12)),V(P[0])+V((k*.05,-.1,.20)),(V(P[1])+V((k*.04,.05,.17))),(V(P[2])+V((k*.03,0,.12)))],10),.013,rb,8)
arm([(-1.02,-4.02,-.72),(-1.32,-4.50,-.26),(-.82,-4.84,-.42),(-.33,-4.93,-.655)],.0); arm([(1.02,-4.02,-.72),(1.38,-4.55,-.36),(1.12,-5.10,-.50),(.80,-5.36,-.74)],.05)
# かご
BY0,BY1,BX,BZ=-5.42,-4.12,.80,-1.42
for z in(BZ,BZ+.15,BZ+.30): tube('sub',[(-BX,BY1,z),(-BX,BY0,z),(BX,BY0,z),(BX,BY1,z)],.017,st,10,closed=True)
for x in np.linspace(-BX,BX,7): tube('sub',[(x,BY0,BZ),(x,BY0,BZ+.30)],.012,st,8)
for y in np.linspace(BY0,BY1,6): [tube('sub',[(x,y,BZ),(x,y,BZ+.30)],.012,st,8) for x in(-BX,BX)]
for x in np.linspace(-BX,BX,23): tube('sub',[(x,BY0,BZ),(x,BY1,BZ)],.005,st,6)
for y in np.linspace(BY0,BY1,18): tube('sub',[(-BX,y,BZ),(BX,y,BZ)],.005,st,6)
for x in(-1,1): tube('sub',spl([(x*.78,-3.9,-1.52),(x*.80,-2.,-1.56),(x*.80,2.4,-1.56),(x*.78,2.9,-1.45)],8),.055,dk,12); [tube('sub',[(x*.8,y,-1.56),(x*.7,y,-1.2)],.03,dk,8) for y in(-3.2,-1,1.4)]
# 試験の装置(梁40×40×200mm)。実物の大きさ
R0=V((-.10,-5.02,BZ+.39)); box('rig',(.34,.22,.305),(-.10,-5.0,BZ+.155),dk,bev=.012,seg=3); [cyl('rig',.018,.03,(-.10+x,-5.12,BZ+.23),st,(math.pi/2,0,0),24) for x in(-.11,-.04,.03,.10)]; box('rig',(.12,.004,.06),(-.12,-5.112,BZ+.12),mat('lb','#B9BDB6',.6)); [box('rig',(.02,.24,.33),(-.10+x,-5.0,BZ+.155),yl,bev=.003) for x in(-.175,.175)]; k=.01; bx=lambda sz,p,m,b=.0012: box('rig',tuple(np.array(sz)*k),tuple(R0+V(p)*k),m,bev=b,seg=2); cy=lambda r,l,p,m,rot=(0,0,0),n=32: cyl('rig',r*k,l*k,tuple(R0+V(p)*k),m,rot,n)
bx((26,6.4,1.5),(0,0,-6.6),yl); [bx((1.9,1.9,24),(x,2.4,5),yl) for x in(-11.6,11.6)]; bx((26,3.2,2.6),(0,2.4,13.8),yl); [(cy(.75,5.2,(x,0,-2.78),st,(math.pi/2,0,0)),bx((2.6,5.6,2.6),(x,0,-4.55),yl)) for x in(-7.5,7.5)]; bx((20,4,4),(0,0,0),co,.0010); cy(.62,9,(0,0,7.3),st); cy(.95,.9,(0,0,3.35),st); cy(.7,5,(0,0,2.68),st,(math.pi/2,0,0)); cy(1.65,4.4,(0,0,10.8),dk); cy(1.8,.5,(0,0,9.65),st)
tube('rig',spl([R0+V(p)*k for p in((1.5,-.4,12.2),(5,-3.,15),(12,-1.,13.),(19,6.,3.),(24,22.,-3.),(20,60.,0.))],12),.0032,rb,8); tube('rig',spl([R0+V(p)*k for p in((4.2,-2.1,.9),(5.4,-3.4,-2.2),(9.,-5.,-8.8),(18,-2.,-10.),(26,20,-10.3))],12),.0012,mat('red','#B8322A',.5),6)
# かごの中のほかの道具
for i in range(4): x=.36+.105*i; cyl('rig',.038,.42,(x,-4.42,BZ+.22),glassm('acr','#DDEFF2'),n=32); cyl('rig',.041,.05,(x,-4.42,BZ+.44),yl,n=32); cyl('rig',.012,.10,(x,-4.42,BZ+.51),st,n=16); tube('rig',[(x-.035,-4.42,BZ+.56),(x+.035,-4.42,BZ+.56)],.009,st,8)
box('rig',(.42,.34,.24),(.52,-5.02,BZ+.13),mat('bx','#C9CDCB',.5),bev=.018); box('rig',(.44,.36,.03),(.52,-5.02,BZ+.262),mat('lid','#2F5F86',.45),bev=.008); [tube('rig',[(-.56+.11*math.cos(t),-4.72+.11*math.sin(t),BZ+.03+.012*(t/6.28)) for t in np.linspace(0,25,160)],.011,mat('rope','#C76A2A',.8),8)]
# 明かり
for p,d,kk in LP: light('SPOT','own',tuple(V(p)+V(d)*.03),120*kk,'#EAF6FF',.05,target=tuple(V(p)+V(d)),spot=92,blend=.9)
light('AREA','own',(0,-7.4,-.2),34,'#CFEFF4',3.4,target=(0,-4.2,-.2)); light('AREA','own',(-.2,-6.1,.9),16,'#EAF6FF',.5,target=(-.1,-5.0,-1.3))
light('AREA','rim',(4.5,5.5,6.5),2600,'#7FD6E6',5,target=(0,-1,0)); light('AREA','rim',(-7,3,3.5),900,'#5FB6D6',4,target=(0,-1,0)); light('AREA','fill',(-5.5,-9.5,-2.2),420,'#CFE9F4',2.4,target=(0,-3,-.2))
if K=='A': camera((-5.9,-13.0,-1.35),(.15,-1.55,-.12),40); 
else: camera((-.55,-6.16,-.80),(-.075,-4.98,-.985),50,fstop=2.2,focus=1.22)
camjson('sub'+K); import json; json.dump([[list(map(float,p)),list(map(float,d)),kk] for p,d,kk in LP],open('/home/claude/bl/lay/sub_lamps.json','w'))
hold=[]; rlay(f'sub{K}_own',W,h,spp,lights=['own','disc','cab'],aux=True); rlay(f'sub{K}_rim',W,h,max(12,spp*2//3),lights=['rim']); rlay(f'sub{K}_fill',W,h,max(12,spp*2//3),lights=['fill'])
