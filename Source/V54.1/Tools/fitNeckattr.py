from pathlib import Path
import sys,numpy as np,bpy
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R/'Tools'))
from base541 import b16,load541,C,out
import fitNeck
s,o=load541('B1',out)
fitNeck.apply(s,o)
m=o['0937'];dg=C.evaluated_depsgraph_get()
me=m.evaluated_get(dg).data
print('attributes',[(a.name,a.data_type,a.domain)for a in me.attributes])
print('UV',[(l.name,l.active,l.active_render)for l in me.uv_layers])
p,f=b16.geom(m,dg);ids=np.array([it.vertex_index for it in me.loops]);idx=np.array([a.loops[:] for a in me.loop_triangles])
data={'p':p,'f':f,'ids':ids,'idx':idx}
for l in me.uv_layers:data[l.name]=np.array([a.uv[:]for a in l.data])
for a in me.attributes:
 if a.data_type=='FLOAT_VECTOR':data['a_'+a.name]=np.array([b.vector[:] for b in a.data])
m=m.data.materials[0]
print('material',m.name)
for n in m.node_tree.nodes:
 if n.name in ('Separate XYZ.001','Math.003','Math.004','Map Range.008','Math.005','Math.006','Mix (Legacy).009','Mix (Legacy).010'):
  print(n.name,n.type,getattr(n,'operation',''),getattr(n,'interpolation_type',''),[(i.name,i.links[0].from_socket.name if i.links else str(getattr(i,'default_value',0)))for i in n.inputs],flush=True)
