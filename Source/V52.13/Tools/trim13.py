"""Pose-driven relief limited to the front tip of the shoulder metalwork and top of the side chain."""
from core13 import *
from body12 import smooth
from sleeve12 import points,mesh
def apply(sc,ob):
 arm=rigof(sc);result={}
 for n,shift in [('0954',(-10.,-3.,-4.)),('0958',(0.,-2.25,.8)),('0953',(0.,1.9,3.))]:
  o=ob[n];x,y,z=points(mesh(o)).T
  if n=='0954':w=smooth((-y-6.)/47.)
  elif n=='0953':w=smooth((-y-93.)/33.)*smooth((z-1112.)/48.)
  else:w=np.ones(len(x))
  attr=o.data.attributes.new('trim13_relief','FLOAT','POINT')
  attr.data.foreach_set('value',w.astype('f'))
  g=B.node_groups.new('V5213 · 饰件随动 / '+n,'GeometryNodeTree')
  g.interface.new_socket(name='Geometry',in_out='INPUT',socket_type='NodeSocketGeometry')
  g.interface.new_socket(name='Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry')
  mod=o.modifiers.new(g.name,'NODES');mod.node_group=g
  def node(name,x,y):
   a=g.nodes.new(name);a.location=(x,y);return a
  src=node('NodeGroupInput',-200,200);out=node('NodeGroupOutput',430,200)
  vec=node('ShaderNodeVectorMath',0,-120);vec.operation='SCALE'
  val=node('GeometryNodeInputNamedAttribute',-250,-180);val.data_type='FLOAT';val.inputs['Name'].default_value=attr.name
  sp=node('GeometryNodeSetPosition',200,240);link=g.links.new
  link(src.outputs[0],sp.inputs[0]);link(val.outputs['Attribute'],vec.inputs['Scale']);link(vec.outputs[0],sp.inputs['Offset']);link(sp.outputs[0],out.inputs[0])
  for j,u in enumerate(shift):
   if not u:continue
   dr=vec.inputs[0].driver_add('default_value',j).driver;dr.type='SCRIPTED'
   for label,bone,axis in [('s','UpperArm_1','Y'),('e','Forearm_1','Y'),('u','UpperArm_1','Z'),('v','Forearm_1','Z')]:
    var=dr.variables.new();var.type='TRANSFORMS';var.name=label;t=var.targets[0];t.id=arm;t.bone_target='DEF-'+bone+'.R';t.transform_type='LOC_'+axis;t.transform_space='WORLD_SPACE'
   a='min(1,max(0,(s-e-.072)/.045))'
   if n=='0958':a='min(1,max(0,(s-e-.166)/.017))'
   if n=='0953':a='min(1,max(0,(s-e-.136)/.02))*min(1,max(0,(u-v-.04)/.034))'
   if n=='0953' and j==1:
    for label,bone in [('th','Thigh_1'),('kn','Knee_1')]:
     var=dr.variables.new();var.type='TRANSFORMS';var.name=label;t=var.targets[0];t.id=arm;t.bone_target='DEF-'+bone+'.L';t.transform_type='LOC_Y';t.transform_space='WORLD_SPACE'
    a='min(1,max(0,(th-kn-.195)/.060))*min(1,max(0,(.37-th+kn)/.05))*min(1,max(0,(.06-s+e)/.05))'
   dr.expression=f'{u*.001}*'+a
  result[n]=dict(vertices=int((w>.01).sum()),vector_mm=shift)
 return result
