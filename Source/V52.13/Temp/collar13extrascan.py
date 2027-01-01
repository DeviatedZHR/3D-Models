import numpy as np,json
from pathlib import Path
d=np.load("Temp/U1.npz");f=np.load("Temp/trisU1.npy",mmap_mode="r");p=np.load("Temp/filmU1.npy",mmap_mode="r")
names=d['ids'][d['part']]
def part(k):
 i=np.flatnonzero(names==k)
 return p[:,i[0]:i[-1]+1].astype('d'),f[0][(f[0,:,0]>=i[0]) & (f[0,:,0]<=i[-1])]-i[0]
u,a=part('0940');v,b=part('0943')
seam=json.loads(Path('../V52.12/Mapping/seams12.json').read_text('utf8'))['protect']['0940']
import sys
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core13 import B,P,rr,activate,ids,rigof
from sleeve12 import spin
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='U1');activate(sc,0);ob=ids(sc);o=ob['0940'];arm=rigof(sc)

sys.path.insert(0,str(Path.cwd()/'Temp'));import collar13extra
from mathutils.bvhtree import BVHTree
collar13extra.apply(sc,ob)
def tree(x,a):return BVHTree.FromPolygons(x.tolist(),a.tolist(),all_triangles=True)
def get(o):
 m=o.evaluated_get(BPY.context.evaluated_depsgraph_get()).data;m.calc_loop_triangles();x=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',x.ravel());a=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',a.ravel());return x*1000.,a
import bpy as BPY
for k in range(171):
 activate(sc,k);x,a=get(o);t=tree(x,a)
 for n in ['0943','0937','0940']:
  y,b=get(ob[n]);j=np.array(t.overlap(tree(y,b)),'i').reshape(-1,2)
  if n=='0940':j=j[j[:,0]<j[:,1]]
  if not len(j):continue
  j=j[(np.linalg.norm(x[a[j[:,0]]][:,:,None]-y[b[j[:,1]]][:,None,:],axis=3).min((1,2))>.002)]
  if len(j):print(k,n,len(j),a[j[:,0]].tolist()[:6],flush=True)
