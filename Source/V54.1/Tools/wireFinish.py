"""Fit only the asymmetric silver wire to the existing wrist-local basis.
The same Graph basis is used by the two unchanged stars and the cuff shell."""
import numpy as np
from pathlib import Path
def apply(s,o):
 import bpy
 assert s.get('trial')=='B1'
 ob=o['0956']
 if ob.data.users>1:ob.data=ob.data.copy()
 me=ob.data;size=len(me.vertices)
 assert size==1066 and len(o['0955'].data.vertices)==453
 params=np.load(Path(__file__).with_suffix('.npz'))
 mask=params['pick'];expect=np.r_[0:238,695:1066]
 assert np.array_equal(mask,expect) and len(mask)==609
 att=me.attributes
 assert att['KS541turn_gain'].domain=='POINT'
 for dim,key in enumerate(['KS541turn_0','KS541turn_1','KS541turn_2','KS541turn_gain']):
  a=att[key].data;v=np.empty(size,'f');a.foreach_get('value',v)
  if dim==3:
   assert not v[mask].any() and np.all(v[238:695]==1)
   v[mask]=1
  else:v[mask]=params['offset'][:,dim]
  a.foreach_set('value',v)
 me.update();ob.update_tag();bpy.context.view_layer.update()
 print('0956: original 609 wire points now follow existing cuff basis. Both pairs of stars and all sleeve surfaces retained.',flush=True)

