import sys,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from solve import *
Y=[np.load(p/'trial.npz')[str(i)] for i in range(len(X))]
Y[3]=shape(X,params)[3]
def test(a):
 Z=Y.copy()
 for i in (3,12):
  P=Z[i]=Y[i].copy();x,v,z=P.copy().T
  if i==3:P[:,1]-=a[0]*soft((55-abs(x))/33)*soft((-v-80)/17)
  if i==12:P[:,1]+=a[1]*soft((55-abs(x))/33)*soft((-v-72)/12)
 idx=[3,6,12];A=audit([Z[i]for i in idx],[F[i]for i in idx]);print(a,{(idx[i],idx[j]):len(t)for(i,j),t in A.items()if i!=j})
for a in [(1,1),(2,1),(3,1),(4,1),(5,1),(-2,1),(-3,2),(6,2),(8,2)]:test(a)
Q=Y[3];T=F[3];V=pv(Q,T)
mods=[[0,1,2,3,5,6,7],[655,654,653,661,664,666,761,434,656]]
for k,L in enumerate(mods):
 best=1e6
 for ax in [[0,1,0],[0,0,1],[1,0,0],[1,1,1],[1,1,0],[1,0,1],[0,1,1],[-1,1,0],[1,0,-1],[0,1,-1]]:
  for n in [-1,1]:
   for r in [.45,.85,1.4,2.3,3.5,5.5]:
    Z=Q.copy();D=np.array(ax)*n*r;Z[np.isin(V,V[L])]+=D
    tr=tree(Z,T);C=np.asarray(tr.overlap(tr));C=C[C[:,0]<C[:,1]];ids=V[T[C]]
    C=C[~np.any(ids[:,0,:,None]==ids[:,1,None,:],axis=(1,2))]
    C=C[(Z[T[C[:,0]],0].mean(1)>0)==bool(k)]
    cost=len(C)+.01*np.linalg.norm(D)
    if cost<best:best=cost;print(k,'better',len(C),D)

