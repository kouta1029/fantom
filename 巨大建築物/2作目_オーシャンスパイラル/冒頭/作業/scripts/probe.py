import bpy
S=bpy.context.scene
print('ENG',[e.identifier for e in S.render.bl_rna.properties['engine'].enum_items])
m=bpy.data.materials.new('a');m.use_nodes=True
n=m.node_tree.nodes.new('ShaderNodeTexSky');print('SKY',[e.identifier for e in n.bl_rna.properties['sky_type'].enum_items],[p.identifier for p in n.bl_rna.properties][-16:])
print('MAT',[p.identifier for p in m.bl_rna.properties if 'render' in p.identifier or 'transp' in p.identifier or 'refr' in p.identifier])
print('EEVEE',[p.identifier for p in S.eevee.bl_rna.properties])
print('R',[p.identifier for p in S.render.bl_rna.properties if 'blur' in p.identifier or 'compos' in p.identifier])
print('L',[p.identifier for p in bpy.data.lights.new('x','POINT').bl_rna.properties if 'shadow' in p.identifier or 'cutoff' in p.identifier])
import numpy;print('np',numpy.__version__)
p=bpy.context.preferences.addons.get('cycles')
