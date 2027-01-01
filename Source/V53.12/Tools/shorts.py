"""V53.12 safety shorts. Cooperative hip-angle drivers act after skinning.
All fields are editable in the object point attributes; no frame index or cache required.
"""
from pathlib import Path
import numpy as np,bpy
def apply(sc,oo,src):
 ob=oo['0973'];m=ob.data
 offsets=np.load(Path(__file__).with_name('shorts.npy'))
 assert offsets.shape==(3,len(m.vertices),3)
 g=bpy.data.node_groups.new('V53.12 · 安全裤局部应变修正','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(ty,x,y):
  no=g.nodes.new(ty);no.location=(195*x,205*y);return no
 link=g.links.new
 def driver(expr,label,y):
  a=node('ShaderNodeValue',-8,y);a.label=label
  dr=a.outputs[0].driver_add('default_value').driver;dr.type='SCRIPTED'
  for name,side in zip(['l','r'],['左','右']):
   v=dr.variables.new();v.name=name;v.type='ROTATION_DIFF'
   for tg,b in zip(v.targets,[side+'足D','下半身']):tg.id=src;tg.bone_target=b
  dr.expression=expr
  return a.outputs[0]
 def ramp(source,lo,hi,x,y):
  k=node('ShaderNodeMapRange',x,y);k.interpolation_type='SMOOTHSTEP';k.clamp=True
  link(source,k.inputs[0]);k.inputs[1].default_value=lo;k.inputs[2].default_value=hi
  return k.outputs[0]
 def prod(a,b,x,y):
  m=node('ShaderNodeMath',x,y);m.operation='MULTIPLY';link(a,m.inputs[0]);link(b,m.inputs[1]);return m.outputs[0]
 f=driver('min(l,r)','共同屈髋',0);diff=driver('l-r','双髋转角差',5);lt=driver('l','左髋',3)
 rates=[prod(ramp(diff,.05,.33,-6,5),ramp(lt,.12,.36,-6,3),-4,4),prod(ramp(f,.10,.72,-6,1),ramp(f,1.37,.72,-6,-1),-4,0),ramp(f,.72,1.37,-6,-3)]
 out=None
 for j,(a,field,label)in enumerate(zip(rates,offsets,['迈步','半蹲','坐姿'])):
  nam='V5312_shorts_'+str(j)
  att=m.attributes.new(nam,'FLOAT_VECTOR','POINT')
  att.data.foreach_set('vector',(field*.001).astype('f').ravel())
  pin=node('GeometryNodeInputNamedAttribute',-3,5-3*j);pin.data_type='FLOAT_VECTOR';pin.inputs['Name'].default_value=att.name
  mul=node('ShaderNodeVectorMath',-2,4-3*j);mul.operation='SCALE';mul.label=label
  link(a,mul.inputs[3]);link(pin.outputs[0],mul.inputs[0])
  if out is None:out=mul.outputs[0]
  else:
   add=node('ShaderNodeVectorMath',j-2,4-2*j);add.operation='ADD';link(out,add.inputs[0]);link(mul.outputs[0],add.inputs[1]);out=add.outputs[0]
 setp=node('GeometryNodeSetPosition',1,2);link(out,setp.inputs['Offset'])
 link(node('NodeGroupInput',0,3).outputs[0],setp.inputs[0]);link(setp.outputs[0],node('NodeGroupOutput',2,2).inputs[0])
 ob.modifiers.new('随髋屈曲分散腰边拉伸','NODES').node_group=g
 m.update();ob.update_tag();bpy.context.view_layer.update()

