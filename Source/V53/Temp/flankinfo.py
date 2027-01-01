import sys,os
from pathlib import Path
sys.dont_write_bytecode=True
W=Path(__file__).resolve().parents[1];Q=W.parent/'V52.16'
sys.path[:0]=[str(Q/'Tools'),str(W/'Tools')]
from core16 import *
from sleeve12 import spin,mesh,points
import hits16
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='C3');ob=ids(sc);activate(sc,171)
for n in ['0938','0939','0940','0943']:
 o=ob[n];p=points(mesh(o));sel=(p[:,2]>=1150)&(p[:,2]<1290)&(abs(p[:,0])>110)&(abs(p[:,0])<155)
 print(n,len(p),[(m.name,m.type) for m in o.modifiers])
 print('keys',[(t.name,round(t.value,2)) for t in o.data.shape_keys.key_blocks if (t.value>0 or '529' in t.name)])
 for a in o.data.attributes:
  if a.name.startswith('pin50'):
   print(a.name,np.sum([a.data[i].value for i in np.flatnonzero(sel)]))
