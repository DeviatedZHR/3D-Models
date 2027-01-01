"""I/O and geometry helpers. Run mid.py to construct the proxy surfaces."""
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
base=Path(__file__).resolve().parent
T=base/'Temp'
def load(k):
 a=np.load(T/(k+'.npz'))
 assert str(a['hash']).startswith('be37dcd5673c6bdc0bbd2a1a2195b368d92d036457f1513fcec6c71698d436a7')
 return a['p'],a['f']
def frame(f,i=171):return f[i] if f.ndim==3 else f
def edges(t):
 return np.unique(np.sort(np.concatenate([t[:,[i,i-1]] for i in range(3)]),axis=1),axis=0,return_counts=True)
def obstacle(keys):
 motion=[];faces=[];off=0
 for k in keys:
  p,t=load(k);f=frame(t)
  # Select complete triangles around the two hems according to bind pose.
  ok=(p[-1,:,2]>490)&(p[-1,:,2]<1110)
  t=f[ok[f].all(1)]
  ids,x=np.unique(t,return_inverse=True)
  motion.append(p[:,ids]);faces.append(x.reshape(-1,3)+off);off+=len(ids)
 return dict(p=np.concatenate(motion,axis=1),f=np.vstack(faces).astype('i'))