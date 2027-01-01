"""Closest hand vertices to fully evaluated leg and safety layer. Coordinates mm, no smoothing."""
from pathlib import Path
import numpy as np,bpy,json,sys
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str((p/a[0]).resolve()),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
zs=np.load(p/'zone_ref.npy')
d=bpy.context.evaluated_depsgraph_get();L=[next(o for o in s.objects if o.name.startswith(n))for n in ['手掌与前臂.L','手掌与前臂.R','双腿 ·','35 · 安全']]
def mesh(o):
 e=o.evaluated_get(d);assert np.abs(np.array(e.matrix_world)-np.eye(4)).max()<1.e-5
 m=e.data
 V=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',V.ravel())
 return V*1000
def ft(o):
 t=o.evaluated_get(d).data.loop_triangles;F=np.empty((len(t),3),'i');t.foreach_get('vertices',F.ravel());return F.tolist()
s.frame_set(1000);FL=[ft(o)for o in L];result={}
frames=[*range(1079,1089),895,896,916,917,919,922,927,930,1068,1069,1070,1147,1198,1224]
for f in frames:
 s.frame_set(f);V=[mesh(o)for o in L];TV=[BVHTree.FromPolygons(x.tolist(),y,all_triangles=True)for x,y in zip(V,FL)]
 sub={}
 for i,h in enumerate('LR'):
  for j,b in enumerate(['leg','safe'],2):
   c=TV[i].overlap(TV[j]);z=zs[i];key=h+b
   # Use a coarse pass to find a safe upper bound on the minimum distance.
   R=V[i];x=R[::48].tolist()
   upper=min(TV[j].find_nearest(t)[3]for t in x)+.1
   A=np.where(np.all((R>=V[j].min(0)-upper)&(R<=V[j].max(0)+upper),axis=1))[0]
   best=upper;k=-1
   for v,q in zip(A,R[A].tolist()):
    dist=TV[j].find_nearest(q,best)[3]
    if dist is not None and dist<best:k=v;best=dist
   assert k>=0
   sub[key]=[len(c),round(float(best),4),int(k),int(z[k])]
 print(f,sub['Rleg'][:2],sub['Rsafe'][:2],flush=True)
 result[f]=sub
(p/('witness_'+a[1]+'.json')).write_text(json.dumps(result,indent=1),'utf8')
