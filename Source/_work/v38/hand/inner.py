import numpy as np,bpy
def step(low,high,x):
 t=np.clip((x-low)/(high-low),0,1)
 return t*t*(3.-2.*t)
def pos(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());mesh=e.data
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 W=np.array(e.matrix_world)
 return (pp@W[:3,:3].T+W[:3,3])*1000
def mat(r,side):
 ks=['DEF-Forearm_1.'+side,'DEF-Forearm_2.'+side,'DEF-Wrist.'+side]
 return ks,np.stack([np.array(r.matrix_world@r.pose.bones[k].matrix@r.data.bones[k].matrix_local.inverted()@r.matrix_world.inverted()) for k in ks])
def weights(P,a=.41,b=.42):
 x,y,z=P.T
 k=.67555*(abs(x)-267.72)-.0347*(y-30.29)-.73658*(z-1147.43)
 u=a*step(201,127,k)
 w=b*step(196,243,k)
 return np.c_[u,1-u-w,w]
def adjust(objs,params):
 stats={}
 X={o:pos(o)*.001 for o in objs}
 def setco(o,y):
  o.data.vertices.foreach_set('co',np.ascontiguousarray(y,'f').ravel());o.data.update()
 def read(o):
  a=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',a.ravel());return a.astype('d')
 orig={o:read(o)for o in objs}
 def now():
  bpy.context.view_layer.update()
  return {o:pos(o)*.001 for o in objs}
 for o in objs:
  o.modifiers[0].use_deform_preserve_volume=True
  side,a,b=params[o]
  ks=['DEF-Forearm_1.'+side,'DEF-Forearm_2.'+side,'DEF-Wrist.'+side]
  W=weights(X[o]*1000,a,b)
  for k in ks:
   if o.vertex_groups.get(k) is None:o.vertex_groups.new(name=k)
  for i,row in enumerate(W):
   for k,w in zip(ks,row):o.vertex_groups[k].add([i],float(w),'REPLACE')
  o.data.update()
 base=now()
 J={o:np.empty((len(X[o]),3,3))for o in objs}
 for j in range(3):
  for o in objs:setco(o,orig[o]+np.eye(3)[j]*.0004)
  Y=now()
  for o in objs:J[o][:,:,j]=(Y[o]-base[o])/.0004
 inv={o:np.linalg.inv(J[o]) for o in objs}
 for _ in range(5):
  for o in objs:
   orig[o]+=np.einsum('ijk,ik->ij',inv[o],X[o]-base[o]);setco(o,orig[o])
  base=now()
  err=max(np.linalg.norm(X[o]-base[o],axis=1).max()for o in objs)
  if err<1e-6:break
 assert err<1e-5,err
 return {o.name:dict(max_delta_mm=float(np.linalg.norm(X[o]-base[o],axis=1).max()*1000),params=params[o])for o in objs}
def apply(s,a=1.0,b=.42):
 objs=[s.objects['31 · 白色内袖.'+side]for side in 'LR']
 return adjust(objs,{o:(side,a,b)for o,side in zip(objs,'LR')})

