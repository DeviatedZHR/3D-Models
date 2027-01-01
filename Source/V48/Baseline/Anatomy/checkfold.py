from drive import *
from scipy.spatial import cKDTree
from pathlib import Path
sys.path.insert(0,str(D.parent/'QA'))
from geometry import crossing
@njit(cache=True)
def tr(p,f,ii):
 ids=[]
 for i,j in ii:
  u=f[i];v=f[j]
  if u[0] in v or u[1] in v or u[2] in v:continue
  h=crossing(p,f,i,j)
  if h[2]>1e-4:ids.append((i,j))
 return ids
def test(k):
 R,B=matrices(np.fromfile(take('seat'),'<f4').reshape(-1,156,7)[k-1:k]);B*=1000
 db,ds=features(np.fromfile(take('seat'),'<f4').reshape(-1,156,7)[k-1:k])
 for model in [body,pant]:
  P=lbs(model,R,B)[0]
  if model is body:P[ix]+=db[0]
  else:P+=ds[0]
  T=model['faces'];q0=model['pos']*1e3
  lim=(q0[:,2]<1370)&(q0[:,2]>805)&(q0[:,0]>0)&(model['region']<8)if model is body else np.ones(len(P),bool)
  T=T[lim[T].all(1)]
  pc=P[T].mean(1);ii=cKDTree(pc).query_pairs(19.,output_type='ndarray')
  r=tr(P,T,ii)
  if not len(r):continue
  r=np.array(r);A=T[r];z=q0[A].mean(2);s=model['region'][A].min(2)
  for a,b in np.unique(s,axis=0):
   w=(s[:,0]==a)&(s[:,1]==b);v=z[w]
   print(k,a,b,len(v),'minmax',v.min(0).round().astype(int).tolist(),v.max(0).round().astype(int).tolist())
for i in [64,107,117]:test(i)

