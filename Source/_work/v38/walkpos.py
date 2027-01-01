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
s=load(v/(args[0]+'.blend'));B=s.objects['RIG_FEMEND'].pose.bones
names=['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 钴蓝','31 · 侧裙','31 · 挂颈内裙','31 · 下摆','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','31 · 皮鞋.L · 鞋底','31 · 皮鞋.R · 鞋底','肩颈 · 挂领','31 · 连肩长袖.L']
ob=[sel(n)for n in names];dg=bpy.context.evaluated_depsgraph_get()
F=[np.array([l.vertices[:] for l in o.evaluated_get(dg).data.loop_triangles]) for o in ob]
for t in [783,785,799,812,882,906]:
 at(t);X=[P(o)for o in ob]
 print("thigh",t, [round(B["Thigh."+q].matrix[1][1],4)for q in "LR"]);trees=[BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True)for x,f in zip(X,F)]
 for i,j in [(0,6),(10,6),(8,6),(4,6),(0,4),(0,5),(1,6),(10,4),(8,4)]:
  pairs=trees[i].overlap(trees[j])
  if pairs:
   a,b=np.array(pairs).T;ix=np.unique(F[j][b]);u=X[j][ix]
   print('HIT',t,i,j,len(a),u.min(0).round(),u.max(0).round(),flush=True)
   if i==0 or i==1:
    at(1);U=P(ob[j])[ix];print(U.min(0).round(),U.max(0).round(),U[::10].round());at(t)
 if t==941:
  for i in [0,1,6,4,10,8]:
   x,y,z=X[i].T;print(i,z.min().round(),z.max().round(),X[i][np.argmin(z)].round(),[np.percentile(z[abs(x-h)<12],5).round() if (abs(x-h)<12).any() else -1 for h in [0,40,80,120,160]])
