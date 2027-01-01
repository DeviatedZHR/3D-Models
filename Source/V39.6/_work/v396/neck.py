"""Where the hands come up beneath the tie, choose the least folded XPBD response
that does not increase the measured intersections beyond the skin-driven result."""
from pathlib import Path
import numpy as np,json,sys
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
a=np.load(p/'body.npz');b=np.load(p/'safe.npz');X=a['X'][1:];N=a['N'];R=a['R'][1:];T=a['T']
def sl(i):return slice(N[i],N[i+1])
def tree(y,f):return BVHTree.FromPolygons(y.tolist(),f.tolist(),all_triangles=True)
F=np.concatenate([a[f'F{i}']+N[i] for i in [0,1,2,3]])
Ft=np.concatenate([a[f'F{i}']+N[i]-N[9] for i in [9,10,11]])
Fc=np.concatenate([a[f'F{i}']+N[i]-N[6] for i in [6,7]])
for i in [0,1,2,3,6,7,9,10,11]:
 I=a[f'I{i}'];W=a[f'W{i}']
 d=b[f'coef{i}']@b[f'mode{i}'].reshape(len(b[f'mode{i}']),-1)
 for j in range(len(X)):
  X[j,sl(i)]+=np.einsum('nijk,ni,nk->nj',R[j][I],W,d[j].reshape(-1,3))*1000
joints=a['J'][1:];ref=a['X'][1:,N[9]:N[12]]
press=np.zeros(len(T));cost={}
for t,(x,j)in enumerate(zip(X,joints)):
 g=x[N[9]:N[12]];lim=g[:,2].min()
 if x[N[15]:N[17],2].max()<lim or min(j[0,2],j[5,2])<lim-70 or max(np.linalg.norm(j[0]-j[5]),0)>310:continue
 y=tree(x[:N[4]],F);m=tree(x[N[6]:N[8]],Fc)
 k=x[N[15]:N[17]]
 # nearest signed-magnitude proxy from equally spaced samples of the evaluated hand
 values=[]
 for w in [0.,.5,1.]:
  piece=g*(1-w)+w*ref[t];q=tree(piece,Ft)
  vals=sum(1 for r in k[::6]if q.find_nearest(r,4.)[0]!=None)
  values.append(vals+len(q.overlap(y))*.33+len(q.overlap(m))*1.2)
 if min(values)<values[0]-.5:
  press[t]=.5*np.argmin(values)
 cost[str(int(T[t]))]=values
press=np.convolve(press,np.array([1.,3.,6.,8.,6.,3.,1.])/28.,'same')
np.save(p/'relief.npy',press)
(p/'relief.json').write_text(json.dumps(cost))
print('pressure',len(cost),sum(press>0),T[press>0],flush=True)
