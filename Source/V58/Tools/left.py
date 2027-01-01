"""Ease two facing folds during asymmetric arm elevation. Follow the sleeve orientation in rig space."""
def install_left(s):
 import bpy
 def ob(k):return next(o for o in s.objects if o.name.startswith('K2 / '+k+'.')and not o.hide_render)
 o=ob('0940');name='T1 · 左袖抬臂缝边净空'
 assert not o.modifiers.get(name)
 g=bpy.data.node_groups.new(name,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 rows={}
 def node(t,i,lab):
  n=g.nodes.new(t);j=rows.get(i,0);rows[i]=j+1;n.location=(220*i,400-337*j);n.label=lab;return n
 def ln(n,k,v):
  if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
  else:n.inputs[k].default_value=v
 src=node('NodeGroupInput',0,'外套').outputs[0];idx=node('GeometryNodeInputIndex',3,'裁片点号').outputs[0]
 p=node('GeometryNodeInputPosition',0,'袖山坐标').outputs[0]
 def gate(k,a,b,x,y,label):
  obj=node('GeometryNodeObjectInfo',0,label);obj.transform_space='RELATIVE';ln(obj,'Object',ob(k))
  sub=node('ShaderNodeVectorMath',2,label);sub.operation='SUBTRACT'
  for i,j in enumerate([a,b]):
   t=node('GeometryNodeSampleIndex',1,'受力点');t.data_type='FLOAT_VECTOR';t.domain='POINT'
   ln(t,'Geometry',obj.outputs['Geometry']);ln(t,'Index',j);ln(t,'Value',p);ln(sub,i,t.outputs[0])
  q=node('ShaderNodeSeparateXYZ',3,label);ln(q,0,sub.outputs[0])
  v=node('ShaderNodeMapRange',4,label);v.interpolation_type='SMOOTHSTEP';v.clamp=True
  for i,j in enumerate([q.outputs[2],x,y,0.,1.]):ln(v,i,j)
  return v.outputs[0]
 w=node('ShaderNodeMath',5,'单侧抬臂');w.operation='MULTIPLY'
 ln(w,0,gate('0938',442,112,.043,.079,'左袖抬起'));ln(w,1,gate('0939',307,769,-.060,-.110,'另一侧肩带'))
 steps=[(2233,(.00018,0.,-.00016)),(2229,(0.,-.00065,-.00030))]
 for i,(j,d)in enumerate(steps):
  sel=node('ShaderNodeMath',5,'折点');sel.operation='COMPARE';ln(sel,0,idx);ln(sel,1,j);ln(sel,2,.1)
  v=node('ShaderNodeVectorMath',6,'缝边避让');v.operation='SCALE';ln(v,0,d);ln(v,'Scale',w.outputs[0])
  t=node('GeometryNodeSetPosition',7+i,'接条同步');ln(t,'Geometry',src);ln(t,'Selection',sel.outputs[0]);ln(t,'Offset',v.outputs[0]);src=t.outputs[0]
 ln(node('NodeGroupOutput',9,'输出'),0,src)
 o.modifiers.new(name,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=name,moves=steps)
