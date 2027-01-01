"""Pose-driven coat clearance. Takes the real deformed side-panel compression as input.
Fixed-topology patch weights use U1_seamrest in metres and leave strip stitch anchors alone.
No per-frame corrections, scene handlers, external lookups or shape edits."""
def lining556(s):
 import bpy
 assert s==bpy.context.scene and s.get('trial')=='B1'
 coat=next(o for o in s.objects if o.type=='MESH' and o.get('id524')=='0940' and not o.hide_render)
 name='P1 · 内搭净空与后腋放量'
 assert not coat.modifiers.get(name)
 g=bpy.data.node_groups.new(name,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(typ,lab,x,y):
  t=g.nodes.new(typ);t.label=lab;t.location=(215*x,265*y);t.width=182
  return t
 def link(n,i,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[i])
  else:n.inputs[i].default_value=v
 def op(kind,a,b,x,y,vector=False,label=None):
  t=node('ShaderNodeVectorMath' if vector else 'ShaderNodeMath',label or kind,x,y);t.operation=kind
  link(t,0,a)
  if b is not None:link(t,'Scale' if kind=='SCALE' else 1,b)
  return t.outputs['Value' if kind=='LENGTH' else 0]
 def ramp(v,x0,x1,full,x,y,label):
  q=node('ShaderNodeMapRange',label,x,y);q.interpolation_type='SMOOTHSTEP';q.clamp=True
  for k,t in enumerate([v,x0,x1,full,0.]):link(q,k,t)
  return q.outputs[0]
 geo=node('NodeGroupInput','上游外套',0,1).outputs[0]
 ref=node('GeometryNodeInputNamedAttribute','原裁片坐标',0,-3);ref.data_type='FLOAT_VECTOR';link(ref,'Name','U1_seamrest')
 pos=node('GeometryNodeInputPosition','变形后坐标',0,3).outputs[0]
 y=node('ShaderNodeSeparateXYZ','沿胸廓前后轴',1,3);link(y,0,pos)
 def sample(idx,row):
  t=node('GeometryNodeSampleIndex','背侧锚点',2,row);t.data_type='FLOAT';t.domain='POINT'
  link(t,'Index',idx);link(t,'Geometry',geo);link(t,'Value',y.outputs[1])
  return t.outputs['Value']
 def drive(i,j,row,label):
  delta=op('SUBTRACT',sample(i,row+1),sample(j,row-.5),3,row)
  return ramp(delta,-.018,-.001,1.,4,row,label)
 R=drive(54,951,4,'右侧腋后压缩')
 L=drive(2088,2087,1,'左侧腋后压缩')
 x=node('ShaderNodeSeparateXYZ','裁片分侧',1,-2);link(x,0,ref.outputs['Attribute'])
 sign=op('SIGN',x.outputs[0],None,2,-2)
 left=op('MAXIMUM',sign,0.,3,-2)
 blend=op('ADD',R,op('MULTIPLY',left,op('SUBTRACT',L,R,5,2),6,2),7,3,False,'两侧独立响应')
 symmetric=op('MULTIPLY',ref.outputs['Attribute'],(1.,1.,1.),1,-4,True)
 mirror=node('ShaderNodeCombineXYZ','仅横轴镜像',3,-3);link(mirror,0,sign);link(mirror,1,1.);link(mirror,2,1.)
 coord=op('MULTIPLY',symmetric,mirror.outputs[0],4,-3,True)
 def zone(origin,size,r0,r1,full,row,lab):
  d=op('SUBTRACT',coord,origin,5,row,True)
  d=op('DIVIDE',d,size,6,row,True);d=op('LENGTH',d,None,7,row,True)
  return ramp(d,r0,r1,full,8,row,lab)
 back=zone((.097,.067,1.216),(.029,.024,.037),.71,1.56,.0065,1,'后背裁片余量')
 front=zone((.108,-.082,1.215),(.020,.026,.030),.65,1.35,.00095,-1,'腋下前侧过渡')
 fold=zone((.035,-.134,1.235),(.024,.016,.021),.71,1.56,.00054,-3,'胸前折边余量')
 back=op('MULTIPLY',back,blend,9,1);front=op('MULTIPLY',front,blend,9,-1)
 dx=op('MULTIPLY',op('ADD',back,front,10,1),sign,11,1)
 dy=op('SUBTRACT',op('SUBTRACT',op('MULTIPLY',back,.32,10,-.5),op('MULTIPLY',front,.60,10,-2),11,-1),fold,12,-1)
 vec=node('ShaderNodeCombineXYZ','局部净空',13,0);link(vec,0,dx);link(vec,1,dy)
 t=node('GeometryNodeSetPosition','局部放量',14,1);link(t,'Geometry',geo);link(t,'Offset',vec.outputs[0])
 link(node('NodeGroupOutput','外套输出',15,1),0,t.outputs[0])
 md=coat.modifiers.new(name,'NODES');md.node_group=g
 bpy.context.view_layer.update()
 return dict(name=name,driver='posterior armhole shear',anchor_samples=[[54,951],[2088,2087]],limits_mm=[6.5,.95,.54])
