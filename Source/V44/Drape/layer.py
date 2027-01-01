from mathutils.bvhtree import BVHTree
import sys,os,csv
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base import *
data=dict(np.load(S/"candidate2.npz"))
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
with open(S/'candidate2_hits.csv',encoding='utf8') as file:
 raw=list(csv.DictReader(file))
ids=np.array([float(row["848_940"]) for row in raw])
field=sm(ids,0.,35.)
lift=np.concatenate([np.convolve(d,[.09,.49,1.,.48,.12],'same').clip(0,1)for d in [field[:576],field[576:]]])
for i in np.where(lift>0)[0]:
 f=frames[i]
 parts=[848,849,850,938,941,944,946,951,940]
 x={}
 for j in parts:
  X=A[j][i]
  if j>=938:X=X+data['Game_%04d'%j][i]
  x[j]=loc(f,j,X)
 trees={j:tree(x[j],j) for j in parts}
 def cnt(T):
  return [sum(len(T[n].overlap(T[j]))for j in Cl) for n in parts[:5]]+[len(T[940].overlap(T[j])) for j in [944,946,951]]
 old=cnt(trees)
 scores=[]
 for scale in [1.,.85,.65,.45]:
  shift={}
  for j in Cl:
   w=sm(length(x[j]-[.142,-.085,.90]),.090,.043)
   shift[j]=w[:,None]*lift[i]*.007*np.array([-.643,.766,0])*(1. if j==940 else scale)
   trees[j]=tree(x[j]+shift[j],j)
  t=cnt(trees)
  scores.append((sum(t[:3])*1e4+sum(t[3:]),scale,t,shift))
 _,scale,t,shift=min(scores)
 print(f,old,scale,t,flush=True)
 for j in Cl:data['Game_%04d'%j][i]+=shift[j]@R[i].T
np.savez('final.npz',**data)
