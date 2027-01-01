from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
def get(k):
 a=dict(np.load('Temp/'+k+'.npz'));p=np.load(f'Temp/film{k}.npy',mmap_mode='r');ids=a['ids'][a['part']];f=a['f'];ix=ids[f[:,0]]
 def part(n):
  t=f[ix==n]-np.flatnonzero(ids==n).min()
  return p[:,ids==n].astype('d'),t
 return part
a=get('B3');b=get('T1');x,ff=a('Dress');y,_=b('Dress')
e=np.unique(np.sort(np.concatenate([ff[:,(0,1)],ff[:,(1,2)],ff[:,(2,0)]]),axis=1),axis=0)
X,Y,Z=x[1,e].mean(1).T
l=np.linalg.norm(x[1,e[:,0]]-x[1,e[:,1]],axis=1)
mask=(Z<1070)&(l>2)
fflist=ff.tolist();du=y[160]-x[160];q=x[0]
r=np.linalg.norm(y[160,e[:,0]]-y[160,e[:,1]],axis=1)/np.maximum(.001,l)
m=mask&(r>2)&(np.linalg.norm(du[e],axis=2).max(1)>.1)
for u in [q[e[m]].mean(1),du[e[m]].mean(1)]:print(u.min(0),u.max(0))
def tree(v):return BVHTree.FromPolygons((v*.001).tolist(),fflist,all_triangles=True)
def cnt(v):
 t=tree(v)
 j=np.array(t.overlap(t),'i').reshape((-1,2))
 j=j[j[:,0]<j[:,1]]
 if not len(j):return 0
 u,w=ff[j[:,0]],ff[j[:,1]]
 return (~(u[:,:,None]==w[:,None,:]).any((1,2))).sum()
for mix in [0.,.10,.2,.3,.4,.5,.6,.7,.8,.9,1.]:
 p=x[160]+mix*du;r=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)/np.maximum(.001,l)
 print(mix,(r[mask]>2).sum(),r[mask].max(),[cnt(x[j]*(1-mix)+y[j]*mix)for j in (145,150,154,157,159,160,165,169)],flush=True)
