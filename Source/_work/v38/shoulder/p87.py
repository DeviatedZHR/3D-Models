import bpy,math,json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'../../v37/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
R=s.objects['RIG_FEMEND'];out={}
def get(o):
 a=o.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.array(a.matrix_world)
 v=a.data.vertices;P=np.empty((len(v),3),'f');v.foreach_get('co',P.ravel());return (P@M[:3,:3].T+M[:3,3])*1000.
s.frame_set(1)
obs=[o for o in s.objects if o.name.startswith(('35 · 肩缝','31 · ','视频补件'))and not o.hide_render]
A={o.name:get(o)for o in obs}
edges={o.name:np.array([e.vertices[:]for e in o.data.edges])for o in obs}
def measure(P,E):
 return np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)

N=['35 · 肩缝 · 肩袖与开襟内侧衔接','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 钴蓝开襟与后腰','31 · 肩部翻领与兜帽','视频补件 · 白色三角肩章','31 · 肩袖吊扣.R']
O=s.objects

import runpy
B=runpy.run_path(str(p/'apply.py'))
print('START',B['apply'](s),flush=True)
links=json.loads((p/'seams.json').read_text('utf8'))
def lengths(X,k):
 i,j=edges[k].T;return np.linalg.norm(X[i]-X[j],axis=1)
def tree(k):
 F=[t.vertices[:]for t in O[k].evaluated_get(bpy.context.evaluated_depsgraph_get()).data.loop_triangles]
 return BVHTree.FromPolygons(get(O[k]).tolist(),F,all_triangles=True)
out={}
for f in [87]:
 s.frame_set(f);u={};D={n:get(O[n])for n in N};p0=D[N[0]]
 S=[np.linalg.norm(p0[i]-D[n][k])for i,n,k,d in links if n in D and d<.05]
 for k in N:
  a=lengths(A[k],k);l=lengths(D[k],k);q=l[a>.5]/a[a>.5]
  u[k]=[round(float(c),3)for c in [np.min(q),np.percentile(q,99),np.max(q),np.sum(q>=2)]]
 u['seam']=float(lengths(p0,N[0])[289]);u['gap']=float(max(S))
 T=[tree(k)for k in N];skin=tree('肩颈 · 挂领内侧')
 for t,k in zip(T,N):
  pairs=skin.overlap(t)
  if not len(pairs): continue
  ix=sorted(set(i for l,r in pairs for i in O[k].data.loop_triangles[r].vertices))
  ids=A[k][ix];print(k,len(ix),ids.min(0).round(1),ids.max(0).round(1),ids[::max(1,len(ix)//10)].round(1).tolist())
 u['skin']=[len(skin.overlap(t))for t in T]
 u['patch']=[len(T[5].overlap(t))for t in T[:5]]
 u['inside']=[len(T[i].overlap(T[j]))for i,j in [(0,4),(0,3),(1,4),(2,4),(1,3),(2,3)]]
 if f==85:
  for n in N[:5]:
   a=lengths(A[n],n);l=lengths(D[n],n);rate=l/np.maximum(a,.5);hi=np.argsort(rate)[-5:];print(n, np.round((A[n][edges[n][hi]].mean(axis=1)).astype(float),1).tolist(), np.round(rate[hi],2))
 print(f,round(u['seam'],4),round(u['gap'],4),u[N[0]],u[N[1]],u['skin'],u['patch'],u['inside'],flush=True)
 out[f]=u
(p/'one.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
