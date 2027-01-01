import bpy
g=bpy.data.node_groups.new("s",'GeometryNodeTree')
for nd in ['GeometryNodeAttributeStatistic','GeometryNodeProximity','GeometryNodeSampleNearestSurface','GeometryNodeObjectInfo']:
 n=g.nodes.new(nd)
 if hasattr(n,'data_type'):n.data_type='FLOAT_VECTOR'
 print(nd,list(n.inputs.keys()),list(n.outputs.keys()))

