from pathlib import Path
import bpy,numpy as np,json
def apply(s):
 p=Path(__file__).resolve().parent
 v=np.load(p/'fit.npz')
 o=s.objects['肩颈 · 挂领内侧']
 assert o.data.users==1 and len(o.users_scene)==1
 P=np.empty((len(o.data.vertices),3),'f');o.data.shape_keys.key_blocks[0].data.foreach_get('co',P.ravel())
 k=o.shape_key_add(name='36 · 领口与胸前内搭贴合',from_mix=False)
 k.data.foreach_set('co',np.ascontiguousarray(P+v['skin']*.001,'f').ravel());k.value=1.;k.slider_min=0;k.slider_max=1
 o.data.shape_keys.update_tag();o.data.update()
 report=json.loads((p/'fit.json').read_text('utf8'))
 report['body_shape']=k.name
 def normalized(q):return q/np.linalg.norm(q,axis=-1,keepdims=True).clip(1e-10)
 for n,t in [('31 · 立领与挂颈胸片','front'),('31 · 挂领刺绣与内扣','dec')]:
  ob=s.objects[n];m=ob.data
  assert m.users==1 and len(ob.users_scene)==1
  old=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',old.ravel())
  u=np.array(ob.matrix_world.inverted())
  new=(v[t]*.001)@u[:3,:3].T+u[:3,3]
  f=np.array([tuple(tri.vertices)for tri in m.loop_triangles])
  def fn(x):return normalized(np.cross(x[f[:,1]]-x[f[:,0]],x[f[:,2]]-x[f[:,0]]))
  f0,f1=fn(old),fn(new)
  a=np.zeros_like(new);b=np.zeros_like(new)
  for i in range(3):
   np.add.at(a,f[:,i],f0);np.add.at(b,f[:,i],f1)
  ix=np.array([l.vertex_index for l in m.loops])
  a,b=normalized(a)[ix],normalized(b)[ix]
  N=np.array([x.vector for x in m.corner_normals])
  K=np.cross(a,b)
  T=normalized(N+np.cross(K,N)+np.cross(K,np.cross(K,N))/(1.+(a*b).sum(1,keepdims=True)).clip(1e-8))
  delta=np.linalg.norm(old-new,axis=1)*1e3
  m.vertices.foreach_set('co',np.ascontiguousarray(new,'f').ravel())
  m.normals_split_custom_set(T.tolist());m.update()
  report[n]={'peak_mm':float(delta.max()),'change_mm_gt_005':int((delta>.05).sum()),'cos_min':float((f0*f1).sum(1).min())}
 bpy.context.view_layer.update()
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());Q=np.array([ev.matrix_world@x.co for x in ev.data.vertices])*1000
 if Q.shape==v['ev'].shape:report['skin_residual_mm']=float(np.linalg.norm(Q-v['ev'],axis=1).max())
 return report
