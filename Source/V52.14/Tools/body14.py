"""V52.14 arm shell fit in the common F000 pose. Fit left/right surfaces to actual
X skin triangle cross-sections; maintain U1 topology, fingers and rig."""
import numpy as np, hashlib
from core14 import D,activate
from body12 import _base,smooth
from functools import lru_cache

def _frame(j):
 z=j[1]-j[0];z/=np.linalg.norm(z)
 x=np.cross(z,[0.,1.,0.]);x/=np.linalg.norm(x)
 return np.stack([x,np.cross(x,z),z],axis=-1)
def _slice(p,h):
 p=p[(p[:,:,2].max(1)>h)&(p[:,:,2].min(1)<=h)]
 a=p.reshape(-1,3);b=np.roll(p,1,axis=1).reshape(-1,3)
 test=(a[:,2]>h)!=(b[:,2]>h);a=a[test];b=b[test]
 xy=(a+(b-a)*((h-a[:,2])/(b[:,2]-a[:,2]))[:,None])[:,:2].reshape(-1,2,2)
 return xy[(np.linalg.norm(xy,axis=2)<54.).all(1)]
@lru_cache(2)
def _source(ref):
 z=D.parent/'V52.13/Temp'/('refsX.npz' if ref else 'U1.npz')
 with np.load(z)as a:
  m=a['part']==9 if ref else a['ids'][a['part']]=='0972'
  p=a['v'][0].astype(float);f=a['f'];j=dict(zip(a['names'],a['joints'][0].astype(float)))
  return p[m],p[f[m[f].all(1)]],j,hashlib.sha256(z.read_bytes()).hexdigest()
def _target(s,ref):
 p,t,j,h=_source(ref)
 f=np.array([j[z+s] for z in ('shoulder','elbow','wrist')]);r=_frame(f)
 tr=(t-f[0])@r
 t=tr[(tr[:,:,2].max(1)>49)&(tr[:,:,2].min(1)<431)&(np.linalg.norm(tr[:,:,:2],axis=2).min(1)<57)]
 return (p-f[0])@r,t,r
@lru_cache(2)
def _wrap(s):
 src,tr,rot=_target(s,False)
 _,trX,_=_target(s,True)
 lv=np.arange(55,426,5,dtype=float)
 dirs=np.arange(96)*(2.*np.pi/96)
 xy=np.stack([np.cos(dirs),np.sin(dirs)],1)
 centers=[];surfaces=[]
 for h in lv:
  us=_slice(tr,h).reshape(-1,2);xx=_slice(trX,h).reshape(-1,2)
  cU=(us.max(0)+us.min(0))*.5;cX=(xx.max(0)+xx.min(0))*.5
  centers.append(cU)
  a=(xx-cX);q=np.arctan2(a[:,1],a[:,0]);idx=q.argsort()
  rad=np.interp(dirs,q[idx],np.linalg.norm(a,axis=1)[idx],period=2*np.pi)
  surfaces.append(cX+xy*rad[:,None])
 centers=np.array(centers);surfaces=np.array(surfaces)
 h=src[:,2];dist=np.linalg.norm(src[:,:2],axis=1)
 good=(h>55)&(h<425)&(dist<55)
 index=np.where(good)[0]
 hh=(h[good]-55.)/5.;i=np.floor(hh).astype(int);a=hh-i
 cn=centers[i]*(1.-a[:,None])+centers[i+1]*a[:,None]
 q=src[good,:2]-cn
 phi=(np.arctan2(q[:,1],q[:,0])*96./(2*np.pi))%96
 l=np.floor(phi).astype(int)%96;b=phi-np.floor(phi)
 def at(j):return (1.-b[:,None])*surfaces[j,l]+b[:,None]*surfaces[j,(l+1)%96]
 target=(1.-a[:,None])*at(i)+a[:,None]*at(i+1)
 d=target-src[good,:2]
 # Blend to undisturbed deltoid and wrist; limit excess volume on the axilla side.
 u=h[good];w=smooth((u-55)/67.)*smooth((425.-u)/65.)*smooth((55-dist[good])/10.)
 sg=1. if s=='L' else -1.
 # Preserve the original clearance along the inner arc, near the moving cuffs.
 inner=smooth((.25-q[:,0]*sg/np.linalg.norm(q,axis=1))/.82)
 w*=1.-smooth((u-195.)/72.)*inner*.93
 cap=1.15+3.6*smooth((u-124.)/48.)
 d[:,0]=sg*np.maximum(-cap,d[:,0]*sg)
 d[:,1]=np.minimum(8.7,d[:,1])
 delta=np.zeros_like(src);delta[good]=(d*w[:,None])@rot[:,:2].T
 return delta,index,u,src[good,:2],target,rot

def apply(sc,ob,k):
 activate(sc,0);o=ob['0972'];p=_base(o);d=np.zeros_like(p)
 info={'reference':'V52.13/Temp/refsX.npz','sha':_source(True)[3],'planes':75,'azimuths':96,'from_mm':55,'to_mm':425}
 gain=.34 if k=='A1' else 1.
 for s in 'LR':
  dx,idx,u,base,target,r=_wrap(s)
  assert dx.shape==d.shape
  delta=dx*gain
  d+=delta
  measured=(u>120)&(u<375)
  err=np.linalg.norm(target-base,axis=1)
  post=np.linalg.norm(target-base-delta[idx]@r[:,:2],axis=1)
  info[s]=dict(before_mean=float(err[measured].mean()),after_mean=float(post[measured].mean()),n=int(measured.sum()))
 n=np.linalg.norm(d,axis=1);active=n>.0001
 assert active.sum()>700 and np.min(abs(p[active,0]))>115
 m=o.data
 for key in m.shape_keys.key_blocks:
  q=np.empty_like(p,'f');key.data.foreach_get('co',q.ravel());q[active]+=d[active]*.001
  key.data.foreach_set('co',q.ravel())
 q=np.empty_like(p,'f');m.vertices.foreach_get('co',q.ravel());q[active]+=d[active]*.001
 m.vertices.foreach_set('co',q.ravel());m.shape_keys.update_tag();m.update()
 activate(sc,0)
 return dict(info,gain=gain,changed=int(active.sum()),max_mm=float(n.max()))
