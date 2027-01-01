from shots import *
import sys
setup(1280,720,4); c.use_denoising=False
def cut(tree,typ,sock=None):
    for n in list(tree.nodes):
        if n.bl_idname==typ: tree.nodes.remove(n)
render(17,'/tmp/a.exr'); render(17.04,'/tmp/a.exr'); print('T bump off')
for m in bpy.data.materials: cut(m.node_tree,'ShaderNodeBump')
render(17.04,'/tmp/a.exr'); print('T fog noise off')
cut(g,'ShaderNodeTexNoise'); render(17.04,'/tmp/a.exr'); print('T wood noise off')
for m in bpy.data.materials: cut(m.node_tree,'ShaderNodeTexNoise')
cut(S.world.node_tree,'ShaderNodeTexNoise'); render(17.04,'/tmp/a.exr'); print('T trees off')
for o in list(bpy.data.objects):
    if o.name.startswith('t'): bpy.data.objects.remove(o)
render(17.04,'/tmp/a.exr')
