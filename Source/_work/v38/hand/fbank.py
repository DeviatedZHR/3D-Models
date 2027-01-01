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
for f in range(855,873):
 s.frame_set(f);a=B['DEF-Wrist.L'];u=B['Forearm.L'];w=B['DEF-Forearm_2.L']
 pa=pos(oh[0]);ps=pos(oi[0])
 print(f,np.round(np.degrees(tuple((u.matrix.inverted()@B['Wrist.L'].matrix).to_euler()))),np.round(np.degrees(tuple((w.matrix.inverted()@a.matrix).to_euler()))),np.round(np.array(w.matrix.to_3x3().col[0]),2),np.round(ps.mean(0)),np.round(pa.mean(0)),flush=True)
