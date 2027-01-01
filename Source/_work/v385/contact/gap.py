import bpy,numpy as np,math,json,sys,time,runpy
from pathlib import Path
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(Path(args[0]).resolve() if args else path.parents[1]/'v39/base.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
r=s.objects['RIG_FEMEND'];B=r.pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
 e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]

from mathutils.bvhtree import BVHTree
G=g
H=[sel(n)for n in ['手掌与前臂.L','手掌与前臂.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R']]
s.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
F=[np.asarray([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in G]
rest=[P(o)for o in H]
for f in list(map(int,args[1:]))if args else [931,935,938,941,950,954,958]:
 s.frame_set(f)
 G0=[P(o)for o in G];T=[BVHTree.FromPolygons(x.tolist(),q.tolist(),all_triangles=True)for x,q in zip(G0,F)]
 print('frame',f)
 for o,x in zip(H,rest):
  side=o.name[-1]
  cur=P(o)
  if len(cur)>300:
   ix=np.where(abs(x[:,0])>415)[0]
  else:ix=np.arange(len(cur))
  sub=ix[np.argsort(cur[ix,2])[:200]]
  d=np.array([min((tc.ray_cast(v,(0,0,-1))[3] or 999 for tc in T))for v in cur[sub]])
  i=sub[np.argmin(d)]
  E=np.array(B['IK-Wrist.'+side].head)*1000
  print(o.name, E.round(1), 'min_z',cur[ix,2].min().round(2),'down',d.min().round(2),cur[i].round(2))
