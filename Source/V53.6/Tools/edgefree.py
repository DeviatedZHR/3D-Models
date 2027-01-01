import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from probe536 import *
c=np.load(U6/'co2.npz');V=c['p'];T=c['f']
vv=k.v[k.lab=='0940']
def search(coords,samples):
 ids=np.unique(T[0][np.isin(T[0],samples).any(1)])
 f=T[0][np.min(k.lens(vv[T[0]]-coords),axis=1)<45]
 print('sets',ids,flush=True)
 def score(p,i):
  z=selfcheck(tree(p,f),f)
  return len(z)
 order=[n for n in range(172) if score(V[n],n)>0]
 print('fail',order,flush=True)
 rest=[n for n in range(172)if n not in order]
 cand=[]
 for vi in ids:
  if not np.isin(vi,samples):continue
  neigh=np.unique(f[(f==vi).any(1)])
  neigh=neigh[neigh!=vi]
  diff=(V[:,neigh].mean(1)-V[:,vi])
  for target in [None]+neigh.tolist():
   vec=V[:,target]-V[:,vi] if target is not None else diff
   for size in [.05,-.055,.105,-.107,.18,.247,.35,-.21,.52]:
    if max(k.lens(vec[order]))*abs(size)>3:continue
    ss=0
    for r in order:
     p=V[r].copy();p[vi]+=size*vec[r];ss+=score(p,r)
     if ss>=2:break
    if ss>=2:continue
    for r in rest:
     p=V[r].copy();p[vi]+=size*vec[r];ss+=score(p,r)
     if ss>=2:break
    if ss<2:
     cand.append((ss,round(float(max(k.lens(vec))*abs(size)),4),int(vi),str(target),size))
 print('rank',sorted(cand)[:8],flush=True)
search([-129,-58,1278],[141,145,146,147,148,149,150,154])
search([129,-52,1274],[307,311,353,2500,2501,2502,2503,2504,2505])

