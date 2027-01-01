"""Pose-based underarm ease. Keep bilateral strip anchors and their existing sampling.
The time gate isolates previous clips. Fit uses no per-frame offsets or animation keys.
"""
def seam555(s, first, last):
 import bpy
 assert s.get('trial') == 'B1' and s==bpy.context.scene and 354<first<last
 def item(i):return next(o for o in s.objects if o.get('id524')==i and o.type=='MESH' and not o.hide_render)
 coat=item('0940');skin=item('0972')
 dress=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
 name='V55.5 · 腋下侧缝余量'
 assert not coat.modifiers.get(name)
 group=bpy.data.node_groups.new(name,'GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 def node(typ,label,x,y,operation=None):
  t=group.nodes.new(typ);t.label=label;t.location=(x*205,y*235);t.width=178
  if operation:t.operation=operation
  return t
 def ln(n,i,socket):
  if isinstance(socket,bpy.types.NodeSocket):group.links.new(socket,n.inputs[i])
  else:n.inputs[i].default_value=socket
 def op(mode,a,b,x,y,vec=False,label=None):
  t=node('ShaderNodeVectorMath' if vec else 'ShaderNodeMath',label or mode,x,y,mode)
  ln(t,0,a)
  if b is not None:ln(t,'Scale' if mode=='SCALE' else 1,b)
  return t.outputs['Value' if vec and mode=='LENGTH' else 0]
 def ramp(v,lo,hi,a,b,x,y,label):
  t=node('ShaderNodeMapRange',label,x,y);t.interpolation_type='SMOOTHSTEP';t.clamp=True
  for idx,q in enumerate([v,lo,hi,a,b]):ln(t,idx,q)
  return t.outputs[0]
 geo=node('NodeGroupInput','外套上游',-1,2).outputs[0]
 out=node('NodeGroupOutput','保留接条跟随',12,2)
 ref=node('GeometryNodeInputNamedAttribute','原裁片坐标',0,-1);ref.data_type='FLOAT_VECTOR';ln(ref,'Name','U1_seamrest')
 edge=ref.outputs['Attribute']
 side=node('ShaderNodeSeparateXYZ','左右侧',1,0);ln(side,0,edge)
 sign=op('SIGN',side.outputs[0],None,2,0)
 dist=op('ABSOLUTE',edge,None,1,-1.5,True)
 dist=op('SUBTRACT',dist,(.141,0.,1.248),2,-1.5,True)
 dist=op('DIVIDE',dist,(.025,.043,.033),3,-1.5,True)
 dist=op('LENGTH',dist,None,4,-1.5,True)
 taper=ramp(dist,.65,1.50,-.0054,0,5,-1.5,'局部回收上限 5.4 mm')
 pos=node('GeometryNodeInputPosition','当前坐标',0,3).outputs[0]
 def sample(index,y):
  t=node('GeometryNodeSampleIndex','腋下锚点',1,y);t.data_type='FLOAT_VECTOR';t.domain='POINT'
  ln(t,'Geometry',geo);ln(t,'Value',pos);ln(t,'Index',index);return t.outputs['Value']
 axis=op('SUBTRACT',sample(2204,4),sample(73,2.4),2,3,True,'双侧腋下连线')
 axis_n=op('NORMALIZE',axis,None,3,4,True)
 span=op('LENGTH',axis,None,3,2.5,True)
 retain=ramp(span,.246,.268,1.,0.,4,2.5,'展臂时保留原裁片')
 tilt=node('ShaderNodeSeparateXYZ','两肩高差',4,4)
 ln(tilt,0,axis_n)
 quiet=op('MULTIPLY',tilt.outputs[2],sign,5,3,False,'垂臂一侧独立保留松量')
 retain=op('MAXIMUM',retain,ramp(quiet,-.115,-.018,1.,0.,6,3,'左右袖分开响应'),7,3)
 def near(o,lab,y):
  src=node('GeometryNodeObjectInfo',lab,0,y);src.transform_space='RELATIVE';ln(src,'Object',o)
  t=node('GeometryNodeProximity','表面净空',1,y);t.target_element='FACES'
  ln(t,'Geometry',src.outputs['Geometry'])
  return t.outputs['Distance']
 clearance=op('MINIMUM',near(skin,'人体',-3),near(dress,'内搭',-5),2,-3.5)
 gate=ramp(clearance,.001,.007,0.,1.,3,-3.5,'内层接近时减小回收')
 seconds=node('GeometryNodeInputSceneTime','旧片段隔离',0,-7).outputs['Frame']
 start=ramp(seconds,max(354,first-4),first,0.,1.,1,-7,'进入新片段')
 end=ramp(seconds,last,last+4,1.,0.,1,-9,'退出新片段')
 active=op('MULTIPLY',start,end,2,-7)
 v=op('MULTIPLY',taper,sign,6,0)
 for i,factor in enumerate([gate,retain,active]):v=op('MULTIPLY',v,factor,7+i,0)
 offset=op('SCALE',axis_n,v,10,1,True,'随躯干旋转')
 move=node('GeometryNodeSetPosition','腋下回收，袖片不动',11,2);ln(move,'Geometry',geo);ln(move,'Offset',offset);ln(out,0,move.outputs[0])
 md=coat.modifiers.new(name,'NODES');md.node_group=group
 bpy.context.view_layer.update()
 return {'modifier':name,'object':coat.name,'first':int(first),'last':int(last),'max_mm':5.4,'span_fade_mm':[246,268],'clearance_mm':[1,7],'archive_preserved_through':max(354,int(first-4))}

