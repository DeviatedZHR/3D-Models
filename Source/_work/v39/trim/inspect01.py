import bpy,sys,numpy as np,runpy,json,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Vector
from math import sin,cos,radians as d
v=Path(__file__).resolve().parent
def load():
 bpy.ops.wm.open_mainfile(filepath=str(v.parents[1]/'v38/master.blend'),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1);return s
def pos(o,ev=True):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if ev else o;mesh=e.data
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 W=np.array(e.matrix_world)
 return (pp@W[:3,:3].T+W[:3,3])*1000
def faces(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [f.vertices[:]for f in e.data.loop_triangles]
names=['31 · 肩部翻领与兜帽','31 · 钴蓝开襟与后腰','31 · 挂颈内裙与裙摆','31 · 右叶 · 双折领巾','31 · 左叶 · 双折领巾','31 · 蓝缎飘带','31 · 银星胸针与穿环','31 · 白色内袖.L','31 · 阔口袖筒.L','31 · 连肩长袖.L','31 · 袖箍与星扣.L','手掌与前臂.L']
def tree(o):return BVHTree.FromPolygons(pos(o).tolist(),faces(o),all_triangles=True)
def normal(a):return a/max(np.linalg.norm(a),1.e-9)

s=load();B=s.objects['RIG_FEMEND'];R=B.pose.bones
obs=[s.objects[n] for n in names];np.set_printoptions(precision=2,suppress=True)
for i,o in enumerate(obs):
 if i<3:continue
 X=pos(o);x=pos(o,False)
 print(i,o.name,len(X),len(x),X.min(0),X.max(0),[(m.name,m.type)for m in o.modifiers], 'sh', o.data.shape_keys is not None)
 print(sorted(set(o.vertex_groups[g.group].name for t in o.data.vertices for g in t.groups if g.weight>.001)))
 print('rest',x.min(0),x.max(0))
for n in ['DEF-Forearm_2.L','DEF-Wrist.L','V36-Rigid-Chest']:
 o=R[n];print(n,np.array(B.matrix_world@o.head)*1000,np.array(B.matrix_world@o.tail)*1000)
for i in (3,4,5,7,8,9,10):
 o=obs[i];X=pos(o);z=X[:,2]
 bins=np.linspace(z.min(),z.max(),10)
 for a,b in zip(bins,bins[1:]):
  d=X[(z>=a)&(z<=b)]
  if len(d):print(i,len(d),d.min(0),d.max(0))
for f in (1,137,149,732,959,960):
 s.frame_set(f)
 for i,j in ((7,9),(5,1)):
  t=tree(obs[i]);w=tree(obs[j]);hits=t.overlap(w)
  if hits:
   x=pos(obs[i]);idx=np.unique(np.array(faces(obs[i]))[[u[0]for u in hits]])
   print('hit',f,i,j,len(hits),idx, x[idx].min(0), x[idx].max(0),pos(obs[i],False)[idx].min(0),pos(obs[i],False)[idx].max(0))

