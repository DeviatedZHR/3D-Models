import bpy,numpy as np
from pathlib import Path
p=Path('D:/model/V59/Blender/基石少女-V59-U1.blend')
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(354)
for o in s.objects:
 if o.name.startswith(('K2 / 0538','K2 / 0539','K2 / F1')):
  print('OBJECT',o.name,o.type,o.parent,o.matrix_world)
  print('mods',[(x.name,x.type,x.show_viewport) for x in o.modifiers])
  print('materials',[m.name for m in o.data.materials])
  print('keys',list(o.data.shape_keys.key_blocks.keys())[:35] if o.data.shape_keys else None)
  print('attrs',[(a.name,a.domain,a.data_type) for a in o.data.attributes][:30])
  print('object anim',o.animation_data)
  groups={o.vertex_groups[g.group].name for v in o.data.vertices for g in v.groups if g.weight>.2}
  print('groups',len(groups),sorted(groups)[:30])
  for m in [o.data,o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data]:
   v=np.array([x.co for x in m.vertices]);print('verts',len(v),np.round([v.min(0),v.max(0)],4))
  print('rings',np.round(np.percentile(v[:,2],[0,5,10,20,40,60,80,100]),4))
for o in s.objects:
 if o.type=='ARMATURE':print(o.name,[b.name for b in o.pose.bones if any(v in b.name for v in ['hair','Hair','髪','毛','发'])][:55])
