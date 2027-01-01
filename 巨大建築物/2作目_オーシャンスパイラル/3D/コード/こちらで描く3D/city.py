import sys; sys.path.insert(0,'/home/claude/bl/site'); sys.path.insert(0,'/home/claude/bl')
import bpy,math,numpy as np,time,os
"""冒頭と同じ球体の街(PCで作った.blend)を読み、光を先に計算して、点の色として焼き付ける"""
CZ=-262.
def get(o,attr=None):
    me=o.data; M=np.array(o.matrix_world); V=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; me.calc_loop_triangles(); T=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',T); T=T.reshape(-1,3); a=None
    if attr and attr in me.attributes:
        q=me.attributes[attr]; d=np.empty(len(q.data),np.float32); q.data.foreach_get('value',d); pi=np.empty(len(me.loop_triangles),np.int32); me.loop_triangles.foreach_get('polygon_index',pi); a=d[pi] if q.domain=='FACE' else d[T[:,0]]
    return V,T,a
def subdiv(V,T,L,a=None,it=14):
    """長い辺を半分に割っていく"""
    V=V.copy();a=np.zeros(len(T)) if a is None else a
    for _ in range(it):
        P=V[T]; e=np.stack([np.linalg.norm(P[:,1]-P[:,0],axis=1),np.linalg.norm(P[:,2]-P[:,1],axis=1),np.linalg.norm(P[:,0]-P[:,2],axis=1)],1); k=e.argmax(1); m=e.max(1)>L
        if not m.any(): break
        t=T[m]; k=k[m]; r=np.arange(len(t)); A=t[r,k];B=t[r,(k+1)%3];C=t[r,(k+2)%3]; key=np.sort(np.stack([A,B],1),1); u,iv=np.unique(key,axis=0,return_inverse=True); mid=(V[u[:,0]]+V[u[:,1]])*.5; n=len(V)+iv.reshape(-1); V=np.concatenate([V,mid]); T=np.concatenate([T[~m],np.stack([A,n,C],1),np.stack([n,B,C],1)]); a=np.concatenate([a[~m],a[m],a[m]])
    return V,T.astype(np.int32),a
FL=((CZ-95,46,196),(CZ-20,150,214),(CZ+62,130,192),(CZ+130,60,128))
def cut(V,T,test):
    """広場の大きな輪の面を外す(あとで細かい格子に置きかえる)"""
    r=np.hypot(V[:,0],V[:,1]); k=np.zeros(len(V),bool)
    for z,r0,r1 in FL: k|=test(V[:,2]-z,r,r0,r1)
    return T[~k[T].all(1)]
def ring(z,r0,r1,d,up=True):
    n=int(2*math.pi*r1/d); m=max(1,int((r1-r0)/d)); a=np.linspace(0,2*math.pi,n+1); r=np.linspace(r0,r1,m+1); R,A=np.meshgrid(r,a,indexing='ij'); V=np.stack([R*np.cos(A),R*np.sin(A),R*0+z],-1).reshape(-1,3); i=(np.arange(m)[:,None]*(n+1)+np.arange(n)[None]).reshape(-1); q=np.stack([i,i+n+1,i+n+2,i+1],1); q=q if up else q[:,::-1]; return V,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype(np.int32)
def wall_(r,z0,z1,d,out=True):
    n=int(2*math.pi*r/d); a=np.linspace(0,2*math.pi,n+1); V=np.concatenate([np.stack([r*np.cos(a),r*np.sin(a),a*0+z],-1) for z in(z0,z1)]); i=np.arange(n); q=np.stack([i,i+1,i+n+2,i+n+1],1); q=q if out else q[:,::-1]; return V,np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]).astype(np.int32)
def join(L):
    V=[];T=[];o=0
    for v,t in L: V.append(v);T.append(t+o);o+=len(v)
    return np.concatenate(V),np.concatenate(T).astype(np.int32)
