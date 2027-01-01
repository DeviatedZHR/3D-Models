"""R1. Relax folded armhole rails in the *current* pose before the connector samples them.
0943 reads both surfaces after their modifiers. No animated weights or topology edits.
"""
def install_seam(s):
 import bpy
 assert s==bpy.context.scene and s.get('trial')=='B1'
 result={}
 for key,rows in {
   '0938':[(100,99,105,.24,.76),(104,99,105,.48,.76)],
   '0939':[(748,747,753,.24,.76),(752,747,753,.48,.76)],
   '0940':[(2234,2231,2239,.24,.76),(2235,2231,2239,.48,.76),
           (105,85,109,.24,.76),(106,85,109,.48,.76),
           (2229,2228,2231,.61,.85),(2231,2228,2234,.48,.42)]
 }.items():
  o=next(q for q in s.objects if q.name.startswith('K2 / '+key+'.') and q.type=='MESH' and not q.hide_render)
  name='R1 · 袖窿缝边展平 / '+key
  assert not o.modifiers.get(name)
  tree=bpy.data.node_groups.new(name,'GeometryNodeTree')
  for io in ('INPUT','OUTPUT'):tree.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
  line={}
  def node(typ,col,label):
   n=tree.nodes.new(typ);i=line.get(col,0);line[col]=i+1
   n.location=(col*215,490-i*320);n.width=165;n.label=label
   return n
  def feed(n,k,v):
   if isinstance(v,bpy.types.NodeSocket):tree.links.new(v,n.inputs[k])
   else:n.inputs[k].default_value=v
  mesh=node('NodeGroupInput',0,'变形后裁片').outputs[0]
  pos=node('GeometryNodeInputPosition',0,'当前坐标').outputs[0]
  idx=node('GeometryNodeInputIndex',0,'缝边编号').outputs[0]
  cache={}
  def sample(i):
   if i not in cache:
    n=node('GeometryNodeSampleIndex',1,'柔性端点 '+str(i));n.data_type='FLOAT_VECTOR';n.domain='POINT'
    feed(n,'Geometry',mesh);feed(n,'Value',pos);feed(n,'Index',i);cache[i]=n.outputs['Value']
   return cache[i]
  def vec(op,x,a,b):
   n=node('ShaderNodeVectorMath',x,op);n.operation=op
   feed(n,0,a);feed(n,'Scale' if op=='SCALE' else 1,b)
   return n.outputs[0]
  def mask(i):
   q=node('ShaderNodeMath',4,'缝点 '+str(i));q.operation='COMPARE'
   feed(q,0,idx);feed(q,1,float(i));feed(q,2,.25)
   return q.outputs[0]
  changes=[]
  for j,i,k,t,w in rows:
   dest=vec('ADD',3,vec('SCALE',2,sample(i),1.-t),vec('SCALE',2,sample(k),t))
   correction=vec('SCALE',6,vec('SUBTRACT',5,dest,pos),w)
   changes.append(vec('SCALE',7,correction,mask(j)))
  # Support the loose underside of the right folded facing, leaving shared edges unchanged.
  backing=[117,121,122,125] if key=='0940' else []
  for j in backing:changes.append(vec('SCALE',7,(.00084,0.,0.),mask(j)))
  # A slight allowance for the inside of the right underarm. Neither endpoint
  # is a seam anchor. The edge otherwise grazes the contact strip during abduction.
  inner=[715,744] if key=='0939' else []
  for j in inner:changes.append(vec('SCALE',7,(-.00028,.0001,-.00036),mask(j)))
  # When the clavicle rotates high above the chest, unload the backing below
  # the collar. This keeps the strip clear under either triangulation of its quad.
  if key=='0940':
   dif=vec('SUBTRACT',2,sample(171),sample(170))
   axis=node('ShaderNodeSeparateXYZ',3,'领肩高度差');feed(axis,0,dif)
   cue=node('ShaderNodeMapRange',4,'折边负荷');cue.interpolation_type='SMOOTHSTEP';cue.clamp=True
   for i,v in enumerate([axis.outputs[2],.012,.021,0.,1.]):feed(cue,i,v)
   relief=vec('SCALE',6,(0.,-.004,.004),cue.outputs[0])
   changes.append(vec('SCALE',7,relief,mask(169)))
  x=8
  while len(changes)>1:
   changes=[vec('ADD',x,changes[i],changes[i+1]) if i+1<len(changes) else changes[i] for i in range(0,len(changes),2)];x+=1
  out=node('GeometryNodeSetPosition',x,'保留缝边配对');feed(out,'Geometry',mesh);feed(out,'Offset',changes[0])
  feed(node('NodeGroupOutput',x+1,'供 0943 共用'),0,out.outputs[0])
  o.modifiers.new(name,'NODES').node_group=tree
  result[key]=dict(rails=rows,inside_facing=backing,mm=.84 if backing else 0.,underarm_edge=inner,collar_relief_id=169 if backing else None)
 bpy.context.view_layer.update()
 return result
