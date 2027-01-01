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
print(runpy.run_path(str(v/'inner.py'))['apply'](s),flush=True)
s.frame_set(1)
basis={n:B[n].rotation_quaternion.to_matrix()@B[n].matrix.to_3x3().normalized().transposed()for n in ['IK-Wrist.L','IK-Wrist.R','POLE-UpperArm.L','POLE-UpperArm.R']}
for f in (852,859,863,869):
 s.frame_set(f)
 print(f,*[list(np.rint(np.array(B[j+'.L'].head)*1000).astype(int).tolist())for j in ['UpperArm','Forearm','Wrist','IK-Wrist','POLE-UpperArm']])
for D in [(0,0,0),(.1,0,0),(-.1,0,0),(0,.10,0),(0,-.1,0),(0,.25,0),(0,-.25,0),(0,.42,0),(.14,.25,0),(.28,.42,0)]:
 spans=[];cross=0;last=None
 for f in list(range(852,864))+list(range(868,875)):
  s.frame_set(f);k=(f-852)/11 if f<=863 else (875-f)/8
  k=min(1,max(0,k))
  n='POLE-UpperArm.L';B[n].location+=basis[n]@Vector(D)*k
  bpy.context.view_layer.update()
  M=B['DEF-Forearm_2.L'].matrix.to_quaternion()
  if last is not None:spans.append(np.degrees(last.rotation_difference(M).angle))
  last=M;cross+=len(tree(oi[0]).overlap(tree(oh[0])))
 print('trial',D,round(max(spans),2),cross,np.round(spans).astype('i').tolist(),flush=True)
