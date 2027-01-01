"""C1 shell extension with the original surface driver, sleeve topology only."""
from pathlib import Path
import numpy as np
def apply(s,o):
 import bpy
 dr=o['Dress']
 if dr.get('yoke541'):return
 old=dr.data
 data=np.load(Path(__file__).with_suffix('.npz'))
 p=data['base'];si=data['si'];sw=data['sw'];g=data['gap']
 oldn=len(old.vertices)
 assert oldn==9661 and len(old.polygons)==18593 and len(old.loops)==3*18593
 n=len(p)
 tr=np.empty((len(old.polygons),3),'i');old.loops.foreach_get('vertex_index',tr.ravel())
 f=np.vstack((tr,data['ff']))
 m=bpy.data.meshes.new('V54.1 · 白搭袖窿外扩')
 m.from_pydata((p*.001).tolist(),[],f.tolist())
 for mat in old.materials:m.materials.append(mat)
 m.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
 for name in list(old.uv_layers.keys()):
  olduv=old.uv_layers[name]
  uv=np.empty((len(old.loops),2),'f');olduv.data.foreach_get('uv',uv.ravel())
  lay=m.uv_layers.new(name=name)
  lay.data.foreach_set('uv',np.vstack((uv,data['uv'].reshape(-1,2) if name in ['Panel','Cut'] else np.zeros((3*len(data['ff']),2)))).astype('f').ravel())
  lay.active_render=olduv.active_render
 m.uv_layers.active_index=old.uv_layers.active_index
 lookup={'KS_Gap':g*.001}
 for j in range(3):lookup['KS_Mix'+str(j)]=sw[:,j];lookup['KS_Body'+str(j)]=si[:,j]
 for a in old.attributes:
  if a.domain!='POINT' or not a.name.startswith('KS_'):continue
  assert a.domain=='POINT' and a.data_type in ['FLOAT','INT']
  x=np.zeros(n,'f' if a.data_type=='FLOAT' else 'i');a.data.foreach_get('value',x[:oldn])
  if a.name in lookup:x[:]=lookup[a.name]
  m.attributes.new(a.name,a.data_type,'POINT').data.foreach_set('value',x)
 m.update()
 dr.data=m;dr['yoke541']=True;dr['v541_extra']=n-oldn;dr.update_tag();bpy.context.view_layer.update()
 fac=o.get('Facing')
 if fac:
  if fac.data.users>1:fac.data=fac.data.copy()
  lay=fac.data.attributes['lay5311']
  pts=np.load(Path(__file__).with_suffix('.npz'))['frontal'] if 'frontal'in data else np.load(Path(__file__).resolve().parents[2]/'V53.16/Temp/D1_extra.npz')['p'][171,:429]
  for i,(x,y,z) in enumerate(pts):
   if z<1320 and y<-20 and abs(x)<108:
    lay.data[i].value=max(lay.data[i].value,.00085)
  fac.data.update()
  fac.update_tag()
  bpy.context.view_layer.update()

