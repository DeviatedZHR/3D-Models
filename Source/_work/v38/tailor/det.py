import sys,json,bpy,runpy
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'test.blend'),load_ui=False,use_scripts=False)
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

report=runpy.run_path(str(p/'apply.py'))['apply'](s)
rb=items[7];x=xyz(rb);x0=x.copy();fc=faces(rb)
r=s.objects['RIG_FEMEND']
def tree(o):return BVHTree.FromPolygons(xyz(o).tolist(),faces(o).tolist(),all_triangles=True)

for t in [1,291,309,317,325,863,930,958]:
 s.frame_set(t)
 hits=tree(rb).overlap(tree(items[1]))
 print(t,len(hits),[np.round(r.pose.bones[n].matrix_basis.to_euler()[:],3) for n in ['FK-Spine','FK-RibCage','FK-Chest']])
 if hits:
  ids=fc[[i for i,j in hits]].ravel()
  print(x[ids].min(0),x[ids].max(0))

