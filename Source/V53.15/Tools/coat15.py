import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b15 import *

import inner15
def patch(co,dr):
 g=[]
 for j,m in enumerate(co.modifiers):
  if m.type!='NODES':continue
  has=any(i.type=='OBJECT_INFO' and i.inputs[0].default_value and i.inputs[0].default_value.get('v5313proxy')for i in m.node_group.nodes)
  if not has:continue
  m.node_group=m.node_group.copy()
  for i in m.node_group.nodes:
   if i.type=='OBJECT_INFO' and i.inputs[0].default_value and i.inputs[0].default_value.get('v5313proxy'):
    i.inputs[0].default_value=dr
    g.append((j,m.name,i.name,dr.name))
  m.node_group.name='C1 / '+m.name
 assert len(g)==5
 return g
def apply(sc,oo):
 inner15.apply(sc,oo)
 co=oo['0940'];dr=oo['Dress']
 if co.data.users>1:co.data=co.data.copy()
 links=patch(co,dr)
 if 'raw'not in sys.argv:
  follow(co,dr)
  for ob in list(sc.objects):
   if ob.get('v5313proxy'):
    assert not any(n.inputs[0].default_value==ob for m in co.modifiers if m.type=='NODES'for n in m.node_group.nodes if n.type=='OBJECT_INFO')
    B.objects.remove(ob,do_unlink=True)
 C.view_layer.update()
def follow(co,dr):
 from shell14 import Graph,add
 data=np.load(home/'Tools/fit15.npz')
 g=Graph('V53.15 · 裁片余量与肩袖分区')
 for key in data.files:
  a=data[key]
  if a.ndim==2:
   field=co.data.attributes.new('KS15_'+key,'FLOAT_VECTOR','POINT')
   field.data.foreach_set('vector',(a*.001).astype('f').ravel())
  elif key in ['idx','root']:add(co.data,'KS15_'+key,a,'INT')
  else:add(co.data,'KS15_'+key,a*(.001 if key=='restx' else 1))
 def attr(k,x,y,kind='FLOAT'):return g.attr('KS15_'+k,x,y,kind)
 def op(kind,a,b,x,y):
  h=g.node('ShaderNodeMath',x,y);h.operation=kind;g.link(a,h.inputs[0]);g.link(b,h.inputs[1]);return h.outputs[0]
 src=g.src(dr,-11,-3)
 sleeve=g.sample(g.start,g.pos,attr('root',-9,5,'INT'),-7,6)
 anchor=g.node('FunctionNodeInputInt',-10,1);anchor.integer=153
 shoulder=g.sample(src,g.pos,anchor.outputs[0],-8,2)
 dx=g.vec('SUBTRACT',sleeve,shoulder,-6,5)
 sep=g.node('ShaderNodeSeparateXYZ',-5,5);g.link(dx,sep.inputs[0])
 span=op('SUBTRACT',sep.outputs['X'],attr('restx',-5,3),-4,5)
 side=op('MULTIPLY',span,attr('sign',-4,2),-3,5)
 n=g.node('ShaderNodeMapRange',-2,5);n.clamp=True;n.interpolation_type='SMOOTHSTEP';g.link(side,n.inputs[0])
 n.inputs[1].default_value=.003;n.inputs[2].default_value=.027
 w=op('MULTIPLY',n.outputs[0],attr('weight',-2,1),-1,4)
 point=g.sample(src,g.pos,attr('idx',-9,-2,'INT'),-7,-2)
 delta=g.vec('SUBTRACT',g.vec('ADD',point,attr('ref',-6,-4,'FLOAT_VECTOR'),-5,-1),g.pos,-3,-1)
 offset=g.vec('ADD',g.vec('SCALE',delta,w,1,2),attr('bias',0,-1,'FLOAT_VECTOR'),2,3)
 g.end(co,offset,True)
 co['Fit_version']='C1 · B1 body shell'
 co.data.update();co.update_tag()
