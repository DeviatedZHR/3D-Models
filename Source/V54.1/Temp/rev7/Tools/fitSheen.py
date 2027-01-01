from pathlib import Path
import numpy as np
def apply(s=None,o=None):
 import bpy,sys
 path=Path(__file__).resolve();sys.path.insert(0,str(path.parent))
 from base541 import b16
 if s is None:s=next(scene for scene in bpy.data.scenes if scene.get('trial')=='B1')
 if o is None:o=b16.ids(s)
 m=o['0937'];assert s.get('trial')=='B1'
 if m.data.users>1:m.data=m.data.copy()
 data=np.load(path.with_suffix('.npz'))
 idx=data['ix'];flag=data['change'][idx]
 a=m.data.attributes['V523_Roll']
 w=np.zeros((len(m.data.vertices),3),'f');a.data.foreach_get('vector',w.ravel())
 w[flag,0]=data['value'][idx[flag]]
 a.data.foreach_set('vector',w.ravel())
 m.data.update();m.update_tag();bpy.context.view_layer.update()
