import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd()/'Tools'),str(Path.cwd().parent/'V52.12/Tools')]
from core12 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='T1');activate(sc,0);ob=ids(sc);ar=rigof(sc)
import sleeve12 as sl

for fr in [0,1,13,37,120,130,150,160]:
 activate(sc,fr)
 print(fr,[(n,[(k.name,round(k.value,2))for k in ob[n].data.shape_keys.key_blocks if k.value]) for n in ('0938','0941')])
 o=ob['0938']
 if fr in (0,1):
  ix=[519,524]
  for md in reversed(o.modifiers):
   print(md.name,sl.points(sl.mesh(o))[ix].round(1));md.show_viewport=False;C.view_layer.update()
  print(sl.points(sl.mesh(o))[ix].round(1))
  for md in o.modifiers:md.show_viewport=True
  C.view_layer.update()
  for attr in o.data.attributes:
   if attr.domain=='POINT' and attr.data_type in ('FLOAT','INT'):
    t=np.array([i.value for i in attr.data]);print(attr.name,t.min(),t.max(),t[ix],len(np.flatnonzero(t)))

