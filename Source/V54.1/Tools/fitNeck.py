from pathlib import Path
import sys,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp'
def apply(s=None,o=None):
 import bpy
 sys.path.insert(0,str(R/'Tools'))
 from base541 import b16
 from shell14 import Graph,add
 if s is None:s=next(scene for scene in bpy.data.scenes if scene.get('trial')=='B1')
 if o is None:o=b16.ids(s)
 m=o['0937'];dg=bpy.context.evaluated_depsgraph_get()
 assert s.get('trial')=='B1' and len(m.data.vertices)==1195
 if m.data.users>1:m.data=m.data.copy()
 arr=np.load(Path(__file__).with_suffix('.npz'))
 w=arr['delta']
 ix=arr['ix']
 assert len(ix)==len(m.data.vertices) and w.shape==(1056,3)
 a=m.data.attributes.new('KS541_rollFit','FLOAT_VECTOR','POINT')
 a.data.foreach_set('vector',(w[ix]*.001).astype('f').ravel())
 g=Graph('V54.1 · 翻领内曲线')
 g.end(m,g.attr('KS541_rollFit',-4,3,'FLOAT_VECTOR'),True)
 m.data.update();m.update_tag();bpy.context.view_layer.update()

