from pathlib import Path
import numpy as np
p=Path(__file__).resolve().parent
a=np.load(p/'input.npz');N=a['N'];T=a['T'];R=a['R'][1:];n=len(T)
q=np.load(p/'pressure.npz');M=np.zeros((n,N[15],3),'f')
for k in (0,1,2,3,4,5,6,7,8,12,13,14):
 d=q['coef%d'%k]@q['mode%d'%k].reshape(len(q['mode%d'%k]),-1)
 d=d.reshape(len(T),-1,3)*1000
 W=a['W%d'%k];I=a['I%d'%k]
 for t in range(n):M[t,N[k]:N[k+1]]=np.einsum('nij,nj->ni',np.einsum('nijk,ni->njk',R[t][I],W),d[t])
np.save(p/'PCA.npy',M)
