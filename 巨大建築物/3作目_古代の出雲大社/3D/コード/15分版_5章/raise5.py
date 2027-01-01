"""答えを言わないテンポ版の、新しい3Dの絵。冒頭の世界(iz/scene.py)を、場面ごとに組みかえて使う
world.py 種類 …  h:床の高さ:階段の長さ:段数:名前 / night / pillar / raise:始め:終わり:おき  [小]"""
import sys,re,time,math; T0=time.time()
A=sys.argv[1].split(':'); MODE=A[0]; SM=len(sys.argv)>2; src=open('/root/iz/scene.py').read()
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
D='o/' if SM else 'r/'
if MODE=='h': aim((-108,-98,24),(4,-34,20),30); sund((.75,.55,.16),5.,'#FFB878'); amb('#8A93A6',.55); shoot(D+f'h{A[4]}.exr')
if MODE in('night','pillar'): aim((-46,-66,2.2),(2,-9,23),26); sund((.45,.80,.42),1.5,'#B9CCF0',.6); amb('#5B739C',.16); shoot(D+MODE+'.exr')
if MODE=='raise':
    sund((-.80,.30,.20),5.,'#FFBE84'); amb('#93A0B2',.5)
    tk=B('起こす柱',WZ); tk.log((0,0,-2),(0,0,42),1.32,1.05,36,20,.03); TK=tk.done(); TK.location=(0,0,-.5)
    ob=by
    RY=(-7.5,-2.8,2.2,7.0,12.); rp=[]
    for y in RY:
        cu=bpy.data.curves.new('綱','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.032; cu.bevel_resolution=2; s_=cu.splines.new('POLY'); s_.points.add(41); cu.materials.append(flat('綱','#B79A66',.9)); o=bpy.data.objects.new('綱',cu); S.collection.objects.link(o); rp.append(s_)
    act=open('/root/iz2/actors.py').read(); a=act.index('def fuse'); b=act.index('def cloth'); exec(act[a:b])
    CL=[flat('麻',h_,.95) for h_ in('#8A7C62','#6E654F','#9A8E78')]; SK=flat('肌','#8A5E44',.7)
    def puller(k):
        """綱を引く人。体を後ろ(+x)へ倒す"""
        q=random.Random(k); L_=q.uniform(.42,.62); P_=lambda x,y,z:(x*math.cos(L_)+z*math.sin(L_),y,-x*math.sin(L_)+z*math.cos(L_)); c_=[]
        hip=P_(0,0,.86); ch_=P_(-.03,0,1.32); c_+=[(hip,ch_,.15,.17),(P_(-.03,-.17,1.36),P_(-.03,.17,1.36),.08,.08)]
        for s in(-1,1): kn=(hip[0]-.24-.10*s,s*.12,.47); c_+=[((hip[0],s*.09,hip[2]),kn,.11,.075),(kn,(hip[0]-.42-.24*s,s*.14,.06),.07,.055),((hip[0]-.42-.24*s,s*.14,.05),(hip[0]-.62-.24*s,s*.15,.05),.05,.04)]
        o=fuse('引く人',c_,.022,CL[k%3],6); sh_=P_(-.03,0,1.34); a_=[]
        for s in(-1,1): a_+=[((sh_[0],s*.19,sh_[2]),(sh_[0]-.24,s*.17,1.02),.055,.045),((sh_[0]-.24,s*.17,1.02),(sh_[0]-.46-.10*s,.0,1.02),.043,.038)]
        hd=P_(-.02,0,1.62); o2=fuse('腕と頭',a_+[(P_(-.03,0,1.40),P_(-.02,0,1.52),.05,.05)],.018,SK,4,[(hd,(.10,.09,.125))]); return o,o2
    PP=[puller(k) for k in range(4)]; dg=bpy.context.evaluated_depsgraph_get(); ME=[]
    for p_ in PP:
        ME.append([bpy.data.meshes.new_from_object(o.evaluated_get(dg)) for o in p_]); 
        for o in p_: o.hide_render=True; o.hide_viewport=True
    PL_=[]; q=random.Random(3)
    for i,y in enumerate(RY):
        for j in range(9):
            x=25.5+j*2.15+q.uniform(-.3,.3); e_=bpy.data.objects.new('組',None); S.collection.objects.link(e_); e_.location=(x+.45,y+(.16 if j%2 else -.16),ground(x,y)-.1); s_=q.uniform(.94,1.05); e_.scale=(s_,)*3; e_.rotation_euler=(0,0,q.uniform(-.12,.12)); PL_.append((e_,x,q.random()*6.28))
            for m_ in ME[q.randrange(4)]: o=bpy.data.objects.new('人',m_); S.collection.objects.link(o); o.parent=e_
    def pose(u):
        k_=min(1,max(0,(u+.6)/5.7)); an=math.radians(46+44*(k_**1.55) if k_<1 else 90); TK.rotation_euler=(0,-(math.pi/2-an),0); d_=V((-math.cos(an),0,math.sin(an))); shk=.10*math.exp(-3.2*max(0,u-5.1))*math.sin((u-5.1)*38) if u>5.1 else 0; pull=.55*u+.10*math.sin(u*5.2)
        for i,(y,s_) in enumerate(zip(RY,rp)):
            a_=d_*(39.5-i*.5)+V((0,0,-.5)); b_=V((23.5,y,1.02+ground(23.5,y))); n_=30
            for j in range(42):
                if j<=n_: t=j/n_; p=a_.lerp(b_,t); p.z-=1.1*4*t*(1-t)*.5; p.z+=.05*math.sin(u*31+i*2+t*9)*math.sin(math.pi*t)
                else: t=(j-n_)/(41-n_); p=V((23.5+t*24,y,1.02+ground(23.5+t*24,y)))
                s_.points[j].co=(*p,1)
        for e_,x,ph in PL_: e_.location.x=x+.45+.42*min(u,5.1)+.07*math.sin(u*5.2+ph*.12); e_.rotation_euler[1]=.05*math.sin(u*5.2+ph*.12)-.18*(1 if u>5.15 else 0)*min(1,(u-5.15)*2.5)
        k=min(1,u/6.5); aim((41.5-2.2*k,-13.2+1.2*k,1.4+shk),(-7+4*k,2.6,15.5+2.6*k+shk*3),21,.0)
    import json
    fs=sorted(set(range(0,168,2))|{167}); fs=[int(float(x)*24) for x in A[2:]] if SM else fs[::-1] if A[1]=='逆' else fs
    for f in fs:
        p=(D if SM else 'k/')+f'U{f:04d}.exr'
        if os.path.exists(p) and not SM: continue
        if time.time()-T0>3000: break
        pose(f/24); bpy.context.view_layer.update(); json.dump([[list(q_) for q_ in co.matrix_world],cd.lens],open(p[:-3]+'json','w')); shoot(p)
