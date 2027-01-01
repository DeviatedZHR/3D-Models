import numpy as np
from mathutils.bvhtree import BVHTree as T
from itertools import product
a=dict(np.load('Temp/U1.npz'));v=np.load('Temp/filmU1.npy',mmap_mode='r');f=np.load('Temp/trisU1.npy',mmap_mode='r')
labels=a['ids'][a['part']];idx={}
for k in ('0954','0958','0939','0937','0940','0953','0949','0948','0972','Dress','0000'):
 j=np.where(labels==k)[0];z=np.where(labels[a['f'][:,0]]==k)[0]
 idx[k]=(slice(j[0],j[-1]+1),slice(z[0],z[-1]+1))
def data(k,i):
 j,z=idx[k];return v[i,j].astype(float),(f[i,z]-j.start).tolist()
def tree(q,s):return T.FromPolygons((q/1000).tolist(),s,all_triangles=True)
for k,h in [('0954',['0937','0939','0958']),('0958',['0937','0939','0954']),('0953',['0949','0940','Dress'])]:
 picks=[]
 for i in list(range(118,165))+[0,1,13,25,37,85]:
  p,t=data(k,i);base=tree(p,t)
  ts=[tree(*data(n,i))for n in h]
  c=[len(base.overlap(tr))for tr in ts]
  if sum(c)>0:picks.append([i,p,t,ts,c])
 print(k,[(i,c)for i,p,t,ts,c in picks],flush=True)
 for i,p,t,ts,c in picks:
  if i not in (130,150):continue
  size=4 if k=='0954'else 2
  good=[]
  for axis in sorted(product(range(-3,4),repeat=3),key=lambda x:np.linalg.norm(x)):
   off=np.array(axis)*size;base=tree(p+off,t);scores=[len(base.overlap(tr))for tr in ts]
   if not sum(scores):good.append(off.tolist())
   if len(good)>6:break
  print(i,good,flush=True)
