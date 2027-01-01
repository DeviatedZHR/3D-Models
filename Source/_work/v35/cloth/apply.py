import bpy,numpy as np,json
from pathlib import Path
D=Path(__file__).resolve().parent
def coords(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());W=np.array(ev.matrix_world)
 p=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',p.ravel())
 return (p@W[:3,:3].T+W[:3,3])*1000
def setq(o,P):
 o.data.vertices.foreach_set('co',np.ascontiguousarray(P,'f').ravel());o.data.update()
def norm(A):return A/np.linalg.norm(A,axis=-1,keepdims=True).clip(1e-9)
def apply(s):
 base=json.loads((D.parents[1]/'v34/final.json').read_text('utf8'))
 names=base['names'][2][:16]
 with np.load(D/'final.npz')as a:
  Y={s.objects[names[i]]:a[str(i)]for i in [3,4,5,6,7,8,9,10,11,12,13,15]}
 bpy.context.view_layer.update()
 X={o:coords(o) for o in Y};P={};N={};A={o:[] for o in Y}
 for o in Y:
  m=o.data;assert m.users==1 and m.shape_keys is None and len(o.users_scene)==1
  Q=np.empty_like(X[o],dtype='f');m.vertices.foreach_get('co',Q.ravel());P[o]=Q.astype(float)
  n=np.empty((len(m.loops),3),'f');m.corner_normals.foreach_get('vector',n.ravel());N[o]=n.astype(float)
 for k in range(3):
  for o in Y:setq(o,P[o]+np.eye(3)[k]*.005)
  bpy.context.view_layer.update()
  for o in Y:A[o].append((coords(o)-X[o])/5)
 report={}
 for o in Y:
  m=o.data;R=P[o]+np.linalg.solve(np.stack(A[o],axis=-1),(Y[o]-X[o])[:,:,None]).reshape(-1,3)*.001
  setq(o,R)
  idx=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',idx)
  J=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',J.ravel())
  def fn(Q):
   a,b,c=Q[J].transpose(1,0,2);return norm(np.cross(b-a,c-a))
  old=fn(P[o]);new=fn(R);align=(old*new).sum(1)
  assert np.min(align)>0,(o.name,align.min())
  # Source custom normals are transferred with a local rotation, preserving UV seams and intentional splits.
  before=np.zeros_like(R);after=np.zeros_like(R)
  for v in range(3):
   np.add.at(before,J[:,v],old);np.add.at(after,J[:,v],new)
  u=norm(before)[idx];w=norm(after)[idx];axis=np.cross(u,w)
  n=N[o];t=np.cross(axis,n)
  moved=norm(n+t+np.cross(axis,t)/(1+(u*w).sum(1)[:,None]).clip(.05))
  moved[np.linalg.norm((R-P[o])[idx],axis=1)<1e-8]=n[np.linalg.norm((R-P[o])[idx],axis=1)<1e-8]
  m.normals_split_custom_set(moved.tolist());m.update()
  o['V35裁片']='保留原 PMX 拓扑与 UV，沿裁片调整层次和折边间隙。'
  report[o.name]=dict(moved=int((np.linalg.norm(Y[o]-X[o],axis=1)>.01).sum()),peak_mm=float(np.linalg.norm(Y[o]-X[o],axis=1).max()),normal_cos_min=float(align.min()))
 bpy.context.view_layer.update()
 for o in Y:
  err=float(np.linalg.norm(coords(o)-Y[o],axis=1).max())
  assert err<.002,(o.name,err)
  report[o.name]['residual_mm']=err
 return report
