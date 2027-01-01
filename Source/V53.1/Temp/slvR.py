import sys,pathlib
root=pathlib.Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53/Tools')]
from core53 import *
from sleeve12 import mesh,points,spin
from sleeve13 import coords
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='P3');activate(sc,0);ob=ids(sc)
for n in ['0938','0939']:
 o=ob[n];m=o.data;sk=m.shape_keys
 for j in [110,121,125,137,160,171]:
  activate(sc,j)
  print(n,j,[(k.name,round(k.value,3))for k in sk.key_blocks if abs(k.value)>.00001])
