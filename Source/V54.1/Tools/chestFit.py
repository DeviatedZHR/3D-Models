"""Local graded fit. Follow the actual posed garment neighbourhood and matching inner surface."""
import numpy as np
from pathlib import Path
def apply(s,o,tag='chestFit'):
 import bpy
 from shell14 import Graph,add
 data=np.load(Path(__file__).parent/(tag+'.npz'))
 m=o['0940']
 if m.data.users>1:m.data=m.data.copy()
 ev=m.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 ix=np.zeros(len(m.data.vertices),int)
 ix[[u.vertex_index for u in m.data.loops]]=[u.vertex_index for u in ev.loops]
 assert np.array_equal(ix,data['mapping'])
 result=np.zeros((len(ev.vertices),data['w'].shape[1]));result[data['inc']]=data['w']
 table=np.zeros(result.shape,int);table[data['inc']]=np.c_[data['ns'],data['idx']]
 g=Graph('V54.1 · 胸侧裁片顺形');inner=g.src(o['Dress'],-9,-25);v=None
 for j in range(table.shape[1]):
  row=16-3*j;id='KS541DartIdx%02d'%j;wt='KS541DartWeight%02d'%j
  add(m.data,id,table[ix,j],'INT');add(m.data,wt,result[ix,j])
  x=g.sample(g.start if j<data['ns'].shape[1] else inner,g.pos,g.attr(id,-8,row,'INT'),-6,row)
  df=g.vec('SUBTRACT',x,g.pos,-5,row)
  y=g.vec('SCALE',df,g.attr(wt,-5,row-1),-3,row)
  v=g.vec('ADD',v,y,0,row) if v is not None else y
 def point(i,x,y):
  n=g.node('FunctionNodeInputInt',x,y);n.integer=i;return g.sample(g.start,g.pos,n.outputs[0],x+1,y)
 # Retain fold clearance when either armhole compresses.
 amount=None
 for j,(u,z,a,b,sg) in enumerate([(131,126,10.35,12.27,-1),(319,2244,8.09,9.38,1)]):
  y=13-9*j
  length=g.node('ShaderNodeVectorMath',4,y);length.operation='DISTANCE'
  g.link(point(u,2,y),length.inputs[0]);g.link(point(z,2,y-2),length.inputs[1])
  rng=g.node('ShaderNodeMapRange',5,y);rng.clamp=True;rng.interpolation_type='SMOOTHERSTEP'
  g.link(length.outputs['Value'],rng.inputs[0])
  for h,x in zip(rng.inputs[1:5],[a*.001,b*.001,1.,0.]):h.default_value=x
  fac=np.zeros(len(ev.vertices));ids=data['inc']
  ref=np.array([ev.vertices[int(i)].co.x for i in ids])
  P=np.isin(ids,[125,131,121,273,277,319,255,168,169,167,132,134,138])
  fac[ids]=(ref*sg>0)*1.0
  key='KS541Axilla%d'%j
  add(m.data,key,fac[ix])
  drop=g.node('ShaderNodeMath',6,y);drop.operation='MULTIPLY';g.link(rng.outputs[0],drop.inputs[0]);g.link(g.attr(key,4,y-4),drop.inputs[1])
  if amount is None:amount=drop.outputs[0]
  else:
   sm=g.node('ShaderNodeMath',7,y);sm.operation='ADD';g.link(amount,sm.inputs[0]);g.link(drop.outputs[0],sm.inputs[1]);amount=sm.outputs[0]
 sub=g.node('ShaderNodeMath',8,2);sub.operation='SUBTRACT';sub.inputs[0].default_value=1;g.link(amount,sub.inputs[1])
 g.end(m,g.vec('SCALE',v,sub.outputs[0],8,0),True);m.data.update();m.update_tag();bpy.context.view_layer.update()
