from b13 import *
def apply(sc,o,src):
 activate(sc,0)
 X=np.load(home/'Tools/back13.npy')
 g=B.node_groups.new('V53.13 · 后幅褶皱与座面','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 link=g.links.new
 def node(ty,x,y):
  no=g.nodes.new(ty);no.location=(205*x,208*y);return no
 def angle(expr,y):
  a=node('ShaderNodeValue',-11,y);a.label='双髋较小角' if 'min' in expr else '双髋较大角'
  dr=a.outputs[0].driver_add('default_value').driver;dr.type='SCRIPTED'
  for name,side in zip(['l','r'],['左','右']):
   v=dr.variables.new();v.name=name;v.type='ROTATION_DIFF'
   for tg,b in zip(v.targets,[side+'足D','下半身']):tg.id=src;tg.bone_target=b
  dr.expression=expr
  return a.outputs[0]
 def ramp(source,lo,hi,x,y):
  n=node('ShaderNodeMapRange',x,y);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  link(source,n.inputs[0]);n.inputs[1].default_value=lo;n.inputs[2].default_value=hi
  return n.outputs[0]
 def calc(a,b,x,y,op='MULTIPLY'):
  m=node('ShaderNodeMath',x,y);m.operation=op;link(a,m.inputs[0])
  if isinstance(b,float):m.inputs[1].default_value=b
  else:link(b,m.inputs[1])
  return m.outputs[0]
 l=angle('min(l,r)',-1);m=angle('max(l,r)',9)
 aw=calc(calc(ramp(m,.017,.49,-10,10),.65,-9,10),calc(ramp(l,.05,.305,-10,8),.35,-9,8),-8,9,'ADD')
 ramps=[calc(aw,ramp(l,.687,.283,-8,7),-7,8),calc(ramp(l,.267,.738,-9,5),ramp(l,1.046,.787,-9,3),-7,4),calc(ramp(l,.79,1.071,-9,0),ramp(l,1.372,1.051,-9,-2),-7,-1),ramp(l,1.05,1.368,-7,-5)]
 out=None
 for i,r in enumerate(ramps):
  key='V5313_rear_'+str(i);idx=0
  for n in labels:
   ob=o[n];cnt=len(ob.data.vertices);att=ob.data.attributes.new(key,'FLOAT_VECTOR','POINT')
   att.data.foreach_set('vector',(X[i,idx:idx+cnt]*.001).astype('f').ravel());idx+=cnt
  assert idx==X.shape[1]
  pin=node('GeometryNodeInputNamedAttribute',-5,8-4*i);pin.data_type='FLOAT_VECTOR';pin.inputs['Name'].default_value=key
  mul=node('ShaderNodeVectorMath',-4,7-4*i);mul.operation='SCALE';mul.label=['轻屈与迈步','半屈','深屈过渡','坐稳'][i]
  link(pin.outputs[0],mul.inputs[0]);link(r,mul.inputs[3])
  if out is None:out=mul.outputs[0]
  else:
   add=node('ShaderNodeVectorMath',i-4,7-3*i);add.operation='ADD';link(out,add.inputs[0]);link(mul.outputs[0],add.inputs[1]);out=add.outputs[0]
 st=node('GeometryNodeSetPosition',1,2);link(out,st.inputs['Offset'])
 link(node('NodeGroupInput',0,4).outputs[0],st.inputs[0]);link(st.outputs[0],node('NodeGroupOutput',2,2).inputs[0])
 for n in labels:
  ob=o[n];ob.modifiers.new('V53.13 · 后幅张力与座面过渡','NODES').node_group=g;ob.data.update();ob.update_tag()
 activate(sc,0);C.view_layer.update()

