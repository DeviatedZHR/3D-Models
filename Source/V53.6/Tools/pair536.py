import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
c=np.load(U6/'co2.npz');V=c['p'];T=c['f'];vv=k.v[k.lab=='0940']
def search(coords,sets):
 f=T[0][np.min(k.lens(vv[T[0]]-coords),axis=1)<40]
 def score(p):return len(selfcheck(tree(p,f),f))
 order=[n for n in range(172) if score(V[n])>0]
 rest=[n for n in range(172)if n not in order]
 print('fail',order,flush=True)
 cand=[]
 b0=coords[0]>0
 # Local direction from pairs of vertices follows the armhole.
 pairs=[(304,293),(287,289),(311,308),(308,2500),(353,311),(2504,2500),(307,2503)]if b0 else [(154,147),(155,145),(149,146),(157,146),(149,148),(141,154),(147,148)]
 for vi in sets:
  for target,source in pairs:
   dif=k.unit(V[:,target]-V[:,source])
   for size in [.25,-.25,.6,-.6,1.,-1.,1.55,-1.55,2.,-2.]:
    ss=0
    for r in order+rest:
     p=V[r].copy();p[vi]+=size*dif[r];ss+=score(p)
     if ss>1:break
    if ss<=1:cand.append((ss,len(vi)*size**2,vi,target,source,size))
 print('rank',sorted(cand)[:9],flush=True)
search([-129,-58,1278],[[147],[146],[148],[154],[147,141],[147,141,150],[146,148],[146,154,148],[145,147],[146,145]])
search([129,-52,1274],[[2502],[2503],[311],[2505],[2504],[2503,2501],[2500,2502],[2502,2505],[2500,2502,2505],[2503,2504],[2503,2504,2501],[2500,2499,2502,2505]])

