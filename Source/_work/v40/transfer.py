"""Independent XPBD sample: solve translation-only zonal helpers. Never inspect main correction curves."""
import numpy as np,json
from pathlib import Path
p=Path(__file__).resolve().parent
F=np.load(p/'fit.npz');X=np.load(p/'map.npz');N=F['names'];R=F['rest'];P=F['hold'].copy();S=np.load(p/'extra/cloth97.npz');report={}
for k in S.files:
 w=F[k+'w'];i=F[k+'i'];x=X[k+'x'];t=S[k]
 assert len(x)==t.shape[1],k
 f=np.zeros((len(w),len(N)))
 np.add.at(f,(np.arange(len(w))[:,None],i),w)
 b=[j for j,n in enumerate(N) if n.startswith(('Drape_'+k+'_','Sleeve_'+k+'_','Silk_'+k+'_'))]
 if not b:continue
 a=f[:,b]
 g=(f @ (P@np.linalg.inv(R))[:,:,:3].reshape(len(P),len(R),12)).reshape(len(t),len(w),3,4)
 y=(g[:,:,:,:3]@x[None,:,:,None])[...,0]+g[:,:,:,3]
 d=np.linalg.solve(a.T@a+.45*np.eye(len(b)),a.T)@(t-y)
 d*=np.minimum(1,.08/np.maximum(1.e-7,np.linalg.norm(d,axis=-1,keepdims=True)))
 P[:,:,:3,3][:,b]+=d
 err=lambda u:[round(float(v*1000),4)for v in (np.linalg.norm(u,axis=-1).mean(),np.linalg.norm(u,axis=-1).max())]
 report[k]=[err(t-y),err(t-y-a@d),err(d)]
print(report);(p/'independent.json').write_text(json.dumps(report))
np.savez(p/'transfer.npz',**{n:F[n]if n!='hold'else P for n in F.files})

