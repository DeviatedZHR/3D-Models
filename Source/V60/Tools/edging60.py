"""Bind the ten feather veins and thirty edge strips to their vane's animated bend field."""
def install_edging60():
 import numpy as np
 groups={}
 for i in (612,635,658,681,704,729,752,775,798,821):
  vane=obj(f'{i:04d}')
  bone=next(v.name for v in vane.vertex_groups if v.name.startswith('V36-Wing-'))
  name='V60 · 腰羽渐弯 '+bone.split('Wing-')[1]
  group=next(m.node_group for m in vane.modifiers if m.type=='NODES' and m.node_group and m.node_group.name.startswith(name))
  for off in (1,2,21,22):
   oid=f'{i+off:04d}';edge=obj(oid)
   assert not edge.hide_render and bone in edge.vertex_groups,oid
   assert np.allclose(edge.matrix_world,vane.matrix_world,atol=1.e-6),oid
   if not any(m.type=='NODES' and m.node_group==group for m in edge.modifiers):
    md=edge.modifiers.new(group.name,'NODES');md.node_group=group
   groups.setdefault(group.name,[]).append(oid)
 assert len(groups)==4 and sum(map(len,groups.values()))==40
 return dict(veins=10,edges=30,shared_fields=groups)
