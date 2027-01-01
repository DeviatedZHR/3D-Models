import bpy,numpy as np
import kit535 as k
def barrier(o,source,gain,limit=18.,name='人体约束',margin=3.):
 mod=o.modifiers.new('V53.5 · '+name,'NODES')
 g=mod.node_group=bpy.data.node_groups.new('535 / '+name+' / '+o.name,'GeometryNodeTree')
 g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
 g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
 nodes=g.nodes;link=g.links.new
 def add(typ,x,y):
  n=nodes.new(typ);n.location=(x,y);return n
 def binary(typ,op,a,b,x,y):
  n=add('ShaderNode'+typ,x,y);n.operation=op
  for h,c in enumerate([a,b]):
   t=n.inputs['Scale']if op=='SCALE' and h==1 else n.inputs[h]
   if isinstance(c,(float,int)):t.default_value=c
   else:link(c,t)
  return n.outputs['Value'if op=='DOT_PRODUCT' else 0]
 def vm(*a):return binary('VectorMath',*a)
 def math(*a):return binary('Math',*a)
 s=add('NodeGroupInput',500,500);e=add('NodeGroupOutput',1230,370)
 src=add('GeometryNodeObjectInfo',-1240,120);src.transform_space='RELATIVE';src.inputs['Object'].default_value=source
 pos=add('GeometryNodeInputPosition',-1220,350).outputs[0];normal=add('GeometryNodeInputNormal',-1230,-350).outputs[0]
 def near(field,h):
  n=add('GeometryNodeSampleNearestSurface',-945,h);n.data_type='FLOAT_VECTOR'
  link(src.outputs['Geometry'],n.inputs['Mesh']);link(field,n.inputs['Value']);return n.outputs['Value']
 q=near(pos,230);N=near(normal,-135)
 d=vm('SUBTRACT',pos,q,-681,287)
 proj=vm('DOT_PRODUCT',d,N,-485,208)
 cut=math('SUBTRACT',margin*.001,proj,-272,167)
 clip=math('MINIMUM',limit*.001,math('MAXIMUM',0.,cut,-42,241),160,241)
 att=o.data.attributes.new(name='535_'+name,type='FLOAT',domain='POINT')
 att.data.foreach_set('value',np.asarray(gain,'f').ravel())
 a=add('GeometryNodeInputNamedAttribute',160,-120);a.data_type='FLOAT';a.inputs['Name'].default_value=att.name
 total=math('MULTIPLY',clip,a.outputs['Attribute'],390,215);off=vm('SCALE',N,total,590,203)
 if name=='手背净空':
  tag=source.data.attributes.new(name='535_hand_guard',type='FLOAT_VECTOR',domain='POINT')
  cc=np.zeros_like(k.q,dtype='f')
  cc[:,0]=-np.sign(k.q[:,0])*k.ramp(abs(k.q[:,0]),343.,387.)
  tag.data.foreach_set('vector',cc.ravel())
  field=add('GeometryNodeInputNamedAttribute',-1256,-614);field.data_type='FLOAT_VECTOR';field.inputs['Name'].default_value=tag.name
  vec=near(field.outputs['Attribute'],-546)
  off=vm('SCALE',vec,total,600,-110)
 out=add('GeometryNodeSetPosition',900,391)
 link(s.outputs[0],out.inputs['Geometry']);link(off,out.inputs['Offset']);link(out.outputs[0],e.inputs[0])
def add_contacts(obs):
 for n in ['0938','0939','0943','0937','0940','0959','0960']:
  o=obs[n];p=k.v[k.lab==n];x,y,z=p.T;x=abs(x);r=k.ramp
  if n in ['0938','0939','0943']:a=r(z,1185,1240);space=3.15
  if n=='0937':a=r(x,60,95)*r(z,1320,1362);space=3.45
  if n=='0940':a=r(z,1145,1200)*r(x,64,100);space=6.
  if n in ['0959','0960']:a=r(z,170,300);space=3.6
  barrier(o,obs['0972'],a,margin=space)
  if n in ['0938','0939']:
   gain=r(50-abs(z-1255),0,29)*r(48-abs(x-141),0,28)*r(53-abs(y-18),0,26)
   barrier(o,obs['0972'],gain,6.5,'后腋余量',7.5)
  if n in ['0959','0960']:
   gain=r(76-abs(z-408),0,50)*r(y,17,59)
   barrier(o,obs['0972'],gain,5.,'腿肚余量',7.25)
  if n=='0940':barrier(o,obs['Dress'],r(z,1160,1198)*r(1350-z,0,40)*r(-y,21,57)*r(153-x,0,27)*r(x,35,70),25.,'内搭净空',6.9)
  if n=='0940':barrier(o,obs['0972'],r(150-abs(z-858),0,96)*r(x,95,145),30.,'手背净空',25.)
