import bpy,math,json,numpy as np,runpy,sys
from mathutils import Vector,Matrix
from pathlib import Path
v=Path(__file__).resolve().parent
p=v.parents[1]/'v36/master.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1)
R=s.objects['RIG_FEMEND'];B=R.pose.bones['DEF-Head'];F=s.objects['S_actor_endminf_face_01_lod0'];L=s.objects['13 · Studio'];sun=s.objects['主光 · 天光']

m=bpy.data.materials['34 · 肌肤 · 软分界'];g=m.node_tree
for z in g.nodes:
 if z.type in ['TEX_COORD']:
  print(z.name,z.object.name if z.object else '-',z.object.parent_bone if z.object else '')
 elif z.type=='NEW_GEOMETRY':
  for a in z.outputs:
   for l in a.links:
    b=l.to_node;print(z.name,a.name,b.name,b.operation,list(b.inputs[1].default_value),[(oo.name,lk.to_node.name)for oo in b.outputs for lk in oo.links])
for ob in (sun,R):print(ob.name,[ob.path_resolve('matrix_world[2]['+str(i)+']')for i in range(3)])
for n in ('34 · 颊面光影与鼻侧半影',):
 X=bpy.data.node_groups[n]
 for z in X.nodes:
  if z.type=='MATH':print(z.name,z.operation,[(a.links[0].from_node.name if a.links else round(a.default_value,5))for a in z.inputs[:2]])

