"""Ease between the two real cloth layers. Sample current outer panel landmarks
against the lining. Distribute the missing clearance over each cut panel in rest
space. No time socket or additional action data are used."""
def install_bodice(s):
 import bpy
 outer=next(o for o in s.objects if o.name.startswith('K2 / 0940.') and not o.hide_render)
 cloth=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
 name='S1 · 里外衣片净空'
 assert not outer.modifiers.get(name)
 g=bpy.data.node_groups.new(name,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 rows={}
 def node(typ,col,label):
  n=g.nodes.new(typ);i=rows.get(col,0);rows[col]=i+1;n.location=(222*col,510-325*i);n.width=178;n.label=label
  return n
 def feed(n,k,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 def scalar(mode,col,a,b=None):
  n=node('ShaderNodeMath',col,mode);n.operation=mode;feed(n,0,a)
  if b is not None:feed(n,1,b)
  return n.outputs[0]
 def scale(col,*args):
  x=args[0]
  for k,y in enumerate(args[1:]):x=scalar('MULTIPLY',col+k,x,y)
  return x
 def ease(col,x,a,b,label):
  t=node('ShaderNodeMapRange',col,label);t.clamp=True;t.interpolation_type='SMOOTHSTEP'
  for k,v in enumerate((x,a,b,0.,1.)):feed(t,k,v)
  return t.outputs[0]
 def xyz(col,v):
  n=node('ShaderNodeSeparateXYZ',col,'分量');feed(n,0,v);return n.outputs
 geo=node('NodeGroupInput',0,'外衣').outputs[0]
 src=node('GeometryNodeObjectInfo',1,'完整白裙');src.transform_space='RELATIVE';feed(src,'Object',cloth)
 p=node('GeometryNodeInputPosition',0,'衣片坐标').outputs[0]
 idx=node('GeometryNodeInputIndex',0,'布点').outputs[0]
 attr=node('GeometryNodeInputNamedAttribute',0,'裁剪前位置');attr.data_type='FLOAT_VECTOR';feed(attr,'Name','P1_garment')
 x,y,z=xyz(1,attr.outputs['Attribute'])
 def pressure(i,axis,lo,hi,label):
  t=node('GeometryNodeSampleIndex',1,label);t.data_type='FLOAT_VECTOR';t.domain='POINT'
  feed(t,'Geometry',geo);feed(t,'Index',i);feed(t,'Value',p)
  prox=node('GeometryNodeProximity',2,label);prox.target_element='FACES'
  feed(prox,0,src.outputs['Geometry']);feed(prox,'Sample Position',t.outputs[0])
  dv=node('ShaderNodeVectorMath',3,'内外间距');dv.operation='SUBTRACT'
  feed(dv,0,t.outputs[0]);feed(dv,1,prox.outputs['Position'])
  v=xyz(4,dv.outputs[0])[axis]
  q=ease(5,v,lo,hi,label)
  local=ease(4,prox.outputs['Distance'],.021,.009,'远端关闭')
  return scale(6,q,local)
 def ids(values):
  v=[]
  for i in values:
   q=node('ShaderNodeMath',3,'胸侧缝 '+str(i));q.operation='COMPARE';feed(q,0,idx);feed(q,1,i);feed(q,2,.25)
   v.append(q.outputs[0])
  col=4
  while len(v)>1:
   v=[scalar('MAXIMUM',col,v[k],v[k+1]) if k+1<len(v) else v[k] for k in range(0,len(v),2)];col+=1
  return v[0]
 chest_r=scale(8,ids([133,136,137,139]),pressure(133,0,-.007,-.0037,'右胸侧压缩'),-.0025)
 chest_l=scale(8,ids([313,317,318,320,321,2240]),pressure(313,0,.0065,.0034,'左胸侧压缩'),.0025)
 seam=ease(3,scalar('ABSOLUTE',2,y),.082,.037,'侧褶')
 panel_r=scale(4,seam,ease(3,x,-.132,-.171,'右裙侧'),ease(3,z,1.00,.93,'裙侧渐变'))
 panel_l=scale(4,seam,ease(3,x,.124,.152,'左裙侧'),ease(3,z,1.056,1.0,'腰侧渐变'))
 right=scale(8,panel_r,pressure(741,0,-.0049,.0001,'右裙边内折'),-.0086)
 left=scale(8,panel_l,pressure(1259,0,.0040,.00175,'左侧腰压缩'),.00145)
 forward=scale(4,ease(3,x,-.084,-.121,'右开襟'),ease(3,y,-.116,-.15,'前襟'),ease(3,z,.929,.873,'前摆'))
 dy=scale(8,forward,pressure(665,1,-.008,-.0015,'前摆压缩'),-.0026)
 dx=scalar('ADD',11,scalar('ADD',10,chest_r,chest_l),scalar('ADD',10,right,left))
 vec=node('ShaderNodeCombineXYZ',12,'内外衣层之间的余量');feed(vec,0,dx);feed(vec,1,dy)
 out=node('GeometryNodeSetPosition',13,'局部放松');feed(out,'Geometry',geo);feed(out,'Offset',vec.outputs[0])
 feed(node('NodeGroupOutput',14,'输出'),0,out.outputs[0])
 outer.modifiers.new(name,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=name,source=cloth.name,panel=outer.name,probes=[133,313,741,1259,665],max_mm=[2.5,2.5,8.6,1.45,2.6])
