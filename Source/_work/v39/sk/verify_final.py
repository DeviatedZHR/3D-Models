import bpy, numpy as np, math, json, runpy, sys, os
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'base.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;s.frame_set(1)
B=s.objects['RIG_FEMEND'].pose.bones
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(ev.data.vertices),3),'f')
 ev.data.vertices.foreach_get('co',X.ravel());M=np.array(ev.matrix_world);return 1000*(X@M[:3,:3].T+M[:3,3])

from mathutils.bvhtree import BVHTree
env=runpy.run_path(str(v.parent/'wind.py'))['config']()
env['cached']=True
N=['31 · 挂颈内裙','31 · 侧裙','31 · 钴蓝','31 · 下摆','双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','手掌与前臂.L','手掌与前臂.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R']
O=[sel(n)for n in N];F=range(701,1161)
times=[1,85,385,701,780,802,895,964,1091,1115,1120,791,797,800,810,855,888,922,940,959,960,961,966,980,1004,1016,1019,1028,1042,1044,1065,1071,1074,1079,1083,1089,1096,1105,1114,1118,1121,1125,1135,1160]
A={}
for t in times:
 s.frame_set(t);A[t]=[P(o) for o in O[:4]]
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
O=[sel(n)for n in N];print('MASTER',s.name,[len(o.data.shape_keys.key_blocks)for o in O[:4]],flush=True)
s.frame_set(701)
db=bpy.context.evaluated_depsgraph_get()
poly=[[tuple(f.vertices) for f in o.evaluated_get(db).data.loop_triangles]for o in O]
R={};dg={};ct=[]
for t in [1,85,385]+list(F):
 s.frame_set(t);X=[P(o)for o in O]
 if t in times:
  err=[]
  for i,x in enumerate(X[:4]):
   dx=x-A[t][i];j=int(np.linalg.norm(dx,axis=1).argmax());err.append([np.linalg.norm(dx[j]),j,(dx[j]).round(5).tolist()])
  R[t]=err
 T=[BVHTree.FromPolygons(x.tolist(),f,all_triangles=True)for x,f in zip(X,poly)]
 hits={str(i)+'-'+str(j):len(r)for i in range(4)for j in range(4,len(T)) if (r:=T[i].overlap(T[j]))}
 if t<701 and hits:dg[t]=hits
 if hits and t>=701:ct.append([t,hits])
 if t%60==0:print(t,hits,flush=True)
print('CHECK',len(ct),ct[:10],flush=True)
(v/'verify_final.json').write_text(json.dumps(dict(object_names=N,frames=[701,1160],sample_deltas_mm=R,fields=['distance_mm','vertex_id','delta_mm'],contacts=ct,prior=dg),ensure_ascii=False,default=float,indent=1),'utf8')

