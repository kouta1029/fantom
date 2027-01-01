"""3章の3D。 A:鉄の輪 / B:九本の柱 / C:柱を見上げる。 keys3.py 秒数の上限 スレッド数 場面...|f=場面:秒"""
import sys,os,time,json; T0=time.time()
from pit import *
ARG=sys.argv[3:]; TEST=[a[2:] for a in ARG if a.startswith('f=')]; CS=[t.split(':')[0] for t in TEST] or ARG
ss=lambda a,b,t:(lambda x:x*x*(3-2*x))(min(1,max(0,(t-a)/(b-a))))
def lp(a,b,k): return tuple(x+(y-x)*k for x,y in zip(a,b))
S.cycles.transparent_max_bounces=14
LEN={'A':96,'B':216,'C':132}; HIT=[.55,1.15,1.75]      # 鉄の輪が締まる時刻(秒)
def keyf(k):
    n=LEN[k]
    if k=='A': return [f for f in range(n) if any(h*24-9<=f<=h*24+2 for h in HIT) or f%6==0 or f==n-1]
    return sorted(set(list(range(0,n,4))+[n-1]))
FOUND=(0,1,2); BUN+=[(-7.3,0.),(-7.3,6.1),(7.3,6.1),(-7.3,12.2),(0.,12.2),(7.3,12.2)]
me=bpy.data.meshes.new('土間'); me.from_pydata([(-90,-90,0),(90,-90,0),(90,90,0),(-90,90,0)],[],[(0,1,2,3)]); me.materials.append(SOILM); GND=bpy.data.objects.new('土間',me); S.collection.objects.link(GND)
FR=(oldwood('新しい頭',False,True),oldwood('新しい横',True,True))
def area(name,p,q,e,size,col):
    l=bpy.data.lights.new(name,'AREA'); l.energy=e; l.size=size; l.color=lin(col)[:3]; o=bpy.data.objects.new(name,l); o.location=p; o.rotation_euler=(V(q)-V(p)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o); return l
def hull(rad,n=36):
    """三本を囲む輪の形"""
    v=[]
    for i in range(3):
        a0=90+120*i; c_=(OFF*math.cos(math.radians(a0)),OFF*math.sin(math.radians(a0)))
        for j in range(n+1): a=math.radians(a0-60+120*j/n); v.append((c_[0]+rad*math.cos(a),c_[1]+rad*math.sin(a)))
    return np.array(v)
def hoop(name,mat,h=.17,t=.045):
    A_,B_=hull(LR*1.012),hull(LR*1.012+t); n=len(A_); b=.012; prof=[(0,-h/2),(1,-h/2+b),(1,h/2-b),(0,h/2)]; v=[]
    for s,z in prof: v+=[(*(A_[i]*(1-s)+B_[i]*s),z) for i in range(n)]
    f=[(q*n+i,q*n+(i+1)%n,((q+1)%4)*n+(i+1)%n,((q+1)%4)*n+i) for q in range(4) for i in range(n)]; m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); m.materials.append(mat); m.update(); o=bpy.data.objects.new(name,m); S.collection.objects.link(o); return o
