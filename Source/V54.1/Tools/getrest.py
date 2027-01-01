from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541()
for n in ('0955','0956','0941','0942'):
 ob=o[n];me=ob.data
 x=np.array([p.co[:] for p in me.vertices])*1000
 print(n, sorted(set((ob.vertex_groups[g.group].name,round(g.weight,4)) for i,p in enumerate(me.vertices) for g in p.groups if n!='0956' or 238<=i<695))[:17])
 print(ob.matrix_world,me.shape_keys)
 np.savez(ROOT541/f'Temp/rest{n}.npz',x=x,t=[t.vertices[:]for t in me.loop_triangles])
for n in ('Metal','Pin','Seat','0955','0612','0613','0000'):
 for m in o[n].data.materials:
  if not m:continue
  print(n,m.name,[(x.type,x.name,[(i.name,round(i.default_value,2),i.is_linked)for i in x.inputs if i.name in ('Roughness','Metallic','Fac')])for x in m.node_tree.nodes if x.type in ('BSDF_PRINCIPLED','MIX_SHADER','EMISSION','GROUP','NORMAL_MAP','BUMP')])

