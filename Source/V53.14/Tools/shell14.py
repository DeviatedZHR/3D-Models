from b14 import *
class Graph:
 def __init__(self,name):
  self.g=g=B.node_groups.new(name,'GeometryNodeTree')
  for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
  self.link=g.links.new;self.pos=self.node('GeometryNodeInputPosition',-11,6).outputs[0]
  self.start=self.node('NodeGroupInput',-2,7).outputs[0]
 def node(self,typ,x,y):
  n=self.g.nodes.new(typ);n.location=(x*215,y*198);return n
 def attr(self,key,x,y,ty='FLOAT'):
  n=self.node('GeometryNodeInputNamedAttribute',x,y);n.data_type=ty;n.inputs['Name'].default_value=key;return n.outputs[0]
 def src(self,ob,x,y):
  n=self.node('GeometryNodeObjectInfo',x,y);n.inputs[0].default_value=ob;n.transform_space='RELATIVE';return n.outputs['Geometry']
 def vec(self,op,a,b,x,y):
  n=self.node('ShaderNodeVectorMath',x,y);n.operation=op;self.link(a,n.inputs[0])
  if b is not None:self.link(b,n.inputs[3 if op=='SCALE' else 1])
  return n.outputs[0]
 def sample(self,src,field,index,x,y):
  n=self.node('GeometryNodeSampleIndex',x,y);n.data_type='FLOAT_VECTOR';n.domain='POINT';self.link(src,n.inputs['Geometry']);self.link(field,n.inputs['Value']);self.link(index,n.inputs['Index']);return n.outputs[0]
 def end(self,m,field,offset=False):
  n=self.node('GeometryNodeSetPosition',4,4);self.link(self.start,n.inputs[0]);self.link(field,n.inputs['Offset' if offset else 'Position'])
  self.link(n.outputs[0],self.node('NodeGroupOutput',5,4).inputs[0]);m.modifiers.new(self.g.name,'NODES').node_group=self.g
def add(me,key,arr,ty='FLOAT'):
 a=me.attributes.new(key,ty,'POINT');a.data.foreach_set('value',np.asarray(arr,dtype='i'if ty=='INT'else'f').ravel())
def soft(x):
 a=np.clip(x,0,1);return a*a*(3-2*a)
def fit(m,obs,mask,margin,cap,label,key):
 add(m.data,key,mask)
 g=Graph(label)
 tar=g.node('GeometryNodeJoinGeometry',-9,1)
 for j,t in enumerate(obs):g.link(g.src(t,-11,1-2*j),tar.inputs[0])
 d=g.node('GeometryNodeProximity',-7,1);d.target_element='FACES';g.link(tar.outputs[0],d.inputs[0]);g.link(g.pos,d.inputs['Sample Position'])
 delta=g.vec('SUBTRACT',d.outputs['Position'],g.pos,-6,6)
 def fn(op,a,b,x,y):
  h=g.node('ShaderNodeMath',x,y);h.operation=op;g.link(a,h.inputs[0])
  if type(b)==float:h.inputs[1].default_value=b
  else:g.link(b,h.inputs[1])
  return h.outputs[0]
 dst=d.outputs['Distance']
 lim=fn('MINIMUM',fn('MAXIMUM',fn('SUBTRACT',dst,float(margin),-5,2),0.,-4,2),float(cap),-3,2)
 norm=g.vec('NORMALIZE',delta,None,-3,6)
 gain=fn('MULTIPLY',lim,g.attr(key,-3,0),-1,2)
 g.end(m,g.vec('SCALE',norm,gain,1,5),True)
def frontfit(co,dr):
 g=Graph('V53.14 · 前片等距微调')
 mask=np.load(home/'Tools/dress14.npz')['base']
 src=g.src(dr,-11,2)
 total=None
 for j,(anchor,r0,r1,amp) in enumerate([([0,-111,1166],.024,.055,.0015),([0,-142,1307],.047,.097,.00125)]):
  y=6-j*4
  idx=g.node('FunctionNodeInputInt',-10,y);idx.integer=int(np.argmin(np.linalg.norm(mask-anchor,axis=1)))
  p=g.sample(src,g.pos,idx.outputs[0],-9,y)
  sub=g.vec('SUBTRACT',g.pos,p,-7,y)
  n=g.node('ShaderNodeVectorMath',-6,y);n.operation='LENGTH';g.link(sub,n.inputs[0])
  t=g.node('ShaderNodeMapRange',-4,y);t.clamp=True;t.interpolation_type='SMOOTHERSTEP'
  g.link(n.outputs['Value'],t.inputs[0])
  for i,val in enumerate([r0,r1,amp,0.]):t.inputs[i+1].default_value=val
  if j==0:total=t.outputs[0]
  else:
   plus=g.node('ShaderNodeMath',-2,5);plus.operation='ADD';g.link(total,plus.inputs[0]);g.link(t.outputs[0],plus.inputs[1]);total=plus.outputs[0]
 ve=g.node('ShaderNodeCombineXYZ',1,5);g.link(total,ve.inputs['Y'])
 g.end(co,ve.outputs[0],True)
