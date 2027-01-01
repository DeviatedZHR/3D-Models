import sys
sys.path.insert(0,'D:/model/V53.1/Tools')
from core531 import *
rr.load(U/'all3.blend')
sc=next(s for s in B.scenes if s['trial']=='Q1');o=ids(sc)['0940']
for f in [0,1,5,9,13,17,25,37,85,120,171]:
 activate(sc,f)
 print(f,[(k.name,round(k.value,2))for k in o.data.shape_keys.key_blocks if k.value>.01][:15])
