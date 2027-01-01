import sys,time; sys.path.insert(0,'/home/claude/bl/site')
import bpy
print(bpy.app.version_string, bpy.app.background)
bpy.ops.wm.read_factory_settings(use_empty=False)
s=bpy.context.scene; print([e.identifier for e in s.render.bl_rna.properties['engine'].enum_items])
s.render.resolution_x=640; s.render.resolution_y=360
import os
for eng in sys.argv[1:]:
    s.render.engine=eng; s.render.filepath=f'/home/claude/bl/t0_{eng}.png'
    if eng=='CYCLES': s.cycles.samples=16; s.cycles.device='CPU'
    t=time.time()
    try: bpy.ops.render.render(write_still=True); print(eng,'ok',round(time.time()-t,1),os.path.exists(s.render.filepath))
    except Exception as e: print(eng,'NG',str(e)[:300])
