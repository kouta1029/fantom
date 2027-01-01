"""保存した場面を描く: th_r.py 場面.blend 出力 幅 サンプル"""
import sys; sys.path.insert(0,'/home/claude/bl/site')
import bpy
f,out,W,spp=sys.argv[1:5]; bpy.ops.wm.open_mainfile(filepath=f,load_ui=False); s=bpy.context.scene; W=int(W)
s.render.resolution_x=W; s.render.resolution_y=W*9//16; s.cycles.samples=int(spp); i=s.render.image_settings
if out.endswith('.exr'):
    s.view_layers[0].use_pass_z=True; s.cycles.use_denoising=False; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='32'
s.render.filepath=out; bpy.ops.render.render(write_still=True)
