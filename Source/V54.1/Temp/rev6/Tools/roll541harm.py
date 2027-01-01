from roll541solve import *
from scipy.sparse.csgraph import dijkstra
import scipy.sparse as sp
e=np.unique(np.sort(f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),axis=1),axis=0)
l,h=e.T;le=np.linalg.norm(P[l]-P[h],axis=1)
def mat(a):
 g=sp.csr_matrix((a,(l,h)),shape=(len(P),len(P)));return g+g.T
dist=dijkstra(mat(le),indices=rim)
def calc(lim=48,alpha=2.3,fix=1):
 known=np.r_[rim,[132,137,141,145,149,833,222,225,226,234,365]]
 W=np.zeros((len(P),len(rim)));W[rim]=np.eye(len(rim))
 for j,k in zip(known[len(rim):],[1,2,3,4,5,6,11,12,13,14,15]):W[j,k]=fix
 D=dist.min(0)
 ids=np.flatnonzero((D<lim)&(~np.isin(np.arange(len(P)),known)))
 M=mat(np.maximum(le,.75)**(-alpha));L=sp.diags(np.asarray(M.sum(1))[:,0])-M
 W[ids]=sp.linalg.spsolve(L[ids,:][:,ids].tocsc(),-L[ids,:][:,known]@W[known])
 return W
if __name__=='__main__':
 H=[]
 for r in [26,35,40,48,58,69]:
  for s in [1,1.5,2,2.5]:
   for t in [1,.95,.85]:
    w=calc(r,s,t);H.append(w)
 np.save(T/'rollweights.npy',np.array(H))
 V=np.lib.format.open_memmap(T/'rollvariants.npy','w+',dtype='f',shape=(len(H),*v.shape))
 for j,w in enumerate(H):V[j]=evalw(w)
