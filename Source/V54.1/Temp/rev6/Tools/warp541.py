from pathlib import Path
import numpy as np
T=Path(__file__).resolve().parent
def apply(s,o):
 import bpy
 for k in ('0938','0939','0941','0942'):
  obj=o[k]
  if obj.data.users>1:obj.data=obj.data.copy()
  m=obj.data
  d=np.load(T/f'static{k}.npz')
  for key,sock,field in [('KS541_Grain','vector','attribute'),('KS541_Direction','value','angle')]:
   x=m.attributes[key].data
   check=np.empty_like(d[field]);x.foreach_get(sock,check.ravel())
   assert np.array_equal(check,d['orig_'+field]),k
   x.foreach_set(sock,d[field].ravel())
  m.update();obj.update_tag();m.materials[0]['KS541_fitted']=True
 bpy.context.view_layer.update()

