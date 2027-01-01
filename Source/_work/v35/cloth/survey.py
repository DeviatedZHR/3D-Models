import numpy as np,json,sys
from pathlib import Path
p=Path(__file__).resolve().parent;q=p.parents[1]/'v34'
j=json.loads((q/'final.json').read_text('utf-8'));names=j['names'][2][:16]
f=np.load(q/'final.npz');X=[f[n]for n in names];F=[f[n+'_F']for n in names]
from mathutils.bvhtree import BVHTree
def tree(A,T):return BVHTree.FromPolygons(A.tolist(),T.tolist(),all_triangles=True)
def pv(X,F,l=4):return np.unique(np.round(X,l),axis=0,return_inverse=True)[1].reshape(-1)
def binx(X,F):
 idx=pv(X,F)
 k=np.arange(1+idx.max())
 t=idx[F]
 for _ in range(80):
  v=k.copy();np.minimum.at(v,t,k[t].min(1)[:,None]);v=v[v];d=(k==v).all();k=v
  if d:break
 return np.unique(k[idx],return_inverse=True)[1].reshape(-1)
def audit(X,F):
 tr=[tree(a,b)for a,b in zip(X,F)];V=[pv(x,f) for x,f in zip(X,F)];out={}
 for i in range(len(tr)):
  for j in range(i,len(tr)):
   t=tr[i].overlap(tr[j])
   if i==j:t=[(a,b)for a,b in t if a<b and not set(V[i][F[i][a]])&set(V[j][F[j][b]])]
   if t:out[i,j]=np.asarray(t)
 return out
if __name__=='__main__':
 C=[binx(x,f)for x,f in zip(X,F)]
 for i,c in enumerate(C):print(i,names[i],len(X[i]),len(F[i]),np.bincount(c)[:25])
 A=audit(X,F)
 for (i,j),t in A.items():
  pairs=np.c_[C[i][F[i][t[:,0],0]],C[j][F[j][t[:,1],0]]]
  for a in np.unique(pairs,axis=0):
   sel=t[(pairs==a).all(1)]
   ca=X[i][F[i][sel[:,0]]].mean(1);print(i,j,'parts',*a,'n',len(sel),'box',*ca.min(0).round().astype(int),*ca.max(0).round().astype(int))
 np.savez(p/'pairs.npz',**{str(i)+'_'+str(j):a for (i,j),a in A.items()})
