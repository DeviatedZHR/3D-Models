import bpy,numpy as np
def apply(s):
 r=s.objects['RIG_FEMEND'];s.frame_set(1)
 def select(k):return next(o for o in s.objects if o.name.startswith(k))
 def S(x,a,b):
  q=np.clip((x-a)/(b-a),0,1);return q*q*(3.-2.*q)
 def gauss(x,w):return np.exp(-(x/w)**2)
 def coords(o):
  X=np.array([v.co[:] for v in o.data.vertices]);M=np.array(o.matrix_world)
  return (X@M[:3,:3].T+M[:3,3])*1000
 def put(o,label,offset):
  key=o.shape_key_add(name='38 · '+label,from_mix=False)
  X=np.array([v.co[:]for v in o.data.shape_keys.key_blocks[0].data])
  K=X+offset@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T*.001
  key.data.foreach_set('co',K.astype('f').ravel());o.data.update();return key.driver_add('value').driver
 stats={}
 o=select('双腿 · 原始轮廓')
 x,y,z=coords(o).T
 for h,side in [(1,'L'),(-1,'R')]:
  # Follow the extensor surface, relax the popliteal crease and widen the condyles under flexion.
  k=(x*h>0)*S(z,499,527)*S(z,621,574)
  knee=k*gauss(z-552,37);front=S(y,4,-46);rear=S(y,7,47)
  D=np.c_[1.84*knee*np.clip((x-h*77)/47,-1,1),knee*(-4.05*front-2.65*rear),.88*(z-552)*knee*rear*.132]
  d=put(o,'屈膝 · 髌面与膝窝.'+side,D);d.type='SCRIPTED';var=d.variables.new();var.name='a';var.type='ROTATION_DIFF'
  for target,bone in zip(var.targets,['Thigh.','Knee.']):
   target.id=r;target.bone_target=bone+side
  d.expression='min(1,max(0,(a-.13)/1.50))**1.3'
  if not d.is_simple_expression:d.expression='min(1,max(0,(a-.13)/1.5))*min(1,max(0,(a-.13)/.83))'
  stats[side]=float(np.linalg.norm(D,axis=1).max())
 for k,scale in [('31 · 钴蓝',1.),('31 · 挂颈内裙',.65),('31 · 侧裙',.78)]:
  o=select(k);x,y,z=coords(o).T
  pressure=S(z,976,1020)*S(z,1152,1092)
  seam=z-(1052+.24*abs(x))
  fold=(2.28*gauss(seam,22)-.73*gauss(seam+30,18))*S(y,46,-97)
  D=np.c_[x/140,-np.ones_like(x),np.zeros_like(x)]*(pressure*fold*scale)[:,None]
  d=put(o,'腰部 · 俯身受压',D);d.type='SCRIPTED';var=d.variables.new();var.name='a';t=var.targets[0];t.id=r;t.data_path='pose.bones["FK-RibCage"].rotation_quaternion[1]';d.expression='min(1,max(0,(a-.011)/.069))'
  stats[k]=float(np.linalg.norm(D,axis=1).max())
 bpy.context.view_layer.update()
 return stats
