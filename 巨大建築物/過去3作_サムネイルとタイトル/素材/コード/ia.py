"""48mの神殿と、15階建てのビルを並べる"""
import sys,math,time,os; WI,SP,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
src=open('/home/claude/w/code/iz_scene.py').read(); a="def clear(x,y): return"; assert a in src
src=src.replace(a,"def clear(x,y): return (-110<x<40 and -175<y<48) or",1); exec(src)
def aim(p,q,lens): p,q=V(p),V(q); co.location=p; co.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); cd.lens=lens
S.render.film_transparent=True; c.max_bounces=4; c.diffuse_bounces=3; c.adaptive_threshold=.03
g.nodes['glow'].outputs[0].default_value=0.; g.nodes['nz'].outputs[0].default_value=0.
m=[q for q in g.nodes if q.name=='fogc'][0]; m.inputs['A'].default_value=lin('#B9A58E'); m.inputs['B'].default_value=lin('#9FB6CC')
so.rotation_euler=V((-.55,-.75,.40)).to_track_quat('Z','Y').to_euler(); sl_.energy=6.6; sl_.color=lin('#FFC68A')[:3]; sl_.angle=.014
l=w.node_tree.links; [l.remove(k) for k in list(bg.inputs[0].links)]; bg.inputs[0].default_value=lin('#7FA0CC'); bg.inputs[1].default_value=.62
# ビル(15階、48m)
CX,CY,BW,BD=-37.5,22.,19.,13.; rz=math.radians(28); wl=B('ビル',flat('ビル','#C9CDD0',.7,0,.8,.05)); gl=B('窓',flat('窓','#1B2A3A',.08,.0)); lt=flat('灯','#FFC56A',.5); lt.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=lin('#FFC56A'); lt.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1.6; li=B('灯',lt); ra=B('柵',flat('柵','#7E8C96',.3,.3)); Mz=Matrix.Rotation(rz,4,'Z')
def bb(b,x,y,z,sx,sy,sz): p=Mz@V((x,y,0)); b.box((CX+p.x,CY+p.y,z),(sx,sy,sz),rz=rz,bev=.02)
FH=3.2; rr=random.Random(6)
bb(wl,0,0,24,BW-1.6,BD-1.6,47.4); bb(wl,0,0,47.7,BW-1,BD-1,.6)
for f in range(15):
    z=f*FH; bb(wl,0,0,z+FH-.12,BW,BD,.24)
    for k in range(6):
        x=-BW/2+1.6+k*(BW-3.2)/5; b_=li if rr.random()<.30 else gl
        bb(b_,x,-(BD/2-.78),z+1.5,2.3,.10,2.2)
        if k<5: bb(wl,x+(BW-3.2)/10,-(BD/2-.5),z+1.6,.22,1.0,3.0)
    bb(ra,0,-(BD/2-.05),z+.75,BW,.06,.95)
    for k in range(4):
        y=-BD/2+2.2+k*(BD-4.4)/3; bb(li if rr.random()<.25 else gl,BW/2-.78,y,z+1.6,.1,1.5,1.5)
for b_ in(wl,gl,li,ra): b_.done()
fig=B('人',flat('人','#17130F',.9,fm=.3)); rb=B('衣',flat('衣','#E9E2D2',.85,fm=.3))
for x,y in((-24,-24),(-22.4,-23.4),(-19,-25)):
    rb.log((x,y,.05),(x,y,1.15),.30,.19,16,4,.03); rb.log((x,y,1.1),(x,y,1.36),.2,.09,14,2); fig.log((x,y,1.36),(x,y,1.76),.09,.08,14,2)
rb.done(); fig.done()
aim((-54.,-73.,1.6),(-14.4,0,28.2),24.5); setfog(co.location,den=.0035,hh=6.,base=.0001,zb=0.)
S.render.resolution_x=WI; S.render.resolution_y=WI*9//16; c.samples=SP; i=S.render.image_settings; i.file_format='PNG'; i.color_mode='RGBA'; i.color_depth='16'; S.render.filepath=os.path.abspath(OUT); t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',round(time.time()-t,1))
