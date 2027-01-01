"""Pose-space relief on the high rear waist of the white underdress.
A deformation constraint is fitted in the seated pose, then transferred to local skin space."""
from core13 import *
from sleeve12 import points,mesh,spin,lengths
from body12 import _base,_set,smooth
def apply(sc,ob,gain=1.):
 o=ob['Dress'];arm=rigof(sc)
 activate(sc,1);p=points(mesh(o));activate(sc,160);m=mesh(o);q=points(m)
 ed=np.empty((len(m.edges),2),'i');m.edges.foreach_get('vertices',ed.ravel())
 a,b=ed.T;l=lengths(p[b]-p[a]);n=len(p);r=np.zeros_like(q)
 w=smooth((1168.-p[:,2])/49.)*smooth((p[:,2]-735.)/50.)*smooth((p[:,1]+30.)/34.)
 w*=smooth((lengths((p-[-105.,66.,1003.])*[1,1,.52])-26.)/13.)
 def acc(a,b,m):return np.stack([np.bincount(a,s,minlength=n)-np.bincount(b,s,minlength=n)for s in m.T],1)
 neighbors=np.bincount(np.concatenate((a,b)),minlength=n)
 for it in range(160):
  v=q+r;axis=v[b]-v[a];ln=lengths(axis)
  correction=axis*np.clip(1.-1.825*l/np.maximum(.01,ln),0.,.65)[:,None]
  dr=acc(a,b,correction+.031*(r[b]-r[a]))
  r+=.94*(dr-.012*r)/np.maximum(1,neighbors[:,None])
  r*=w[:,None]
 M=spin(arm,o);iv=np.linalg.inv(M.transpose((0,2,1))@M+np.eye(3)*.0004)@M.transpose((0,2,1))
 delta=np.einsum('ijk,ik->ij',iv,r)*gain
 activate(sc,0)
 for side,factor in [('L',smooth((p[:,0]+63)/126)),('R',smooth((63-p[:,0])/126))]:
  _set(o,arm,'V5213 白裙腰背分力 '+side,'DEF-Thigh_1.'+side,_base(o),delta*factor[:,None],'min(1,max(0,(-bend-.73)/.765))')
 activate(sc,0)
 return dict(max_mm=float(lengths(delta).max()),gain=gain)
