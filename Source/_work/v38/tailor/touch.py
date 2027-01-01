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

print(runpy.run_path(str(p/'ribbon.py'))['apply'](s))
ids=[np.where(xyz(items[j])[:,2]>1293.)[0]for j in [5,6]]
for t in [1,727,865,941,960,980]:
 s.frame_set(t)
 T=tree(items[8]);A=tree(items[6]);x=xyz(items[5])[ids[0]]
 print(t,min(T.find_nearest(q)[3]for q in x),min(A.find_nearest(q)[3]for q in x))

