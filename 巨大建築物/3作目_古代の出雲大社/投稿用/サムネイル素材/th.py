"""出雲のサムネイル用の3D。 th.py A|B 幅 サンプル 出力  A:昼に見上げる神殿 B:月夜に倒れる神殿"""
import sys,math,time,os; KD,WI,SP,OUT=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
src=open('/root/iz/scene.py').read(); a="def clear(x,y): return"; assert a in src
src=src.replace(a,"def clear(x,y): return (-95<x<34 and -175<y<12) or" if KD=='A' else "def clear(x,y): return (-95<x<75 and -160<y<72) or",1)
sys.path.insert(0,'/root/iz2'); exec(src)
def aim(p,q,lens,roll=0.): p,q=V(p),V(q); co.location=p; co.rotation_euler=((q-p).to_track_quat('-Z','Y')@__import__('mathutils').Quaternion((0,0,1),roll)).to_euler(); cd.lens=lens
def sund(p,e,col,ang=1.): so.rotation_euler=V(p).to_track_quat('Z','Y').to_euler(); sl_.energy=e; sl_.color=lin(col)[:3]; sl_.angle=math.radians(ang)
def amb(col,e):
    l=w.node_tree.links; [l.remove(k) for k in list(bg.inputs[0].links)]; bg.inputs[0].default_value=lin(col); bg.inputs[1].default_value=e
S.render.film_transparent=True; c.max_bounces=4; c.diffuse_bounces=3; c.adaptive_threshold=.02
g.nodes['glow'].outputs[0].default_value=0.; g.nodes['nz'].outputs[0].default_value=0.
if KD=='A':
    m=[q for q in g.nodes if q.name=='fogc'][0]; m.inputs['A'].default_value=lin('#B9A58E'); m.inputs['B'].default_value=lin('#9FB6CC')
    aim((-34.,-54.,1.5),(-10.5,-14.,19.3),22); sund((-.72,-.62,.42),5.6,'#FFC68A',.8); amb('#7FA0CC',.62); setfog(co.location,den=.006,hh=7.,base=.00035,zb=0.)
    pp=[(-19.0,-29.0),(-17.6,-28.2),(-14.0,-25.0)]; fig=B('人',flat('人','#17130F',.9,fm=.3)); rb=B('衣',flat('衣','#E9E2D2',.85,fm=.3))
    for i,(x,y) in enumerate(pp):      # 白い衣の人(大きさの目安)。身長1.6m
        rb.log((x,y,.05),(x,y,1.15),.30,.19,16,4,.03); rb.log((x-.2,y,.72),(x-.17,y,1.28),.10,.09,10,1); rb.log((x+.2,y,.72),(x+.17,y,1.28),.10,.09,10,1); rb.log((x,y,1.1),(x,y,1.36),.2,.09,14,2); fig.log((x,y,1.36),(x,y,1.62),.085,.10,14,2); fig.log((x,y,1.6),(x,y,1.76),.075,.05,12,1)
    rb.done(); fig.done()
else:
    m=[q for q in g.nodes if q.name=='fogc'][0]; m.inputs['A'].default_value=lin('#1C2F52'); m.inputs['B'].default_value=lin('#33507F')
    import mathutils
    sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); th=math.radians(17)
    for nme in('板','桁','柱','鉄','屋根'):
        for ob in [o for o in bpy.data.objects if o.name.split('.')[0]==nme]:
            n_=len(ob.data.vertices); v=np.empty(n_*3,np.float32); ob.data.vertices.foreach_get('co',v); v=v.reshape(-1,3); y=v[:,1]
            wt=sst(-70,-20,y); an=th*wt; ax_z=.0; x0=9.; X,Z=v[:,0]-x0,v[:,2]-ax_z; h=np.clip(v[:,2]/30,0,1.2)
            v[:,0]=x0+X*np.cos(an)+Z*np.sin(an); v[:,2]=ax_z-X*np.sin(an)*np.clip(h*1.2,0,1)+Z*np.cos(an); v[:,2]-=2.0*wt*np.clip(h,0,1)
            ob.data.vertices.foreach_set('co',v.ravel()); ob.data.update()
    q=random.Random(7); db=B('破片',WZ)
    for i in range(150):
        k_=q.random(); x=q.gauss(3,9) if k_<.6 else q.gauss(15,4); y=q.gauss(3,6); z=abs(q.gauss(0,2.2))+.2 if k_<.6 else q.uniform(3,30); a_=q.uniform(0,6.28); e=q.uniform(-1.1,1.1); l_=q.uniform(.8,6.5); d_=V((math.cos(a_)*math.cos(e),math.sin(a_)*math.cos(e),math.sin(e)))*l_
        if q.random()<.45: r_=q.uniform(.08,.38); db.log((x,y,z),V((x,y,z))+d_,r_,r_*.8,14,3,.05)
        else: db.box((x,y,z),(l_,.4,.10),rx=q.uniform(-1,1),ry=q.uniform(-1.2,1.2),rz=a_)
    db.done()
    aim((-15.,47.,1.6),(-2.5,0.,20.),21,.0); sund((.80,.12,.46),9.,'#A9C6FF',.6); amb('#3E5E9A',.42); setfog(co.location,den=.012,hh=9.,base=.0006,zb=0.)
    al=bpy.data.lights.new('起こし','AREA'); al.energy=60000; al.size=30; al.color=lin('#7FA4E8')[:3]; ao=bpy.data.objects.new('起こし',al); ao.location=(-45,60,38); ao.rotation_euler=(V((2,-8,20))-ao.location).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(ao)
S.render.resolution_x=WI; S.render.resolution_y=WI*9//16; c.samples=SP; S.render.threads_mode='FIXED'; S.render.threads=2; S.view_layers[0].use_pass_z=True
try: S.render.image_settings.media_type='IMAGE'
except Exception: pass
S.render.image_settings.file_format='OPEN_EXR'; S.render.image_settings.color_mode='RGBA'; S.render.image_settings.color_depth='16'; S.render.filepath=os.path.abspath(OUT); t=time.time(); bpy.ops.render.render(write_still=True); print('描画',round(time.time()-t,1))
