"""The cuff facing can bridge a convex fold even when the two vertices clear it.
Use a soft minimum over the entire facing to move the trim with its supporting sleeve.
"""
import bpy
def install_wrists(s):
 def ob(key):return next(q for q in s.objects if q.name.startswith('K2 / '+key+'.') or q.name=='K2 / '+key)
 metal=next(m.node_group for m in ob('0953').modifiers if m.name.startswith('R1 · 侧饰'))
 limit=next(v for n in metal.nodes if n.type=='MATH'for v in n.inputs if not v.is_linked and abs(v.default_value-.0063)<1e-6)
 limit.default_value=.0081
 title='S1 · 反折边与腰褶净空'
 g=bpy.data.node_groups.new(title,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(t,i,j,name):
  n=g.nodes.new(t);n.location=(222*i,290*j);n.label=name;n.width=188
  return n
 def link(n,k,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 src=node('GeometryNodeObjectInfo',0,1,'外衣褶面');src.transform_space='RELATIVE';link(src,'Object',ob('0940'))
 p=node('GeometryNodeInputPosition',0,0,'袖口位置')
 prox=node('GeometryNodeProximity',1,1,'实际间距');prox.target_element='FACES'
 link(prox,0,src.outputs['Geometry']);link(prox,'Sample Position',p.outputs[0])
 ramp=node('ShaderNodeMapRange',2,1,'弧面余量');ramp.interpolation_type='SMOOTHSTEP';ramp.clamp=True
 for j,v in enumerate([prox.outputs['Distance'],.013,.001,0.,.0036]):link(ramp,j,v)
 pos=node('ShaderNodeCombineXYZ',3,1,'外侧释放');link(pos,0,ramp.outputs[0])
 geo=node('NodeGroupInput',3,0,'反折边')
 out=node('GeometryNodeSetPosition',4,0,'压褶');link(out,'Geometry',geo.outputs[0]);link(out,'Offset',pos.outputs[0])
 link(node('NodeGroupOutput',5,0,'输出'),0,out.outputs[0])
 ob('0941').modifiers.new(title,'NODES').node_group=g
 return dict(trim_max_mm=3.6,metal_max_mm=8.1)
