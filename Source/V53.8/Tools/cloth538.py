"""V53.8 / live strain limitation. Edge rest vectors are sampled from F000 in mm.
Passes run in deformed space, after armature and weld. They do not read timeline values.
"""
from pathlib import Path
import bpy,numpy as np
GAIN={'0938':.54,'0939':.54,'Dress':.65,'0940':.65}
def ramp(x,a,b):
 t=np.clip((x-a)/(b-a),0.,1.);return t*t*(3.-2.*t)

def attr(o,name,val,dt='FLOAT'):
 m=o.data;a=m.attributes.get(name)or m.attributes.new(name,dt,'POINT')
 a.data.foreach_set('value'if dt=='FLOAT'else'vector',np.ascontiguousarray(val,'f').ravel());m.update()

def setup(o,n,src):
 group=bpy.data.node_groups.new('V53.8 · 活动余量 · '+n,'GeometryNodeTree')
 mod=o.modifiers.new('V53.8 · 拉伸约束','NODES')
 for i in ['INPUT','OUTPUT']:group.interface.new_socket(name='Geometry',in_out=i,socket_type='NodeSocketGeometry')
 link=group.links.new
 def node(typ,col,lev):
  t=group.nodes.new(typ);t.location=(215*col,245*lev);return t
 def plug(a,b):
  if isinstance(a,(int,float)):b.default_value=float(a)
  else:link(a,b)
 def math(op,a,b,x,y):
  t=node('ShaderNodeMath',x,y);t.operation=op;plug(a,t.inputs[0]);plug(b,t.inputs[1]);return t.outputs[0]
 def vm(op,a,b,x,y):
  t=node('ShaderNodeVectorMath',x,y);t.operation=op;plug(a,t.inputs[0])
  if b is not None:plug(b,t.inputs[3 if op=='SCALE'else 1])
  return t.outputs[1 if op in ('LENGTH','DISTANCE')else 0]
 def at(name,dt,x,y):
  t=node('GeometryNodeInputNamedAttribute',x,y);t.data_type=dt;t.inputs['Name'].default_value=name;return t.outputs[0]
 def cv(v,dt,x,y):
  t=node('GeometryNodeFieldOnDomain',x,y);t.data_type=dt;t.domain='EDGE';link(v,t.inputs[0]);return t.outputs[0]
 if n in ('Dress','0940','Cascade'):
  # Use hip and knee centers from the PMX chain, not animation time.
  d=node('ShaderNodeValue',0,2).outputs[0];d.default_value=0.
  drv=d.driver_add('default_value').driver;drv.type='SCRIPTED'
  for tag,j in [('a','左足'),('b','左ひざ'),('c','右足'),('d','右ひざ')]:
   v=drv.variables.new();v.type='TRANSFORMS';v.name=tag
   t=v.targets[0];t.id=src;t.bone_target=j;t.transform_space='WORLD_SPACE';t.transform_type='LOC_Y'
  drv.expression='max(0,min(1,((a-b+c-d)*0.5-0.095)/0.298))'
  q=at('V538_relief','FLOAT_VECTOR',0,0)
  corr=vm('SCALE',q,d,1,0)
  y=node('GeometryNodeSetPosition',2,1);link(node('NodeGroupInput',1,1).outputs[0],y.inputs[0]);link(corr,y.inputs['Offset'])
  link(y.outputs[0],node('NodeGroupOutput',3,1).inputs[0]);mod.node_group=group
  return mod
 edges=node('GeometryNodeInputMeshEdgeVertices',0,0)
 rest=at('V538_rest','FLOAT_VECTOR',0,1)
 def ri(j):
  t=node('GeometryNodeFieldAtIndex',1,2*j);t.data_type='FLOAT_VECTOR';t.domain='POINT'
  link(rest,t.inputs['Value']);link(edges.outputs[j],t.inputs['Index']);return t.outputs['Value']
 r=vm('DISTANCE',ri(0),ri(1),2,1)
 length=vm('DISTANCE',edges.outputs[2],edges.outputs[3],2,-1)
 lim=math('MULTIPLY',r,1.15,3,1)
 den=math('MAXIMUM',length,.0001,3,-1)
 diff=math('SUBTRACT',length,lim,4,1)
 div=math('DIVIDE',diff,den,5,1)
 # Damped Jacobi projection of stretched edges. Interpolation EDGE -> POINT
 # computes the mean weighted edge midpoints and the mean weights separately.
 w=math('MAXIMUM',div,0.,6,1)
 mid2=vm('ADD',edges.outputs[2],edges.outputs[3],6,-1)
 v=cv(vm('SCALE',mid2,w,7,-1),'FLOAT_VECTOR',8,-1)
 avg=cv(math('MULTIPLY',w,2.,7,1),'FLOAT',8,1)
 pos=node('GeometryNodeInputPosition',8,2).outputs[0]
 cp=vm('SCALE',pos,avg,9,1)
 corr=vm('SUBTRACT',v,cp,10,0)
 amount=at('V538_weight','FLOAT',10,-1)
 corr=vm('SCALE',corr,amount,11,0)
 g=node('NodeGroupInput',11,1).outputs[0]
 y=node('GeometryNodeSetPosition',12,1);link(g,y.inputs[0]);link(corr,y.inputs['Offset'])
 link(y.outputs[0],node('NodeGroupOutput',13,1).inputs[0])
 mod.node_group=group
 return mod

def apply(sc,oo,src):
 from case537 import indexed,activate
 activate(sc,0);dg=bpy.context.evaluated_depsgraph_get()
 seam=indexed(oo['0943'],dg)[0]
 for n,t in GAIN.items():
  o=oo[n];p=indexed(o,bpy.context.evaluated_depsgraph_get())[0];x,y,z=p.T
  if n in ('0938','0939'):
   d=np.linalg.norm(p[:,None]-seam[None],axis=2).min(1)
   weight=ramp(d,3,33)*ramp(abs(x),135,177)
   # Preserve thin layers at the rolled elbow fold.
   ctr=np.asarray([(255.,32.,1234.),(242.,52.,1232.)] if n=='0938' else [(259.,33.,1234.),(242.,52.,1232.)])
   tmin=np.linalg.norm(np.c_[abs(x),y,z][:,None]-ctr[None],axis=2).min(1)
   weight*=ramp(tmin,4.,17.)
  else:
   weight=ramp(z,1108,980)*ramp(abs(x),90,177)
   if n=='Dress':weight*=ramp(y,10.,-38.)
   relief=np.c_[-.07*x,-.125*y-.05*(z-900),z*0]*weight[:,None]
   attr(o,'V538_relief',relief*t/1000.,'FLOAT_VECTOR')
   setup(o,n,src)
   continue
  attr(o,'V538_rest',p/1000.,'FLOAT_VECTOR');attr(o,'V538_weight',weight*t)
  setup(o,n,src)
 side(sc,oo,src)
 activate(sc,0)
def side(sc,oo,src):
 from case537 import indexed,activate
 activate(sc,0)
 o=oo['Cascade']
 x,y,z=indexed(o,bpy.context.evaluated_depsgraph_get())[0].T
 w=ramp(x,112,173)*ramp(z,1080,931)*ramp(z,760,860)
 relief=w[:,None]*np.array([-.012,.003,0.])
 attr(o,'V538_relief',relief,'FLOAT_VECTOR')
 setup(o,'Cascade',src)
 activate(sc,0)

