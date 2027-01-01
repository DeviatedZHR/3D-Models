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
cand=[]
f=894
T=[tree(loc(f,j),j) for j in [848,849,850,938,941]]
A0=loc(f,940,A[940][F[f]]+data['Game_0940'][F[f]])
for angle in range(-90,91,15):
 for mm0 in [0,4,6,8,10,12]:
  a=np.radians(angle)
  b=A0+msk[:,None]*mm0*.001*np.array([-np.cos(a),np.sin(a),0])
  bt=BVHTree.FromPolygons(b.tolist(),tr,all_triangles=True)
  hits=[len(t.overlap(bt)) for t in T]
  cand.append((sum(hits[:3]),mm0,angle,hits))
print(sorted(cand)[:14])
