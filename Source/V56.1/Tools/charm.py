"""Keep the raised waist ornament off the passing cuff. Follow the measured clearance, no time input."""
import bpy
def install_charm(s):
 def ob(k):return next(o for o in s.objects if o.name.startswith('K2 / '+k+'.') or o.name=='K2 / '+k)
 title='R1 · 侧饰让袖'
 g=bpy.data.node_groups.new(title,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(t,i,j,name):
  n=g.nodes.new(t);n.location=(210*i,300*j);n.width=175;n.label=name
  return n
 def link(n,k,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 def ramp(x,a,b,i,j,lab):
  n=node('ShaderNodeMapRange',i,j,lab);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for k,v in enumerate([x,a,b,0.,1.]):link(n,k,v)
  return n.outputs[0]
 def mul(a,b,i,j):
  n=node('ShaderNodeMath',i,j,'压力分配');n.operation='MULTIPLY';link(n,0,a);link(n,1,b);return n.outputs[0]
 geo=node('NodeGroupInput',0,0,'侧饰').outputs[0]
 pos=node('GeometryNodeInputPosition',0,1,'饰件位置').outputs[0]
 point=node('GeometryNodeSampleIndex',1,0,'外缘中心');point.data_type='FLOAT_VECTOR';point.domain='POINT'
 link(point,'Geometry',geo);link(point,'Value',pos);link(point,'Index',5158)
 p=point.outputs[0]
 src=node('GeometryNodeObjectInfo',1,2,'右袖口');src.transform_space='RELATIVE';link(src,'Object',ob('0942'))
 prox=node('GeometryNodeProximity',2,1,'距袖面');prox.target_element='FACES';link(prox,0,src.outputs['Geometry']);link(prox,'Sample Position',p)
 v=node('ShaderNodeVectorMath',3,1,'横向间距');v.operation='SUBTRACT';link(v,0,p);link(v,1,prox.outputs['Position'])
 x=node('ShaderNodeSeparateXYZ',4,1,'外缘余量');link(x,0,v.outputs[0])
 d=node('ShaderNodeVectorMath',3,-1,'到搭扣的距离');d.operation='DISTANCE';link(d,0,p);link(d,1,pos)
 q=ramp(d.outputs['Value'],.067,.026,4,-1,'链接处渐退')
 gate=ramp(prox.outputs['Distance'],.011,.005,4,0,'袖面靠近')
 hit=ramp(x.outputs[0],.00455,-.0014,5,1,'内收')
 amt=mul(mul(hit,.0063,6,1),mul(q,gate,5,-1),7,0)
 comb=node('ShaderNodeCombineXYZ',8,0,'侧饰避让');link(comb,0,amt)
 out=node('GeometryNodeSetPosition',9,0,'侧饰贴合');link(out,'Geometry',geo);link(out,'Offset',comb.outputs[0])
 link(node('NodeGroupOutput',10,0,'输出'),0,out.outputs[0])
 ob('0953').modifiers.new(title,'NODES').node_group=g
 return dict(centre=5158,max_mm=6.3,gate_mm=11.)
