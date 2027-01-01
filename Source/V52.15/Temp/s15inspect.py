from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path.cwd()/'Tools'))
from core15 import *
from sleeve12 import points,mesh,spin
from sleeve13 import coords
import hits13 as hit
from mathutils.bvhtree import BVHTree
sc=source()['A2'];ob=ids(sc)
o=ob['0940'];m=o.data;k=m.shape_keys
print(list(a.name for a in m.attributes))
activate(sc,171)
v=points(mesh(o))
for z in [0,1,13,37,171,172,173,174]:
 activate(sc,z)
 print(z,[(a.name,round(a.value,4)) for a in k.key_blocks if a.value>.001])
print([x.name for x in k.key_blocks]);print([(x.data_path,x.driver.expression) for x in k.animation_data.drivers])
for i in np.where((np.abs(v[:,0])>100)&(v[:,1]<-25)&(v[:,1]>-100)&(v[:,2]>1160)&(v[:,2]<1260))[0]:
 print(i,v[i].round(2),m.attributes['pin50_2'].data[i].value)

