"""Material envelopes evaluated on the actual post-skin body. No clip or frame tests."""
from .pose import *
from .surface47 import d
def sleeve(a,skin0,current,sg,k):
 # The 25 shared loops describe the deformed arm, including the compression
 # of the inner elbow. Fit a local orthonormal section using the first harmonic.
 indices=np.load(root/'Anatomy/rings.npz')['arm0' if sg>0 else 'arm1']
 q0=d.p[indices]*.001
 q=skin0[:,indices]
 axis=unit(bind[a+4]-bind[a]);L=unit(np.cross(axis,[0,1,0]))*sg
 Y=np.cross(L,axis)*sg
 p=xyz[sel(k)];t=(p-bind[a])@axis
 ref=q0.mean(1);c=q.mean(2)
 th=np.arange(indices.shape[1])*2*np.pi/indices.shape[1]
 U=np.einsum('frni,n->fri',q,np.cos(th))*2/len(th)
 V=np.einsum('frni,n->fri',q,np.sin(th))*2/len(th)
 ex=unit(U);ey=unit(V-ex*dot(ex,V)[...,None])
 step=(ref-bind[a])@axis
 i=np.clip(np.searchsorted(step,t)-1,0,len(step)-2)
 beta=((t-step[i])/(step[i+1]-step[i]))[:,None]
 beta=np.clip(beta,-1.9,1.6)
 def lerp(v):return v[...,i,:]*(1-beta)+v[...,i+1,:]*beta
 xx=unit(lerp(ex));yy=unit(lerp(ey));o=lerp(c)
 offset=p-lerp(ref)
 u,v=offset@L,offset@Y
 radial=u[None,:,None]*xx+v[None,:,None]*yy
 # Keep the original puff, and retain a fabric margin where the donor radius is very small.
 rr=length(radial)
 pad=np.maximum(0,.037-rr)*ease(t,.041,.09)*ease(t,.348,.24)
 goal=o+radial+unit(radial)*pad[...,None]
 coverage=ease(t,.008,.067)*ease(t,.373,.292)
 return (goal-current)*coverage[None,:,None]
def armfit(anim,X):
 n=len(anim)
 R,B=matrices(anim)
 out={k:[]for k in (938,939)}
 for t in range(0,n,24):
  sl=slice(t,t+24)
  q=d.lbs(d.body,R[sl],B[sl]*1000)
  dx,sd=d.features(anim[sl])
  q[:,d.ix]+=np.rint(dx*100)/100
  for j,k,sg in [(37,938,1),(64,939,-1)]:
   out[k].append(sleeve(j,q*.001,X[k][sl],sg,k))
 return {k:np.concatenate(b)for k,b in out.items()}
