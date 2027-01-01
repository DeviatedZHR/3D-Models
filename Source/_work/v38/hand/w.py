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
h.modifiers[-1].show_viewport=False;s.frame_set(1)
X=local(pos(h));print("key",[(q.name,q.value)for q in h.data.shape_keys.key_blocks]);print("mod",h.modifiers[-1].render_levels,h.modifiers[-1].levels)
print('xyz',X.min(0),X.max(0),[g.name for g in h.vertex_groups])
for i in range(-7,7):
 ids=np.where((X[:,1]>=i*5)&(X[:,1]<(i+1)*5))[0]
 if ids.size:print('ring',i*5,len(ids),X[ids].min(0).round(1),X[ids].max(0).round(1),[(h.vertex_groups[g.group].name,round(g.weight,2))for g in h.data.vertices[ids[0]].groups])
for i in [1,25,55,85,109,123,137,149,161,169,191]:
 s.frame_set(i);line=[]
 for side in 'LR':
  b=B['DEF-Wrist.'+side]
  localm=R.convert_space(pose_bone=b,matrix=b.matrix,from_space='POSE',to_space='LOCAL')
  line.append(np.round(np.degrees(tuple(localm.to_euler())),2).tolist())
 print(i,line)
