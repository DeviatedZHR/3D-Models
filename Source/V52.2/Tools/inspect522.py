import bpy,sys
from pathlib import Path
d=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(d.parent/'V52.1/Blender/V52.1-基石少女.blend'),load_ui=False,use_scripts=False)
s=bpy.context.scene;print('active',s.name)
for c in s.collection.children:
 print(c.name,len(c.objects),[o.name for o in c.objects][:10])
for o in s.objects:
 if o.type=='MESH' and (o.name[-4:] in ['0972','0937','0938','0940','0974','0973','0943','0954'] or o.name=='V521_Dress'):
  m=o.data;print(o.name,len(m.vertices),m.has_custom_normals, [a.name for a in m.attributes], [a.name for a in m.materials], [a.name for a in o.modifiers],len(m.shape_keys.key_blocks) if m.shape_keys else None,tuple(o.location))
  if '0972' in o.name:
   n=m.materials[0].node_tree.nodes;print([(t.name,[(a.name,a.default_value)for a in t.inputs if a.type=='VALUE'])for t in n if t.type=='GROUP' and '锁骨' in t.name])
print('world',s.world.name,[(o.name,o.data.energy)for o in s.objects if o.type=='LIGHT'])

