from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from test import *
import pose529,sleeve529,shim
for j in [3,2,1]:
 load();sc=setup('AR2')
 if j:c.apply(sc,j)
 if j:shim.apply(sc)
 sleeve529.setup(sc)
 for frame in [1,13,25,37,85,6,18,30,34,100]:
  pose529.apply_pose(sc,frame)
  m=test.meshdata(sc);p=test.panels(m)
  hits=test.contacts(m,{'Metal','Seat','Pin'})
  print(j,frame,hits['hits'],{n:len(v)for n,v in p.items()},flush=True)
  for n,v in p.items():
   a,b=n.split('/')
   g=m[a][0][m[a][1][np.array(v)[:,0]]].mean(1)*[1e3,-1e3,1e3]
   print(n,g.min(0).round(2),g.max(0).round(2),g.mean(0).round(2),flush=True)
  for n,ex in hits['examples'].items():print(n,ex[:2],flush=True)

