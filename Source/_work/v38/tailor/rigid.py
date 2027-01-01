import sys,json,bpy,runpy
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v37/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
need=['双折领巾','挂领刺绣','立领与','胸针','银星冠片','蓝缎飘带','肩部翻领','钴蓝开襟','挂颈内裙']
items=[o for o in s.objects if o.type=='MESH' and not o.hide_render and any(v in o.name for v in need)]
def xyz(o,e=True):
 if e:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 M=np.array(o.matrix_world);P=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get("co",P.ravel())
 return 1000*(P@M[:3,:3].T+M[:3,3])
def faces(o,e=True):
 if e:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 F=np.empty((len(o.data.loop_triangles),3),'i');o.data.loop_triangles.foreach_get("vertices",F.ravel())
 return F

for o in items[8:]:
 print(o.name,o.parent_type,o.parent_bone, o.parent and o.parent.name,len(o.constraints), [g.name for g in o.vertex_groups][:5])
print('target',s.objects['RIG_FEMEND'].data.bones['V36-Rigid-Chest'].use_deform)
for f in [1,85,291,309,317,325,334,345,369,385]:
 s.frame_set(f)
 R=s.objects['RIG_FEMEND'];B=R.pose.bones['V36-Rigid-Chest'];world=np.array(R.matrix_world@B.matrix)
 arr=[]
 for o in items[8:]:
  x=xyz(o);q=(x-world[:3,3]*1000)@np.linalg.inv(world[:3,:3]).T
  arr.append(q)
 if f==1:a=arr
 print(f,[np.linalg.norm(x-y,axis=1).max().round(3)for x,y in zip(arr,a)],np.linalg.norm(arr[0].mean(0)-arr[1].mean(0)),(arr[0].mean(0)-arr[1].mean(0)).round(1))

