"""答えを言わないテンポ版の、新しい3Dの絵。冒頭の世界(iz/scene.py)を、場面ごとに組みかえて使う
world.py 種類 …  h:床の高さ:階段の長さ:段数:名前 / night / pillar / raise:始め:終わり:おき  [小]"""
import sys,re,time,math; T0=time.time()
KD=sys.argv[1]; LIM=float(sys.argv[2]); TS=[float(a[2:]) for a in sys.argv[3:] if a[:2]=='t=']; MODE='pillar'; A=['pillar']; SM=bool(TS); import os,json; src=open('/root/iz/scene.py').read()
def sub(a,b):
    global src; assert a in src,a[:50]; src=src.replace(a,b,1)
if MODE=='h': fl,sl,ns=float(A[1]),float(A[2]),int(A[3]); sub("FL=30.4; NS=170; TR=109/170; RI=FL/NS; Y1=-8.6; Y0=Y1-109",f"FL={fl}; NS={ns}; SLN={sl}; TR=SLN/NS; RI=FL/NS; Y1=-8.6; Y0=Y1-SLN"); src=src.replace("(y-Y0)/109*FL","(y-Y0)/SLN*FL").replace("i*109/n","i*SLN/n").replace("(i+1)*109/n","(i+1)*SLN/n"); 
sub("# ---- 地面、山、海 ----","R=random.Random(11)\n# ---- 地面、山、海 ----")
sub("def clear(x,y): return","def clear(x,y): return (-78<x<30 and -135<y<14) or" if MODE!='raise' else "def clear(x,y): return (-60<x<75 and -45<y<26) or")
if MODE in('pillar','raise'):
    a=src.index("for i in range(NS):"); b=src.index("# 本殿\ndef bundle"); src=src[:a]+src[b:]
    a=src.index("for x in(-6,0,6):\n    for y in(-6,0,6): bundle"); b=src.index("# ---- 地面、山、海 ----"); keep="R=random.Random(11)\n"; mid=''
    if MODE=='pillar': mid="""
bundle(-6,-6,29.5)
q=random.Random(5)
for i in range(46):      # くずれた材木
    x,y=q.gauss(1,8),q.gauss(-6,13); a_=q.uniform(0,3.14); e=q.uniform(-.05,.34); l_=q.uniform(5,15); z=q.uniform(.3,2.6)*max(.3,1-math.hypot(x,y+4)/26); d_=V((math.cos(a_)*math.cos(e),math.sin(a_)*math.cos(e),math.sin(e)))*l_; r_=q.uniform(.18,.62); by.log((x,y,z),V((x,y,z))+d_,r_,r_*.9,14,3)
for i in range(120): x,y=q.gauss(0,9),q.gauss(-6,14); bx.box((x,y,q.uniform(.1,2.0)*max(.2,1-math.hypot(x,y+4)/28)),(q.uniform(1.5,6),.45,.12),rx=q.uniform(-.5,.5),ry=q.uniform(-.6,.6),rz=q.uniform(0,3.1))
DD=random.Random(8)
def oreta(p,a_,e,l_,r_):      # 太い材木。片方の端が、ささくれて折れている
    d=V((math.cos(a_)*math.cos(e),math.sin(a_)*math.cos(e),math.sin(e))); p=V(p); by.log(p,p+d*l_,r_,r_*.94,40,14,.03); x=d.orthogonal().normalized(); y=d.cross(x)
    for i in range(34): q=DD.random()*6.28; rr=r_*.93*DD.random()**.5; c_=p+x*math.cos(q)*rr+y*math.sin(q)*rr; L__=DD.uniform(.15,1.0)*(1-.5*rr/r_); t=DD.uniform(.03,.10); by.log(c_+d*.3,c_-d*L__+x*DD.uniform(-.08,.08),t,.006,7,2,.05)
for q_ in ((-17.,-25.,.55,.35,.10,9.,.52),(-13.2,-20.5,.7,1.15,.02,11.,.60),(-20.5,-19.6,.5,.12,.16,8.,.46),(-8.6,-23.,.6,2.5,.12,10.,.55),(-11.5,-13.2,1.3,.7,-.04,12.,.62),(-4.,-18.5,.6,1.9,.2,11.,.6),(-15.5,-11.6,.5,2.9,.08,9.,.5)): oreta(q_[:3],*q_[3:])
for b_ in(bx,by,bz,ir): b_.done()
"""
    src=src[:a]+mid+keep+src[b:]
    if MODE=='raise': src=src.replace("[cedar(k,h,9000,120,40)","[cedar(k,h,5000,90,32)")
