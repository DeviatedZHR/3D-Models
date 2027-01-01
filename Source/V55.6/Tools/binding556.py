"""Keep both sides of 0943 pinned. Give the backing fold its own clearance.
Targets are evaluated B1 cloth fold points only, never points of the shared seam.
The response uses armhole shear, not timeline values or shot IDs."""
def binding556(s):
 import bpy
 assert s==bpy.context.scene and s.get('trial')=='B1'
 coat=next(o for o in s.objects if o.type=='MESH' and o.get('id524')=='0940' and not o.hide_render)
 name='P1 · 接条里折边净空'
 assert not coat.modifiers.get(name)
 assert len(coat.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.vertices)==2303
 g=bpy.data.node_groups.new(name,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(typ,lab,x,y):
  t=g.nodes.new(typ);t.label=lab;t.location=(214*x,253*y);t.width=180
  return t
 def link(n,i,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[i])
  else:n.inputs[i].default_value=v
 def op(kind,a,b,x,y):
  t=node('ShaderNodeMath',kind,x,y);t.operation=kind
  link(t,0,a);link(t,1,b)
  return t.outputs[0]
 def ramp(v,a,b,u,w,x,y,label):
  t=node('ShaderNodeMapRange',label,x,y);t.interpolation_type='SMOOTHSTEP';t.clamp=True
  for i,q in enumerate([v,a,b,u,w]):link(t,i,q)
  return t.outputs[0]
 geo=node('NodeGroupInput','传入外套',0,5).outputs[0]
 ind=node('GeometryNodeInputIndex','里层裁片点号',0,-3).outputs[0]
 pos=node('GeometryNodeInputPosition','局部位置',0,3).outputs[0]
 split=node('ShaderNodeSeparateXYZ','前后轴',1,3);link(split,0,pos)
 def yof(index,y):
  t=node('GeometryNodeSampleIndex','腋侧锚点',2,y);t.data_type='FLOAT';t.domain='POINT'
  link(t,'Geometry',geo);link(t,'Index',index);link(t,'Value',split.outputs[1])
  return t.outputs['Value']
 def mask(ids,y):
  parts=[]
  for i,k in enumerate(ids):
   n=node('ShaderNodeMath',str(k),1,y-i*1.15);n.operation='COMPARE'
   link(n,0,ind);link(n,1,float(k));link(n,2,.25);parts.append(n.outputs[0])
  c=2
  while len(parts)>1:
   parts=[op('MAXIMUM',parts[i],parts[i+1],c,y-i*1.15) if i+1<len(parts) else parts[i] for i in range(0,len(parts),2)]
   c+=1
  return parts[0]
 R=[117,121,122,123,125,126,129,131];L=[319,2244,2246,2247,277];sub=[56,59,63]
 rc=op('SUBTRACT',yof(54,5),yof(951,3.6),3,4.2)
 lc=op('SUBTRACT',yof(2088,2),yof(2087,.6),3,1.2)
 right=ramp(rc,-.001,-.018,.00115,.00295,4,4,'右袖前折边')
 left=ramp(lc,-.001,-.018,-.00115,-.00295,4,1,'左袖前折边')
 under=ramp(rc,-.020,-.027,0.,.00128,4,2.5,'大幅展臂时舒展里褶')
 a=op('MULTIPLY',mask(R,-1),right,6,4)
 b=op('MULTIPLY',mask(L,-11),left,6,1)
 c=op('MULTIPLY',mask(sub,-17),under,6,-1)
 z=op('MULTIPLY',mask([230],-21),-.00092,6,-4)
 shift=node('ShaderNodeCombineXYZ','内折边分区',9,2)
 link(shift,0,op('ADD',op('ADD',a,b,7,2),c,8,2));link(shift,2,z)
 step=node('GeometryNodeSetPosition','保持全部共享缝点',10,4)
 link(step,'Geometry',geo);link(step,'Offset',shift.outputs[0])
 link(node('NodeGroupOutput','整理后外套',11,4),0,step.outputs[0])
 md=coat.modifiers.new(name,'NODES');md.node_group=g
 bpy.context.view_layer.update()
 return dict(name=name,points=R+L+sub+[230],max_mm=2.95)
