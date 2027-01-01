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
for n in N:
 o=O[n]
 print(n,[(m.type,m.show_viewport) for m in o.modifiers],o.data.shape_keys, len(A[n]),A[n].min(0).round(1),A[n].max(0).round(1))
def row(o,i):return {o.vertex_groups[g.group].name:round(g.weight,4)for g in o.data.vertices[i].groups if g.weight>1e-5}
for i in [148,153,*sorted(set(int(k) for a,b in edges[N[0]] if a in [148,153] or b in [148,153] for k in [a,b]))]:
 print(i,A[N[0]][i].round(3),row(O[N[0]],i))
qm=A[N[5]].mean(0)
for k in [N[1],N[5]]:
 ii=np.linalg.norm(A[k]-qm,axis=1).argsort()[:4]
 print(qm.round(2),k)
 for i in ii:print(i,A[k][i].round(2),row(O[k],i))
for f in [1,25,55,70,85,109]:
 s.frame_set(f)
 for n in ['DEF-Shoulder.L','DEF-UpperArm_1.L','V36-Rigid-UpperArm_1.L','DEF-UpperArm_2.L']:
  q=R.pose.bones[n];m=R.matrix_world@q.matrix@q.bone.matrix_local.inverted()@R.matrix_world.inverted()
  print(f,n,'segments',q.bone.bbone_segments,'head',np.array(R.matrix_world@q.head*1000).round(2),'tail',np.array(R.matrix_world@q.tail*1000).round(2),'scale',np.array(m.to_scale()).round(4),'patch',(np.array(m)[:3,:3]@qm+np.array(m)[:3,3]*1000).round(2))
 print('patch center',get(O[N[5]]).mean(0).round(3))
