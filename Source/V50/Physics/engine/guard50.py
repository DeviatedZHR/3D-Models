"""Upper sleeve support in cross sections of the posed result. Metres, right-handed world axes."""
from .skin import *
from . import drive as d
from .seam50 import gain
from .refit import sleeve
import numpy as np
ranges=np.load(root.parent/'Rig/ease50.npz')
rings=np.load(root/'Anatomy/rings.npz')
def dot(x,y):return np.sum(x*y,-1,keepdims=True)
def length(x):return np.sqrt(np.maximum(dot(x,x),1e-16))
def unit(x):return x/length(x)
def ramp(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.)
 return t*t*(3.-2*t)
def shell(X,skin,k,side,j):
 # Arm direction from measured deformed loops. The outer whole-body skin
 # is rotated after corrective shapes, not approximated from wrist tracks.
 surf=skin[:,rings['arm0' if side>0 else 'arm1'][:14]]
 centre=surf.mean(2);H=centre[:,:1]
 axis=unit(centre[:,-2:-1]-H)
 s=dot(centre-H,axis)
 rad=length(surf-centre[:,:,None]).max(2)
 q=xyz[sel(k)];ab=unit(bind[j+4]-bind[j])
 z=((q-bind[j])@ab)[None,:,None]
 ds=ranges[str(k)+'_mm'][None,:,None]*.001
 G=ramp(ds,.000,.017)*ramp(z,.006,.037)*ramp(z,.238,.186)
 # Estimate corresponding circumferential directions from posed cross-sections.
 ideal=X+sleeve(j,skin,X,side,k)
 i=(G[0,:,0]>.0);cur=X[:,i];ref=ideal[:,i]
 def polar(x):
  t=dot(x-H,axis)
  w=np.exp(-((t-s.transpose(0,2,1))/.022)**2)
  w=w/(w.sum(2,keepdims=True)+1e-55)
  delta=x-(w@centre)
  radial=delta-axis*dot(delta,axis)
  return t,radial,w@rad
 t,rel,r=polar(cur)
 _,target,_=polar(ref)
 # Respect azimuth, especially if an inner fold crossed the centre line.
 direction=unit(unit(target)*.83+unit(rel)*.17)
 gap=dot(rel,direction)-r
 shoulder=(skin[:,rings['arm0'][0]].mean(1,keepdims=True)+skin[:,rings['arm1'][0]].mean(1,keepdims=True))*.5
 hips=skin[:,rings['leg0'][0]].mean(1,keepdims=True)*.5+skin[:,rings['leg1'][0]].mean(1,keepdims=True)*.5
 lift=ramp(dot(axis,unit(shoulder-hips)),.14,.74)
 support=np.maximum(.0075+.004*lift*ramp(t,.120,.055)-gap,0)
 corr=direction*support
 # Keep displacement tangent to the section, fade at shoulder and elbow.
 mask=G[:,i]*ramp(t,-.035,.006)*ramp(t,.225,.177)
 X[:,i]+=mask*corr
 return X
def add(anim,posed,out,body_cache):
 R,B=matrices(anim)
 with np.load(body_cache) as u:idx=u['body_idx'];delta=u['body']
 for lo in range(0,len(anim),24):
  sl=slice(lo,lo+24)
  skin=d.lbs(d.body,R[sl],B[sl]*1000)*.001
  skin[:,idx]+=delta[sl]
  for k,sg,j in [(938,1,37),(939,-1,64)]:
   P=posed[k][sl]
   out[k][sl]=shell(P+out[k][sl],skin,k,sg,j)-P
def tension(anim,posed,out,body_cache):
 # Start at the same packet precision as the renderer. The second contact pass
 # restores the supported radial side after the first elastic relaxation.
 from .strain50 import project
 R,B=matrices(anim)
 with np.load(body_cache) as u:idx=u['body_idx'];delta=u['body']
 for k,sg,j in [(938,1,37),(939,-1,64)]:
  P=posed[k];Q=project(k,P+np.rint(out[k]*1.e5)*.00001)
  for lo in range(0,len(anim),28):
   sl=slice(lo,lo+28)
   skin=d.lbs(d.body,R[sl],B[sl]*1000)*.001
   skin[:,idx]+=delta[sl]
   Y=Q[sl]
   Y+=.94*(shell(Y.copy(),skin,k,sg,j)-Y)
  out[k]=project(k,Q,loops=11,scale=1.87)-P


