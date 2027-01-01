from pathlib import Path
import sys
root=Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53.2/Tools')];sys.dont_write_bytecode=True
from core531 import *
from sleeve12 import points,spin,mesh,frame
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='Q1');activate(sc,171)
ob=ids(sc);o=ob['0972'];m=o.data;sk=m.shape_keys
a=ob['0940'].data.shape_keys

for t in a.animation_data.drivers:
 if ' L' in t.data_path:print(t.data_path,t.driver.expression)
for i in [0,1,13,20,25,30,37,56,85,120,125,130,140,145,150,155,160,171]:
 frame(sc,i)
 print(i,[(q.name,round(q.value,3)) for q in a.key_blocks if q.value>.01])
