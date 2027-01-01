"""0-3 の下絵: 0-2 の最後のコマと同じカメラで、奥行き、面の向き、材料の番号を大きく描き出す"""
from shots import *
shot(697/24); setup(2560,1440,1); c.adaptive_threshold=0; c.use_denoising=False; c.max_bounces=0; c.diffuse_bounces=0
v=S.view_layers[0]; v.use_pass_z=v.use_pass_normal=v.use_pass_material_index=True
for m in bpy.data.materials: m.pass_index=1
for n in ('杉の葉','海'): bpy.data.materials[n].pass_index=2
for m in (GR,BARK): m.pass_index=2
try: S.render.image_settings.media_type='MULTI_LAYER_IMAGE'
except Exception: pass
S.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; S.render.image_settings.color_depth='32'; S.render.filter_size=.01; c.filter_width=.01
S.render.filepath='ink.exr'; bpy.ops.render.render(write_still=True)
from bpy_extras.object_utils import world_to_camera_view as wv
import json; bpy.context.view_layer.update()
P={k:[wv(S,co,V(p))[0]*2560,(1-wv(S,co,V(p))[1])*1440] for k,p in {'tip':(1.5,-10.2,47.2),'base':(0,-10.2,0)}.items()}; json.dump(P,open('ink.json','w')); print(P)
