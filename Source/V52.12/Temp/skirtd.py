from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd().parent/'V52.11/Tools'),str(Path.cwd()/'Tools')]
from core11 import *
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='B3')
activate(sc,0)
ob=ids(sc)
arm=rigof(sc)
parts='Dress Cascade Middle Turn 0973 0952 0953 0940 0972'.split()
def geo(o):
 e=o.evaluated_get(C.evaluated_depsgraph_get());m=e.data
 return morph10.coords(m.vertices),np.asarray([p.vertices[:] for p in m.loop_triangles],int)
import body12
sys.path.insert(0,str(Path.cwd()/'Temp'))
import skirtcandidate as skirt12
body12.contours(ob["0972"],arm)
from mathutils.bvhtree import BVHTree
import numpy as np
parts=['Dress','0940','0952','Cascade','Middle','Turn']
base={n:geo(ob[n]) for n in parts}
r=skirt12.apply(sc,ob)
for n in parts:
 p,t=geo(ob[n]);b,f=base[n]
 if n in ('Cascade','Middle','Turn'): b=b[r[n]['index_from']]
 print(n,len(p),len(t),np.max(np.linalg.norm(b-p,axis=1)),r[n]['quads'] if isinstance(r.get(n),dict) else r.get(n))
 if n in ('Dress','0973'):
  print('triangle mismatches',len(set(tuple(sorted(a)) for a in f)-set(tuple(sorted(a)) for a in t)))
pairs='Dress/Dress Dress/0940 Dress/0952 Cascade/Cascade Cascade/Dress Cascade/0940 Cascade/0952 Cascade/Middle Middle/Middle Middle/Turn Turn/Turn Middle/0940'.split()
def test(A,B):
 p,f,b=A; q,g,c=B
 raw=b.overlap(c)
 if not raw:return 0
 j=np.asarray(raw,dtype='i')
 if b==c:
  j=j[j[:,0]<j[:,1]]
  x=f[j[:,0]];y=g[j[:,1]]
  j=j[~(x[:,:,None]==y[:,None,:]).any((1,2))]
 if not len(j):return 0
 u=p[f[j[:,0]]];v=q[g[j[:,1]]]
 dif=u[:,:,None,:]-v[:,None,:,:]
 return int(np.count_nonzero((dif*dif).sum(3).min((1,2))>4e-6))

for k in [0,1,130,*range(131,171)]:
 activate(sc,k)
 A={}
 for n in parts:
  p,f=geo(ob[n]);A[n]=p,f,BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
 bad={pair:h for pair in pairs if (h:=test(*(A[z] for z in pair.split('/'))))}
 if bad:print(k,bad,flush=True)

