from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
R=Path(__file__).resolve().parents[1];T=R/'Temp'
d=np.load(T/'cuffProbe.npz')
def rings(k,th=.001):
 p=d[k+'171'];f=d[k+'F']
 remap=np.arange(len(p))
 for i,j in cKDTree(p).query_pairs(th):remap[j]=i
 for i in range(3):remap=remap[remap]
 f=remap[f]
 e=np.vstack([f[:,[j,(j+1)%3]]for j in range(3)])
 edges,ids,n=np.unique(np.sort(e,1),return_index=True,return_counts=True,axis=0)
 q=e[ids[n==1]]
 paths=[]
 while len(q):
  z=list(q[0]);q=q[1:]
  for it in range(500):
   hits=np.where(q[:,0]==z[-1])[0]
   if not len(hits):break
   ix=hits[0]
   z.append(q[ix,-1]);q=np.delete(q,ix,0)
   if z[-1]==z[0]:break
  paths.append(np.array(z))
 return paths
if __name__=='__main__':
 for k in ['0938','0939','0941','0942','0935','0936']:
  p=d[k+'171'];print(k)
  for q in rings(k):
   if len(q)<4:continue
   print('len',len(q),q[0],q[-1],'center',p[q].mean(0).round(1),'z',p[q,2].min().round(1),p[q,2].max().round(1),'closed',q[0]==q[-1])
