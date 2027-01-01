"""Limit additional warp and weft stretch through a shared cloth displacement field."""
from base5311 import np,bpy,activate,indexed
from cloth538 import attr
labels=['Dress','0940','Cascade','Middle','Turn','0952','0953']
def s(a,l,h):
 t=np.clip((a-l)/(h-l),0.,1.)
 return t*t*(3.-2*t)
def displace(p):
 x,y,z=p.T;d=s(y,-95,-215)
 dx=-x*(.05+.13*s(y,-24,-210))
 return np.column_stack([dx,.072*np.maximum(-y-118,0),d*11-.072*.35*np.minimum(y+118,0)])*s(z,205,59)[:,None]
def apply(sc,oo,src):
 frame=sc.frame_current
 activate(sc,160)
 dg=bpy.context.evaluated_depsgraph_get()
 c=np.mean([np.array(src.matrix_world@src.pose.bones[side+'足D'].head)for side in ['左','右']],axis=0)*1000
 pos={n:indexed(oo[n],dg)[0]-c for n in labels}
 g=bpy.data.node_groups.new('V53.11 · 裙片纵横余量','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(ty,x,y):
  no=g.nodes.new(ty);no.location=(200*x,220*y);return no
 link=g.links.new
 a=node('ShaderNodeValue',-4,0);a.label='双侧髋屈较小角'
 dr=a.outputs[0].driver_add('default_value').driver;dr.type='SCRIPTED'
 for name,side in zip(['l','r'],['左','右']):
  v=dr.variables.new();v.name=name;v.type='ROTATION_DIFF'
  for tg,b in zip(v.targets,[side+'足D','下半身']):tg.id=src;tg.bone_target=b
 dr.expression='min(l,r)'
 k=node('ShaderNodeMapRange',-3,-1);k.interpolation_type='SMOOTHSTEP';k.clamp=True
 link(a.outputs[0],k.inputs[0]);k.inputs[1].default_value=.79;k.inputs[2].default_value=1.38
 pin=node('GeometryNodeInputNamedAttribute',-3,1);pin.data_type='FLOAT_VECTOR';pin.inputs['Name'].default_value='direction5311'
 mul=node('ShaderNodeVectorMath',-1,0);mul.operation='SCALE';link(k.outputs[0],mul.inputs[3]);link(pin.outputs[0],mul.inputs[0])
 mid=node('GeometryNodeInputNamedAttribute',-3,3);mid.data_type='FLOAT_VECTOR';mid.inputs['Name'].default_value='foldMid'
 acc=mid.outputs[0]
 for u,(lo,hi)in enumerate([(.23,.785),(1.316,.785)]):
  ramp=node('ShaderNodeMapRange',-3+u,-3);ramp.interpolation_type='SMOOTHSTEP';ramp.clamp=True
  link(a.outputs[0],ramp.inputs[0]);ramp.inputs[1].default_value=lo;ramp.inputs[2].default_value=hi
  vec=node('ShaderNodeVectorMath',-2+u,3);vec.operation='SCALE';link(ramp.outputs[0],vec.inputs[3]);link(acc,vec.inputs[0]);acc=vec.outputs[0]
 add=node('ShaderNodeVectorMath',0,0);add.operation='ADD';link(acc,add.inputs[1]);link(mul.outputs[0],add.inputs[0])
 setp=node('GeometryNodeSetPosition',1,1);link(add.outputs[0],setp.inputs['Offset'])
 link(node('NodeGroupInput',-1,2).outputs[0],setp.inputs[0]);link(setp.outputs[0],node('NodeGroupOutput',2,1).inputs[0])
 from pathlib import Path
 corr=np.load(Path(__file__).with_suffix('.npy'))
 midcorr=np.load(Path(__file__).with_name('mid.npy'))
 index=0
 for n,p in pos.items():
  ob=oo[n];att=ob.data.attributes.new('direction5311','FLOAT_VECTOR','POINT')
  att.data.foreach_set('vector',((displace(p)+corr[index:index+len(p)])*.001).astype('f').ravel())
  att2=ob.data.attributes.new('foldMid','FLOAT_VECTOR','POINT')
  att2.data.foreach_set('vector',(midcorr[index:index+len(p)]*.001).astype('f').ravel())
  index+=len(p)
  md=ob.modifiers.new('布长与横向约束','NODES');md.node_group=g;ob.update_tag()
 activate(sc,frame);bpy.context.view_layer.update()
