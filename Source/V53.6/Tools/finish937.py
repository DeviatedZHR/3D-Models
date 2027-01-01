"""Re-open the posterior rolled collar along its two opposed fold ridges.
Move coincident UV islands together. Applies once in a U1 copy before export.
"""
import numpy as np
def apply(oo):
 o=oo['0937']
 # Preserve the signed width on both sides of the old nearly collinear diagonal.
 patches=[[628,629,1002,1007],[625,630,676],[626,631,636],[632,633,637]]
 amt=(1.00,-1.41,-.46,1.15)
 m=o.shape_key_add(name='V53.6 · 后领折线',from_mix=False)
 dst=np.empty((len(o.data.vertices),3),'f')
 m.data.foreach_get('co',dst.ravel());d=np.zeros_like(dst)
 for j,z in enumerate(amt):d[patches[j]]=np.asarray([-.018*z,-.22*z,z])
 m.data.foreach_set('co',np.ascontiguousarray(dst+.001*d@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T,dtype='f').ravel())
 m.value=1.
 return m
