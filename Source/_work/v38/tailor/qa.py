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

def assess():
 ans={}
 for t in [1,43,55,70,85,109,123,191,273,291,309,317,325,334,345,369,385]:
  s.frame_set(t);dg=bpy.context.evaluated_depsgraph_get()
  trees=[BVHTree.FromPolygons(xyz(o).tolist(),faces(o).tolist(),all_triangles=True)for o in items]
  ans[t]={}
  for i in (2,4,5,6,7,8,9,10):
   for j in range(len(items)):
    if j==i or (i>j and j not in [0,1,3]):continue
    ans[t][f'{i}-{j}']=len(trees[i].overlap(trees[j]))
 s.frame_set(1)
 return ans
a=assess()
report=runpy.run_path(str(p/'apply.py'))['apply'](s);print(report,flush=True)
b=assess()
print([o.name for o in items])
for key in b[1]:
 old=[q[key]for q in a.values()];new=[q[key]for q in b.values()]
 if old!=new or max(new):print(key,old[0],new[0],max(old),max(new),sum(old),sum(new),[i for i in b if b[i][key]>a[i][key]])
(p/'fit.json').write_text(json.dumps(dict(labels=[o.name for o in items],report=report,old=a,new=b),ensure_ascii=False,indent=1),encoding='utf8')

