"""C1 shell extension with the original surface driver, sleeve topology only."""
from pathlib import Path
import numpy as np
def apply(s,o):
 import bpy
 dr=o['Dress']
 if dr.get('inner16'):return
 old=dr.data
 data=np.load(Path(__file__).with_suffix('.npz'))
 p=data['base'];si=data['si'];sw=data['sw'];g=data['gap']
 oldn=len(old.vertices)
 assert oldn==8790 and len(old.polygons)==16861 and len(old.loops)==3*16861
 n=len(p)
 tr=np.empty((len(old.polygons),3),'i');old.loops.foreach_get('vertex_index',tr.ravel())
 f=np.vstack((tr,data['ff']))
 m=bpy.data.meshes.new('V53.16 · 白搭袖窿外扩')
 m.from_pydata((p*.001).tolist(),[],f.tolist())
 for mat in old.materials:m.materials.append(mat)
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 for name in ('Panel','Cut'):
  olduv=old.uv_layers[name]
  uv=np.empty((len(old.loops),2),'f');olduv.data.foreach_get('uv',uv.ravel())
  lay=m.uv_layers.new(name=name)
  lay.data.foreach_set('uv',np.vstack((uv,data['uv'].reshape(-1,2))).astype('f').ravel())
  lay.active_render=olduv.active_render
 m.uv_layers.active_index=old.uv_layers.active_index
 lookup={'KS_Gap':g*.001}
 for j in range(3):lookup['KS_Mix'+str(j)]=sw[:,j];lookup['KS_Body'+str(j)]=si[:,j]
 for a in old.attributes:
  if not a.name.startswith('KS_'):continue
  assert a.domain=='POINT' and a.data_type in ['FLOAT','INT']
  x=np.zeros(n,'f' if a.data_type=='FLOAT' else 'i');a.data.foreach_get('value',x[:oldn])
  if a.name in lookup:x[:]=lookup[a.name]
  m.attributes.new(a.name,a.data_type,'POINT').data.foreach_set('value',x)
 m.update()
 dr.data=m;dr['inner16']=True;dr['v5316_extra']=n-oldn;dr.update_tag();bpy.context.view_layer.update()

