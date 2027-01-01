"""Transfer historical collar/upper-skirt shape-key deltas to seam transition.
These deltas are in world metres after rotation. They exclude the seam itself.
"""
from pathlib import Path
import sys,numpy as np
folder=Path(__file__).resolve().parent
root=folder.parent
sys.path.insert(0,str(root))
from Physics.engine import legacy_input,skin,seam50
data=np.load(folder/'lining.npz')
ids=np.flatnonzero(data['fade_weight'].sum(1)>0)
assert not np.any(data['anchors'][ids]>=0)
ix=data['fade_index'][ids];w=data['fade_weight'][ids].astype(float)
unique,inv=np.unique(ix.ravel(),return_inverse=True)
H=np.fromfile(root/'Motion/Clips/legacy.bin','<f4').reshape(-1,156,7)
blocks,_=legacy_input.read(H)
delta=np.zeros((len(H),len(unique),3))
for ind,v,scale,q in seam50.inherit(blocks):
    common,i,j=np.intersect1d(ind,unique,return_indices=True)
    if len(common):delta[:,j]+=q[:,None,None].astype(float)*(v[i]*scale)
local=np.einsum('vm,fvmj->fvj',w,delta[:,inv.reshape(ix.shape)])
R,B=skin.matrices(H)
dx=np.zeros_like(local)
for k in range(4):
    dx+=data['weights'][ids,k][None,:,None]*np.einsum('fnij,fnj->fni',R[:,data['ids'][ids,k]],local)
assert np.isfinite(dx).all()
np.savez_compressed(folder/'fit50.npz',ids=ids.astype('i'),dx=dx.astype('f'))
print(len(ids),dx.shape,np.linalg.norm(dx,axis=-1).max()*1e3)

