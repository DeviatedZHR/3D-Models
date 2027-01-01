import bpy,numpy as np
def apply(s):
 o=s.objects['银发 · 11 主体 / 颞侧 / 后颈'];R=s.objects['RIG_FEMEND']
 W=np.array(o.matrix_world);base=o.data.shape_keys.key_blocks[0]
 def loc(k):
  a=np.empty((len(k.data),3),'f');k.data.foreach_get('co',a.ravel());return a.astype(float)
 def step(a,b,p):
  t=np.clip((p-a)/(b-a),0,1);return t*t*(3-2*t)
 bpy.context.view_layer.update()
 k=o.shape_key_add(name='36 · 肩上发尾让位.L',from_mix=True)
 P=loc(k);x,y,z=(1000*(P@W[:3,:3].T+W[:3,3])).T
 notes={}
 for h,side in [(1,'L'),(-1,'R')]:
  if h==-1:k=o.shape_key_add(name='36 · 肩上发尾让位.R',from_mix=False)
  f=step(27,72,h*x)*step(1525,1409,z)
  main=step(-66,-3,y)
  dy=f*(main*4-3)
  Q=np.column_stack((h*f*(main*10+1),dy,f*(9+main*18)))
  k.data.foreach_set('co',np.ascontiguousarray(loc(base)+.001*Q@np.linalg.inv(W[:3,:3]).T,'f').ravel())
  dr=k.driver_add('value').driver;dr.type='SCRIPTED'
  for key,part in [('el','Forearm'),('ua','UpperArm')]:
   t=dr.variables.new();t.type='TRANSFORMS';t.name=key;tar=t.targets[0];tar.id=R;tar.bone_target='DEF-'+part+'_1.'+side;tar.transform_type='LOC_Z';tar.transform_space='WORLD_SPACE'
  dr.expression='min(1,max(0,(el-ua+0.117)*8.42))**2*(3-2*min(1,max(0,(el-ua+0.117)*8.42)))'
  notes[k.name]=[float(f.min()),float(f.max()),int((f>0).sum())]
 o.data.shape_keys.update_tag();o.data.update();bpy.context.view_layer.update()
 return notes