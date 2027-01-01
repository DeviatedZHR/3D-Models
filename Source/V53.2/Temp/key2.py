import sys
sys.path.insert(0,'D:/model/V53.2/Tools')
from core532 import *
sc=source()['Q1'];ob=ids(sc);keys=ob['Dress'].data.shape_keys
for drv in keys.animation_data.drivers:
 if '白裙' in drv.data_path:print(drv.data_path,drv.driver.expression,[(v.name,v.type,v.targets[0].bone_target,v.targets[0].data_path) for v in drv.driver.variables])
for f in range(135,171,2):
 activate(sc,f)
 print(f,[round(k.value,2) for k in keys.key_blocks if '白裙'in k.name])
