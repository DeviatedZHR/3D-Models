"""Local edge constraints, evaluated on the current posed geometry. No keyed state."""
import numpy as np
from pathlib import Path
def apply(s,o):
 from shell14 import Graph
 d=np.load(Path(__file__).with_suffix('.npz'));m=o['0937']
 if m.data.users>1:m.data=m.data.copy()
 g=Graph('V54.1 · 领口与兜帽张力')
 for j,arr in enumerate(d['slots']):
  a=m.data.attributes.new('KS541_edge_%s'%j,'FLOAT_VECTOR','POINT');a.data.foreach_set('vector',arr.astype('f').ravel())
 sub=Graph('V54.1 · 织物局部长度约束')
 sub.g.interface.new_socket(name='Reference',in_out='INPUT',socket_type='NodeSocketGeometry')
 ref=sub.start.node.outputs['Reference']
 def fn(key,x,y,c,r):
  n=sub.node('ShaderNodeMath',c,r);n.operation=key
  for i,t in enumerate((x,y)):
   if isinstance(t,(int,float)):n.inputs[i].default_value=t
   else:sub.link(t,n.inputs[i])
  return n.outputs[0]
 def length(v,x,y):
  n=sub.node('ShaderNodeVectorMath',x,y);n.operation='LENGTH';sub.link(v,n.inputs[0]);return n.outputs['Value']
 total=cnt=None
 for j in range(len(d['slots'])):
  y=6-6*j
  split=sub.node('ShaderNodeSeparateXYZ',-10,y);sub.link(sub.attr('KS541_edge_%s'%j,-11,y,'FLOAT_VECTOR'),split.inputs[0])
  ix,lo,hi=split.outputs[:]
  pt=sub.sample(sub.start,sub.pos,ix,-9,y)
  df=sub.vec('SUBTRACT',sub.pos,pt,-8,y)
  le=length(df,-7,y)
  change=fn('SUBTRACT',fn('MINIMUM',fn('MAXIMUM',le,lo,-6,y),hi,-5,y),le,-4,y)
  inc=sub.vec('SCALE',sub.vec('NORMALIZE',df,None,-5,y+1),change,-3,y)
  flag=fn('GREATER_THAN',fn('ABSOLUTE',change,0.,-3,y-1),.000001,-2,y-1)
  total=inc if total is None else sub.vec('ADD',total,inc,-1,y)
  cnt=flag if cnt is None else fn('ADD',cnt,flag,-1,y-1)
 scale=fn('DIVIDE',.42,fn('MAXIMUM',1.,cnt,0,-2),1,-2)
 shift=sub.vec('SCALE',total,scale,1,0)
 pts=sub.vec('ADD',sub.pos,shift,2,0)
 anchor=sub.sample(ref,sub.pos,sub.node('GeometryNodeInputIndex',-2,9).outputs[0],-1,9)
 vec=sub.vec('SUBTRACT',pts,anchor,3,1)
 cap=fn('MINIMUM',1.,fn('DIVIDE',.00990,fn('MAXIMUM',length(vec,4,0),.00001,5,0),6,0),7,0)
 sub.end(m,sub.vec('ADD',anchor,sub.vec('SCALE',vec,cap,8,0),9,1))
 m.modifiers.remove(m.modifiers[-1])
 cur=g.start
 for k in range(int(d['it'])):
  node=g.node('GeometryNodeGroup',k,5);node.node_tree=sub.g
  g.link(cur,node.inputs[0]);g.link(g.start,node.inputs[1]);cur=node.outputs[0]
 g.link(cur,g.node('NodeGroupOutput',k+1,5).inputs[0])
 m.modifiers.new(g.g.name,'NODES').node_group=g.g
 m.data.update();m.update_tag()
