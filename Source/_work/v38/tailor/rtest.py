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
k=rb.data.shape_keys.key_blocks[-1]
frames=[1,325,701,727,786,793,814,826,841]+list(range(852,877))+list(range(918,980))
out={}
for t in frames:
 s.frame_set(t);T=tree(rb);pairs=[len(T.overlap(tree(items[j]))) for j in (1,3,5,6,8)]
 out[t]=dict(value=k.value,pairs=pairs)
 if (t%7==0 or sum(pairs[:4])>0):print(t,k.value,pairs,flush=True)
(p/'ribbon.json').write_text(json.dumps(out,indent=1,default=float),'utf8')

