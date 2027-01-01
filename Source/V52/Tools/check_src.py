from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render52 import *
sc=scene_open(R/'V51.2/Editable/game.blend',True)
print('render',sc.render.engine,sc.render.use_border,sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.render.use_motion_blur,sc.render.fps,sc.view_layers.keys(),sc.cycles.samples,sc.cycles.use_adaptive_sampling)
for o in sc.objects:
 if o.type=='LIGHT':print(o.name,o.type,o.data.energy,o.hide_render)
 if o.type=='ARMATURE':print(o.name,len(o.data.bones),o.matrix_world)
for i in [940,946,975,972,938]:
 o=sc.objects[f'Game_{i:04d}']
 print(i, o.matrix_world,[(m.type,m.name,getattr(m,'object',None),m.show_render)for m in o.modifiers],o.data.uv_layers.keys(),o.data.shape_keys.key_blocks.keys()[:7],len(o.vertex_groups))
print('world',sc.world.name)
for k in ('34 · 31 · 上装 / coat','34 · 31 · 下装 / dress','34 · 31 · 上装 / metal'):
 m=B.materials[k]
 print(k,[(n.name,getattr(n,'samples',0),getattr(n,'uv_map',''),n.inputs[0].default_value if n.type=='MIX_SHADER' else '-')for n in m.node_tree.nodes if n.type in ['UVMAP','MIX_SHADER','AMBIENT_OCCLUSION']])
