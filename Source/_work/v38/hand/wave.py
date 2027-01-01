import bpy,sys,numpy as np,runpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Euler,Vector
from math import radians as d
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'test.blend'),use_scripts=False,load_ui=False)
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
from mathutils import Matrix
for f in (1,25,835,941):
 s.frame_set(f)
 for side in ('.L','.R'):
  b=B['IK-Wrist'+side];a=B['DEF-Wrist'+side];ik=b.matrix.to_3x3().normalized()
  print('F',f,side,'IK',np.array(ik).round(3).tolist(),'DEF',np.array(a.matrix.to_3x3().normalized()).round(3).tolist())
  print('relative',np.array(ik.transposed()@a.matrix.to_3x3().normalized()).round(3).tolist())
  for j in ['Thumb3','Index3','Middle3','Pinky3']:
   print(j,np.array((ik.transposed()@(B['DEF-Finger_'+j+side].tail-b.head))*1000).round(1))

