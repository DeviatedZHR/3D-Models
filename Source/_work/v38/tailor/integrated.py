import sys,json,bpy,runpy
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/(sys.argv[-1]+'.blend')),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
need=['双折领巾','挂领刺绣','立领与','胸针','银星冠片','蓝缎飘带','肩部翻领','钴蓝开襟','挂颈内裙']
items=[o for o in s.objects if o.type=='MESH' and not o.hide_render and any(v in o.name for v in need)]
items=[s.objects[n] for n in ['31 · 肩部翻领与兜帽', '31 · 钴蓝开襟与后腰', '31 · 挂领刺绣与内扣', '31 · 挂颈内裙与裙摆', '31 · 立领与挂颈胸片', '31 · 右叶 · 双折领巾', '31 · 左叶 · 双折领巾', '31 · 蓝缎飘带', '31 · 银星胸针与穿环', '33 · 银星冠片', '33 · 胸针榫座']]
def xyz(o,e=True):
 if e:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 M=np.array(o.matrix_world);P=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get("co",P.ravel())
 return 1000*(P@M[:3,:3].T+M[:3,3])
def faces(o,e=True):
 if e:o=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 F=np.empty((len(o.data.loop_triangles),3),'i');o.data.loop_triangles.foreach_get("vertices",F.ravel())
 return F

report={}
rb=items[7];x=xyz(rb);x0=x.copy();fc=faces(rb)
r=s.objects['RIG_FEMEND']
def tree(o):return BVHTree.FromPolygons(xyz(o).tolist(),faces(o).tolist(),all_triangles=True)

extra={}
r=s.objects['RIG_FEMEND'];body=r.pose.bones['V36-Rigid-Chest']
F=[faces(o).tolist() for o in items]
result={}
for t in [1]+list(range(s.frame_start,s.frame_end+1)):
 s.frame_set(t)
 A=[xyz(o) for o in items]
 C=[BVHTree.FromPolygons(a.tolist(),f,all_triangles=True) for a,f in zip(A,F)]
 P=np.array(r.matrix_world@body.matrix)
 mounts=np.vstack(A[8:11]);local=(mounts-1000*P[:3,3])@np.linalg.inv(P[:3,:3]).T
 if t==1:ref=local
 err=float(np.linalg.norm(local-ref,axis=1).max())
 pairs={f'{i}-{j}':len(C[i].overlap(C[j])) for i in [5,6,7] for j in [0,1,3,4,5,6,7,8] if i!=j and (j<5 or i<j)}
 pairs.update({f'{i}-{j}':len(C[i].overlap(C[j])) for i,j in [(8,0),(8,1),(9,10),(8,10),(4,0),(4,1)]})
 result[t]=dict(error=err,pairs=pairs)
 if t%40==0:print(t,err,pairs,flush=True)
(p/'integrated.json').write_text(json.dumps(dict(names=[q.name for q in items],data=result,ribbon=extra,report=report),ensure_ascii=False,indent=1),'utf8')

