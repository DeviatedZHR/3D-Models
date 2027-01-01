import bpy,math,json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'../master.blend'),load_ui=False,use_scripts=False)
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
assert s.name.startswith('01 · V38')
print('START',s.name,flush=True)
links=json.loads((p/'seams.json').read_text('utf8'))
def lengths(X,k):
 i,j=edges[k].T;return np.linalg.norm(X[i]-X[j],axis=1)
sk='肩颈 · 挂领内侧'
fn=lambda k: [t.vertices[:]for t in O[k].evaluated_get(bpy.context.evaluated_depsgraph_get()).data.loop_triangles]
tris={k:fn(k)for k in N+[sk]}
def tree(k):
 return BVHTree.FromPolygons(D[k].tolist(),tris[k],all_triangles=True)
out={}
slen={}
for k in N[1:3]:
 xx,yy,zz=A[k][edges[k]].mean(axis=1).T;e=.67555*(abs(xx)-267.72)-.0347*(yy-30.29)-.73658*(zz-1147.43)
 slen[k]=(abs(e)<70)&(lengths(A[k],k)>.5)
for f in [1,55,70,85,385]+list(range(701,981)):
 s.frame_set(f);u={};D={n:get(O[n])for n in N+[sk]};p0=D[N[0]]
 S=[np.linalg.norm(p0[i]-D[n][k])for i,n,k,d in links if n in D and d<.05]
 for k in N:
  a=lengths(A[k],k);l=lengths(D[k],k);q=l[a>.5]/a[a>.5]
  u[k]=[round(float(c),3)for c in [np.min(q),np.percentile(q,99),np.max(q),np.sum(q>=2)]]
  if k in slen:
   sel=slen[k];qq=l[sel]/a[sel];u['elbow'+k[-1]]=[float(np.min(qq)),float(np.max(qq)),float(np.percentile(qq,95))]
 u['seam']=float(lengths(p0,N[0])[289]);u['gap']=float(max(S))
 T=[tree(k)for k in N];skin=tree('肩颈 · 挂领内侧')
 u['patchOffset']=np.round(np.percentile([T[1].find_nearest(q)[3] for q in D[N[5]][::16]],[5,50,95,100]),3).tolist()
 u['rigid_mm_max']={}
 for k in N[5:]:
  u0=A[k].astype('d')-np.mean(A[k].astype('d'),axis=0)
  v0=D[k].astype('d')-np.mean(D[k].astype('d'),axis=0)
  l0,_,rt0=np.linalg.svd(u0.T@v0);l0[:,-1]*=np.linalg.det(l0@rt0)
  u['rigid_mm_max'][k]=float(np.linalg.norm(v0-u0@l0@rt0,axis=1).max())
 u['return_mm_max']=max(float(np.linalg.norm(A[k]-D[k],axis=1).max()) for k in N) if f in [1,385,701,980] else None
 u['edge_id']=289;u['edge_points']=edges[N[0]][289].tolist()
 u['edge_xyz_mm']=p0[edges[N[0]][289]].tolist()
 u['links_n']=len(S)
 u['skin']=[len(skin.overlap(t))for t in T]
 u['patch']=[len(T[5].overlap(t))for t in T[:5]]
 u['self']=[sum(i<j and not set(tris[k][i]).intersection(tris[k][j])for i,j in t.overlap(t)) for k,t in zip(N[:3],T[:3])]
 u['inside']=[len(T[i].overlap(T[j]))for i,j in [(0,4),(0,3),(1,4),(2,4),(1,3),(2,3)]]
 if f==85:
  for n in N[:5]:
   a=lengths(A[n],n);l=lengths(D[n],n);rate=l/np.maximum(a,.5);hi=np.argsort(rate)[-5:];print(n, np.round((A[n][edges[n][hi]].mean(axis=1)).astype(float),1).tolist(), np.round(rate[hi],2))
 print(f,round(u['seam'],4),round(u['gap'],4),u[N[0]],u[N[1]],u['skin'],u['patch'],u['inside'],flush=True)
 out[f]=u
(p/'master.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
