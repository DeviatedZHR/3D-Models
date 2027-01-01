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

import bpy
bpy.ops.wm.open_mainfile(filepath=str(__import__('pathlib').Path('Temp/test4.blend').resolve()))
q=np.load('../V52.12/Temp/filmSeq.npz');h=q['h'];d=h[:,list(q['bn']).index('DEF-UpperArm_1.R')]-h[:,list(q['bn']).index('DEF-Forearm_1.R')]
for k,h in [('0954',['0937','0939','0958']),('0953',['0949','0940','Dress'])]:
 o=bpy.data.objects['U1 / '+k];w=np.array([a.value for a in o.data.attributes['trim13_relief'].data])[:,None]
 picks=[]
 for i in list(range(120,161))+[0,1,13,25,37,85]:
  p,t=data(k,i);ts=[tree(*data(n,i))for n in h];s,e,z=d[i]
  off=np.array([0,-9,5] if k=='0954'else [0,2.7,0])*np.clip((e-87)/61,0,1)*(1 if k=='0954'else np.clip((z-40)/34,0,1))
  orig=p-off*w;origscore=[len(tree(orig,t).overlap(tr))for tr in ts]
  if sum(origscore) or sum([len(tree(p,t).overlap(tr))for tr in ts]):
   print(k,i,*np.round(d[i],1),origscore,flush=True)
   picks.append((i,orig,t,ts))
 size=3 if k=='0954'else 1.5
 good=[]
 for axis in sorted(product(range(-4,5),repeat=3),key=lambda x:np.linalg.norm(x)):
  off=np.array(axis)*size;score=0
  for i,p,t,ts in picks:
   base=tree(p+off*w,t)
   score+=sum(len(base.overlap(tr))for tr in ts)
   if score:break
  if not score:good.append(off.tolist())
  if len(good)>4:break
 print(k,good,flush=True)
