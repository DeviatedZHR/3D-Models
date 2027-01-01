"""Use the measured relative shoulder slope to ease the raised collar and loaded side of the waist."""
def follow_roll(key,attr,anchor,size,offset,side):
 name='Q1 · '+('翻领随肩' if key=='0937' else '侧腰余量')
 g=bpy.data.node_groups.new(name,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 rows={}
 def node(typ,i,lab=''):
  n=g.nodes.new(typ);k=rows.get(i,0);rows[i]=k+1;n.location=(225*i,580-355*k);n.width=178;n.label=lab
  return n
 def bind(n,k,x):
  if isinstance(x,bpy.types.NodeSocket):g.links.new(x,n.inputs[k])
  else:n.inputs[k].default_value=x
 def op(typ,i,a,b=None,v=False):
  n=node('ShaderNodeVectorMath' if v else 'ShaderNodeMath',i);n.operation=typ
  bind(n,0,a)
  if b is not None:bind(n,1,b)
  return n.outputs['Value' if typ=='LENGTH' else 0]
 def ease(a,lo,hi,i,label):
  n=node('ShaderNodeMapRange',i,label);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
  for j,v in enumerate((a,lo,hi,0.,1.)):bind(n,j,v)
  return n.outputs[0]
 src=node('GeometryNodeObjectInfo',0,'实际肩线');src.transform_space='RELATIVE';bind(src,'Object',get('0972'))
 pos=node('GeometryNodeInputPosition',0).outputs[0]
 z=node('ShaderNodeSeparateXYZ',1);bind(z,0,pos)
 def pick(j):
  n=node('GeometryNodeSampleIndex',2,'锁骨下方');n.data_type='FLOAT';n.domain='POINT'
  bind(n,'Geometry',src.outputs['Geometry']);bind(n,'Value',z.outputs[2]);bind(n,'Index',j)
  return n.outputs[0]
 dz=op('SUBTRACT',3,pick(64),pick(1279))
 a=node('GeometryNodeInputNamedAttribute',0,'原始裁片');a.data_type='FLOAT_VECTOR';bind(a,'Name',attr)
 c=a.outputs['Attribute'];split=node('ShaderNodeSeparateXYZ',1);bind(split,0,c)
 sign=op('SIGN',2,split.outputs[0])
 mirror=node('ShaderNodeCombineXYZ',3);bind(mirror,0,sign);bind(mirror,1,1.);bind(mirror,2,1.)
 cross=op('MULTIPLY',4,dz,sign)
 factor=ease(cross,side*.001,side*.011,5,'受力侧')
 if key=='0937':factor=op('ADD',7,.78,op('MULTIPLY',6,factor,.22))
 coord=op('MULTIPLY',4,c,mirror.outputs[0],True)
 sep=op('SUBTRACT',5,coord,anchor,True)
 u=op('LENGTH',7,op('DIVIDE',6,sep,size,True),None,True)
 zone=ease(u,1.55,.63,8,'缝边过渡')
 new=ease(node('GeometryNodeInputSceneTime',6).outputs['Frame'],864,870,7,'保留原动作')
 gain=op('MULTIPLY',9,zone,op('MULTIPLY',8,factor,new))
 vec=op('MULTIPLY',7,mirror.outputs[0],offset,True)
 n=node('ShaderNodeVectorMath',10);n.operation='SCALE';bind(n,0,vec);bind(n,'Scale',gain)
 out=node('GeometryNodeSetPosition',11);bind(out,'Geometry',node('NodeGroupInput',10).outputs[0]);bind(out,'Offset',n.outputs[0])
 bind(node('NodeGroupOutput',12),0,out.outputs[0])
 get(key).modifiers.new(name,'NODES').node_group=g
follow_roll('0937','U1_seamrest',(.142,-.04,1.36),(.033,.036,.032),(0.,0.,.00575),1)
follow_roll('Dress','P1_garment',(.103,-.064,1.076),(.025,.024,.042),(.0012,-.00084,0.),-1)
