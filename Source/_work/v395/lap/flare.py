"""Soft contact mode measuring the horizontal opening of the heel pair in pelvis space."""
import numpy as np,bpy
def ramp(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3.-2.*t)
def apply(s):
 old=s.frame_current;s.frame_set(1);r=s.objects['RIG_FEMEND'];ctrl=s.objects['38.5 · 服装屈髋映射']
 name='39.5 · 右侧跨步 · 裙片侧张'
 for n in ('挂颈内裙','侧裙','钴蓝','下摆'):
  o=next(o for o in s.objects if o.name.startswith('31 · '+n))
  if name in o.data.shape_keys.key_blocks:continue
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
  e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);x,y,z=1000*(X@M[:3,:3].T+M[:3,3]).T
  V=np.empty((len(o.data.vertices),3),'f');o.data.shape_keys.key_blocks[0].data.foreach_get('co',V.ravel())
  amp=ramp(x,-73,-170)*ramp(z,1022,859)*ramp(y,108,25)
  D=np.c_[-amp*27,-amp*8,amp*3]
  k=o.shape_key_add(name=name,from_mix=False)
  k.data.foreach_set('co',np.ascontiguousarray(V+.001*D@np.linalg.inv(M[:3,:3]).T,'f').ravel())
  d=k.driver_add('value').driver
  for j,side in enumerate('LR'):
   v=d.variables.new();v.type='SINGLE_PROP';v.name='x'+str(j);v.targets[0].id=r;v.targets[0].data_path='pose.bones["IK-Foot.'+side+'"].head[0]'
  d.type='SCRIPTED';t='min(1,max(0,(x0-x1-.313)/.188))';d.expression=f'{t}*{t}*(3-2*{t}) if frame>=701 else 0';assert d.is_simple_expression
  o.data.shape_keys.update_tag();o.data.update()
 s.frame_set(old);bpy.context.view_layer.update()

