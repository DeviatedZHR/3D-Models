"""Keep the white underdress clear in deep rotating strides and when far from the origin."""
def install_sweep(s):
 import bpy
 dress=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
 skin=next(o for o in s.objects if o.name.startswith('K2 / 0972.') and not o.hide_render)
 title='S1 · 内裙后幅与后背净空'
 assert not dress.modifiers.get(title)
 g=bpy.data.node_groups.new(title,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 rows={}
 def node(typ,col,label):
  n=g.nodes.new(typ);k=rows.get(col,0);rows[col]=k+1;n.location=(220*col,550-330*k);n.width=182;n.label=label
  return n
 def bind(n,k,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 def op(mode,col,x,y=None):
  n=node('ShaderNodeMath',col,mode);n.operation=mode;bind(n,0,x)
  if y is not None:bind(n,1,y)
  return n.outputs[0]
 def mul(col,*args):
  x=args[0]
  for k,v in enumerate(args[1:]):x=op('MULTIPLY',col+k,x,v)
  return x
 def ramp(col,x,a,b,lab):
  n=node('ShaderNodeMapRange',col,lab);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
  for i,v in enumerate((x,a,b,0.,1.)):bind(n,i,v)
  return n.outputs[0]
 geo=node('NodeGroupInput',0,'白裙与内搭').outputs[0]
 src=node('GeometryNodeObjectInfo',0,'人体');src.transform_space='RELATIVE';bind(src,'Object',skin)
 p=node('GeometryNodeInputPosition',0,'变形后').outputs[0]
 attr=node('GeometryNodeInputNamedAttribute',0,'原始裁片');attr.data_type='FLOAT_VECTOR';bind(attr,'Name','P1_garment')
 split=node('ShaderNodeSeparateXYZ',1,'分区');bind(split,0,attr.outputs['Attribute'])
 x,y,z=split.outputs
 prox=node('GeometryNodeProximity',1,'裙面到身体');prox.target_element='FACES'
 bind(prox,0,src.outputs['Geometry']);bind(prox,'Sample Position',p)
 # Ease both back quarters using the same spatial pressure, with a smooth lateral falloff.
 ax=op('ABSOLUTE',2,x)
 zone=mul(4,ramp(3,y,.022,.062,'后片'),ramp(3,z,.805,.887,'下摆上沿'),ramp(3,z,1.011,.941,'腰以下'),
          ramp(3,ax,.038,.102,'后侧'),ramp(3,ax,.202,.149,'侧褶渐退'))
 press=ramp(2,prox.outputs['Distance'],.009,.003,'内裙净空')
 blur=node('GeometryNodeBlurAttribute',3,'邻域压力');blur.data_type='FLOAT';bind(blur,'Value',press);bind(blur,'Iterations',1);bind(blur,'Weight',.62)
 lower=mul(8,zone,op('MAXIMUM',4,press,blur.outputs['Value']),.0026)
 # The upper backing nearly coincides with the body. Add 0.032 mm normal allowance
 # in reference space so a long translation does not consume the submicron gap.
 upper=mul(5,ramp(4,y,.018,.043,'后背'),ramp(4,z,1.17,1.24,'上身'),.000032)
 front=mul(5,ramp(4,y,-.008,-.033,'胸侧面'),ramp(4,z,1.20,1.25,'上沿'),ramp(4,ax,.012,.044,'胸侧'),op('SIGN',4,x),.000022)
 shift=node('ShaderNodeCombineXYZ',11,'向后放松');bind(shift,1,op('ADD',10,lower,upper))
 bind(shift,0,front)
 out=node('GeometryNodeSetPosition',12,'内裙');bind(out,'Geometry',geo);bind(out,'Offset',shift.outputs[0])
 bind(node('NodeGroupOutput',13,'输出'),0,out.outputs[0])
 dress.modifiers.new(title,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=title,skin=skin.name,lower_mm=2.6,pressure_mm=[9.,3.],backing_mm=.032,front_mm=.022)
