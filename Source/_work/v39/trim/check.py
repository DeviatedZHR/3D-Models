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

for tag in ('test', 'base', 'master'):
 path= v/'test.blend' if tag=='test' else v.parent/'base.blend' if tag=='base' else v.parents[1]/'v38/master.blend'
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(732)
 O=[s.objects[n]for n in names]
 print(tag,'hit',len(tree(O[7]).overlap(tree(O[9]))),pos(O[7])[0],pos(O[9])[550],flush=True)
 for o in O[3:11]:
  if o.data.shape_keys:print(o.name,[k.value for k in o.data.shape_keys.key_blocks])

