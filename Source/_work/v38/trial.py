import sys,bpy,json,math,hashlib,numpy as np,runpy,os
from mathutils import Vector,Matrix,Euler,Quaternion
from math import radians as d,sin,cos
from mathutils.bvhtree import BVHTree
from pathlib import Path
v=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
def load(path):
 bpy.ops.wm.open_mainfile(filepath=str(path),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;s.frame_set(1);return s
def at(i):
 s.frame_set(i);bpy.context.view_layer.update()
def P(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel())
 W=np.array(e.matrix_world);return 1000*(a@W[:3,:3].T+W[:3,3])
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def save(n,D):(v/(n+'.json')).write_text(json.dumps(D,ensure_ascii=False,indent=1,default=float),'utf8')
def mod(n):return runpy.run_path(str(v/(n+'.py')))
s=load(v.parent/'v37/master.blend')
O=s.objects;R=O['RIG_FEMEND'];B=R.pose.bones;at(1)
m=mod('move');m['init'](s);m['apply'](s);at(1)
if 'correct' in args:mod('skirt')['apply'](s)
if 'save' in args:
 bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(v/('test2.blend' if 'correct' in args else 'test.blend')),compress=True,relative_remap=False)
names=['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 钴蓝','31 · 侧裙','31 · 挂颈内裙','31 · 下摆','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','31 · 皮鞋.L · 鞋底','31 · 皮鞋.R · 鞋底','肩颈 · 挂领','31 · 连肩长袖.L']
ob=[sel(n)for n in names];dg=bpy.context.evaluated_depsgraph_get()
F=[np.array([l.vertices[:] for l in o.evaluated_get(dg).data.loop_triangles]) for o in ob]
for t in [1,776,782,790,796,818,825,835,863,924,927,930,933,937,941,958,964,980]:
 at(t);X=[P(o) for o in ob]
 trees=[BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)for x,f in zip(X,F)]
 out={}
 for i,j in [(i,j)for i in [0,1] for j in range(2,8)]+[(i,j)for i in [8,9,10,11] for j in [4,5,6]]+[(8,10),(9,11),(14,15)]:
  pairs=trees[i].overlap(trees[j])
  if pairs:out[f'{i}-{j}']=len(pairs)
 a=B['Thigh.L'];k=B['Knee.L']
 print(t,'bend',round(math.degrees(a.vector.angle(k.vector)),1),'hip',*(round(b*1000)for b in a.head),'soles',*(round(x[:,2].min(),1)for x in X[12:14]),'hem',X[6].min(0).round().astype(int),'wrist',X[10].mean(0).round().astype(int),out,flush=True)
