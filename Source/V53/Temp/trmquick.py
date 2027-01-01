from pathlib import Path
import sys, os
pth=Path(__file__).resolve().parent.parent
sys.dont_write_bytecode=True
sys.path[:0]=[str(pth/'Tools'),str(pth.parent/'V52.16/Tools')]
from core16 import *

import hits16
from mathutils.bvhtree import BVHTree
import trim53
d=dict(np.load(U/'C3.npz'));v=np.load(U/'filmC3.npy',mmap_mode='r');fs=np.load(U/'trisC3.npy',mmap_mode='r')
nat=np.load(U/'naturalC3.npz')['v'][0]
nm=d['ids'][d['part']]
def geom(n):
 i=np.flatnonzero(nm==n);p=np.concatenate((v[:,i],nat[None,i])).astype('d')
 f=d['f'];ix=np.flatnonzero(np.isin(f[:,0],i))
 return p,np.concatenate((fs[:,ix],f[None,ix]))-i[0]
g,f=geom('0958')
tmp=np.load('Temp/trmdata.npz');q=tmp['0958v'];e=tmp['0958t']
u,_,vt=np.linalg.svd((q-q.mean(0)).T@(g-g.mean(1,keepdims=True)))
r=u@vt
def tree(p,t):return p*.001,t,BVHTree.FromPolygons((p*.001).tolist(),t.tolist(),all_triangles=True)
neighbors={}
which=[0,1,5,13,25,37,58,76,85,105,119,130,150,163,171]
for n in ['0940','0937','0939']:
 pp,tt=geom(n);neighbors[n]=[tree(pp[j],tt[j])for j in which]
def metrics(delta):
 result=[]
 for ix,j in enumerate(which):
  z=g[j]+delta@r[j];a=tree(z,f[j])
  if ix==0:
   own=hits16.hits(*a,*a,True)
   if own>47:return (own,999,999,999)
  result.append([hits16.hits(*a,*b[ix],False)for b in neighbors.values()])
 return (own,*np.sum(result,axis=0))

for amp in [0.,.55,1.]:
 D=trim53.hook(q,amp)
 print(amp,metrics(D))

