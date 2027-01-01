import bpy
g=bpy.data.node_groups.new('test','GeometryNodeTree')
for name in [x for x in dir(bpy.types) if 'Normal' in x and 'GeometryNode' in x]:
 n=g.nodes.new(name);print(name,[(i.name,i.type,i.enabled)for i in n.inputs],[(a.name,a.type)for a in n.outputs])
 for a in n.bl_rna.properties:
  if a.type=='ENUM'and not a.is_readonly:print(a.identifier,[v.identifier for v in a.enum_items])
