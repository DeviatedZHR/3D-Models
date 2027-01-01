import sys
sys.path.insert(0,'D:/model/V53.2/Tools')
from core532 import *
sc=source()['Q1'];ob=ids(sc)
for n in ['Dress','0940','0953','Cascade','Middle','Turn']:
 o=ob[n];m=o.data
 if m.shape_keys==None:print(n,'none');continue
 for f in [0,140,150,160]:
  activate(sc,f)
  print(n,f,[(k.name,round(k.value,3))for k in m.shape_keys.key_blocks if k.value>.0001])
