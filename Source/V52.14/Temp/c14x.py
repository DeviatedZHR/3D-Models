import sys,os
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'))
sys.dont_write_bytecode=True
from core14 import *
s=source()['U1'];activate(s,0);ob=ids(s)

o=ob['0939'];m=o.data
print([k.name for k in m.uv_layers]);print([(a.name,a.data_type,a.domain) for a in m.attributes]);print([(g.name,g.index)for g in o.vertex_groups if 'Arm' in g.name or 'Fore' in g.name])
for f in [0,1,37,120,130,171]:
 activate(s,f);print(f,[(k.name,round(k.value,3))for k in m.shape_keys.key_blocks if k.value>.02])
from sleeve12 import points,mesh
for f in [0,171]:
 activate(s,f)
 for n in ['0938','0939','0941','0942']:
  o=ob[n]; print(f,n,np.max(abs(points(mesh(o))-np.array([v.co for v in o.data.vertices])*1000)))

