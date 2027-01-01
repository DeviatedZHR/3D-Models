"""Pose-based underarm ease. Keep bilateral strip anchors and their existing sampling.
Fit uses no per-frame offsets or animation keys.
"""
def ease556(s,key):
 import bpy
 assert s.get('trial') == 'B1' and s==bpy.context.scene 
 def item(i):return next(o for o in s.objects if o.get('id524')==i and o.type=='MESH' and not o.hide_render)
 coat=item(key);skin=item('0972')
 dress=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
 name='P1 · 袖窿随动 / '+key
 if key=='0940':
  md=coat.modifiers.get('V55.5 · 腋下侧缝余量')
  if md:md.show_viewport=False;md.show_render=False
 limit=-.00525 if key=='0940' else .00235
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
 dist=op('DIVIDE',dist,(.027,.05,.037),3,-1.5,True)
 dist=op('LENGTH',dist,None,4,-1.5,True)
 taper=ramp(dist,.70,1.66,limit,0.,5,-1.5,'腋下分区松量')
 pos=node('GeometryNodeInputPosition','当前坐标',0,3).outputs[0]
 def near(o,lab,y):
  src=node('GeometryNodeObjectInfo',lab,0,y);src.transform_space='RELATIVE';ln(src,'Object',o)
  t=node('GeometryNodeProximity','表面净空',1,y);t.target_element='FACES'
  ln(t,'Geometry',src.outputs['Geometry'])
  return t.outputs['Distance']
 clearance=op('MINIMUM',near(skin,'人体',-3),near(dress,'内搭',-5),2,-3.5)
 gate=ramp(clearance,.001,.007,0.,1.,3,-3.5,'内层接近时减小回收')

 area=op('MULTIPLY',taper,sign,6,0)
 scale=op('MULTIPLY',area,gate,7,0)
 axes=node('ShaderNodeCombineXYZ','横向布料余量',8,0)
 ln(axes,0,scale)
 offset=axes.outputs[0]
 move=node('GeometryNodeSetPosition','按内搭净空分配让量',11,2);ln(move,'Geometry',geo);ln(move,'Offset',offset);ln(out,0,move.outputs[0])
 md=coat.modifiers.new(name,'NODES');md.node_group=group
 bpy.context.view_layer.update()
 return dict(layer=key,travel_mm=round(1000*limit,3))
def install556(s):return [ease556(s,k) for k in ('0940','0938','0939')]
