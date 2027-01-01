"""Carry existing 0937 cloth onto only the newly sewn portion of shoulder band 0943."""
import numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1];T=R/'Temp'
def apply(s,o):
 import bpy
 lapel=o['0937']
 if lapel.data.users>1:lapel.data=lapel.data.copy()
 old=np.load(T/'clothUV_R0937.npz');new=np.load(T/'clothUV_H0937.npz')
 current=lapel.data.uv_layers['KS_Textile541']
 a=np.empty_like(old['uv'],dtype='f');current.data.foreach_get('uv',a.ravel())
 assert np.array_equal(a,old['uv']) and int(old['charts'])==int(new['charts']) and float(old['ppm'])==float(new['ppm'])
 current.data.foreach_set('uv',new['uv'].astype('f').ravel())
 lapel.data.materials[0]['KS541_atlas']='H0937'
 lapel.data.update();lapel.update_tag()
 ob=o['0943']
 if ob.data.users>1:ob.data=ob.data.copy()
 me=ob.data;d=np.load(T/'clothHoodDye.npz');c=np.load(T/'clothUV_H0943.npz')
 n=int(d['basecount']);assert len(me.loops)==n+len(d['li'])
 assert np.array_equal(np.array([u.vertex_index for u in me.loops[n:]]),d['li'])
 assert me.uv_layers.get('KS_Textile541') is None
 act=me.uv_layers.active.name;ren=next(u.name for u in me.uv_layers if u.active_render)
 for name,key in [('KS_Bake16','bake'),('衔接带','art')]:
  x=np.empty((len(me.loops),2),'f');me.uv_layers[name].data.foreach_get('uv',x.ravel())
  x[n:]=d[key];me.uv_layers[name].data.foreach_set('uv',x.ravel())
 uv=me.uv_layers.new(name='KS_Textile541',do_init=False)
 uv.data.foreach_set('uv',c['uv'].astype('f').ravel())
 me.uv_layers.active=me.uv_layers[act];me.uv_layers[ren].active_render=True
 col=np.zeros((len(me.loops),4),'f');col[n:]=d['color']
 dye=me.attributes.new('KS541_HoodDye','FLOAT_COLOR','CORNER');dye.data.foreach_set('color',col.ravel())
 # The original strip turns through approximately 90 degrees at these two end folds.
 # Separate normals at the existing seam, keep all interior loops smooth and shared.
 count=0
 for e in me.edges:
  if set(e.vertices) in ({32,33},{62,63},{32,208},{62,212}):e.use_edge_sharp=True;count+=1
 assert count==4
 bpy.context.view_layer.update()
 band=lapel.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
 attr=np.zeros((len(me.vertices),3),'f')
 top=np.array([32,213,214,215,62])
 attr[top]=np.array([band.attributes['V523_Roll'].data[k].vector[:] for k in [559,447,441,437,450]])
 bottom=np.array([33,208,209,210,211,212,63])
 for j in range(3):
  attr[bottom,j]=np.interp(np.linspace(0,4,len(bottom)),np.arange(5),attr[top,j])
 roll=me.attributes.new('V523_Roll','FLOAT_VECTOR','POINT');roll.data.foreach_set('vector',attr.ravel())
 mat=o['0937'].data.materials[0].copy()
 mat.name='V54.1 · 0943 / 帽根原色延续'
 tree=mat.node_tree;N=tree.nodes
 image=N['Image Texture']
 src=image.outputs['Color'];dest=[l.to_socket for l in src.links]
 a=N.new('ShaderNodeAttribute');a.attribute_name=a.name='KS541_HoodDye';a.label='帽根与后片的接缝原色';a.location=(image.location.x+35,image.location.y-410)
 for to in dest:tree.links.new(a.outputs['Color'],to)
 for node in N:
  if node.type=='UVMAP'and node.uv_map=='PMX_UV':node.uv_map='KS_Textile541'
 mat['reference_ppm']=float(c['ppm']);mat['chart_count']=int(c['charts']);mat['KS541_atlas']='H0943'
 N['物理密度 · 64 根纱线'].inputs['Scale'].default_value=float(c['res'])/(float(c['ppm'])*64*mat['pitch_mm'])
 idx=len(me.materials);me.materials.append(mat)
 for poly in me.polygons:
  if poly.loop_start>=n:poly.use_smooth=True;poly.material_index=idx
 me.update();ob.update_tag();bpy.context.view_layer.update()
 print('Hood dye',idx,len(me.loops)-n,mat['chart_count'],mat['pitch_mm'],flush=True)
