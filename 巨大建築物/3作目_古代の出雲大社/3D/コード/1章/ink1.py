"""言い伝えの神殿だけを、1章のカメラで大きく描く(線の元)。 ink1.py 上限 [コマ...|fig]"""
import sys,os,time; T0=time.time()
from temple import *
from plan import *
import cams
S.cycles.samples=1; S.cycles.adaptive_threshold=0; S.cycles.use_denoising=False; S.cycles.max_bounces=0; S.cycles.diffuse_bounces=0; v=S.view_layers[0]; v.use_pass_z=v.use_pass_normal=v.use_pass_position=True
try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='32'; S.cycles.filter_width=.01; S.cycles.seed=1; sl_.energy=0
os.makedirs('i',exist_ok=True); a=sys.argv[2:]
if a==['fig']:                       # 1-4 の図: 平行投影、正面から28度
    q=math.radians(28); cd.type='ORTHO'; cd.ortho_scale=128.; S.render.resolution_x=2560; S.render.resolution_y=1440; d=V((-math.sin(q),-math.cos(q),0)); co.location=d*400+V((0,0,30)); co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cd.clip_end=2000; S.render.filepath='i/fig.exr'; bpy.ops.render.render(write_still=True)
else:
    S.render.resolution_x=1920; S.render.resolution_y=1080
    for f in ([int(x) for x in a] or [*range(*CUT['1-3']),*range(CUT['1-5'][0],CUT['1-5'][0]+120)]):
        p=f'i/{f:04d}.exr'
        if os.path.exists(p): continue
        if time.time()-T0>float(sys.argv[1]): break
        M_,lens=cams.matrix(f); co.matrix_world=Matrix(M_.tolist()); cd.lens=lens; S.render.filepath=p+'.tmp.exr'; q=time.time(); bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.exr',p); print('T',f,round(time.time()-q,1),flush=True)
