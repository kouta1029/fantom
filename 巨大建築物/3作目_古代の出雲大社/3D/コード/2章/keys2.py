"""発掘のコマを描く。 keys2.py 秒数の上限 スレッド数 カット番号...|f=カット番号:秒..."""
import sys,os,time; T0=time.time()
from actors import *
from plan import *
A_=sys.argv[3:]; TEST=[a[2:] for a in A_ if a.startswith('f=')]; CS=[t.split(':')[0] for t in TEST] or A_
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
def lp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
Gd=Ground(); surround() if set(CS)&{'2-1','2-3','2-6','2-8'} else None
for b in range(3):
    for k in range(3): mklog(b,k)
ST=[stones(b) for b in range(3)]; WA=water(); props() if set(CS)&{'2-1','2-3','2-6','2-8'} else None
full=lambda p:np.ones_like(p['X']); none=lambda p:np.zeros_like(p['X']); STATE={}
def dig(b,name,fn,deep=None):
    if STATE.get(b)!=(name,deep): Gd.dig(b,fn,deep); STATE[b]=(name,deep)
def show(b,on):
    ST[b].hide_render=not on
def near(k,rad,seed=0): return lambda p:sm(rad,rad-.22,p['d'][k]+.16*p['n']+.03*vn(p['X'],p['Y'],.1,3,77+seed))
mx=lambda *f:(lambda p:np.max([q(p) for q in f],0))
lamp=bpy.data.lights.new('灯','AREA'); lamp.energy=0; LO=bpy.data.objects.new('灯',lamp); S.collection.objects.link(LO)
def lampset(p,q,e,size,col='#FFD2A0'): LO.location=p; LO.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler(); lamp.energy=e; lamp.size=size; lamp.color=lin(col)[:3]
# --- 2-2: 刷毛の動き ---
C1=np.array(logs(0)[1]); BR0=.55
def stroke(u):
    """毛先の位置(x,y)、持ち上げ、向き"""
    t=max(0,u-BR0); P=.92; i=int(t/P); q=t/P-i; w=C1+np.array([.12-.045*(i%3),-.36+.115*i]); L_=.36+.02*(i%2)
    if q<.62: h=ss(0,.62,q); return w+np.array([L_*(.9-1.7*h),.10*math.sin(h*3.14)-.05*h]),.0+.05*(1-ss(0,.1,q)),h
    h=ss(.62,1.,q); n=C1+np.array([.12-.045*((i+1)%3),-.36+.115*(i+1)]); a=w+np.array([-.8*L_,-.05]); b=n+np.array([(.36+.02*((i+1)%2))*.9,0]); return a+(b-a)*h,.05*math.sin(h*3.14)+.05*h,1-h
HAND=PASS=CRB=None
def setup22():
    global HAND,PASS,CRB
    HAND=brushhand(); p=Gd.p[0]; X,Y=p['X'],p['Y']; PASS=np.full(len(X),99.,np.float32); sel=np.where(np.hypot(X-C1[0],Y-C1[1])<1.1)[0]; wob=.03*vn(X,Y,.16,3,31)[sel]+.012*vn(X,Y,.05,2,32)[sel]
    for t in np.arange(BR0,7.5,1/60):
        (x,y),h,_=stroke(t)
        if h<.02: d=np.hypot((X[sel]-x)*.8,Y[sel]-y)+wob; k=sel[d<.085]; PASS[k]=np.minimum(PASS[k],t)
    r=np.random.default_rng(6); CRB=[]
    for i in range(260):
        t0=BR0+r.uniform(0,6.6); (x,y),h,q=stroke(t0)
        if h>.01: continue
        o=bpy.data.objects.new('飛ぶ土',bpy.data.meshes['飛']) if '飛' in bpy.data.meshes else None
        if o is None:
            import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); me=bpy.data.meshes.new('飛'); bm.to_mesh(me); bm.free(); me.materials.append(SOILM); me.use_fake_user=True; o=bpy.data.objects.new('飛ぶ土',me)
        s_=float(np.exp(r.normal(-6.0,.45))); o.scale=(s_*1.3,s_,s_*.8); S.collection.objects.link(o); CRB.append((o,t0,np.array([x-.03,y+r.uniform(-.06,.06),-1.20]),np.array([-r.uniform(.25,1.0),r.normal(0,.22),r.uniform(.15,.75)])))
