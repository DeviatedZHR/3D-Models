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
oi=[O['31 · 白色内袖.'+a]for a in 'LR'];oh=[O['手掌与前臂.'+a] for a in 'LR']
cx=[pos(o) for o in oi];T={o:faces(o)for o in oi+oh}
def tree(o):
 return BVHTree.FromPolygons(pos(o).tolist(),T[o],all_triangles=True)
tool=runpy.run_path(str(v/'inner.py'))
opts={};params={}
for a in [.38,.48,.60,.75,.90,1.]:
 for b in [.0,.12,.35,.5]:
  opts[a,b]=[]
  for side,o in zip('LR',oi):
   u=o.copy();u.modifiers[0].use_deform_preserve_volume=True;u.data=o.data.copy();s.collection.objects.link(u)
   opts[a,b].append(u);params[u]=(side,a,b)
bpy.context.view_layer.update()
print('rebind',len(tool['adjust'](list(params),params)),flush=True)
E={k:[] for k in opts}
for f in [835,941,825,1,137,149,191,25,85,830,822,844,937,930,928,927,961,819,823]:
 s.frame_set(f)
 for i in range(2):
  hand=tree(oh[i])
  for k,c in opts.items():
   tissue=BVHTree.FromPolygons(pos(c[i]).tolist(),T[oi[i]],all_triangles=True)
   E[k].append(len(hand.overlap(tissue)))
 print(f,sorted([(sum(t),k)for k,t in E.items()])[:5],flush=True)
print('all',sorted([(sum(t),k,t)for k,t in E.items()])[:1])
