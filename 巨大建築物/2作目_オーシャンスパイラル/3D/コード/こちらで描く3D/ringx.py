import sys; sys.path.insert(0,'/home/claude/bl/site'); sys.path.insert(0,'/home/claude/bl')
import bpy,numpy as np,os
from city import get
bpy.ops.wm.open_mainfile(filepath='/home/claude/pc/sets_film/海底_映画2.blend',load_ui=False); O=bpy.data.objects; d={}
for n in('輪','輪の管','輪の骨と管','青い灯','赤い灯','白い灯','窓'):
    if n not in O: continue
    V,T,a=get(O[n],'rnd'); d['V:'+n]=V.astype(np.float32);d['T:'+n]=T; print(n,len(V),len(T))
    if 'UV' in O[n].data.attributes: me=O[n].data; u=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',u); L=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('loops',L); d['U:'+n]=u.reshape(-1,2)[L].reshape(-1,3,2); print('uv',d['U:'+n].min((0,1)),d['U:'+n].max((0,1)))
print([o.name for o in O if o.type=='MESH']); L=[(tuple(o.matrix_world.translation),o.data.type,o.data.energy,tuple(o.data.color)) for o in O if o.type=='LIGHT']; print(len(L),L[0]); d['L']=np.array([p for p,_,_,_ in L]); np.savez('/home/claude/bl/lay/ring_raw.npz',**d)
n='輪の管'; V=d['V:'+n]; r=np.hypot(V[:,0],V[:,1]); print('管 半径',r.min(),r.max(),'z',V[:,2].min(),V[:,2].max())
sys.stdout.flush(); os._exit(0)
