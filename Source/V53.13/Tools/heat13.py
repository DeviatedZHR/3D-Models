import base64,json
from pathlib import Path
import numpy as np
from ref13 import own
root=Path(__file__).resolve().parents[1]
frames=[0,138,144,150,153,156,157,158,159,160,161,162,163,164,165,169,171]
def b64(a):return base64.b64encode(a.tobytes()).decode('ascii')
def heat():
 groups={}
 for s in ['Z1','A1']:
  for key,v,t in own(s):
   typ=key[-1]
   if typ!='s':
    t=t[(v[0,t,2].mean(1)<1080)]
   ids,t=np.unique(t,return_inverse=True);t=t.reshape(-1,3)
   p=v[frames][:,ids].astype('d')
   tr=p[:,t];ll=np.linalg.norm(tr-np.roll(tr,1,axis=2),axis=-1)
   ratio=np.divide(ll,ll[0],out=np.ones_like(ll),where=ll[0]>(1 if typ!='s' else 1.e-6)).max(2)
   assert np.max(abs(p))<1638 and t.max()<65536
   groups[key]=[b64(np.rint(p*20).astype('<i2')),b64(t.astype('<u2')),b64(np.clip(np.rint((ratio-1)*300),0,255).astype('u1'))]
 return (root/'Tools/heat13.txt').read_text('utf8').replace('__MESH__',json.dumps(groups)).replace('__KEYS__',str(frames))
