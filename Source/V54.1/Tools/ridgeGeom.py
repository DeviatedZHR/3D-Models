from pathlib import Path
import sys,numpy as np,bpy
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R/'Tools'))
from base541 import b16,load541,C,out
for tag in ('B1','A1'):
 s,o=load541(tag,out);b16.activate(s,171)
 m=o['0937'];dg=C.evaluated_depsgraph_get();p,f=b16.geom(m,dg);me=m.evaluated_get(dg).data
 print(tag,m.name,'M',len(me.vertices),me.has_custom_normals,[q.name for q in me.attributes],flush=True)
 print([(q.name,q.type,q.show_viewport) for q in m.modifiers])
 np.savez(T/f'ridgeGeom{tag}.npz',p=p,f=f,n=np.asarray([a.normal[:] for a in me.vertices]),a=np.asarray([x.vector[:]for x in me.attributes['V523_Roll'].data]),fN=np.array([a.vector[:] for a in me.corner_normals]),l=np.array([x.vertex_index for x in me.loops]))
 if tag=='B1':
  for n in m.data.materials[0].node_tree.nodes:
   desc=[]
   for x in n.inputs:
    if x.is_linked:desc.append(f'{x.name}:@{x.links[0].from_node.name}/{x.links[0].from_socket.name}')
    elif not x.is_unavailable and hasattr(x,'default_value'):
     v=x.default_value;desc.append(f'{x.name}:{round(v,5) if isinstance(v,(int,float)) else str(v)[:25]}')
   print(n.name,n.type,getattr(n,'operation',''),getattr(n,'attribute_name',''),' '.join(desc)[:280])

