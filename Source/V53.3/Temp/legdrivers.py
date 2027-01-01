from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root.parent/'V53.2/Tools'),str(root/'Tools')]
sys.dont_write_bytecode=True
from core532 import *
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='R1');activate(sc,0)
ob=ids(sc)
for o in [ob['0960'],ob['0966']]:
 print(o.name)
 a=o.data.shape_keys.animation_data
 if a:
  for dr in a.drivers:
   print(dr.data_path,dr.driver.expression,[(v.name,v.type,[j.bone_target for j in v.targets])for v in dr.driver.variables])
for i in range(135,171,2):
 activate(sc,i)
 print(i,[round(k.value,3)for k in ob['0960'].data.shape_keys.key_blocks])
