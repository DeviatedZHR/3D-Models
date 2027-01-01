from pathlib import Path
import sys
root=Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53/Tools')];sys.dont_write_bytecode=True
from core53 import *
from sleeve12 import points,spin,mesh,frame
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='P3');activate(sc,171)
ob=ids(sc);o=ob['0972'];m=o.data;sk=m.shape_keys
print([(mod.name,mod.type) for mod in o.modifiers])
for j in [0,1,13,25,37,85,120,130,150,171]: 
 activate(sc,j);print(j,[(k.name,round(k.value,3))for k in sk.key_blocks if abs(k.value)>.01])
print(*[k.name for k in sk.key_blocks])