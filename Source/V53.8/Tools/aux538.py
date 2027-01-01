"""Two local fold allowances on the posterior upper coat and rolled collar.
Collar adjusted in bind pose, upper coat in the existing offset node. UV duplicates move together. No edits to face order, UVs or posed animation.
"""
import numpy as np
def apply(sc,oo,src):
 corrections={
 '0940': [([2414],[-.27,.13,-.14]),([2410,2411],[.15,-.07,.08])],
 '0937': [([616,1178],[0.,-.18,-.30])]
 }
 for label,patch in corrections.items():
  o=oo[label]
  d=np.zeros((len(o.data.vertices),3),dtype='f')
  for idx,x in patch:d[idx]=x
  if label=='0940':
   # Enter the existing fold allowance node after welding/smoothing. UV split pairs move together.
   att=o.data.attributes['536_return_allowance']
   assert att.domain=='POINT' and att.data_type=='FLOAT_VECTOR'
   x=np.empty_like(d);att.data.foreach_get('vector',x.ravel())
   x+=.001*d@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T
   att.data.foreach_set('vector',x.ravel());o.data.update()
   continue
  b=o.shape_key_add(name='V53.8 · 后肩折线余量',from_mix=False)
  x=np.empty_like(d);b.data.foreach_get('co',x.ravel())
  x+=.001*d@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T
  b.data.foreach_set('co',x.ravel());b.value=1.
  o.data.update()

