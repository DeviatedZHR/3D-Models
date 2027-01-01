import bpy
n=bpy.data.node_groups.new('X','GeometryNodeTree')
for k in ['GeometryNodeSampleIndex','GeometryNodeInputNamedAttribute','GeometryNodeSampleNearestSurface','GeometryNodeObjectInfo','GeometryNodeSetPosition','ShaderNodeVectorMath']:
 a=n.nodes.new(k)
 if hasattr(a,'data_type'):a.data_type='FLOAT_VECTOR'
 if hasattr(a,'operation'):a.operation='SCALE'
 print(k,[(j,x.name,x.bl_idname)for j,x in enumerate(a.inputs)],[(j,x.name)for j,x in enumerate(a.outputs)])