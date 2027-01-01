from mathutils.bvhtree import BVHTree
import sys,os,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base import *
cw=dict(np.load(S/"s2.npz"))
for f in [893,1058,1065,1091,1344]:
 for k in [848,844,849,850]:
  for j in Cl:
   a,b=[loc(f,n)for n in [k,j]]
   b+=cw["Game_%04d"%j][F[f]]@R[F[f]]
   L=I[k]
   if k in H:L=L[H[k][L].sum(1)>=2]
   pairs=BVHTree.FromPolygons(a.tolist(),L.tolist(),all_triangles=True).overlap(BVHTree.FromPolygons(b.tolist(),I[j].tolist(),all_triangles=True))
   if len(pairs)==0:continue
   ids=np.unique(I[j][[p[1]for p in pairs]])
   print(f,k,j,len(pairs),'rest',mm(P[j][ids].mean(0)),mm(P[j][ids].min(0)),mm(P[j][ids].max(0)),'now',mm(b[ids].mean(0)),mm((loc(f,j)[ids]-b[ids]).mean(0)))
