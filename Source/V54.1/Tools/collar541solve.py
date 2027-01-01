from pathlib import Path
import sys,numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import dijkstra
R=Path(__file__).resolve().parents[1];T=R/'Temp'
a=dict(np.load(T/'collarraw.npz'))
P=a['0937'][171];F=a['0937f']
e=np.unique(np.sort(np.vstack([F[:,[j,(j+1)%3]]for j in range(3)]),axis=1),axis=0)
rim=np.array([129,133,138,142,146,151,839,842,841,928,926,219,220,223,227,226,229,236,368,371,376,375,379])
anchor=np.array([1214,1213,1231,1235,1237,1268,3256,3258,3258,3252,3245,5,4,17,24,24,392,396,401,406,406,411,416])
margin=np.array([3.,1.5,1.5,1.6,1.9,2.1,2.,1.8,1.9,3.,4.,3.,1.5,1.5,1.6,1.6,1.9,2.1,2.,1.8,1.9,3.,4.])
sel=np.array([.68,1,1,1,1,1,1,.95,.84,.55,.23,.68,1,1,1,1,1,1,1,.95,.8,.55,.23])
l,h=e.T
le=np.linalg.norm(P[l]-P[h],axis=1)
def form(clip=34.,alpha=1.3):
 m=sp.csr_matrix((le,(l,h)),shape=(len(P),len(P)))
 dist=dijkstra(m+m.T,indices=rim)
 b=(dist.min(0)<clip)&(P[:,1]<25)
 q=np.where(b&(~np.isin(np.arange(len(P)),rim)))[0]
 weights=np.maximum(le,1.)**(-alpha)
 A=sp.csr_matrix((weights,(l,h)),shape=m.shape);A=A+A.T
 L=sp.diags(np.asarray(A.sum(1))[:,0])-A
 W=np.zeros((len(P),len(rim)));W[rim]=np.eye(len(rim))
 W[q]=sp.linalg.spsolve(L[q,:][:,q].tocsc(),-L[q,:][:,rim].toarray())
 # keep the few dominant anchors
 order=np.argsort(-W,axis=1);g=order[:,:5];v=W[np.arange(len(P))[:,None],g]
 v*=W.sum(1)[:,None]/np.maximum(v.sum(1)[:,None],1.e-8)
 W*=0;W[np.arange(len(P))[:,None],g]=v
 return W
if __name__=='__main__':
 W=form()
 delta=a['0972'][:,anchor]+a['n'][:,anchor]*margin[:,None]-a['0937'][:,rim]
 out=a['0937']+np.einsum('jp,fpk->fjk',W*sel,delta)
 print('hits',len(np.flatnonzero(W.sum(1)>0)),np.max(np.linalg.norm(delta,axis=2)))
 print('rim',out[171,rim].round(1))
 from collar541map import diagram
 d=dict(np.load(T/'collar0.npz'));d['0937_p']=out[171]
 diagram(d,'test')
 np.savez(T/'collartrial.npz',out=out)

