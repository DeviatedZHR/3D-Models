"""Apply the dedicated inside return after cuff541. Never edit prior loops or colors."""
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];T=R/'Temp'
def apply(s,o):
 import bpy
 for k in ('0941','0942'):
  obj=o[k]
  if obj.data.users>1:obj.data=obj.data.copy()
  me=obj.data;pack=np.load(T/f'clothCuff_{k}.npz');n=int(pack['oldcorner']);count=len(me.loops)
  assert count==n+len(pack['li'])
  assert np.array_equal([a.vertex_index for a in me.loops[n:]],pack['li'])
  def update(layer,field,value):
   x=np.empty((count,)+value.shape[1:],'f')
   layer.data.foreach_get(field,x.ravel());x[n:]=value
   layer.data.foreach_set(field,x.ravel())
  for name in ('KS_Bake16','PMX_UV','KS_Textile541'):
   update(me.uv_layers[name],'uv',pack[name])
  for name,typ,field,key in [('KS541_Grain','FLOAT_VECTOR','vector','attribute'),('KS541_Direction','FLOAT','value','angle'),('KS541_Fold','FLOAT','value','mask'),('KS541_FoldDye','FLOAT_COLOR','color','color')]:
   layer=me.attributes.get(name) or me.attributes.new(name,typ,'CORNER')
   update(layer,field,pack[key])
  mat=me.materials[0]
  if mat.users>1:mat=me.materials[0]=mat.copy()
  tree=mat.node_tree;N=tree.nodes;link=tree.links.new
  if not N.get('KS541_FoldDye'):
   u=N['Image Texture'];src=u.outputs['Color'];dest=[l.to_socket for l in src.links]
   x,y=u.location
   def attr(key,label,y):
    a=N.new('ShaderNodeAttribute');a.name=key;a.attribute_name=key;a.label=label;a.location=(x,y);return a
   mask=attr('KS541_Fold','翻边原有裁片界线',y-395)
   color=attr('KS541_FoldDye','两边缘原色连续过渡',y-610)
   mix=N.new('ShaderNodeMixRGB');mix.location=(x+320,y-390);mix.label='沿用原色 · 袖筒至袖口'
   link(mask.outputs['Fac'],mix.inputs[0]);link(src,mix.inputs[1]);link(color.outputs['Color'],mix.inputs[2])
   for to in dest:link(mix.outputs[0],to)
  mat['KS541_atlas']='CF'+k
  mat['chart_count']=int(pack['charts'])
  me.update();obj.update_tag()
  print(k,'fold charts',int(pack['extra']),'new triangles',len(pack['idx']),flush=True)
 bpy.context.view_layer.update()

