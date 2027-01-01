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

C=['IK-Wrist.L','POLE-UpperArm.L'];U=R.pose.bones
basis={n:U[n].rotation_quaternion.to_matrix()@U[n].matrix.to_3x3().normalized().transposed() for n in C}
for f in [822,823,825,848]:
 s.frame_set(f)
 ctrl={n:U[n].location.copy()for n in C}
 from mathutils import Vector
 print('BASE',f,[list(np.round(tuple(U[n].head),3)) for n in C],flush=True)
 for x,y,xp,yp in [(0,0,0,0),(75,0,75,0),(75,0,140,0),(120,0,120,0),(75,-80,75,0),(75,80,75,0),(75,0,75,-120),(75,0,75,120),(0,-80,0,0),(-50,0,-50,0),(120,-80,120,-120),(120,-80,120,120),(0,0,180,0),(0,0,0,-180),(0,0,0,180)]:
  for n,h,j in zip(C,[x,xp],[y,yp]):U[n].location=ctrl[n]+basis[n]@Vector((h*.001,j*.001,0))
  bpy.context.view_layer.update()
  D={n:get(O[n])for n in N};T=[tree(k)for k in N]
  pchi=len(T[5].overlap(T[3]));armchi=len(T[1].overlap(T[3]));self0=sum(i<j and not set(tris[N[1]][i]).intersection(tris[N[1]][j])for i,j in T[1].overlap(T[1]))
  print(f,x,y,xp,yp,'patch/arm/self',pchi,armchi,self0,'elbow',np.round(np.array(U['DEF-Forearm_1.L'].head)*1000,1),flush=True)
