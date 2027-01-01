"""Transient common warp for display. No garment, weights, modifier or source changes."""
from forms import *
q=np.load(D/'Temp'/'static.npz')
b=np.load(A/'shapes.npz')
for k in 'OABC':
 out={}
 for n in q.files:
  i=int(n[-4:])
  if i==972:out[n]=b[k];continue
  if 9<=i<=558 or 961<=i<=964:
   out[n]=q[n];continue
  p=q[n].astype(float)*1000
  out[n]=np.array(field(p,k)*.001,dtype='f')
 np.savez_compressed(D/'Temp'/('fit-'+k+'.npz'),**out)
 print('Review coordinates',k,len(out))
