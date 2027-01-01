"""Keep four folded facing points outside the side seam on the positive X side."""
from base5311 import bpy,np
def apply(sc,oo,src):
 ob=oo['0940'];ids=[2502,2505,2507,2500]
 m=ob.data;pair=np.arange(len(m.vertices),dtype='i');pair[ids]=[2503,2504,2506,2501];pair-=np.arange(len(pair),dtype='i')
 att=m.attributes.new('foldmate','INT','POINT');att.data.foreach_set('value',pair)
 mask=m.attributes.new('foldlimit','FLOAT','POINT');w=np.zeros(len(pair),'f');w[ids]=1.;mask.data.foreach_set('value',w)
 g=bpy.data.node_groups.new('V53.11 · 侧缝折边顺序','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(ty,x,y):
  no=g.nodes.new(ty);no.location=(210*x,220*y);return no
 link=g.links.new
 a=node('ShaderNodeValue',-4,-2);a.label='双侧髋屈较小角'
 dr=a.outputs[0].driver_add('default_value').driver;dr.type='SCRIPTED'
 for name,side in zip(['l','r'],['左','右']):
  v=dr.variables.new();v.name=name;v.type='ROTATION_DIFF'
  for tg,b in zip(v.targets,[side+'足D','下半身']):tg.id=src;tg.bone_target=b
 dr.expression='min(l,r)'
 k=node('ShaderNodeMapRange',-3,-2);k.interpolation_type='SMOOTHSTEP';k.clamp=True
 link(a.outputs[0],k.inputs[0]);k.inputs[1].default_value=.23;k.inputs[2].default_value=.395
 index=node('GeometryNodeInputNamedAttribute',-5,2);index.data_type='INT';index.inputs['Name'].default_value='foldmate'
 wt=node('GeometryNodeInputNamedAttribute',-3,-1);wt.data_type='FLOAT';wt.inputs['Name'].default_value='foldlimit'
 pos=node('GeometryNodeInputPosition',-6,1);sep=node('ShaderNodeSeparateXYZ',-5,1)
 link(pos.outputs[0],sep.inputs[0])
 take=node('GeometryNodeFieldAtIndex',-4,2);take.data_type='FLOAT';take.domain='POINT'
 idx=node('GeometryNodeInputIndex',-6,3)
 shift=node('ShaderNodeMath',-4,3);shift.operation='ADD'
 link(idx.outputs[0],shift.inputs[0]);link(index.outputs[0],shift.inputs[1])
 link(shift.outputs[0],take.inputs['Index']);link(sep.outputs[0],take.inputs['Value'])
 def calc(f,x,y,b,c):
  n=node('ShaderNodeMath',x,y);n.operation=f;link(b,n.inputs[0])
  if type(c)==float:n.inputs[1].default_value=c
  else:link(c,n.inputs[1])
  return n.outputs[0]
 delta=calc('SUBTRACT',-3,2,take.outputs['Value'],sep.outputs[0])
 err=calc('MAXIMUM',-1,2,calc('ADD',-2,2,delta,.00024),0.)
 mult=calc('MULTIPLY',0,1,err,calc('MULTIPLY',-1,-1,wt.outputs[0],k.outputs[0]))
 xyz=node('ShaderNodeCombineXYZ',1,1);link(mult,xyz.inputs[0])
 st=node('GeometryNodeSetPosition',2,2);link(node('NodeGroupInput',1,3).outputs[0],st.inputs[0]);link(xyz.outputs[0],st.inputs['Offset']);link(st.outputs[0],node('NodeGroupOutput',3,2).inputs[0])
 ob.modifiers.new('侧缝内折保护','NODES').node_group=g;ob.update_tag()
