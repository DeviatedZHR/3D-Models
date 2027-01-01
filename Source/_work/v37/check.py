import bpy,sys
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'v36/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
f=s.objects['S_actor_endminf_face_01_lod0'];R=s.objects['RIG_FEMEND']
L=s.objects['13 · Studio']
print('L',list(L.items()),L.animation_data and L.animation_data.action)
print('R',[(n.name,n.rotation_mode,tuple(n.rotation_quaternion)) for n in R.pose.bones if n.name in ('FK-Head','FK-Neck')],R.animation_data.action.name,s.frame_end)
print('light',s.objects['主光 · 天光'].matrix_world)
for obj in s.objects:
 if obj.name.startswith('眼睫 · 13'):
  print(obj.name)
  for m in obj.data.materials:
   n=m.node_tree.nodes.get("Emission")
   if n:print(m.name,m.users,tuple(n.inputs[0].default_value),n.inputs[0].is_linked)
  break
for i in [1,6]:
 tree=f.data.materials[i].node_tree
 for n in tree.nodes:
  if n.type in ['MIX_RGB','GROUP','COMBXYZ','MAP_RANGE']:
   print(n.name,n.label,*[a.links[0].from_node.name if a.is_linked else tuple(round(t,3) for t in a.default_value) if hasattr(a.default_value,'__len__') else round(a.default_value,3) for a in list(n.inputs)[:5]])
