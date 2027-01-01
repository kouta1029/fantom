import sys,time
from pit import *
t=time.time(); G=Ground(); [mklog(b,k) for b in range(3) for k in range(3)]; [stones(b) for b in range(3)]; W_=water(); props(); surround(); print('build',time.time()-t)
c=S.cycles; c.samples=6; S.render.resolution_x=960; S.render.resolution_y=540; S.render.image_settings.file_format='OPEN_EXR'
def go(n):
    S.render.filepath=f'o/{n}.exr'; q=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-q,1),flush=True)
for b in range(3): G.dig(b,lambda p:np.ones_like(p['X']))
W_.location.z=-1.45; world(.55); sun(-60,58,3.2,'#FFF0DC',3)
aim((.0,-.01,4.2),(0,0,-1.3),35); go('a')
aim((-2.6,-3.3,-.35),(.3,.5,-1.35),28); go('b')
aim((3.6,2.6,22),(3.6,2.601,0),35); go('c')
for b in range(3): G.dig(b,lambda p:p['X']*0)
W_.location.z=-1.265; aim((-3.5,-4.4,1.35),(1.0,3.4,-1.2),24); go('d')
