"""V54.1 pulls the original lapel's free inside edge towards shoulder anchors."""
from pathlib import Path
import numpy as np
def apply(s,o):
 from shell14 import Graph,add
 m=o['0937']
 for modifier in list(m.modifiers):
  if '翻领内缘贴肩' in modifier.name or '翻领整带' in modifier.name:m.modifiers.remove(modifier)
 if m.data.users>1:m.data=m.data.copy()
 for attr in list(m.data.attributes):
  if attr.name.startswith('KS541roll_'):m.data.attributes.remove(attr)
 data=dict(np.load(Path(__file__).with_suffix('.npz')))
 assert len(m.data.vertices)==len(data['weight'])
 g=Graph('V54.1 • 翻领整带贴合')
 body=g.src(o['0972'],-13,0)
 normal=g.node('GeometryNodeInputNormal',-12,4).outputs[0]
 total=None
 for i,(a,b,r) in enumerate(zip(data['rim'],data['anchors'],data['margin'])):
  if not np.any(data['weight'][:,i]):continue
  y=5-i*6
  tag='KS541roll_%d'%int(a)
  add(m.data,tag,data['weight'][:,i])
  def fixed(idx,x,h):
   n=g.node('FunctionNodeInputInt',x,h);n.integer=int(idx);return n.outputs[0]
  idx=fixed(b,-10,y)
  ref=g.sample(body,g.pos,idx,-9,y)
  n=g.sample(body,normal,idx,-9,y-1.7)
  val=g.node('ShaderNodeValue',-9,y-3);val.outputs[0].default_value=float(r*.001)
  target=g.vec('ADD',ref,g.vec('SCALE',n,val.outputs[0],-8,y-2),-7,y)
  start=g.sample(g.start,g.pos,fixed(a,-8,y-4),-7,y-2)
  shift=g.vec('SUBTRACT',target,start,-6,y)
  limit=g.node('ShaderNodeVectorMath',-5,y);limit.operation='MAXIMUM';g.link(shift,limit.inputs[0]);limit.inputs[1].default_value=(-.001 if int(a)==220 else -1,-1,-(8.0 if int(a) in (226,227) else float(data['limit']))*.001)
  piece=g.vec('SCALE',limit.outputs[0],g.attr(tag,-5,y-2),-4,y)
  total=piece if total is None else g.vec('ADD',total,piece,-3,y)
 # The short return at the front edge is brought inside the previous lip.
 trim=data['trim']*.001
 add(m.data,'KS541roll_return',trim)
 n=g.node('ShaderNodeCombineXYZ',0,-6)
 g.link(g.attr('KS541roll_return',-1,-6),n.inputs[1])
 add(m.data,'KS541roll_lift',data.get('lift',np.zeros(len(m.data.vertices)))*.001)
 g.link(g.attr('KS541roll_lift',-1,-8),n.inputs[2])
 total=g.vec('ADD',total,n.outputs[0],1,2)
 g.end(m,total,True)
 m.data.update();m.update_tag()
