"""V52.11 · Smooth horizontal section retarget in rest space, millimetres.
A3 retains joint height, abdominal depth and under-skirt thigh length. Fit the
flank and sacral transition to a stationary A0 shell. No vertex reordering.
"""
import numpy as np
def _s(x):
 t=np.clip(x,0.,1.)
 return t*t*(3.-2.*t)
def _spline(z,controls):
 # Cubic B-spline with zero continuation outside the waist.
 h=(z-900.)/20.
 i=np.floor(h).astype(int); t=h-i
 c=np.concatenate((np.zeros(4),controls,np.zeros(4)))
 g=lambda j:c[np.clip(i+4+j,0,len(c)-1)]
 return ((1.-t)**3*g(-1)+(4.-6*t*t+3*t**3)*g(0)+(1.+3*t+3*t*t-3*t**3)*g(1)+t**3*g(2))/6.
def _shape(p):
 x,y,z=p.T
 # Horizontal support remains well inside the A-pose arms. Blend a
 # broad lower-back volume into the taper at the waist, preserving Z.
 gate=_s((205.-np.abs(x))/48.)
 side=_spline(z,[.3,1.2,2.5,4.4,6.9,10.,14.,18.3,20.7,15.7,9.,5.6,2.3,0.])
 back=_spline(z,[-.4,-1.2,-2.5,-3.9,-3.,.5,5.,10.6,16.,11.6,6.4,4.,1.4,0.])
 front=_spline(z,[.1,1.,2.4,4.,5.,4.,2.5,.8,-.1,-.5,-.4,-.1,0.,0.])
 q=p.copy()
 q[:,0]-=gate*side*x/135.
 q[:,1]-=gate*(back*_s((y+45.)/110.)+front*_s((-y-12.)/80.))
 return q
def _get(layer):
 q=np.empty((len(layer),3),'f');layer.foreach_get('co',q.ravel())
 return q.astype('d')*1000.
def _put(layer,q):
 layer.foreach_set('co',np.ascontiguousarray(q*.001,dtype='f').ravel())
def apply(objects,k):
 assert k in (2,3,'B2','B3')
 m=objects['0972'].data
 a=_get(m.vertices);b=_shape(a);delta=b-a
 if m.shape_keys:
  for block in m.shape_keys.key_blocks:
   _put(block.data,_shape(_get(block.data)))
  m.shape_keys.update_tag()
 _put(m.vertices,b);m.update()
 r=_get(m.vertices);hot=np.where((r!=a).any(1))[0]
 assert len(hot) and np.array_equal(r[:,2],a[:,2])
 return dict(part='0972',method='A3 lateral and posterior C2 profile, horizontal sections only',affected=int(len(hot)),range_z_mm=np.round([a[hot,2].min(),a[hot,2].max()],3).tolist(),max_abs_xyz_mm=np.round(np.abs(r-a).max(0),4).tolist(),blocks=len(m.shape_keys.key_blocks) if m.shape_keys else 0)

