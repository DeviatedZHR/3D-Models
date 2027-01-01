import bpy,sys,runpy,json
from pathlib import Path
from mathutils import Vector, Matrix,Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'master.blend' if sys.argv[-1]=='master' else Path(sys.argv[-1]).resolve()),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda o:o.name)
bpy.context.window.scene=s
s.frame_set(701)
r=s.objects['RIG_FEMEND']
dg=bpy.context.evaluated_depsgraph_get()
B=r.pose.bones
def P(o):
 e=o.evaluated_get(dg);m=e.data
 x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x)
 W=np.array(e.matrix_world);return 1000*(x.reshape(-1,3)@W[:3,:3].T+W[:3,3])
wing=[o for o in s.objects if o.type=='MESH' and o.parent_bone.startswith('V36-Wing')]

obs=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('31 · 连肩','31 · 钴蓝','31 · 阔口','31 · 侧裙','31 · 挂颈','31 · 下摆','31 · 袖箍','双腿','手掌','38 · 座垫'))]
v0={o:np.array([t.vertices[:] for t in o.evaluated_get(dg).data.loop_triangles],dtype='i') for o in wing+obs}

# Static topology lists usable after evaluation because all hosts and the
# armature use stable modifier count. Track occupied contact beyond anchors.
for o in v0:v0[o]=v0[o].tolist()
diag=json.loads((p/'wing_diagnostics.json').read_text())
T1={};T2={};tip={};Q={};M={};bones=[B[n]for n in diag['summary']['root_bones']]
for j,bone in enumerate(bones):
 o=next(o for o in wing if o.name.startswith('光羽')and o.parent_bone==bone.name)
 x=P(o);R=np.array(r.matrix_world@bone.matrix);u=(x-1000*R[:3,3])@R[:3,:3];i=np.linalg.norm(u,axis=1).argmax()
 tip[j]=o,int(i),u[i]
for o in wing:
 d=np.linalg.norm(P(o)-1000*np.array(B[o.parent_bone].head),axis=1)
 M[o]=(d[np.array(v0[o])].max(axis=1))
frames=[int(x)for x in sys.argv[-2].split(',')] if sys.argv[-2]!='all' else range(701,1161)
for f in frames:
 s.frame_set(f)
 A={o:P(o) for o in v0};tri={};boxes={o:np.r_[a.min(axis=0),a.max(axis=0)] for o,a in A.items()}
 def tree(o):
  if o not in tri:tri[o]=BVHTree.FromPolygons(A[o].tolist(),v0[o],all_triangles=True)
  return tri[o]
 pairs={};outer={}
 for i,o in enumerate(wing):
  X=boxes[o];mm=M[o]
  for k in obs+wing[:i]:
   if k.parent_bone==o.parent_bone:continue
   Y=boxes[k]
   if (X[:3]>Y[3:]).any() or (Y[:3]>X[3:]).any():continue
   ov=tree(o).overlap(tree(k))
   if not ov:continue
   D=mm[np.array(ov)[:,0]];key=o.name+'/'+k.name
   pairs[key]=(len(ov),round(float(D.max()),3))
   if D.max()>52:outer[key]=(int(np.count_nonzero(D>52)),round(float(D.max()),3))
 T1[f]=pairs
 if outer:T2[f]=outer;print('HIT',f,outer,flush=True)
 err=[]
 for j,bone in enumerate(bones):
  o,ix,base=tip[j]
  L=np.array(r.matrix_world@bone.matrix@bone.matrix_basis.inverted())
  X=A[o][ix]-(L[:3,:3]@base+L[:3,3]*1000)
  err.append(float(np.linalg.norm(X-diag['tip_relative_mm'][f-701][j])))
 Q[f]=err
 if f%20==0:print(f,np.max(err),len(T2),flush=True)
summary={'tested_frames':len(Q),'frames_with_hits_outside_mount_52_mm':len(T2),'max_tip_cache_error_mm':np.max(list(Q.values())),'objects':[o.name for o in obs]}
print(summary,flush=True)
(p/'wing_bvh.json').write_text(json.dumps(dict(summary=summary,outside=T2,raw=T1,cache_err=Q),ensure_ascii=False),'utf8')
