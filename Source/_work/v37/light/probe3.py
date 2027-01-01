import bpy,math,json,numpy as np,runpy,sys
from mathutils import Vector,Matrix
from pathlib import Path
v=Path(__file__).resolve().parent
p=v.parents[1]/'v36/master.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1)
R=s.objects['RIG_FEMEND'];B=R.pose.bones['DEF-Head'];F=s.objects['S_actor_endminf_face_01_lod0'];L=s.objects['13 · Studio'];sun=s.objects['主光 · 天光']

g=bpy.data.materials['34 · 肌肤 · 软分界'].node_tree
for n in ('Vector Math.011','Vector Math.051'):
 z=g.nodes[n]
 for i in range(10):
  print(z.name,z.type,z.label,[(l.to_node.name,l.to_socket.name)for o in z.outputs for l in o.links],[(x.position,tuple(round(val,4)for val in x.color))for x in z.color_ramp.elements] if z.type=='VALTORGB' else '')
  links=[l for o in z.outputs for l in o.links]
  if not links:break
  z=links[0].to_node
print([(o.name,o.type,o.parent_bone)for o in s.objects if '坐标' in o.name])

