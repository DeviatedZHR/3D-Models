"""V50 local pattern interface. No clip names, timestamps or skeleton edits."""
from .skin import root,sel,xyz
import numpy as np, json
maps=root.parent/'Rig'
parts=(937,938,939,940)
with np.load(maps/'ease50.npz') as ar:
 gain={k:ar[str(k)][None,:,None] for k in parts}
pairs=np.asarray(json.loads((maps/'seams50.json').read_bytes())['pairs'],dtype=int)
assert np.array_equal(xyz[pairs[:,0]],xyz[pairs[:,1]])
def protect(X):
 for k in parts:
  if k in X:X[k]*=gain[k]
def finish(L,cv):
 # Retain the supported free sleeve. Blend the total correction, not just the final iteration.
 for k in parts:cv[k]=L[k]+(cv[k]-L[k])*gain[k]
def inherit(blocks):
 # Project controls in bind space BEFORE skinning. Keep all original Fit channels and their addressing.
 donor={};slaves=set(pairs[:,0])
 for i,j in pairs:donor.setdefault(j,[]).append(i)
 for idx,v,unit,a in blocks:
  if not len(idx) or idx.max()<pairs.min() or idx.min()>pairs.max():yield idx,v,unit,a;continue
  take=np.array([i not in slaves for i in idx])
  src=[];dst=[]
  for h,i in enumerate(idx):
   for j in donor.get(i,()):src.append(h);dst.append(j)
  yield np.r_[idx[take],np.asarray(dst,dtype=idx.dtype)],np.concatenate((v[take],v[src])),unit,a

