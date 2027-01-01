import numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
base=np.load(p.parents[1]/'v34/final.npz');t=np.load(p/'post.npz');X=t['X'];F=t['F'];b=base[base.files[0]]
def norm(A):return A/np.linalg.norm(A,axis=1).clip(1e-10)[:,None]
def normal(A):return np.cross(A[F[:,1]]-A[F[:,0]],A[F[:,2]]-A[F[:,0]])
N0=normal(b);N1=normal(X);good=np.linalg.norm(N0,axis=1)>1e-7;cc=(norm(N0)*norm(N1)).sum(1);rr=np.linalg.norm(N1,axis=1)/np.maximum(1e-12,np.linalg.norm(N0,axis=1))
bad=good&((cc<.55)|(rr<.5)|(rr>2));w=np.where(bad)[0]
print(bad.sum())
for i in w[:30]:print(i,cc[i].round(2),rr[i].round(2),b[F[i]].mean(0).round(1),np.linalg.norm(N0[i]).round(6))