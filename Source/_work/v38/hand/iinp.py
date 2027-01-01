import bpy,sys,numpy as np,runpy,json
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Euler,Vector
from math import radians as d
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'draft.blend'),use_scripts=False,load_ui=False)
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
tool=runpy.run_path(str(v/'inner.py'));side='LR';pairs=[tool['mat'](R,k)[1]for k in side]
opt={}
for a in [0.,.13,.23,.32,.42,.55]:
 for b in [0.,.08,.16,.24,.32,.4,.50,.65,.80,.95]:
  opt[a,b]=[]
  for i in range(2):
   X=cx[i];w=tool['weights'](X,a,b)
   x=tool['inv'](X,w,pairs[i]);opt[a,b].append((np.c_[x,np.ones(len(x))],w))
E={k:[] for k in opt}
for f in [835,941,825,1,137,149,191,25,85,830,822,844,937,930,928,927,961,819,823]:
 s.frame_set(f)
 for i in range(2):
  hand=tree(oh[i]);M=tool['mat'](R,side[i])[1]
  for k,c in opt.items():
   P,w=c[i];X=np.einsum('ij,jkl,il->ik',w,M[:,:3,:],P)*1000.
   tissue=BVHTree.FromPolygons(X.tolist(),T[oi[i]],all_triangles=True)
   E[k].append(len(hand.overlap(tissue)))
 print(f,sorted([(sum(t),k)for k,t in E.items()])[:5],flush=True)
print('all',sorted([(sum(t),k,t)for k,t in E.items()])[:6])
