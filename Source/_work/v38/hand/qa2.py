import bpy,sys,numpy as np,runpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Euler,Vector
from math import radians as d
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'draft2.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1)
O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones;h=O['手掌与前臂.L']
def pos(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=e.data
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 W=np.array(e.matrix_world)
 return (pp@W[:3,:3].T+W[:3,3])*1000
def faces(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [f.vertices[:]for f in e.data.loop_triangles]
def local(X):
 W=np.array((R.matrix_world@B['DEF-Wrist.L'].matrix).inverted())
 return X@W[:3,:3].T+W[:3,3]*1e3
oi=[O['31 · 白色内袖.'+a]for a in 'LR'];oh=[O['手掌与前臂.'+a] for a in 'LR']
cx=[pos(o) for o in oi];T={o:faces(o)for o in oi+oh}
def tree(o):
 return BVHTree.FromPolygons(pos(o).tolist(),T[o],all_triangles=True)
oo=[O['31 · 阔口袖筒.'+k]for k in 'LR'];ol=[O['31 · 连肩长袖.'+k]for k in 'LR']
for o in oo+ol:T[o]=faces(o)
frames=[1,25,85,137,149,161,169,712,745,757,789,818,825,830,835,840,844,849,862,887,926,930,936,941,955,962,977,980]
def calc():
 rep={}
 for f in frames:
  s.frame_set(f);result=[]
  for i in range(2):
   ts=tree(oi[i])
   result.append([len(ts.overlap(tree(o)))for o in [oh[i],oo[i],ol[i]]])
  rep[f]=result
  if f==161:src={o.name:pos(o)for o in oi}
  if f==169:print('thumb',max([np.max(np.linalg.norm(pos(o)-src[o.name],axis=1))for o in oi]))
 return rep
a=calc();s.frame_set(1);report=runpy.run_path(str(v/'inner.py'))['apply'](s);b=calc()
print('result',report)
for f in frames:print(f,a[f],b[f])
(v/'innercheck.json').write_text(json.dumps(dict(bind=report,draft=a,corrected=b),ensure_ascii=False,indent=1),'utf8')
