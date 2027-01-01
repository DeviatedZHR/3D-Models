from pathlib import Path
import numpy as np
import bpy
ids=('0845','0846','0847')
A=np.array([[1.01061731739129, -0.022227150242969937, -0.1999930372629098], [0.05108827326587611, 1.017792511834072, 0.15151632144811708], [0.18048964760100047, -0.16298223225884134, 0.9713263361137126]])
origin=np.array([-295.63569153348607, -52.39123405697636, 849.3187207824145])
center=np.array([-292.69131, -55.52389, 844.38149])
normal=np.array([0.31950095973420256, -0.005841756381639952, 0.9475679451159695])
def apply(s,o):
 from b16 import geom
 if o['0845'].get('KS541_Ring'):return
 pre=s.frame_current+s.frame_subframe
 s.frame_set(171)
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 fits=[]
 for key in ids:
  ob=o[key]
  assert all(ob.vertex_groups[g.group].name=='DEF-Finger_Middle1.R' for v in ob.data.vertices for g in v.groups if g.weight>.01)
  rest=np.array([v.co[:]for v in ob.data.vertices])*1000
  p,f=geom(ob,dg)
  assert len(rest)==len(p)
  co=np.c_[rest,np.ones(len(rest))]
  fit=np.linalg.lstsq(co,p,rcond=None)[0]
  residual=np.max(np.abs(co@fit-p))
  print('ring',key,'neutral affine residual mm',residual,flush=True)
  assert residual<.008
  delta=((p-origin)@A+center-p)@np.linalg.inv(fit[:3])
  fits.append((ob,rest,delta))
 for ob,rest,delta in fits:
  if ob.data.users>1:ob.data=ob.data.copy()
  m=ob.data
  if m.shape_keys:
   for block in m.shape_keys.key_blocks:
    pts=np.array([p.co[:]for p in block.data])
    block.data.foreach_set('co',(pts+delta*.001).astype('f').ravel())
  m.vertices.foreach_set('co',((rest+delta)*.001).astype('f').ravel())
  m.update();ob.update_tag();ob['KS541_Ring']='Middle1.R • F171 section'
 s.frame_set(int(pre),subframe=pre-int(pre));bpy.context.view_layer.update()
