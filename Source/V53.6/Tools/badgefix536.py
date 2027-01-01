import bpy
def move(o,src,probe,v,bias,maxmove):
 if o.modifiers.get('V53.6 · 饰件支点避让'):return
 m=o.modifiers.new('V53.6 · 饰件支点避让','NODES')
 g=m.node_group=bpy.data.node_groups.new('V53.6 · 支点 / '+o.name,'GeometryNodeTree')
 for io in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 link=g.links.new
 def node(t,x,y):
  n=g.nodes.new(t);n.location=(x,y);return n
 geo=node('NodeGroupInput',-1100,210).outputs[0]
 ref=node('GeometryNodeObjectInfo',-840,100);ref.transform_space='RELATIVE';ref.inputs['Object'].default_value=src
 pos=node('GeometryNodeInputPosition',-1100,-50).outputs[0]
 probe_node=node('GeometryNodeSampleIndex',-820,-240);probe_node.data_type='FLOAT_VECTOR'
 link(geo,probe_node.inputs['Geometry']);link(pos,probe_node.inputs['Value']);probe_node.inputs['Index'].default_value=probe
 near=node('GeometryNodeProximity',-550,110);near.target_element='FACES'
 link(ref.outputs['Geometry'],near.inputs['Geometry']);link(probe_node.outputs['Value'],near.inputs['Sample Position'])
 delta=node('ShaderNodeMapRange',-300,140);delta.interpolation_type='SMOOTHERSTEP';delta.clamp=True
 link(near.outputs['Distance'],delta.inputs['Value'])
 delta.inputs['From Min'].default_value=bias*.001;delta.inputs['From Max'].default_value=(bias+1.65)*.001
 delta.inputs['To Min'].default_value=maxmove*.001;delta.inputs['To Max'].default_value=0.
 vm=node('ShaderNodeVectorMath',-35,140);vm.operation='SCALE';vm.inputs[0].default_value=v;link(delta.outputs[0],vm.inputs['Scale'])
 sp=node('GeometryNodeSetPosition',200,250);link(geo,sp.inputs['Geometry']);link(vm.outputs[0],sp.inputs['Offset'])
 link(sp.outputs[0],node('NodeGroupOutput',450,240).inputs[0])
def apply(oo):
 move(oo['0958'],oo['0940'],280,(-.85,-.16,.49),1.45,2.45)
 move(oo['0954'],oo['0939'],190,(.22,-.68,.70),1.1,2.3)
