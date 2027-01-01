import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
sc,t,oo=start()
modify(sc,oo,True)

for n,o in oo.items():
 for m in o.modifiers:
  if m.type!='NODES':continue
  for nd in m.node_group.nodes:
   if nd.type=='OBJECT_INFO' and nd.inputs[0].default_value in [oo[p]for p in ['0937','0938','0939','0940']]:
    print(n,m.name,nd.inputs[0].default_value.name)
    for nn in m.node_group.nodes:
     if nn.bl_idname=='GeometryNodeInputNamedAttribute':print('data',nn.inputs[0].default_value,nn.data_type,[(q.to_node.name,q.to_socket.name)for y in nn.outputs for q in y.links])
     if nn.type=='MATH':print('math',nn.operation,[x.default_value for x in nn.inputs if not x.is_linked])
for n in ['0937','0938','0939','0940']:track(oo[n])
maps={}
for fr in (0,171,37,130,163):
 activate(sc,fr);dg=C.evaluated_depsgraph_get()
 for n in ['0937','0938','0939','0940']:
  v,_,idx=indexed(oo[n],dg)
  print(fr,n,len(v),idx.max(),sum(maps.setdefault(n,idx)!=idx))
np.savez(U6/'badgemaps.npz',**maps)
