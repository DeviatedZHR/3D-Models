"""Shared skirt response. Read the two knee axes from the actual evaluated body.
A continuous deformation field keeps adjacent pleats and the facing together."""
def follow556(s):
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
 group=bpy.data.node_groups.new('P1 · 屈髋与转体净空','GeometryNodeTree')
 group.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 group.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 amount=group.interface.new_socket(name='层间跟随',in_out='INPUT',socket_type='NodeSocketFloat')
 amount.default_value=1.;amount.min_value=0.;amount.max_value=1.8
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
 def loc(pair,label):
  def sample(idx):
   q=node('GeometryNodeSampleIndex',2,label);q.data_type='FLOAT_VECTOR';q.domain='POINT'
   link(q,'Geometry',source.outputs['Geometry']);link(q,'Value',pos);link(q,'Index',idx)
   return q.outputs[0]
  a=node('ShaderNodeVectorMath',3,label);a.operation='ADD';link(a,0,sample(pair[0]));link(a,1,sample(pair[1]))
  b=node('ShaderNodeVectorMath',4,label);b.operation='SCALE';link(b,0,a.outputs[0]);link(b,'Scale',.5)
  return sep(b.outputs[0],5)
 def prod(j,*arr):
  val=arr[0]
  for n,item in enumerate(arr[1:]):val=mul(val,item,j+n)
  return val
 def clamp(a,hi,c):return op('MINIMUM',op('MAXIMUM',a,0.,c),hi,c+1)
 u=loc([6080,6288],'髋部中心')
 x,y,z=[sub(b,a,6)for a,b in zip(u,[x,y,z])]
 l=loc(samples[0],'左膝');r=loc(samples[1],'右膝')
 w=ramp(x,-.105,.105,7,'中线过渡')
 def project(i):return sub(u[i],add(r[i],mul(w,sub(l[i],r[i],7),8),9),10)
 S=project(1);C=project(2)
 d=op('SQRT',add(mul(C,C,11),mul(S,S,11),12),None,13)
 c=op('DIVIDE',C,d,14,'大腿纵向');si=op('DIVIDE',S,d,14,'屈髋前向')
 h=mul(-1.,add(mul(y,si,15),mul(z,c,15),16),17)
 g=sub(mul(z,si,15),mul(y,c,15),16)
 front=prod(19,ramp(h,-.03,.158,18,'膝侧'),ramp(g,-.047,.029,18,'避开后片'),ramp(g,.276,.183,18,'固定腰带'))
 a=prod(20,.79,clamp(sub(si,.013,16),.33,17),clamp(h,.213,18),ramp(si,.84,.43,17,'换步'))
 b=prod(20,.044,ramp(si,.68,.90,17,'屈膝'),ramp(c,.15,.278,18,'着座松弛'))
 amount=mul(add(a,b,23),front,24)
 dx=prod(20,x,.12,ramp(op('ABSOLUTE',x,None,17),.05,.15,18,'侧摆'),ramp(si,.01,.20,18,'迈步'),ramp(si,.75,.28,18,'髋部减力'),ramp(h,-.14,.10,19,'髋侧'),ramp(g,.28,.18,19,'上衣固定'))
 rear=prod(20,.0065,ramp(y,-.004,.031,19,'后侧松量'),ramp(z,.08,.015,19,'腰侧'),ramp(z,-.118,-.025,19,'后摆'),ramp(si,.20,.36,19,'屈髋'),ramp(si,.72,.56,19,'后腰回收'))
 dx=add(dx,prod(21,1.1,rear,op('SIGN',x,None,18),ramp(op('ABSOLUTE',x,None,18),.053,.103,19,'臀侧')),26)
 dy=add(rear,prod(25,-1.,amount,c),27);dz=mul(amount,si,25)
 ref=node('GeometryNodeInputNamedAttribute',0,'原裁片空间');ref.data_type='FLOAT_VECTOR';link(ref,'Name','P1_garment')
 xr,yr,zr=sep(ref.outputs['Attribute'],1)
 ax=op('ABSOLUTE',xr,None,2)
 guard=ramp(zr,1.098,.978,8,'锁定腰线上方')
 w0=prod(16,ramp(zr,.944,1.011,9,'后腰下界'),ramp(zr,1.235,1.112,9,'后腰上界'),ramp(yr,-.023,.017,10,'后褶'),ramp(si,.13,.36,15,'屈膝'))
 buf=prod(20,add(.005,mul(.004,ramp(zr,1.148,1.065,9,'臀侧'),10),11),w0,entry.outputs[1])
 buf=add(buf,prod(16,.0038,ramp(ax,.124,.09,7,'后背中心'),ramp(zr,1.094,1.181,8,'内层腰部'),ramp(zr,1.351,1.291,8,'后领'),ramp(yr,-.023,.012,8,'后片'),ramp(si,.67,.91,15,'后仰')),22)
 rel=prod(16,.0038,ramp(ax,.129,.101,7,'前中线'),ramp(zr,1.215,1.264,8,'胸下'),ramp(zr,1.37,1.31,8,'前领'),ramp(yr,-.011,-.054,9,'前片'),ramp(si,.70,.94,15,'前倾'))
 dx=add(mul(dx,guard,27),prod(24,7.,x,add(buf,rel,23)),28)
 dy=add(mul(dy,guard,28),sub(mul(.73,buf,24),mul(.94,rel,24),25),29)
 dz=sub(mul(dz,guard,27),mul(.36,rel,22),28)
 v=node('ShaderNodeCombineXYZ',30,'沿大腿法向留出裙摆空间')
 for k,val in enumerate([dx,dy,dz]):link(v,k,val)
 gate=ramp(node('GeometryNodeInputSceneTime',23,'保留历史动作区').outputs['Frame'],532.,539.,24,'新版启用')
 move=node('ShaderNodeVectorMath',31,'按衣片分配');move.operation='SCALE';link(move,0,v.outputs[0]);link(move,'Scale',gate)
 setpos=node('GeometryNodeSetPosition',32,'沿膝轴变化');link(setpos,'Geometry',entry.outputs[0]);link(setpos,'Offset',move.outputs[0])
 out=node('NodeGroupOutput',33,'输出');link(out,0,setpos.outputs[0])
 entries=[(byname('B1 / Dress'),1.),(byname('S1 / 白裙折边'),1.),(byid('Cascade'),1.),(byid('Middle'),1.),(byid('Turn'),1.),(byid('0940'),1.5),(byid('0953'),1.)]
 for o,gain in entries:
  ref=o.data.attributes.new('P1_garment','FLOAT_VECTOR','POINT')
  ref.data.foreach_set('vector',np.array([v.co for v in o.data.vertices],dtype='f').ravel())
  mod=o.modifiers.new(group.name,'NODES');block=group if gain==1. else group.copy()
  if gain!=1.:
   block.name='P1 · '+o.name+' 裙摆跟随'
   block.interface.items_tree['层间跟随'].default_value=gain
  mod.node_group=block
 bpy.context.view_layer.update()
 return dict(group=group.name,strength={o.name:a for o,a in entries},samples=samples)
