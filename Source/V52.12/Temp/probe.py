import sys
sys.path.insert(0,'Tools')
from core12 import *
sc=source()['B3'];activate(sc,0)
for n,o in sorted(ids(sc).items()):
 m=o.data
 print(n,len(m.vertices),len(m.polygons),sum(len(p.vertices)==4 for p in m.polygons),len(m.shape_keys.key_blocks) if m.shape_keys else 0,','.join(x.type for x in o.modifiers),int(m.has_custom_normals),','.join(ma.name[:20]for ma in m.materials if ma)[:50])
print('size',[(i.name,i.size[:])for i in B.images][:15])

