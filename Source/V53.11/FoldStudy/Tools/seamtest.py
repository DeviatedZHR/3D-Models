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
for val in [.1,.22,.4,.65,.9,1.2,-.1,-.22,-.4,-.65,-.9,-1.2]:
 for ids in [[2502,2505,2507],[2502,2505],[2502,2505,2507,2500],[2504,2503,2501,2506]]:
  hh=[]
  for j,v,t,w in cases:
   p=v.copy();p[ids,0]+=val*w
   z=selfcheck(tree(p,t),t)
   if len(z):hh.append((j/8,len(z)))
  print(val,ids,len(hh),hh[:2],flush=True)
