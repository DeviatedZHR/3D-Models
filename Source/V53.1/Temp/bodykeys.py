from pathlib import Path
import sys
root=Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53/Tools')];sys.dont_write_bytecode=True
from core53 import *
from sleeve12 import points,spin,mesh,frame
rr.load(root/"Temp/all1.blend");sc=next(s for s in B.scenes if s['trial']=='Q1');activate(sc,171)
ob=ids(sc);o=ob['0972'];m=o.data;sk=m.shape_keys
a=ob['0940'].data.shape_keys
for t in a.animation_data.drivers:
 if '外展上举' in t.data_path:print(t.data_path,t.driver.expression,[(v.name,v.type,v.targets[0].id.name,v.targets[0].data_path)for v in t.driver.variables])
for i in [0,1,13,20,25,30,37,56,85,120,130,150,171]:
 frame(sc,i)
 print(i,[q.value for q in a.key_blocks if '外展上举' in q.name])