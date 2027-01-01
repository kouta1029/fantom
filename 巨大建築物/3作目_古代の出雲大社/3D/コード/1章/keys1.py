"""境内のコマを描く。 keys1.py 秒数の上限 スレッド数 [カット番号|f=コマ番号...]"""
import sys,os,time; T0=time.time()
from keidai import *
import cams; from plan import *
g.nodes['fogc'].inputs['A'].default_value=lin('#7F929E'); g.nodes['fogc'].inputs['B'].default_value=lin('#BFC6C6')
def setc(f):
    M_,lens=cams.matrix(f); co.matrix_world=Matrix(M_.tolist()); cd.lens=lens; k,u=cams.cam(f)[4:]; p=M_[:3,3]
    setfog(p,tm=f/24,**({'den':.0065,'hh':7.,'base':.00009,'glow':1.25,'nz':1.0,'zb':0.} if k=='1-1' and f>=SPL else {'den':.0040,'hh':6.,'base':.00012,'glow':.9,'nz':.9,'zb':0.} if k=='1-1' else {'den':.0062,'hh':6.,'base':.00010,'glow':1.15,'nz':.9,'zb':0.}))
    for i in range(3): S.world.node_tree.nodes['wcam'].inputs[i].default_value=p[i]
sl_.energy=9.; sl_.color=lin('#FFC68A')[:3]; S.world.node_tree.nodes['Background'].inputs[1].default_value=.62; S.cycles.samples=4; S.cycles.adaptive_threshold=0
def setup(w,h,th):
    S.render.resolution_x=w; S.render.resolution_y=h; S.render.threads_mode='FIXED'; S.render.threads=th; S.view_layers[0].use_pass_z=True
    try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='32'
if __name__=='__main__':
    LIM=float(sys.argv[1]); te=[a for a in sys.argv[3:] if a[0]=='f']; setup(960 if te else 1280,540 if te else 720,int(sys.argv[2]))
    K=[int(a[2:]) for a in te] if te else keys(sys.argv[3:] or STEP)
    if not te: K=[k for i in range(8) for k in K[i::8]]
    K=K
    for f in K:
        if CUT['1-8'][0]+round((SOIL+.1)*24)<f and not te: continue
        p=f'o/k{f:04d}.exr' if te else f'k/{f:04d}.exr'
        if os.path.exists(p) and not te: continue
        if time.time()-T0>LIM: break
        setc(f); S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',f,round(time.time()-q,1),flush=True)
    print('残り',sum(not os.path.exists(f'k/{f:04d}.exr') for f in K))