def ribs(k=8,sd=6,r=1.7):
    """外の骨組み(一辺約50mの三角形)。長さ方向に細かく割る"""
    import ras; L,Q=ras.ico(6); E=ras.edges(Q); c0=np.array([0,0,CZ]); A=L[E[:,0]]*250;B=L[E[:,1]]*250; u=np.linspace(0,1,k+1); P=[ras.bars(c0+A+(B-A)*u[i],c0+A+(B-A)*u[i+1],r,sd,up=(.013,.017,1.)) for i in range(k)]; q=np.concatenate([p.reshape(-1,4,3) for p in P]+[ras.bars(c0+L*247.8,c0+L*252.6,3.6,10,up=(1.,.01,.02)).reshape(-1,4,3)]); 
    V,T=ras.quads(q); K,iv=np.unique(np.round(V*200).astype(np.int64),axis=0,return_inverse=True); iv=iv.reshape(-1); W=np.zeros((len(K),3)); W[iv]=V; return W,iv[T].astype(np.int32)
def emis(n,c,s):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.35,.35,.35,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=s; return m
if __name__=='__main__':
    spp=int(sys.argv[1]) if len(sys.argv)>1 else 24; t0=time.time(); bpy.ops.wm.open_mainfile(filepath='/home/claude/pc/sets_film/球体_映画2.blend',load_ui=False); O=bpy.data.objects; G={}
    for n,L,at in(('外の骨組み',500,None),('床と橋',500,None),('街',9,'rnd'),('塔',9,'rnd'),('木々',50,None),('受け口',7,None),('細い桟',50,None),('骨組みの部品',50,None),('海藻',50,None),('縁の灯',50,None),('街灯',50,None),('ガラス',500,'rnd')): V,T,a=get(O[n],at); G[n]=subdiv(V,T,L,a); print(n,len(T),'→',len(G[n][1]),None if a is None else (a.min(),a.max()))
    V,T,_=G['床と橋']; V0,T0,_=get(O['床と橋']); T0=cut(V0,T0,lambda z,r,r0,r1:((np.abs(z)<.02)|(np.abs(z+4)<.02))&((np.abs(r-r0)<.1)|(np.abs(r-r1)<.1))); V1,T1,_=subdiv(V0,T0,40); Fs=[]
    for z,r0,r1 in FL: Fs+=[ring(z,r0,r1,4.5),ring(z-4,r0,r1,9,False),wall_(r1,z-4,z,9),wall_(r0,z-4,z,9,False)]
    V,T=join([(V1,T1)]+Fs); G['床と橋']=(V,T,np.zeros(len(T))); V0,T0,_=get(O['木々']); T0=cut(V0,T0,lambda z,r,r0,r1:((np.abs(z-.1)<.02)|(np.abs(z-.6)<.02)|(np.abs(z+.4)<.02))&((np.abs(r-r0-2)<.1)|(np.abs(r-r1+4)<.1))); g=ring(FL[0][0]+.35,48,192,4.5); G['木々']=(*join([(V0,T0),g]),None); V,T=ribs(); G['外の骨組み']=(V,T,np.zeros(len(T))); print({k:len(v[1]) for k,v in G.items()})
    lights=[(tuple(o.matrix_world.translation),o.data.energy,tuple(o.data.color),o.data.shadow_soft_size) for o in O if o.type=='LIGHT' and o.data.type=='POINT']; print('点の灯り',lights[:12])
    for n in('艇体','艇の部品','艇の窓','前照灯'): V,T,_=get(O[n]); G['s:'+n]=(V,T,np.zeros(len(T)))
    bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.samples=spp; S.cycles.max_bounces=3; S.cycles.diffuse_bounces=3; S.cycles.use_denoising=False; S.render.threads_mode='FIXED'; S.render.threads=4; S.cycles.sample_clamp_indirect=8
    W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; nt=W.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.6; mr.inputs[2].default_value=1; mr.inputs[3].default_value=.05; mr.inputs[4].default_value=1.6; nt.links.new(tc.outputs['Generated'],sp.inputs[0]); nt.links.new(sp.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],bg.inputs[1]); bg.inputs[0].default_value=(1,1,1,1)
    mats=dict(gray=emis('gray',(1,1,1),0),wall=emis('wall',(1.,.56,.24),.62),tower=emis('tower',(1.,.56,.24),.85),lamp=emis('lamp',(1.,.74,.42),9.),cool=emis('cool',(.62,.88,1.),6.)); use=[('外の骨組み','gray'),('床と橋','gray'),('街','wall'),('塔','tower'),('木々','gray'),('受け口','gray'),('細い桟','gray')]; Vs=[];Ts=[];Ms=[];off=0;rng={}
    for k,(n,m) in enumerate(use+[('街灯','lamp'),('縁の灯','cool')]): V,T,_=G[n]; q=np.sort(T,1); ok=np.zeros(len(T),bool); ok[np.unique(q,axis=0,return_index=True)[1]]=True; ok&=(q[:,0]!=q[:,1])&(q[:,1]!=q[:,2]); T=T[ok]; G[n]=(V,T,None if G[n][2] is None else G[n][2][ok]); Vs.append(V);Ts.append(T+off);Ms.append(np.full(len(T),list(mats).index(m))); rng[n]=(sum(len(t) for t in Ts[:-1]),len(T)); off+=len(V)
    V=np.concatenate(Vs);T=np.concatenate(Ts);Mi=np.concatenate(Ms); 
    # 上を向いた面の壁(屋上)は光らせない
    N=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12; Mi[(np.abs(N[:,2])>.5)&((Mi==1)|(Mi==2))]=0
    me=bpy.data.meshes.new('bake'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype(np.float32).ravel()); me.loops.add(len(T)*3); me.loops.foreach_set('vertex_index',T.ravel()); me.polygons.add(len(T)); me.polygons.foreach_set('loop_start',np.arange(len(T))*3); [me.materials.append(m) for m in mats.values()]; me.polygons.foreach_set('material_index',Mi.astype(np.int32)); me.update(); me.validate(); o=bpy.data.objects.new('bake',me); S.collection.objects.link(o); ca=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=ca
    for i,(p,e,c,r) in enumerate(lights):
        if e<5e4: continue
        l=bpy.data.lights.new(f'l{i}','POINT'); l.energy=e*.42; l.color=c; l.shadow_soft_size=r; q=bpy.data.objects.new(f'l{i}',l); q.location=p; S.collection.objects.link(q)
    bpy.context.view_layer.objects.active=o; o.select_set(True); S.render.bake.use_pass_direct=True; S.render.bake.use_pass_indirect=True; S.render.bake.use_pass_color=False; S.render.bake.target='VERTEX_COLORS'; print('三角',len(T),'準備',round(time.time()-t0,1)); R=[]
    # 面と点の組ごとに平均して、ざらつきを消す
    key=np.concatenate([np.round(V[T].reshape(-1,3)*20),np.round(np.repeat(N,3,0)*4)],1).astype(np.int64); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); cn=np.bincount(iv).astype(np.float64)
    for ps in('city','sky'):
        t1=time.time(); bg.mute=False
        for m,s in(('wall',.62),('tower',.85),('lamp',9.),('cool',6.)): mats[m].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=s if ps=='city' else 0
        for l in bpy.data.lights: l.energy=l.energy if ps=='city' else 0
        mr.inputs[3].default_value,mr.inputs[4].default_value=(0,0) if ps=='city' else (.05,1.6)
        bpy.ops.object.bake(type='DIFFUSE'); a=np.empty(len(T)*3*4,np.float32); me.color_attributes['c'].data.foreach_get('color',a); a=a.reshape(-1,4)[:,:3]; a=np.nan_to_num(np.minimum(a,60)); a=np.stack([np.bincount(iv,a[:,k])/cn for k in range(3)],-1)[iv].reshape(-1,3,3).astype(np.float32); R.append(a); print(ps,'焼き付け',round(time.time()-t1,1),'平均',a.mean((0,1)),'最大',a.max(),flush=True)
    d=dict(V=V.astype(np.float32),T=T,city=R[0],sky=R[1]); 
    for n,(s,c) in rng.items(): d['r:'+n]=np.array([s,c])
    for n in('街','塔'): d['a:'+n]=G[n][2].astype(np.float32)
    for n in('骨組みの部品','海藻','ガラス','s:艇体','s:艇の部品','s:艇の窓','s:前照灯'): d['V:'+n]=G[n][0].astype(np.float32);d['T:'+n]=G[n][1];d['a:'+n]=G[n][2].astype(np.float32)
    np.savez('/home/claude/bl/lay/city_raw.npz',**d); print('終わり',round(time.time()-t0,1)); sys.stdout.flush(); os._exit(0)
