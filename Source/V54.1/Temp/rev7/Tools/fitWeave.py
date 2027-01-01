"""V54.1 side chest. Static yarn repeat coordinates only. No mesh or mask UV edits."""
from pathlib import Path
import numpy as np
def apply(s,o):
 import bpy
 assert s.get('trial')=='B1'
 path=Path(__file__).with_suffix('.npz')
 d=np.load(path)
 obj=o['0940']
 if obj.data.users>1: obj.data=obj.data.copy()
 m=obj.data
 assert len(m.loops)==11244
 a=m.attributes['KS541_Grain'].data
 prev=np.empty_like(d['orig_attribute'])
 a.foreach_get('vector',prev.ravel())
 assert np.array_equal(prev,d['orig_attribute'])
 assert np.count_nonzero((prev!=d['attribute']).any(1))==51
 assert np.array_equal(d['attribute'][:,2],prev[:,2])
 a.foreach_set('vector',d['attribute'].ravel())
 a.foreach_get('vector',prev.ravel())
 assert np.array_equal(prev,d['attribute'])
 m.update()
 obj['KS541_chest_grain_static']=True
 obj.update_tag()
 bpy.context.view_layer.update()
 print('Fitted 0940 grain: 51 existing corners. All atlas UVs, color and geometry preserved.',flush=True)