def ironmat():
    m=bpy.data.materials.new('鉄の輪'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; b=n['Principled BSDF']; b.inputs['Metallic'].default_value=1.; ge=n.new('ShaderNodeNewGeometry'); t=nd(n,'ShaderNodeTexNoise',Scale=7,Detail=8,Roughness=.7); l.new(ge.outputs['Position'],t.inputs['Vector']); r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.35; e[0].color=lin('#2A2422'); e[1].position=.7; e[1].color=lin('#8B8580'); l.new(t.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Base Color']); q=nd(n,'ShaderNodeMapRange',From_Min=.3,From_Max=.7,To_Min=.5,To_Max=.24); l.new(t.outputs[0],q.inputs['Value']); l.new(q.outputs[0],b.inputs['Roughness']); bp=nd(n,'ShaderNodeBump',Strength=.45,Distance=.008); l.new(t.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); return m
HZ=[.95,2.05,3.15]
def ghostmat():
    m=bpy.data.materials.new('まだ見ぬ柱'); m.use_nodes=True; n,l=m.node_tree.nodes,m.node_tree.links; o=n['Material Output']; tr=n.new('ShaderNodeBsdfTransparent'); em=n.new('ShaderNodeEmission'); em.inputs[0].default_value=lin('#C9DCEB'); em.name='光'; lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.32; mx=n.new('ShaderNodeMixShader'); ma=n.new('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.name='濃さ'; ma.inputs[1].default_value=.62; ma.inputs[2].default_value=.05; l.new(lw.outputs['Facing'],ma.inputs[0]); oi=n.new('ShaderNodeObjectInfo'); mm=n.new('ShaderNodeMath'); mm.operation='MULTIPLY'; l.new(ma.outputs[0],mm.inputs[0]); l.new(oi.outputs['Alpha'],mm.inputs[1]); l.new(mm.outputs[0],mx.inputs[0]); l.new(tr.outputs[0],mx.inputs[1]); l.new(em.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs['Surface']); return m
if set(CS)&{'A'}:
    PA=[mklog(0,k,4.3+.06*k,FR) for k in range(3)]; IR=ironmat(); HP=[hoop(f'輪{i}',IR) for i in range(3)]
    area('主',(-4.6,-5.2,6.2),(0,0,2.),900,1.6,'#FFC98C'); area('ふち',(5.2,3.6,4.2),(0,0,2.2),620,1.2,'#9FC2EA'); area('下',(2.6,-5.5,.8),(0,0,1.6),90,2.,'#FF9A54')
if 'B' in CS:
    GM=ghostmat(); PW={}; PG={}; HB=2.6
    for b in range(9):
        for k in range(3):
            if b in FOUND: PW[b,k]=[mklog(b,k,HB,FR)]
            g_=mklog(b,k,HB,(GM,GM)); PG[b,k]=g_
            for q in [g_,*g_.children]: q.visible_shadow=False; q.scale=(1.,1.,1.) if q is not g_ else (1.004,1.004,1.)
    LB=[area(f'柱の灯{b}',(BUN[b][0]-2.6,BUN[b][1]-3.0,5.2),(*BUN[b],1.),0,1.2,'#FFC07A') for b in FOUND]
if 'C' in CS:
    PC=[mklog(b,k,46.,FR) for b in range(9) for k in range(3)]
def setc(k,u):
    T=LEN[k]/24; h=u/T
    if k=='A':
        world(.05,'#8FA6C4'); sun(150,50,.0,'#FFFFFF')
        for i,o in enumerate(HP):
            t=HIT[i]; q=min(1,max(0,(u-(t-.36))/.36)); q=q**2.6; o.hide_render=u<t-.37; s=1.20-.20*q; o.location=(0,0,HZ[i]+2.6*(1-q)); o.scale=(s,s,1); o.rotation_euler=(.10*(1-q),.07*(1-q),0)
        if u<2.45: e=u/2.45; aim(lp((3.0,-8.0,1.1),(1.9,-7.2,1.35),e),lp((.0,0,2.3),(0,0,2.35),e),27)
        else: e=(u-2.45)/1.55; aim(lp((-1.55,-3.0,2.62),(-1.0,-3.05,2.5),e),(-.18,-.7,2.08),40)
        fg=dict(den=0.,base=.012,glow=0.)
    if k=='B':
        world(.10,'#7F99BC'); sun(-60,42,.55,'#A9C2E6',2.)
        a=ss(.0,1.0,u); w=ss(3.0,3.5,u)      # 9本が半透明で現れ、見つかった3か所だけ木になる
        for (b,j),o in PG.items():
            dl=.07*b; v=ss(dl,dl+.45,u); o.location.z=-.02; hid=v<=0 or (b in FOUND and w>=1)
            for q in [o,*o.children]: q.hide_render=hid; q.color=(1,1,1,v)
        for (b,j),(o,) in PW.items():
            v=ss(3.0+.22*b,3.35+.22*b,u); o.location.z=-.03
            for q in [o,*o.children]: q.hide_render=v<=0
        for b,l in enumerate(LB): l.energy=520*ss(3.0+.22*b,3.45+.22*b,u)
        e=ss(-.6,T+.6,u); r=lp((21.,),(17.,),e)[0]; an=math.radians(-118+42*e); aim((r*math.cos(an)*1.05,6.1+r*math.sin(an),lp((4.2,),(13.5,),ss(-.2,4.2,u))[0]),(0,5.6,.6),27); fg=dict(den=0.,base=.010,glow=0.)
    if k=='C':
        world(.55,'#B7C3CF'); sun(-130,46,3.2,'#FFE3B8',2.); e=ss(-.5,T+.5,u); aim(lp((-4.4,-4.2,1.2),(-3.2,1.2,1.6),e),lp((2.2,6.5,9.),(.6,7.5,24.),e),17,lp((0,),(.10,),e)[0]); fg=dict(den=0.,base=.046,glow=0.)
    setfog(co.location,**fg)
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=co.location[i]
def setup(w,h,th):
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.threads_mode='FIXED'; S.render.threads=th; S.view_layers[0].use_pass_z=True; S.cycles.samples=6; S.cycles.adaptive_threshold=0
    try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='16'
def shot(p): S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',p,round(time.time()-q,1),flush=True)
if __name__=='__main__':
    LIM=float(sys.argv[1]); print('組み立て',round(time.time()-T0,1),flush=True); setup(960 if TEST else 1280,540 if TEST else 720,int(sys.argv[2]))
    if TEST:
        for t in TEST: k,u=t.split(':'); setc(k,float(u)); shot(f'o/{k}_{u}.exr')
    else:
        setc('A',95/24)
        for k in CS[::-1]:
            for f in [q for q in keyf(k)[::-1] if k!='C' or q<=84]:
                p=f'k/{k}{f:04d}.exr'
                if os.path.exists(p): continue
                if time.time()-T0>LIM: break
                setc(k,f/24); bpy.context.view_layer.update(); json.dump([[list(r) for r in co.matrix_world],cd.lens],open(p[:-3]+'json','w')); shot(p)
        print('残り',sum(not os.path.exists(f'k/{k}{f:04d}.exr') for k in CS for f in keyf(k)))
