"""Release the two pressed armhole seams as the shoulder rolls over the upper panel."""
def install_chest(s):
 import bpy
 def ob(k):return next(o for o in s.objects if o.name.startswith('K2 / '+k+'.') and not o.hide_render)
 panel=ob('0940')
 name='V58 · 胸侧折边受压与肩部牵引'
 assert not panel.modifiers.get(name)
 g=bpy.data.node_groups.new(name,'GeometryNodeTree');rows={}
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(t,i,label):
  n=g.nodes.new(t);j=rows.get(i,0);rows[i]=j+1;n.location=(228*i,420-326*j);n.width=182;n.label=label;return n
 def ln(n,k,x):
  if isinstance(x,bpy.types.NodeSocket):g.links.new(x,n.inputs[k])
  else:n.inputs[k].default_value=x
 src=node('NodeGroupInput',0,'原外衣').outputs[0];p=node('GeometryNodeInputPosition',0,'当前姿态').outputs[0]
 idx=node('GeometryNodeInputIndex',0,'裁片点号').outputs[0]
 def sample(i,mesh=src):
  n=node('GeometryNodeSampleIndex',1,'标记 '+str(i));n.domain='POINT';n.data_type='FLOAT_VECTOR'
  for k,x in [('Index',i),('Geometry',mesh),('Value',p)]:ln(n,k,x)
  return n.outputs[0]
 def delta(a,b,mesh=src,other=None):
  n=node('ShaderNodeVectorMath',2,'局部位移');n.operation='SUBTRACT';ln(n,0,sample(a,mesh));ln(n,1,sample(b,other if other is not None else mesh))
  q=node('ShaderNodeSeparateXYZ',3,'轴向');ln(q,0,n.outputs[0]);return q.outputs
 def ramp(x,a,b,lab):
  n=node('ShaderNodeMapRange',4,lab);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for j,v in enumerate([x,a*.001,b*.001,0.,1.]):ln(n,j,v)
  return n.outputs[0]
 def mul(a,b):
  n=node('ShaderNodeMath',5,'分配');n.operation='MULTIPLY';ln(n,0,a);ln(n,1,b);return n.outputs[0]
 pushes=[]
 def release(w,zone):
  for keys,v in zone:
   masks=[]
   for k in keys:
    n=node('ShaderNodeMath',6,'布点 '+str(k));n.operation='COMPARE';ln(n,0,idx);ln(n,1,float(k));ln(n,2,.2);masks.append(n.outputs[0])
   col=7
   while len(masks)>1:
    m=[]
    for k in range(0,len(masks)-1,2):
     n=node('ShaderNodeMath',col,'区域');n.operation='MAXIMUM';ln(n,0,masks[k]);ln(n,1,masks[k+1]);m.append(n.outputs[0])
    if len(masks)%2:m.append(masks[-1])
    masks=m;col+=1
   f=node('ShaderNodeMath',11,'局部压力');f.operation='MULTIPLY';ln(f,0,w);ln(f,1,masks[0])
   n=node('ShaderNodeVectorMath',12,'松量');n.operation='SCALE';ln(n,0,tuple(x*.001 for x in v));ln(n,'Scale',f.outputs[0]);pushes.append(n.outputs[0])
 # The two orthogonal indicators separate shoulder protraction during a deep lean
 # from ordinary reaching and from pure arm elevation. All values are local to the rig.
 load=mul(ramp(delta(321,2089)[1],-94,-101,'胸侧前伸'),ramp(delta(230,2089)[2],73,48,'前倾'))
 release(load,[
  ([169,171],(-3.5,1.45,-3.2)),
  ([2249,2252],(-.35,-.26,.15)),
  ([2179,2181,2185,2189,2190,2191,2192,2195,2198,2199],(-2.68,-1.04,.82)),
  ([50,52,56,57,59,61,63],(.8,.1,.14))])
 def geom(key):
  n=node('GeometryNodeObjectInfo',0,'袖口与翻领 '+key);n.transform_space='RELATIVE';ln(n,'Object',ob(key));return n.outputs['Geometry']
 # Rising sleeve, shoulder direction and relative collar clearance.
 arm=delta(161,745,geom('0939'))
 gap=delta(171,37,src,geom('0937'))
 rise=mul(ramp(arm[2],125,180,'抬臂'),ramp(arm[1],56,36,'肩部方向'))
 release(mul(rise,ramp(gap[0],1,4,'翻领折入')),[([129,167,168,169,170],(-4.42,0.,0.)),([126,131],(-3.18,0.,0.))])
 total=pushes[0]
 for i,q in enumerate(pushes[1:]):
  n=node('ShaderNodeVectorMath',13+i,'合并局部放量');n.operation='ADD';ln(n,0,total);ln(n,1,q);total=n.outputs[0]
 out=node('GeometryNodeSetPosition',13+len(pushes),'接条同步采样');ln(out,'Geometry',src);ln(out,'Offset',total)
 ln(node('NodeGroupOutput',14+len(pushes),'裁片'),0,out.outputs[0])
 panel.modifiers.new(name,'NODES').node_group=g
 bpy.context.view_layer.update()
 return dict(name=name,zones=len(pushes))
