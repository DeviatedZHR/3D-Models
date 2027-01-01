from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from foldbase import *
from tension import s
D=dict(np.load(cacheF/'subcoat.npz'));cases=[]
for j in range(143*8,170*8+1):
 v=D[str(j)+'v'];t=D[str(j)+'t'];a=D[str(j)+'a']
 w=s(a,.79,1.38)+s(a,.23,.785)*s(a,1.316,.785)
 ctr=v[2504]
 t=t[(np.linalg.norm(v[t]-ctr,axis=2).min(1)<26)]
 cases.append((j,v,t,w))
for frac in [.8,.98,.6,.3,0]:
 for val in [.05,.24,.46,.8,1.1,1.6,2.,-.35,-.7]:
  hh=[]
  for j,v,t,w in cases:
   p=v.copy();ids=[2502,2505,2507,2500];pair=[2503,2504,2506,2501]
   u=min(1,w*4)
   p[ids,1]+=u*frac*(p[pair,1]-p[ids,1])
   p[ids,0]+=u*np.maximum(val+p[pair,0]-p[ids,0],0) if val>0 else u*np.minimum(val+p[pair,0]-p[ids,0],0)
   z=selfcheck(tree(p,t),t)
   if len(z):hh.append((j/8,len(z)))
  print(frac,val,len(hh),hh[:2],flush=True)
