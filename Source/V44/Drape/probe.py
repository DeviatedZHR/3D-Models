from mathutils.bvhtree import BVHTree
import sys,os,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base import *
for f in [893,1058,1065,1192,1344]:
 for k in [848,844,941,942]:
  for j in Cl:
   a,b=[loc(f,n)for n in [k,j]]
   L=I[k]
   if k in H:L=L[H[k][L].sum(1)>=2]
   pairs=BVHTree.FromPolygons(a.tolist(),L.tolist(),all_triangles=True).overlap(BVHTree.FromPolygons(b.tolist(),I[j].tolist(),all_triangles=True))
   if len(pairs)==0:continue
   ids=np.unique(I[j][[p[1]for p in pairs]])
   print(f,k,j,len(pairs),'rest',mm(P[j][ids].mean(0)),mm(P[j][ids].min(0)),mm(P[j][ids].max(0)),'now',mm(b[ids].mean(0)))
