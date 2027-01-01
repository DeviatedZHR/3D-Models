"""Limit longitudinal extension across the hidden joining strip and posterior collar.
Both ends share the excess. Adjacent panels bind to this strip upstream of shoulder shaping.
"""
import bpy,numpy as np
from sleeve12 import frame
def bridge(o,links):
 n=len(o.data.vertices)
 # Spring rest limits are calibrated in garment millimeters. Zero limit disables correction.
 group=bpy.data.node_groups.new('V533 · 连接片应变回收 / '+o.name,'GeometryNodeTree')
 for i in ['INPUT','OUTPUT']:group.interface.new_socket(name='Geometry',in_out=i,socket_type='NodeSocketGeometry')
 def nd(t,x,y):
  a=group.nodes.new(t);a.location=(x,y);return a
 def put(a,b):
  if isinstance(a,(int,float)):b.default_value=a
  else:group.links.new(a,b)
 def calc(t,a,b,x,z,vec=False):
  m=nd('ShaderNodeVectorMath' if vec else 'ShaderNodeMath',x,z);m.operation=t;put(a,m.inputs[0])
  if b!=None:put(b,m.inputs['Scale'] if t=='SCALE' else m.inputs[1])
  return m.outputs[1 if t=='LENGTH' else 0]
 def field(name,typ,default,idx):
  tag='ks533_'+name
  att=o.data.attributes.new(tag,typ,'POINT');q=np.full(n,default,dtype='i' if typ=='INT' else 'f')
  for i,j,limit in links:
   q[i],q[j]=(j,i) if idx==0 else ((limit/1000,limit/1000) if idx==1 else ((0.,1.) if i==66 else (.5,.5)))
  att.data.foreach_set('value',q)
  a=nd('GeometryNodeInputNamedAttribute',-880,-290-idx*300);a.data_type=typ;a.inputs['Name'].default_value=tag;return a.outputs['Attribute']
 index=field('anchor','INT',0,0);lim=field('limit','FLOAT',1.,1)
 geo=nd('NodeGroupInput',-900,180).outputs[0];pos=nd('GeometryNodeInputPosition',-880,-90).outputs[0]
 samp=nd('GeometryNodeSampleIndex',-615,30);samp.data_type='FLOAT_VECTOR';samp.domain='POINT'
 put(geo,samp.inputs['Geometry']);put(pos,samp.inputs['Value']);put(index,samp.inputs['Index'])
 vec=calc('SUBTRACT',samp.outputs[0],pos,-390,0,True);L=calc('LENGTH',vec,None,-190,-155,True)
 amt=calc('MAXIMUM',0,calc('SUBTRACT',1.,calc('DIVIDE',lim,L,15,-280),215,-250),410,-230)
 weight=calc('MULTIPLY',amt,field('share','FLOAT',0.,2),595,-240);off=calc('SCALE',vec,weight,795,0,True)
 node=nd('GeometryNodeSetPosition',1000,190);put(geo,node.inputs[0]);put(off,node.inputs['Offset']);put(node.outputs[0],nd('NodeGroupOutput',1215,180).inputs[0])
 o.modifiers.new('V533 · 接缝回收','NODES').node_group=group
def apply(sc,ob):
 frame(sc,0)
 bridge(ob['0943'],[(70,71,5.02),(66,67,9.65),(198,199,4.64),(4,77,3.96)])
 bridge(ob['0937'],[(568,572,78.8),(565,571,75.1)])
 frame(sc,0)
 return {'bridge':4,'collar':2}