def apply(s,o):
 old=o['Dress'];base=o['0972']
 body=np.load(home/'Tools/dress14.npz');p=body['base'];f=body['f'];si=body['si'];sw=body['sw'];oi=body['oi'];gap=body['gap']
 m=B.meshes.new('V53.14 | 连衣裙 · 体表裁片与原裙摆')
 m.from_pydata((p*.001).tolist(),[],f.tolist());m.materials.append(old.data.materials[0])
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 for key,a in [('Panel','uv'),('Cut','cut')]:
  u=m.uv_layers.new(name=key);u.data.foreach_set('uv',body[a].astype('f').ravel())
 m.uv_layers.active_index=0
 for j in range(3):
  add(m,'KS_Body'+str(j),np.r_[si[:,j],np.zeros(len(oi))],'INT')
  add(m,'KS_Mix'+str(j),np.r_[sw[:,j],np.zeros(len(oi))])
 add(m,'KS_Gap',np.r_[gap*.001,np.zeros(len(oi))])
 add(m,'KS_Skirt',np.r_[np.zeros(len(si)),oi],'INT');add(m,'KS_Lower',np.r_[np.zeros(len(si)),np.ones(len(oi))])
 m.update()
 dr=B.objects.new('B1 / Dress · 体表外扩',m);s.collection.objects.link(dr)
 dr['id524']=dr['id523']='Dress';dr['skin14']=len(si);dr['skirt14']=len(oi)
 old.name='B1 · 白裙下摆驱动源';old.hide_render=True;old.hide_set(True);old['v5314base']=True;old['id524']=old['id523']='SkirtSource14'
 o['Dress']=dr
 for a in list(s.objects):
  if a.get('binding13'):B.objects.remove(a,do_unlink=True)
 g=Graph('V53.14 · 人体法线外扩与白裙连接');skin=g.src(base,-11,2);norm=g.node('GeometryNodeInputNormal',-11,4).outputs[0]
 gapfield=g.attr('KS_Gap',-7,7)
 new=None
 for i in range(3):
  y=4-i*4;idx=g.attr('KS_Body'+str(i),-10,y,'INT')
  a=g.sample(skin,g.pos,idx,-9,y);b=g.sample(skin,norm,idx,-9,y-1.8)
  q=g.vec('ADD',a,g.vec('SCALE',b,gapfield,-7,y-1),-6,y)
  val=g.vec('SCALE',q,g.attr('KS_Mix'+str(i),-6,y-1.7),-5,y)
  new=val if new is None else g.vec('ADD',new,val,-3+i,y+2)
 bot=g.sample(g.src(old,-7,-8),g.pos,g.attr('KS_Skirt',-6,-7,'INT'),-5,-7)
 new=g.vec('ADD',new,g.vec('SCALE',bot,g.attr('KS_Lower',-4,-8),-2,-7),1,1)
 g.end(dr,new)
 proxy=next(i for i in s.objects if i.get('v5313proxy'));count=0
 proxy.name='B1 · 蓝外衣初始裁片驱动';proxy['id524']=proxy['id523']='CoatSource14'
 wa=next(i for i in s.objects if i.get('waist13'))
 x,y,z=p.T
 fit(dr,[wa,base],np.r_[np.zeros(len(si)),(.68*soft((z-1078)/49)*soft((83-abs(x))/37))[len(si):]],.00178,.006,'V53.14 · 腰线衔接','KS_Waist')
 co=o['0940']
 x,y,z=np.array([v.co[:]for v in co.data.vertices]).T*1000
 front=soft((-y-46)/39)*soft((112-abs(x))/34)
 weight=soft((z-1110)/69)*soft((1360-z)/51)*front*.60*soft((z-1247)/38)*soft((abs(x)-10)/26)
 fit(co,[dr],weight,.00255,.0025,'V53.14 · 外衣前片随白裙贴合','KS_Shell')
 frontfit(co,dr)
 C.view_layer.update()
