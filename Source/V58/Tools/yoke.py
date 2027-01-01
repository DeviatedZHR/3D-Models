"""Allow room for the underarm return where the raised sleeve wraps forward."""
def install_yoke(s):
 import bpy
 panel=next(o for o in s.objects if o.name.startswith('K2 / 0940.') and not o.hide_render)
 title='T1 · 抬臂折返余量'
 assert not panel.modifiers.get(title)
 g=bpy.data.node_groups.new(title,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 rows={}
 def node(t,i,label):
  n=g.nodes.new(t);j=rows.get(i,0);rows[i]=j+1;n.location=(222*i,580-348*j);n.width=175;n.label=label;return n
 def ln(n,k,x):
  if isinstance(x,bpy.types.NodeSocket):g.links.new(x,n.inputs[k])
  else:n.inputs[k].default_value=x
 geo=node('NodeGroupInput',0,'参考裁片').outputs[0]
 p=node('GeometryNodeInputPosition',0,'实际位置').outputs[0]
 ids=node('GeometryNodeInputIndex',0,'点号').outputs[0]
 def sample(i):
  n=node('GeometryNodeSampleIndex',1,'衣片标记 '+str(i));n.data_type='FLOAT_VECTOR';n.domain='POINT'
  for k,x in [('Geometry',geo),('Value',p),('Index',i)]:ln(n,k,x)
  return n.outputs[0]
 def fraction(a,b,axis,lo,hi,label):
  v=node('ShaderNodeVectorMath',2,label);v.operation='SUBTRACT';ln(v,0,sample(a));ln(v,1,sample(b))
  q=node('ShaderNodeSeparateXYZ',3,label);ln(q,0,v.outputs[0])
  n=node('ShaderNodeMapRange',4,label);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for k,x in enumerate((q.outputs[axis],lo*.001,hi*.001,0.,1.)):ln(n,k,x)
  return n.outputs[0]
 w=node('ShaderNodeMath',5,'腋后折返受力');w.operation='MULTIPLY'
 ln(w,0,fraction(80,2089,2,92,124,'抬臂行程'))
 ln(w,1,fraction(105,54,1,-31,-19,'腋后收拢'))
 out=geo
 for j,(i,radius,vec) in enumerate([(105.5,.75,(0.,3.,2.)),(85.,.25,(.32,0.,.87))]):
  m=node('ShaderNodeMath',5,'局部裁片');m.operation='COMPARE';ln(m,0,ids);ln(m,1,i);ln(m,2,radius)
  q=node('ShaderNodeVectorMath',6,'接条余量');q.operation='SCALE';ln(q,0,tuple(x*.001 for x in vec));ln(q,'Scale',w.outputs[0])
  a=node('GeometryNodeSetPosition',7+j,'同步折返');ln(a,'Geometry',out);ln(a,'Offset',q.outputs[0]);ln(a,'Selection',m.outputs[0]);out=a.outputs[0]
 ln(node('NodeGroupOutput',9,'保持连接'),0,out)
 panel.modifiers.new(title,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=title,keys=[85,105,106],max_mm=3.606)
