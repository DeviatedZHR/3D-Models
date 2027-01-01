"""Right sleeve seam allowance from local deformation. Leave the lapel and original pin pairing untouched."""
def install_cap(s):
 import bpy
 sleeve=next(o for o in s.objects if o.name.startswith('K2 / 0939.') and not o.hide_render)
 name='T1 · 袖山折叠余量'
 assert not sleeve.modifiers.get(name)
 g=bpy.data.node_groups.new(name,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(t,x,y,lab):
  n=g.nodes.new(t);n.label=lab;n.location=(222*x,380*y);n.width=182
  return n
 def feed(n,k,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 src=node('NodeGroupInput',0,2,'袖筒').outputs[0]
 p=node('GeometryNodeInputPosition',0,1,'袖面实际位置').outputs[0]
 idx=node('GeometryNodeInputIndex',2,-1,'缝点').outputs[0]
 def point(i,y):
  n=node('GeometryNodeSampleIndex',1,y,'袖山 '+str(i));n.data_type='FLOAT_VECTOR';n.domain='POINT'
  feed(n,'Geometry',src);feed(n,'Value',p);feed(n,'Index',i)
  return n.outputs[0]
 a,b,c=point(710,2),point(748,1),point(745,0)
 def ramp(u,v,axis,x0,x1,y,label):
  d=node('ShaderNodeVectorMath',2,y,label);d.operation='SUBTRACT';feed(d,0,u);feed(d,1,v)
  q=node('ShaderNodeSeparateXYZ',3,y,'相对位置');feed(q,0,d.outputs[0])
  n=node('ShaderNodeMapRange',4,y,label);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for j,x in enumerate([q.outputs[axis],x0,x1,0.,1.]):feed(n,j,x)
  return n.outputs[0]
 def math(op,x,y,u,v,label):
  n=node('ShaderNodeMath',x,y,label);n.operation=op;feed(n,0,u);feed(n,1,v)
  if op=='COMPARE':feed(n,2,.25)
  return n.outputs[0]
 load=math('MULTIPLY',5,1,ramp(a,b,2,-.009,.001,2,'抬臂卷起'),ramp(b,c,1,-.005,-.0027,1,'前侧缝边压缩'),'袖山受压')
 allow=math('MAXIMUM',5,0,math('COMPARE',4,0,idx,743.,'第一缝点'),math('COMPARE',4,-1,idx,745.,'第二缝点'),'两处缝边')
 offset=(0.,-.0011,-.00165)
 delta=node('ShaderNodeVectorMath',6,1,'前下方展开');delta.operation='SCALE';feed(delta,0,offset);feed(delta,'Scale',load)
 move=node('GeometryNodeSetPosition',7,1,'保持接条同步');feed(move,'Geometry',src);feed(move,'Selection',allow);feed(move,'Offset',delta.outputs[0])
 feed(node('NodeGroupOutput',8,1,'输出'),0,move.outputs[0])
 sleeve.modifiers.new(name,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=name,moving=[743,745],connector=[156,158],offset_m=offset)
