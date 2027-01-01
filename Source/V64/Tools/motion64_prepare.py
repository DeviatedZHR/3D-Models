"""Retime unmodified V63 source transfers in joint space. Python 3 + SciPy."""
from pathlib import Path
import hashlib,json
import numpy as np
from scipy.ndimage import gaussian_filter1d as gauss
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation,Slerp

here=Path(__file__).resolve().parents[1]
prev=here.parent/'V63'
ledger=json.loads((prev/'Audit/takes-sources.json').read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def smooth(x):
 y=np.clip(x,0,1)
 return y*y*(3-2*y)
def rotation(q,t,sigma):
 q=q.copy()
 q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(1)<0,-1,1))[:,None]
 return Rotation.from_quat(gauss(Slerp(np.arange(len(q)),Rotation.from_quat(q))(t).as_quat(),sigma,axis=0,mode='nearest'))
def quat(q,t):
 r=rotation(q,t,1.45).as_quat()
 # Quaternions here are wxyz. Treat as unit 4-vectors throughout interpolation.
 if r[0]@q[0]<0:r*=-1
 r[1:]*=np.cumprod(np.where((r[1:]*r[:-1]).sum(1)<0,-1,1))[:,None]
 return r
def clock(d,n):
 # Endpoint blends in the old transfer can exceed 30 degrees/frame. Measure
 # both chains and allocate time on a common monotone clock, retaining rests.
 def angles(k):
  a=d[k];a=a/np.linalg.norm(a,axis=1,keepdims=True)
  return 2*np.arccos(np.clip(np.abs((a[1:]*a[:-1]).sum(1)),0,1))
 def cost(side):
  return angles(side+'腕')+.39*angles(side+'ひじ')+.16*angles(side+'腕捩')+.13*angles(side+'手捩')+.12*angles(side+'手首')+.4*angles(side+'肩')
 load=np.maximum(cost('左'),cost('右'))
 time=np.r_[0,(.36+5.6*gauss(load,.84,mode='nearest')).cumsum()]
 return PchipInterpolator(time/time[-1],np.arange(len(time)))
def upper(d,n):
 path=clock(d,n)
 def take(k):
  # Lead with the trunk, delay the distal chain. No per-frame keys.
  delay={'肩':-.55,'腕':0.,'腕捩':.06,'ひじ':.42,'手捩':.72,'手首':1.08}.get(k[1:],1.34)
  delay=delay+(.27 if k[0]=='左' else -.27) if k[0] in '左右' else -1.1
  domain=np.clip((np.arange(n)-3-delay)/(n-7),0.,1.)
  ramp=.105
  a=np.minimum(domain,1.-domain)
  y=np.where(a<ramp,a*a/(2*ramp),a-.5*ramp)/(1-ramp)
  t=path(np.where(domain>.5,1-y,y))
  return quat(d[k],np.clip(t,0,len(d[k])-1))
 return {k:take(k) for k in d}
def squat(d,n):
 # Vertical trajectory and arm balance retain their captured relationship.
 x=np.arange(len(d['root']));t=np.linspace(x[0],x[-1],n)
 def at(a):
  if a.ndim==3:return rotation(Rotation.from_matrix(a).as_quat(),t,1.0).as_matrix()
  return gauss(PchipInterpolator(x,a)(t),1.0,axis=0,mode='nearest')
 return {k:at(a) for k,a in d.items()}
for tag,n in {'guide':112,'raise':78,'squat':104,'bow':126}.items():
 row=ledger[tag]
 name='takes-'+tag+'.npz'
 src=prev/'Temp'/name;dst=here/'Temp'/name
 assert sha(src)==row['retarget_sha256']
 assert sha(here.parent/row['path'])==row['sha256']
 data=dict(np.load(src))
 new=(squat if tag=='squat' else upper)(data,n)
 np.savez(dst,**new)
 row.update(source_transfer_frames=row['frames'],source_transfer_method=row['method'],source_transfer_sha256=sha(src),
  frames=n,retarget_sha256=sha(dst),method='V63 source transfer + '+('smooth trajectory resampling' if tag=='squat' else 'common angular travel clock + distal phase lag')+'; V64 stance, wrists, digits, gaze and expression in motion64.py')
 print(tag,n)
(here/'Audit/takes-sources.json').write_text(json.dumps(ledger,indent=2,ensure_ascii=False),'utf8')