exec(src)
for m_ in ('den','base','glow'): g.nodes[m_].outputs[0].default_value=0.
S.render.film_transparent=True
for q_ in g.links[:]: pass
def aim(p,q,lens,roll=0.): p,q=V(p),V(q); co.location=p; co.rotation_euler=((q-p).to_track_quat('-Z','Y')@__import__('mathutils').Quaternion((0,0,1),roll)).to_euler(); cd.lens=lens
def sund(p,e,col,ang=1.2): so.rotation_euler=V(p).to_track_quat('Z','Y').to_euler(); sl_.energy=e; sl_.color=lin(col)[:3]; sl_.angle=math.radians(ang)
def amb(col,e):
    l=w.node_tree.links; [l.remove(k) for k in list(bg.inputs[0].links)]; bg.inputs[0].default_value=lin(col); bg.inputs[1].default_value=e
W_,H_=(640,360) if SM else ((1600,900) if MODE!='raise' else (1280,720)); S.render.resolution_x=W_; S.render.resolution_y=H_; c.samples=8 if MODE=='raise' else 24; c.adaptive_threshold=0; S.view_layers[0].use_pass_z=True; S.render.threads_mode='FIXED'; S.render.threads=2 if MODE=='raise' else 2
try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='16'
def shoot(p): S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),round(time.time()-T0,1),flush=True)

ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
mix=lambda a,b,t:tuple(p+(q-p)*t for p,q in zip(a,b))
LEN={'D':120,'E':132,'P':132,'F':144}; STEP={'D':5,'E':8,'P':6,'F':3}
sund((.45,.80,.42),1.7,'#B9CCF0',.6); amb('#5B739C',.20)
if KD=='E': sund((-.55,-.35,.42),2.6,'#C8D6F2',.6); amb('#5B739C',.30)
W_,H_=1280,720; S.render.resolution_x=W_; S.render.resolution_y=H_; c.samples=14; S.render.threads=2
def pose(u):
    if KD=='D': e=.06+u/5.6; aim(mix((-27.,-31.,1.55),(-16.5,-23.2,1.75),e),mix((-6,-10,2.4),(-2,-7,4.6),ss(0,1,e)),24,.02*math.sin(u*.7))
    if KD=='E': e=ss(-.8,6.2,u); aim(mix((-19.9,-27.7,1.5),(-19.1,-26.9,1.15),e),(-17.1,-25.1,.72),32)
    if KD=='P': e=ss(-1.,5.8,u); aim(mix((-31,-40,1.7),(-27,-35.5,2.3),e),mix((-6,-7,4.),(-6,-6,17.5),e),24)
    if KD=='F':
        e=u/6.; an=math.radians(30+60*ss(-.8,5.2,u)); TK.rotation_euler=(0,-(math.pi/2-an),0); aim(mix((-29,-36,1.5),(-27,-33,1.7),e),mix((-3,-7,8.),(-2,-6,15.),e),22)
        for i,(y,s_) in enumerate(zip(RY,rp)):
            d_=V((-math.cos(an),0,math.sin(an))); a_=TK.location+d_*(31-i*.4); b_=V((40.,y*1.3,.9))
            for j in range(26): t=j/25; p=a_.lerp(b_,t); p.z-=2.2*4*t*(1-t)*(1-.7*e); s_.points[j].co=(*p,1)
if KD=='F':
    sund((-.62,.42,.20),5.2,'#FFBE84'); amb('#93A0B2',.5); tk=B('新しい柱',WZ); tk.log((0,0,-2),(0,0,32),1.42,1.2,40,20,.03); TK=tk.done(); TK.location=(1.5,-4,.2); RY=(-9.,-5.,-1.,3.); rp=[]
    for y in RY:
        cu=bpy.data.curves.new('綱','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.045; cu.bevel_resolution=2; s_=cu.splines.new('POLY'); s_.points.add(25); cu.materials.append(flat('綱','#B79A66',.9)); o=bpy.data.objects.new('綱',cu); S.collection.objects.link(o); rp.append(s_)
def shoot(p): S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),round(time.time()-T0,1),flush=True)
def go(p): bpy.context.view_layer.update(); json.dump([[list(r) for r in co.matrix_world],cd.lens],open(p[:-3]+'json','w')); shoot(p)
if TS: [(pose(t),go(f'o/{KD}{int(t*24):04d}.exr')) for t in TS]
else:
    n=LEN[KD]
    for f in sorted(set(range(0,n,STEP[KD]))|{n-1}):
        p=f'k/{KD}{f:04d}.exr'
        if os.path.exists(p): continue
        if time.time()-T0>LIM: break
        pose(f/24); go(p)
