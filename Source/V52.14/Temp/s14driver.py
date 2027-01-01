from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core14 import *
sc=source()['U1'];o=ids(sc)
for i in (0,1,37,85,120,130,140,150,160,171):
 activate(sc,i)
 print(i,[(k.name,round(k.value,2))for k in o['0939'].data.shape_keys.key_blocks if k.value>.001])
for d in o['0939'].data.shape_keys.animation_data.drivers:
 print(d.data_path,d.driver.expression)

