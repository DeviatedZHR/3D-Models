import numpy as np,sys,os,itertools
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).resolve().parent;q=p.parent/'Drape/Scratch'
d=np.load(q/'mesh.npz')
X={n:np.load(q/f'{n}.npy',mmap_mode='r') for n in [844,848,948,949,950,957,940,946]}
T={n:d[f'i{n}'].tolist()for n in X}
def tree(k,x):return BVHTree.FromPolygons(x.tolist(),T[k],all_triangles=True)
deltas=np.zeros_like(X[948]);s=d['p948']
t=np.clip((1.292-s[:,2])/.09,0.,1.);w=t*t*(3-2*t)
dirs=[]
for x,y,z in itertools.product(range(-1,2),repeat=3):
 v=np.array([x,y,z],'f')
 if np.linalg.norm(v)>0:dirs.append(v/np.linalg.norm(v))
candidates=np.array([np.zeros(3)]+[v*a*.001 for a in [8,14,21,29,37,47,59,72]for v in dirs],'f')
cost=[];count=[]
for f in range(1053,1067):
 i=f-701
 trees={k:tree(k,x[i])for k,x in X.items() if k!=948}
 L=[];C=[]
 for v in candidates:
  m=tree(948,X[948][i]+v*w[:,None])
  h=sum(len(m.overlap(trees[k]))for k in [844,848])
  o=sum(len(m.overlap(trees[k]))for k in [949,950,957,940,946])
  L.append(np.sum(v*v)*1e6+h*5000+o*500)
  C.append((h,o))
 cost.append(L);count.append(C)
 j=np.argmin(L)
 print(f,'min',round(L[j]),C[j],np.rint(candidates[j]*1e3),flush=True)
np.savez(p/'Frames/tiecost.npz',cost=cost,count=count,v=candidates,w=w)
