from pathlib import Path
import sys
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here.parents[1]/'Tools'),str(here)]
import assembly as A,trial2
A.curve529=trial2
from start529 import *
sc=original();srcs={s['trial']:s for s in B.scenes}
for j in [3,2,1]:
 inst=A.clone(sc,'J'+str(j))
 print(A.create(inst,srcs,j))
 for frame in [1,13,25,37,85,6,18,30,34,90,100,104]:
  inst.frame_set(frame);C.view_layer.update()
  m=v8.meshdata(inst);p=v8.panels(m)
  hits=v8.contacts(m,{'Metal','Seat','Pin'})
  print(j,frame,hits['hits'],{n:len(v)for n,v in p.items()},flush=True)
  for n,v in p.items():
   a,b=n.split('/')
   g=m[a][0][m[a][1][np.array(v)[:,0]]].mean(1)*[1e3,-1e3,1e3]
   print(n,g.min(0).round(2),g.max(0).round(2),g.mean(0).round(2),flush=True)
  for n,ex in hits['examples'].items():print(n,ex[:2],flush=True)

