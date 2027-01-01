import bpy,math,json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'../draft2.blend'),load_ui=False,use_scripts=False)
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
print(runpy.run_path(str(p/'wave.py'))['apply'](s))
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

arm=O[N[1]];seam=O[N[0]]
for i in [152,153,156,158,159]:
 print('weight',i,[(arm.vertex_groups[g.group].name,g.weight)for g in arm.data.vertices[i].groups])
 print('links',i,[(k,j,d)for k,n,j,d in links if n==N[1] and i==j])
 print('duplicate',i,np.where(np.linalg.norm(A[N[1]]-A[N[1]][i],axis=1)<0.1))
