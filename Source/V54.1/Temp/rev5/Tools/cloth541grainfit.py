"""Independent grain vector attribute. Keep editable atlas coordinates and original map assignments."""
from pathlib import Path
import bpy,numpy as np
R541=Path(__file__).resolve().parents[1]
def apply(s,o):
 for k in 'Dress 0940 0938 0939 0935 0936 0941 0942 0948 0949 0950'.split():
  ob=o[k];me=ob.data
  if me.attributes.get('KS541_Grain'):continue
  field=np.load(R541/'Temp'/f'clothFlow_{k}.npz')
  handle=me.attributes.new('KS541_Grain','FLOAT_VECTOR','CORNER')
  handle.data.foreach_set('vector',field['attribute'].ravel())
  me.attributes.new('KS541_Direction','FLOAT','CORNER').data.foreach_set('value',field['angle'])
  me.update()
  mat=me.materials[0];tree=mat.node_tree;N=tree.nodes;link=tree.links.new
  tile=N['物理密度 · 64 根纱线'];nm=N['织纹切线法线']
  src=nm.inputs['Color'].links[0].from_socket
  def attribute(label,name,x,y):
   z=N.new('ShaderNodeAttribute');z.label=label;z.name=name;z.attribute_name=name;z.parent=tile.parent;z.location=(x,y);return z
  coord=attribute('沿经线 · 毫米积分场','KS541_Grain',-20,-215)
  link(coord.outputs['Vector'],tile.inputs[0])
  angle=attribute('相对裁片的切线旋转','KS541_Direction',1320,810)
  rot=N.new('ShaderNodeVectorRotate');rot.parent=tile.parent;rot.location=(1770,795)
  rot.rotation_type='Z_AXIS';rot.label='经线法线对齐';rot.inputs['Center'].default_value=(.5,.5,.5)
  link(src,rot.inputs['Vector']);link(angle.outputs['Fac'],rot.inputs['Angle']);link(rot.outputs['Vector'],nm.inputs['Color'])
  mat['grain541']='F171 · tangent least squares / periodic'
 bpy.context.view_layer.update()
