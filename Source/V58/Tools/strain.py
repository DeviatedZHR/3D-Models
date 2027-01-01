"""Share excess extension across the adjacent ring, preserving the pinned seam chain."""
def install_strain(s,mode=0):
 import bpy
 def ob(k):return next(o for o in s.objects if o.name.startswith('K2 / '+k+'.') and not o.hide_render)
 panel=ob('0940')
 title='T1 · 腋下布长约束'
 g=bpy.data.node_groups.new(title,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 rows={}
 def node(t,i,label):
  n=g.nodes.new(t);j=rows.get(i,0);rows[i]=j+1;n.location=(220*i,500-326*j);n.width=178;n.label=label;return n
 def ln(n,k,x):
  if isinstance(x,bpy.types.NodeSocket):g.links.new(x,n.inputs[k])
  else:n.inputs[k].default_value=x
 geo=node('NodeGroupInput',0,'输入').outputs[0]
 p=node('GeometryNodeInputPosition',0,'实际位置').outputs[0]
 ids=node('GeometryNodeInputIndex',0,'点号').outputs[0]
 def sample(i,m=geo):
  n=node('GeometryNodeSampleIndex',1,'邻点 '+str(i));n.data_type='FLOAT_VECTOR';n.domain='POINT'
  for k,x in [('Geometry',m),('Value',p),('Index',i)]:ln(n,k,x)
  return n.outputs[0]
 def op(t,a,b,i,vec=False):
  n=node('ShaderNodeVectorMath'if vec else 'ShaderNodeMath',i,t);n.operation=t;ln(n,0,a)
  if b!=None:ln(n,'Scale' if t=='SCALE' else 1,b)
  return n.outputs['Value' if t=='LENGTH'else 0]
 offsets=[]
 def edge(i,j,base,points,m=geo):
  vec=op('SUBTRACT',sample(j,m),sample(i),2,True)
  d=op('LENGTH',vec,None,3,True)
  w=op('MAXIMUM',0.,op('SUBTRACT',d,base*.001,4),5)
  unit=op('NORMALIZE',vec,None,3,True)
  lut=node('GeometryNodeIndexSwitch',4,'受力区域');lut.data_type='FLOAT';ln(lut,'Index',ids)
  while len(lut.index_switch_items)<=max(points):lut.index_switch_items.new()
  for k,u in points.items():lut.inputs[k+1].default_value=u
  lut.hide=True
  offsets.append(op('SCALE',unit,op('MULTIPLY',w,lut.outputs[0],6),7,True))
 if mode&16:edge(54,953,18.,{54:.33,953:-.25,55:.13,943:.07,39:.06,33:-.10,951:-.055})
 if mode&32:
  src=node('GeometryNodeObjectInfo',0,'袖山');src.transform_space='RELATIVE';ln(src,'Object',ob('0938'))
  edge(2166,50,9.,{2166:.50,2167:.16,2163:.12,2165:.075},src.outputs['Geometry'])
 if mode&64:edge(133,139,45.,{133:.29,137:-.04,139:-.075,119:.065,132:.075})
 delta=offsets[0]
 for i,v in enumerate(offsets[1:]):delta=op('ADD',delta,v,8+i,True)
 out=node('GeometryNodeSetPosition',10,'分布拉力');ln(out,'Geometry',geo);ln(out,'Offset',delta)
 ln(node('NodeGroupOutput',11,'面片同步'),0,out.outputs[0])
 panel.modifiers.new(title,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=title,mode=mode)
