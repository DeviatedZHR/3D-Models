import bpy
g=bpy.data.node_groups.new('probe','GeometryNodeTree')
for kind in ['GeometryNodeObjectInfo','GeometryNodeSampleIndex','GeometryNodeInputNamedAttribute','GeometryNodeInputPosition','GeometryNodeSetPosition','ShaderNodeVectorMath']:
 n=g.nodes.new(kind)
 if kind=='GeometryNodeSampleIndex':n.data_type='FLOAT_VECTOR'
 if kind=='GeometryNodeInputNamedAttribute':n.data_type='INT'
 if kind=='ShaderNodeVectorMath':n.operation='SCALE'
 print(kind,[(s.name,s.identifier,s.enabled)for s in n.inputs],[(s.name,s.identifier,s.enabled)for s in n.outputs],flush=True)

