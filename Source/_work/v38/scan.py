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
at(1)
A=[B['IK-Wrist.'+s]for s in 'LR'];T=[b.rotation_quaternion.to_matrix()@b.matrix.to_3x3().normalized().transposed()for b in A]
for t in [932,934,937,941,958,960]:
 at(t);u=-B['TORSO-Spine'].location[1]/.336;g=np.clip((u-.12)/.88,0,1);g=g*g*(3-2*g)
 trees={i:BVHTree.FromPolygons(P(ob[i]).tolist(),F[i].tolist(),all_triangles=True)for i in (4,5,6)}
 orig=[b.location.copy()for b in A]
 print('AT',t,round(u,3))
 for dx,dy,dz in [(-.012,-.043,.046),(-.024,-.064,.056),(-.036,-.077,.064),(0,-.068,.06),(.038,-.078,.071),(.044,-.075,.05),(0,-.047,.081),(.062,-.049,.075)]:
  for i,b in enumerate(A):b.location=orig[i]+T[i]@Vector(((1-i*2)*dx,dy,dz))*g
  bpy.context.view_layer.update();hits=[];mins=[]
  for i in [8,9,10,11]:
   X=P(ob[i]);a=BVHTree.FromPolygons(X.tolist(),F[i].tolist(),all_triangles=True)
   hits.append(sum(len(a.overlap(tr))for tr in trees.values()))
   if i>=10:mins.append(round(min(t.find_nearest(q)[3] for t in trees.values()for q in X[::8])))
  print((dx,dy,dz),hits,mins,flush=True)
