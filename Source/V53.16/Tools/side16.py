from pathlib import Path
import numpy as np
def apply(s,o):
 from shell14 import Graph,add
 co=o['0940'];dr=o['Dress']
 data=np.load(Path(__file__).with_name('side16.npz'))
 g=Graph('V53.16 · 后腰圆顺与提肩分力')
 for key in data.files:
  a=data[key]
  if a.ndim==2:
   field=co.data.attributes.new('KS16s_'+key,'FLOAT_VECTOR','POINT')
   field.data.foreach_set('vector',(a*.001).astype('f').ravel())
  elif key=='root':add(co.data,'KS16s_'+key,a,'INT')
  else:add(co.data,'KS16s_'+key,a*.001)
 def attr(k,x,y,kind='FLOAT'):return g.attr('KS16s_'+k,x,y,kind)
 src=g.src(dr,-11,0)
 sleeve=g.sample(g.start,g.pos,attr('root',-9,5,'INT'),-7,6)
 anchor=g.node('FunctionNodeInputInt',-10,1);anchor.integer=153
 body=g.sample(src,g.pos,anchor.outputs[0],-8,2)
 dx=g.vec('SUBTRACT',sleeve,body,-6,5)
 sep=g.node('ShaderNodeSeparateXYZ',-5,5);g.link(dx,sep.inputs[0])
 span=g.node('ShaderNodeMath',-4,5);span.operation='SUBTRACT';g.link(sep.outputs['Z'],span.inputs[0]);g.link(attr('rest',-5,3),span.inputs[1])
 n=g.node('ShaderNodeMapRange',-2,5);n.clamp=True;n.interpolation_type='SMOOTHSTEP';g.link(span.outputs[0],n.inputs[0])
 n.inputs[1].default_value=.065;n.inputs[2].default_value=.09
 offset=g.vec('ADD',g.vec('SCALE',attr('flow',-1,3,'FLOAT_VECTOR'),n.outputs[0],1,2),attr('smooth',0,-1,'FLOAT_VECTOR'),2,3)
 g.end(co,offset,True)
 co.data.update()
 co.update_tag()
