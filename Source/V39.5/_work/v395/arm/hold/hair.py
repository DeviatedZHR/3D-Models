from pathlib import Path
import bpy, json, numpy as np
from mathutils.bvhtree import BVHTree
def check(s,p):
 result={}
 D=bpy.context.evaluated_depsgraph_get()
 sel=lambda n:next(o for o in s.objects if o.name.startswith(n))
 H=sel('银发 · 11 主体')
 names=['31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','31 · 肩部翻领']
 frame_data=json.loads((p/'wavefull.json').read_text('utf8'))['D'];narrow=[int(k)for k,d in frame_data.items()if d['cuts'].get('hair_upper')]
 for f in narrow:
  s.frame_set(f)
  hair=BVHTree.FromObject(H,D);A=H.evaluated_get(D).matrix_world.inverted()
  unit=np.mean(np.linalg.norm(np.linalg.inv(np.array(A)[:3,:3]),axis=0))*1000
  found=[]
  for name in names:
   o=sel(name);e=o.evaluated_get(D);M=np.array(A@e.matrix_world)
   P=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',P.ravel());P=P@M[:3,:3].T+M[:3,3]
   tri=e.data.loop_triangles;F=np.empty((len(tri),3),'i');tri.foreach_get('vertices',F.ravel())
   tr=BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
   cuts=hair.overlap(tr)
   if len(cuts):
    ix=np.unique(F[np.array(cuts)[:,1]]);depth=[]
    for a in ix:
     near,n,j,d=hair.find_nearest(P[a].tolist())
     depth.append(-float((P[a]-np.asarray(near))@np.asarray(n))*unit)
    found.append(dict(mesh=name,cut_pairs=len(cuts),peak_projected_mm=round(max([0.]+depth),4),vertices=ix.tolist()))
  print(name,f,[(d['mesh'],d['cut_pairs'],d['peak_projected_mm'])for d in found],flush=True)
  result[f]=found
 (p/'hair_depth.json').write_text(json.dumps(result,ensure_ascii=False,indent=1,default=float),'utf8')
