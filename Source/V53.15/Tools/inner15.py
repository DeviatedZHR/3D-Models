"""C1 garment trim. Keep the B1 normal expansion and reference to the same body triangles."""
from pathlib import Path
import numpy as np
def apply(sc,oo):
 dr=oo['Dress']
 if dr.get('inner15'):return
 data=np.load(Path(__file__).with_suffix('.npz'))
 if dr.data.users>1:dr.data=dr.data.copy()
 m=dr.data;assert len(m.vertices)==8790 and len(m.polygons)==16861
 cut=m.uv_layers['Cut'];u=np.empty((len(m.loops),2),'f');cut.data.foreach_get('uv',u.ravel())
 # Cut drives a narrow accent when its coordinates approach zero. Keep the old skirt decoration.
 mask=(u[:,0]<.00145)&(u[:,1]>.55)
 assert mask.sum()==71
 u[mask,0]=.0016
 cut.data.foreach_set('uv',u.ravel())
 i=data['i']
 for j in range(3):
  key='KS_Mix'+str(j);a=m.attributes[key];q=np.empty(len(m.vertices),'f');a.data.foreach_get('value',q)
  q[i]=data['w'][:,j];a.data.foreach_set('value',q)
 a=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',a.ravel())
 a[i]=data['coords']*.001;m.vertices.foreach_set('co',a.ravel())
 m.update();dr['inner15']=True;dr.update_tag()

