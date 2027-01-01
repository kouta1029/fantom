import sys; from keidai import *
def look(p,t,lens): d=V(t)-V(p); co.location=p; co.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cd.lens=lens
def env(den=.010,hh=14.,base=.0007,glow=.35,nz=.5,zb=0.,tm=0.):
    p=co.location; setfog(p,tm=tm,den=den,hh=hh,base=base,glow=glow,nz=nz,zb=zb)
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=p[i]
T=[((-1.5,-98,1.6),(0,-31,5.5),28),((-34,-62,7.5),(1,-4,11),30),((2,-52,1.7),(1.8,-40,0),28),((-9,-48,2.2),(2,-30,3),30)]
if __name__=='__main__':
    sl_.energy=4.2; S.render.resolution_x=960; S.render.resolution_y=540; c.samples=4; c.adaptive_threshold=0; S.render.image_settings.file_format='OPEN_EXR'; S.render.threads_mode='FIXED'; S.render.threads=int(sys.argv[1])
    for i in map(int,sys.argv[2:]): look(*T[i]); env(); q=time.time(); S.render.filepath=f'o/t{i}.exr'; bpy.ops.render.render(write_still=True); print('T',i,round(time.time()-q,1),flush=True)
