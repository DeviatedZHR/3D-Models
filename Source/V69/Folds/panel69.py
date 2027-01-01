"""Binding-space limit for the X2 outer skirt seat field. In-memory only."""
def install_panel69():
 import bpy
 coat=next(o for o in bpy.context.scene.objects if o.name.startswith('K2 / 0940.'))
 mod=next(m for m in coat.modifiers if m.name.startswith('V53.11 · 裙片与座面'))
 # Seven garments share the source tree. Keep drivers through ID.copy() and
 # never install the outer-panel input on other users of this node group.
 base=mod.node_group
 group=base.copy()
 mod.node_group=group
 assert group!=base and group.users==1
 assert len(coat.data.vertices)==2561
 tag='KS69_seat_support'
 def weight(v):
  z=(coat.matrix_world@v.co).z
  q=max(0.,min(1.,(1.148-z)/.093))
  return q*q*(3.-2.*q)
 assert coat.data.attributes.get(tag) is None
 attr=coat.data.attributes.new(tag,'FLOAT','POINT')
 w=[weight(v)for v in coat.data.vertices]
 assert min(w)==0. and max(w)==1.
 attr.data.foreach_set('value',w)
 # The seat field used current hip-relative height to select every panel.
 # Attenuate by immutable rest height as well, before later lapel constraints.
 move=next(n for n in group.nodes if n.bl_idname=='GeometryNodeSetPosition')
 plug=move.inputs['Offset']
 old=plug.links[0].from_socket
 bind=group.nodes.new('GeometryNodeInputNamedAttribute')
 bind.data_type='FLOAT';bind.inputs['Name'].default_value=tag;bind.label='V69 · 座面适用范围'
 mul=group.nodes.new('ShaderNodeVectorMath')
 mul.operation='SCALE';mul.label='V69 · 限于腰下裙片'
 group.links.new(old,mul.inputs[0])
 group.links.new(bind.outputs['Attribute'],mul.inputs['Scale'])
 group.links.new(mul.outputs[0],plug)
 coat.data.update()
 bpy.context.view_layer.update()
 return dict(vertices=len(w),active=sum(x>0 for x in w),region_m=[1.055,1.148])
install_panel69()
