import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
sc,t,oo=start()
modify(sc,oo,True)

for fr in [171,0]:
 activate(sc,fr);dg=C.evaluated_depsgraph_get()
 for n,o in oo.items():
  v,f=geom(o,dg)
  if ((abs(v[:,0])>131)&(v[:,2]>1200)&(v[:,2]<1345)).any():
   print(fr,n,len(v),v.min(0).round().astype(int),v.max(0).round().astype(int),[(m.name,m.type)for m in o.modifiers],flush=True)
