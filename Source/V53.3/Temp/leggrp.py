from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root.parent/'V53.2/Tools'),str(root/'Tools')]
sys.dont_write_bytecode=True
from core532 import *
rr.load(P)
sc=next(s for s in B.scenes if s['trial']=='R1');activate(sc,0)
ob=ids(sc)
o=ob['0960'];m=o.data
p=morph10.coords(m.vertices);q=morph10.coords(m.shape_keys.key_blocks[-1].data)
mask=(p[:,0]<-93)&(p[:,2]>411)
print(np.column_stack((p[mask],q[mask]-p[mask])).round(2))
d=m.shape_keys.animation_data.drivers[0].driver.variables[0].targets[0]
print(d.transform_type,d.transform_space,d.rotation_mode)
