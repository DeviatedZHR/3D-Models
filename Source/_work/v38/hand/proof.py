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
src=(v.parent/'move.py').read_text('utf-8-sig')
if '852<=t<=876' not in src:src=src.replace('target=pivot+R@(relative-pivot)','target=pivot+R@(relative-pivot)\n    if a==pole and 852<=t<=876:target.x-=.100*h*min(1.,max(0.,bow/21.))')
act={};exec(compile(src,'move.py','exec'),act);act['init'](s);act['apply'](s);s.frame_set(1)
print(runpy.run_path(str(v/'apply.py'))['apply'](s));print(runpy.run_path(str(v/'inner.py'))['apply'](s))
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
last=None;rots=[]
for f in range(852,877):
 analyze(f)
 now=[B['DEF-Forearm_2.'+side].matrix.to_quaternion().copy()for side in 'LR']
 if last:rots.append([np.degrees(a.rotation_difference(b).angle)for a,b in zip(last,now)])
 last=now
print('angles',np.array(rots).round(2).tolist(),np.max(rots,axis=0))

