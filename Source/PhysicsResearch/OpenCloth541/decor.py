import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verify as m
import numpy as np
m.init()
for n in sys.argv[sys.argv.index('--')+1:]:
 st,en=m.setup(n)
 for fr in range(max(0,st),en+1):
  d={k:m.tree(*m.raw(k,fr))for k in ['side','turn','mid','flap']}
  for k in m.C:
   v,f=m.patch(k,*m.projected(n,fr,k),1035.)
   a=m.tree(v,f)
   for r,b in d.items():
    p=a.overlap(b)
    if p:
     print(n,fr,k,r,len(p),f[p[0][0]],m.raw(r,fr)[1][p[0][1]],m.full[k]['p'][-1,np.unique(f[[u[0]for u in p]]),2].min().round(1))