"""Fit the absent side to the uninterrupted longitudinal line of the thigh.
No data is written to q. A pressed band copied from the surviving side cannot
be assumed to exist on the unmodelled thigh too."""
from shell import *
def contour(q,v,t):
 p=np.vstack([q,v]);x,y,z=p.T
 mask=(x<-8)&(x>-200)&(z<890)&(z>570)
 ix=np.where(mask)[0]
 # cylindrical least squares in the local thigh frame, damp support grooves on mirror
 rx=x[ix]+92;ry=y[ix]-2;r=np.hypot(rx,ry);a=np.arctan2(rx,ry)
 b=z[ix];out=p.copy()
 for j,i in enumerate(ix):
  if i<len(q) or not 638<b[j]<825:continue
  dx=np.angle(np.exp(1j*(a-a[j])));dz=(b-b[j])/37.
  A=np.c_[np.ones(len(ix)),dx,dz,dx*dx,dx*dz,dz*dz]
  w=np.exp(-.5*((dx/.27)**2+dz**2))
  w*=np.where(ix<len(q),2.,1.)
  w*=np.where((b>700)&(b<755),.25,1.)
  t0=np.linalg.solve(A.T@(w[:,None]*A),A.T@(r*w))[0]
  wt=np.clip((b[j]-638)/54,0,1)*np.clip((780-b[j])/24,0,1)
  out[i,:2]+=np.clip(t0-r[j],-4,4)*wt*np.array([rx[j],ry[j]])/r[j]
 return out[len(q):]
