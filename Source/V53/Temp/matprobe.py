import sys
sys.path.insert(0,'D:/model/V53/Tools')
from core53 import *
rr.load(P)
o=ids(next(sc for sc in B.scenes if sc['trial']=='P3'))['Dress']
m=o.data
print('mats',[(i,t.name,sum(k.material_index==i for k in m.polygons)) for i,t in enumerate(m.materials)],list(m.uv_layers.keys()),m.color_attributes.keys())
for ma in m.materials:
 print(ma.name,[(n.name,n.type)for n in ma.node_tree.nodes][:24])
