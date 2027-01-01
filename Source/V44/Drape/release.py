from mathutils.bvhtree import BVHTree
import sys,os,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base import *
data=dict(np.load("final.npz"))
def tree(x,n):
 t=I[n]
 if n in H:t=t[H[n][t].sum(1)>=2]
 return BVHTree.FromPolygons(x.tolist(),t.tolist(),all_triangles=True)
u=I[940]
ps=P[940]
def sm(x,l,r):
 z=((x-l)/(r-l)).clip(0,1)
 return z*z*(3.-2.*z)
msk=sm(length((ps-[.210,-.106,.888])*[1.,1.,1.15]),.094,.027)
tr=u[(msk[u]>0).any(1)].tolist()
# Current wall at front-left. Reuse measured hand-coat residual across the complete two takes.
with open('candidate2_hits.csv',encoding='utf8') as file:
 raw=list(csv.DictReader(file))
ids=np.array([float(row["848_940"]) for row in raw])
field=sm(ids,0.,35.)
lift=np.concatenate([np.convolve(d,[.09,.49,1.,.48,.12],'same').clip(0,1)for d in [field[:576],field[576:]]])
for i in np.where(lift>0)[0]:
 f=frames[i]
 T=[]
 for j in [848,849,850,938,941,944,946,951]:
  X=A[j][i]
  if j>=938:X=X+data['Game_%04d'%j][i]
  T.append(tree(loc(f,j,X),j))
 A0=loc(f,940,A[940][i]+data['Game_0940'][i])
 bb=BVHTree.FromPolygons(A0.tolist(),tr,all_triangles=True)
 hits0=[len(t.overlap(bb)) for t in T]
 row=[]
 for angle in [45,50,55,60]:
  a=np.radians(angle)
  offset=msk[:,None]*.007*lift[i]*np.array([-np.cos(a),np.sin(a),0])
  b=A0+offset
  bt=BVHTree.FromPolygons(b.tolist(),tr,all_triangles=True)
  hits=[len(t.overlap(bt)) for t in T]
  row.append(hits)
  if angle==50:data['Game_0940'][i]+=offset@R[i].T
 print(f,hits0,'->',row)
np.savez('candidate3.npz',**data)