def setc(k,u):
    a,b=CUT[k]; T=(b-a)/24; h=u/T; lampset((0,0,-9),(0,0,-10),0,1); S.world.node_tree; dn=(0.,0.,0.)
    ST[0].location.z=0; S.cycles.samples=4      # 前に描いた場面の設定を残さない
    if '主' in bpy.data.lights: bpy.data.lights['主'].energy=0
    fg=dict(den=0.,base=.0009,glow=0.); W=WA; W.location.z=-1.55; show(0,1); show(1,1); show(2,1)
    for o in O6:
        for q in [o,*o.children]: q.hide_render=k!='2-6'
    for o in UP.values():
        for q in [o,*o.children]: q.hide_render=k!='2-11'
    for i_,(e_,rz) in enumerate(PP):
        e_.rotation_euler=(.035*math.sin(u*.9+i_*2),.012*math.sin(u*.7+i_),rz+.05*math.sin(u*.55+i_*1.7))
        for q in e_.children: q.hide_render=k!='2-1'
    for o in ([*HAND.children] if HAND else []): o.hide_render=k!='2-2'
    if k!='2-2':
        for c_ in CRB or []: c_[0].hide_render=True
    if '糸' in bpy.data.objects: bpy.data.objects['糸'].hide_render=k=='2-6'
    if k=='2-1':
        for b_ in range(3): dig(b_,'none',none); show(b_,0)
        W.location.z=-1.246+.022*h; world(.42,'#C4CCD2'); sun(-150,36,5.2,'#FFE7C4',1.2); aim(lp((-3.3,-4.7,1.30),(-3.0,-4.2,.72),ss(-.6,T+1,u)),lp((.5,1.2,-1.35),(.6,1.6,-1.30),h),25); WATN.inputs['W'].default_value=u*.25; fg=dict(den=0.,base=.014,glow=0.)
    if k=='2-2':
        for b_ in(1,2): dig(b_,'none',none); show(b_,0)
        if u>=0: n=PASS; Gd.dig(0,lambda p:sm(0,.22,u-n)*np.where(p['d'][1]<LR*1.03,1,.35),None,.075,2.2); STATE.pop(0,None)
        world(.42,'#B9CADB'); sun(-150,40,5.6,'#FFE9C8',1.); e=ss(.5,T+.8,u); aim(lp((-.80,-1.72,-.42),(-.86,-1.58,-.36),e),lp((-.60,-.38,-1.26),(-.70,-.30,-1.27),e),34)
        (x,y),hz,q=stroke(u); HAND.location=(x,y,-1.232+hz+.0); HAND.rotation_euler=(math.radians(-14),math.radians(16-26*q),math.radians(-16+8*q))
        for o,t0,p0,v0 in CRB: t=u-t0; o.hide_render=not(0<t<.75); q_=p0+v0*t+np.array([0,0,-4.9*t*t]); q_[2]=max(q_[2],-1.215); o.location=q_
    if k=='2-3':
        for b_ in(1,2): dig(b_,'none',none); show(b_,0)
        dig(0,'2-3',mx(near(1,.78),lambda p:near(2,.60,3)(p)*.93)); show(0,1)
        world(.30,'#8FA3C4'); sun(196-3*h,34-1.6*h,7.5,'#FFB06A',.8); e=ss(-.4,T+.6,u); aim(lp((-1.9,-3.05,-.18),(-1.15,-3.2,-.02),e),lp((-.45,-.30,-1.3),(.10,-.25,-1.3),e),30)
    if k=='2-4':
        for b_ in(1,2): dig(b_,'none',none); show(b_,0)
        g_=ss(REV0,REV1,u)*1.9-.35
        def f(p): dm=np.min(p['d'],0); return sm(.0,.34,g_-(-.0+.42*p['n']+.55*np.abs(dm/LR-.35)))
        Gd.dig(0,f); STATE.pop(0,None); world(.36,'#B9CADB'); e=ss(REV0-.5,REV1+.6,u); sun(-128+22*e,34,5.8,'#FFE4BE',1.); aim((0,.19,lp((4.3,),(3.45,),ss(0,T+.4,u))[0]),(0,.1901,-1.3),30,.0)
    if k=='2-6':
        dig(0,'full',full); dig(1,'none',none); show(1,0); dig(2,'none',none); world(.38,'#B9CADB'); sun(-35,40,5.4,'#FFE2BA',1.); e=ss(-.3,T+.8,u); aim(lp((.75,9.35,.12),(.12,9.0,.0),e),(0,.4,-.36),40); fg=dict(den=0.,base=.014,glow=0.)
    if k=='2-8':
        for b_ in range(3): dig(b_,'full',full)
        world(.45,'#B9CADB'); sun(-128,38,5.2,'#FFE7C4',1.2); e=ss(.1,3.6,u)*.965+.035*u/T; z=4.75*(23.5/4.75)**e; e2=(z-4.75)/18.75; aim((3.2*e2,(.19+2.86*e2),z-1.3),(3.2*e2,.1901+2.86*e2,-1.3),30); fg=dict(den=0.,base=.0008,glow=0.)
    if k=='2-9':
        dig(0,'deep',full,-2.45); dig(1,'none',none); dig(2,'none',none); show(1,0); show(2,0); ST[0].location.z=-.80; W.location.z=-1.765+.17*ss(-.3,T-.2,u); world(.2,'#A9BCD0'); sun(75,38,0,'#CFE0F2',2.); lampset((-.2,-2.0,-1.45),(-.1,-.5,-1.66),14,.06,'#FFE2B8'); KEY.energy=130; WATN.inputs['W'].default_value=u*.55; e=h; aim(lp((-1.0,-2.0,-1.16),(-.6,-2.1,-1.22),e),lp((-.25,-.72,-1.80),(-.02,-.72,-1.76),e),23); fg=dict(den=0.,base=.0005,glow=0.)
        S.cycles.samples=12
        CAU.inputs['W'].default_value=u*.8
    if k=='2-11':
        for b_ in range(3): dig(b_,'full',full)
        world(.03,'#7F93B5'); sun(150,50,.10,'#9DB4DC'); e=ss(-.2,T+.5,u); aim(lp((-3.6,-7.4,3.3),(-3.0,-7.1,2.7),e),lp((2.7,1.9,-.9),(2.8,2.0,-.55),e),27); fg=dict(den=0.,base=.0008,glow=0.)
        for b_ in range(3):
            for i in range(3): UP[b_,i].location.z=-1.36+1.36*ss(GROW+.25*b_,GROW+3.0+.25*b_,u)
    if k in('2-1','2-3','2-6','2-8'): pass
    setfog(co.location,**fg)
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=co.location[i]
WATN=WAT.node_tree.nodes['波']; REV0,REV1=1.0,6.2; GROW=1.0
if '2-2' in CS: setup22()
O6=[]; UP={}
PP=[]
if '2-1' in CS:
    for p,rz,ps in(((1.6,5.4,FLO),2.6,'shovel'),((-1.4,7.6,FLO),.6,'down'),((5.6,5.2,0),-.7,'down')): e_=person(ps); e_.location=p; e_.rotation_euler.z=rz; PP.append((e_,rz))
