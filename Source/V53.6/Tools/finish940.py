import sys
from pathlib import Path
import bpy,numpy as np
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
from hit535 import tree,selfcheck,hits
def setup():
 bpy.ops.wm.open_mainfile(filepath=str(P6),load_ui=False)
 sc=next(s for s in B.scenes if s.get('trial')=='U1')
 oo=ids(sc)
 return sc,oo
def apply(oo):
 o=oo['0940']
 m=o.modifiers.new('V53.6 · 胸侧折返留量','NODES')
 g=m.node_group=bpy.data.node_groups.new('U1 / 0940 · 局部折返','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 nodes=g.nodes;link=g.links.new
 a=nodes.new('NodeGroupInput');a.location=(-550,230)
 b=nodes.new('NodeGroupOutput');b.location=(200,180)
 s=nodes.new('GeometryNodeSetPosition');s.location=(-50,220)
 u=nodes.new('GeometryNodeInputNamedAttribute');u.location=(-450,-50);u.data_type='FLOAT_VECTOR'
 att=o.data.attributes.new(name='536_return_allowance',type='FLOAT_VECTOR',domain='POINT')
 data=np.zeros((len(o.data.vertices),3),'f')
 for i,dx in [(146,3.),(147,-.2),(307,2.25),(311,1.),(353,.2),(2504,-.1)]:data[i,0]=dx*.001
 data=data@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T
 att.data.foreach_set('vector',np.ascontiguousarray(data,'f').ravel())
 u.inputs['Name'].default_value=att.name
 link(u.outputs['Attribute'],s.inputs['Offset']);link(a.outputs[0],s.inputs['Geometry']);link(s.outputs[0],b.inputs[0])
def test():
 sc,oo=setup();o=oo['0940'];apply(oo);C.view_layer.update()
 res=[]
 for f in list(range(119,165))+list(range(119))+list(range(165,172)):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  p,t=geom(o,dg);g=tree(p,t);z=selfcheck(g,t)
  hs=[len(hits(g,tree(*geom(oo[n],dg))))for n in ['Dress','0972']]
  if len(z)or sum(hs):
   print('HIT',f,hs,t[z].tolist()[:3],flush=True)
   res.append([f,len(z),*hs])
 print('TOTAL',res,flush=True)
if __name__=='__main__' and 'test' in sys.argv:test()
