import bpy,sys,numpy as np,runpy,json,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Vector
from math import sin,cos,radians as d
v=Path(__file__).resolve().parent
def load():
 bpy.ops.wm.open_mainfile(filepath=str(v.parent/'base.blend'),load_ui=False,use_scripts=False)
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

s=load();O=[s.objects[n]for n in names];A=pos(O[5]);G=np.array(faces(O[5]))
for f in (1,959,1007,1010,1013,1016,1022,1031,1036,1044):
 s.frame_set(f)
 p=pos(O[5]);tr=tree(O[1]);h=tree(O[5]).overlap(tr)
 if not h:continue
 idx=np.unique(G[[i for i,j in h]])
 print(f,len(h),A[idx].min(0),A[idx].max(0),flush=True)
 for d in (0,4,8,12,16,20,28):
  q=p+np.array([0,-d,0])*np.clip((1220-A[:,2:])/(1220-1056),0,1)**1.7
  print(d,len(tr.overlap(BVHTree.FromPolygons(q.tolist(),G.tolist(),all_triangles=True))),end=' ')
 print()