if '2-6' in CS:
    m6=(oldwood('立つ頭',False,True),oldwood('立つ横',True,True)); O6=[mklog(0,k,.68,m6) for k in range(3)]
    PE=person(); O6+=list(PE.children); PE.location=(.0,1.92,-1.43)
if '2-9' in CS:
    KEY=bpy.data.lights.new('主','AREA'); KEY.size=1.2; KEY.color=lin('#FFD9AE')[:3]; o=bpy.data.objects.new('主',KEY); o.location=(-2.6,-2.9,1.1); o.rotation_euler=(V((0,-.6,-1.7))-o.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
    nt=lamp.node_tree if lamp.use_nodes else None; lamp.use_nodes=True; nt=lamp.node_tree; n,l=nt.nodes,nt.links; em=n['Emission']; ge=n.new('ShaderNodeNewGeometry'); mp=n.new('ShaderNodeMapping'); CAU=n.new('ShaderNodeTexVoronoi'); CAU.voronoi_dimensions='4D'; CAU.feature='F1'; CAU.inputs['Scale'].default_value=17; l.new(ge.outputs['Incoming'],CAU.inputs['Vector']); pw=n.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=4.5; l.new(CAU.outputs[0],pw.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY_ADD'; mu.inputs[1].default_value=13.; mu.inputs[2].default_value=.42; l.new(pw.outputs[0],mu.inputs[0]); l.new(mu.outputs[0],em.inputs['Strength'])
if '2-11' in CS:
    m_=(oldwood('建つ頭',False,True),oldwood('建つ横',True,True)); UP={(b,k):mklog(b,k,0.,m_) for b in range(3) for k in range(3)}
    for b,(bx,by) in enumerate(BUN):
        for dx,dy,e in((-2.3,-2.5,60),(2.5,-2.2,34)):
            L_=bpy.data.lights.new('穴の灯','AREA'); L_.size=.7; L_.energy=e; L_.color=lin('#FFB772')[:3]; o=bpy.data.objects.new('穴の灯',L_); p=V((bx+dx,by+dy,.55)); o.location=p; o.rotation_euler=(V((bx,by,-1.0))-p).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
def setup(w,h,th):
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.threads_mode='FIXED'; S.render.threads=th; S.view_layers[0].use_pass_z=True; S.cycles.samples=4; S.cycles.adaptive_threshold=0
    try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='32'
def shot(p): S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),flush=True)
if __name__=='__main__':
    import json; LIM=float(sys.argv[1]); print('組み立て',round(time.time()-T0,1),flush=True); setup(960 if TEST else 1280,540 if TEST else 720,int(sys.argv[2]))
    if TEST:
        for t in TEST: k,u=t.split(':'); setc(k,float(u)); shot(f'o/{k}_{u}.exr')
    else:
        K=[(k,f) for k in CS for f in keys([k])]
        if '2-2' not in CS: K=[q for i in range(4) for q in K[i::4]]
        if os.environ.get('REV'): K=K[::-1]      # 2つ目の処理は、うしろから描く
        for k,f in K:
            p=f'k/{f:04d}.exr'
            if os.path.exists(p): continue
            if time.time()-T0>LIM: break
            setc(k,(f-CUT[k][0])/24); bpy.context.view_layer.update(); json.dump([[list(r) for r in co.matrix_world],cd.lens],open(f'k/{f:04d}.json','w')); shot(p)
        print('残り',sum(not os.path.exists(f'k/{f:04d}.exr') for k,f in K))
