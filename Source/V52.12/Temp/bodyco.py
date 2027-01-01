import sys
from pathlib import Path
sys.dont_write_bytecode=True
sys.path[:0]=[str(Path.cwd().parent/'V52.11/Tools'),str(Path.cwd()/'Tools')]
from core11 import *
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='B3');activate(sc,0);ob=ids(sc);ar=rigof(sc)
o=ob['0972'];m=o.data
import body12
body12.apply(sc,ob)
p=body12._p(m.vertices);b=body12._p(m.shape_keys.key_blocks[0].data)
for v in (p,b):
 r=v[(v[:,0]>0)&(abs(v[:,2]-622.8)<.1)]
 print(r[:5],np.linalg.norm(r-np.roll(r,1,axis=0),axis=1).round(1))
print(abs(p-b).max())
for i in ['v5212_source0972','v47_old_index']:
 k=np.empty(len(m.vertices),'i');m.attributes[i].data.foreach_get('value',k)
 print(i,k[(p[:,0]>0)&(abs(p[:,2]-622.8)<.1)])

