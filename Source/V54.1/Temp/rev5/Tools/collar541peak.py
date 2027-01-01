from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp'
raw=np.load(T/'collarraw.npz');a=raw['0937'];b=np.load(T/'collartrial.npz')['out']
b[:,:,0]+=np.load(T/'collarchange.npy');b[:,129,1]+=8.5
t=raw['0937f'];e=np.unique(np.sort(np.vstack([t[:,[j,(j+1)%3]] for j in range(3)]),axis=1),axis=0)
moved=np.linalg.norm(a-b,axis=-1).max(0)>.002
e=e[moved[e].any(1)]
keep=np.ones(len(e),bool)
for v in (a,b):keep&=np.linalg.norm(v[171,e[:,0]]-v[171,e[:,1]],axis=-1)>1.
e=e[keep]
data=np.load(R/'Tools/collar541.npz')
ix=np.load(T/'collarmapping.npy');anchors=data['anchors'];margin=data['margin']
w=data['weight'][np.unique(ix,return_index=True)[1]]
delta=raw['0972'][:,anchors,2]+raw['n'][:,anchors,2]*margin-a[:,data['rim'],2]
views=[]
for u in (4,6,7,7.5,8,9,10,11,12,16):
 scl=np.where(np.isin(data['rim'],[226,227]),u,4)
 shift=(np.maximum(delta,-scl)-np.maximum(delta,-4))@w.T
 y=b.copy();y[:,:,2]+=shift
 le=np.linalg.norm(y[:,e[:,0]]-y[:,e[:,1]],axis=2);ratio=le/le[171]
 print(u,ratio.max(),ratio[37].max(),e[ratio.max(0).argmax()],np.percentile(ratio[37],95),flush=True)
 views.append(y)
np.save(T/'collarPeaks.npy',np.array(views))
