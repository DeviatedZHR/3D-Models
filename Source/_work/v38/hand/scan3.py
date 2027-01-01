import bpy,sys,numpy as np,runpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Euler,Vector
from math import radians as d
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parents[1]/'v37/master.blend'),use_scripts=False,load_ui=False)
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
action=runpy.run_path(str(v.parent/'move.py'));action['init'](s);action['apply'](s);s.frame_set(1)
act=runpy.run_path(str(v/'apply.py'));act['apply'](s);act['key_fist'](s,149);act['key_fist'](s,757)
print(runpy.run_path(str(v/'inner.py'))['apply'](s),flush=True)
oi=[O['31 · 白色内袖.'+a]for a in 'LR'];oh=[O['手掌与前臂.'+a] for a in 'LR']
cx=[pos(o) for o in oi];T={o:faces(o)for o in oi+oh}
def tree(o):
 return BVHTree.FromPolygons(pos(o).tolist(),T[o],all_triangles=True)
def analyze(f):
 s.frame_set(f)
 for side,(o,h) in enumerate(zip(oi,oh)):
  us=tree(o);V=tree(h)
  pairs=us.overlap(V);ix=np.unique([T[o][i]for i,j in pairs]).astype(int)
  q=B['DEF-Wrist.'+'LR'[side]]
  a=np.degrees(tuple(R.convert_space(pose_bone=q,matrix=q.matrix,from_space='POSE',to_space='LOCAL').to_euler('XYZ')))
  rot=np.degrees(B['Forearm.'+'LR'[side]].vector.angle(B['Wrist.'+'LR'[side]].vector))
  if ix.size:
   P=cx[side][ix];x,y,z=P.T
   k=.67555*(abs(x)-267.72)-.0347*(y-30.29)-.73658*(z-1147.43)
   print(f,side,len(pairs),len(ix),P.min(0).round(),P.max(0).round(),np.round([k.min(),k.max()]),a.round(),round(rot),flush=True)
  elif f in [1,25,137,149,835,941] and side==0:print(f,0,'ok',a.round(),round(rot),flush=True)
for f in [1,25,85,137,149,161,169,191,835,941]+list(range(818,856))+list(range(918,970))+list(range(701,818))+list(range(856,918))+list(range(970,981)):
 analyze(f)

