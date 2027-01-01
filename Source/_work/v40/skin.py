import bpy,sys,json
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'fit.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene
o=s.objects['Game_0010'];m=o.data.materials[0]
print(o.data.attributes.keys(),flush=True)
for a in m.node_tree.nodes:
 if a.type in ('TEX_COORD','UVMAP','TEX_IMAGE','ATTRIBUTE','VERTEX_COLOR','GROUP','NEW_GEOMETRY','VECT_TRANSFORM','NORMAL_MAP','GEOMETRY','TEX_NOISE'):
  print(a.type,a.name,getattr(a,'attribute_name',''),getattr(a,'layer_name',''),getattr(a,'object',''),[(k.name,[h.to_node.name for h in k.links]) for k in a.outputs if k.is_linked])
print('sk',[(o.name,len(o.data.vertices),list(o.data.attributes.keys())[:8])for o in s.objects if o.name in ['Game_0012','Game_0422','Game_0009']])
for k in ['37 · 头部光照基准','37 · 表情与视线']:
 o=s.objects[k];print(k,o.matrix_world,o.parent_bone)

