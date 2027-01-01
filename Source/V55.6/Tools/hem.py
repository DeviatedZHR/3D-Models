"""Shared skirt response. Read the two knee axes from the actual evaluated body.
A continuous deformation field keeps adjacent pleats and the facing together."""
def hem555(s,first,last):
 import bpy
 def byid(n):return next(o for o in s.objects if o.name.startswith('K2 / '+n+'.') and not o.hide_render)
 def byname(n):return next(o for o in s.objects if o.name.startswith(n) and not o.hide_render)
 skin=byid('0972')
 s.frame_set(354);bpy.context.view_layer.update()
 m=skin.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 assert len(m.vertices)==9647
 samples=[[2314,2194],[8751,8631]]
 for pair in samples:
  assert abs(sum(m.vertices[j].co.y for j in pair)*.5-.007415)<.00005
 group=bpy.data.node_groups.new('N1 · 交替迈步与裙摆净空','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 amount=group.interface.new_socket(name='层间跟随',in_out='INPUT',socket_type='NodeSocketFloat')
 amount.default_value=1.;amount.min_value=0.;amount.max_value=1.3
 row={}
 def node(typ,c,name):
  t=group.nodes.new(typ);j=row.get(c,0);row[c]=j+1;t.width=172;t.location=(c*219,420-j*327);t.label=name
  return t
 def link(t,k,v):
  if isinstance(v,bpy.types.NodeSocket):group.links.new(v,t.inputs[k])
  else:t.inputs[k].default_value=v
 def op(k,x,y,c,name=''):
  t=node('ShaderNodeMath',c,name or k);t.operation=k;link(t,0,x)
  if y is not None:link(t,1,y)
  return t.outputs[0]
 def mul(a,b,c):return op('MULTIPLY',a,b,c)
 def add(a,b,c):return op('ADD',a,b,c)
 def sub(a,b,c):return op('SUBTRACT',a,b,c)
 def ramp(a,lo,hi,c,name):
  t=node('ShaderNodeMapRange',c,name);t.interpolation_type='SMOOTHSTEP';t.clamp=True
  for k,v in enumerate([a,lo,hi,0.,1.]):link(t,k,v)
  return t.outputs[0]
 def sep(a,c):
  t=node('ShaderNodeSeparateXYZ',c,'局部坐标');link(t,0,a);return t.outputs
 entry=node('NodeGroupInput',0,'原衣片')
 pos=node('GeometryNodeInputPosition',0,'位置').outputs[0]
 x,y,z=sep(pos,1)
 source=node('GeometryNodeObjectInfo',0,'人体 · 终态');source.transform_space='RELATIVE';link(source,'Object',skin)
 def knee(pair,label):
  def sample(idx):
   q=node('GeometryNodeSampleIndex',2,label);q.data_type='FLOAT';q.domain='POINT'
   link(q,'Geometry',source.outputs['Geometry']);link(q,'Value',y);link(q,'Index',idx)
   return q.outputs[0]
  d=sub(mul(add(sample(pair[0]),sample(pair[1]),3),.5,4),.007415,5)
  return [op('MAXIMUM',d,0.,6),op('MAXIMUM',mul(d,-1,6),0.,7)]
 l=knee(samples[0],'左膝 · 前后');r=knee(samples[1],'右膝 · 前后')
 w=ramp(x,-.094,.094,5,'裙中线平顺混合')
 front=ramp(y,.065,-.093,7,'前片');back=ramp(y,-.028,.087,7,'后片')
 height=op('MINIMUM',op('MAXIMUM',sub(1.012,z,2),0.,3),.236,4)
 def side(k,f):
  h=add(mul(l[k],w,8),mul(r[k],sub(1.,w,7),8),9)
  return mul(mul(height,f,8),h,10)
 forward=side(1,2.50);aft=side(0,1.48)
 sidewall=ramp(op('ABSOLUTE',x,None,6),.06,.165,8,'侧褶放量')
 dx=mul(mul(add(forward,aft,11),sidewall,12),mul(x,1.71,9),13)
 a=mul(forward,front,11);b=mul(aft,back,11)
 dy=sub(b,a,12);dz=add(mul(.235,a,12),mul(.075,b,12),13)
 v=node('ShaderNodeCombineXYZ',14,'向前抬摆与侧向松量')
 for k,val in enumerate([dx,dy,dz]):link(v,k,val)
 time=node('GeometryNodeInputSceneTime',8,'保留旧动作').outputs['Frame']
 gate=mul(ramp(time,first-4,first,9,'进入'),ramp(time,last+4,last,9,'离开'),10)
 move=node('ShaderNodeVectorMath',15,'按衣片分配');move.operation='SCALE';link(move,0,v.outputs[0]);link(move,'Scale',mul(gate,entry.outputs[1],14))
 setpos=node('GeometryNodeSetPosition',16,'连续形变');link(setpos,'Geometry',entry.outputs[0]);link(setpos,'Offset',move.outputs[0])
 out=node('NodeGroupOutput',17,'输出');link(out,0,setpos.outputs[0])
 entries=[(byname('B1 / Dress'),1.),(byname('S1 / 白裙折边'),1.),(byid('Cascade'),1.),(byid('Middle'),1.),(byid('Turn'),1.),(byid('0940'),.60),(byid('0953'),.72)]
 for o,gain in entries:
  mod=o.modifiers.new(group.name,'NODES');block=group if gain==1. else group.copy()
  if gain!=1.:
   block.name='N1 · '+o.name+' 裙摆跟随'
   block.interface.items_tree['层间跟随'].default_value=gain
  mod.node_group=block
 bpy.context.view_layer.update()
 return dict(group=group.name,strength={o.name:a for o,a in entries},samples=samples)
