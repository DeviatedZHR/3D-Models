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
s=load(v/'release.blend');at(941)
for pref in ('31 · 挂颈内裙','31 · 侧裙','双腿','35 · 安全','31 · 钴蓝','31 · 下摆'):
 o=sel(pref);A=P(o);e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());F=np.array([t.vertices[:] for t in e.data.loop_triangles])
 T=BVHTree.FromPolygons(A.tolist(),F.tolist(),all_triangles=True)
 q=0;edges=[]
 for y in range(230,451,3):
  for z in range(467,503,2):
   loc,n,idx,dist=T.ray_cast(Vector((450,y,z)),Vector((-1,0,0)))
   if loc and loc.x>0:
    q+=1;edges.append([round(loc.x),y,z,idx,round(n.x,2)])
 print(pref,q,max([q[0]for q in edges],default=0))
 if pref=='31 · 下摆':
  print('SAMPLES',[q for q in edges if q[2]==479][::4])
  at(1);rest=P(o);at(941)
  print('EDGE',A[:128:6].round());print('mats',list(o.data.materials));print('tris',F[:5]);
  for k in set([q[3]for q in edges if q[2]==479 and 360<q[1]<395][:4]):
   print(k,F[k],A[F[k]].round(),rest[F[k]].round())
  V=F[(A[F,2]<505).any(axis=1)];N=A[V];ids=np.where((np.ptp(N[:,:,2],axis=1)>35)&(N[:,:,0].mean(1)>0))[0];print('bad',len(ids))
  for i in ids[:2]:print('zbad',N[i].round(),rest[V[i]].round())
