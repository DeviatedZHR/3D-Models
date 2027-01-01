"""Independent knitted inner facing on body points. Topology follows the waist only. 
No body deletion, no time inputs and no changes to shorts, dress or body materials.
Fields are embedded into the facing mesh when the scene is built.
"""
from pathlib import Path
import bpy,numpy as np
def apply(sc,oo,src):
 if any(o.get('waist13') for o in sc.objects):raise ValueError("second waist layer")
 data=np.load(Path(__file__).with_name('waist13fields.npz'));ids=data['src'];f=data['faces'];base=data['base'];gaps=data['mm']
 m=bpy.data.meshes.new('V53.13 / 腰衬 · 雾蓝针织')
 m.from_pydata((base*.001).tolist(),[],f.tolist());m.update()
 m.materials.append(oo['0973'].data.materials[0])
 for p in m.polygons:p.use_smooth=True
 for key,ty,z in [('waist13_source','INT',ids.astype('i')),('waist13_gap','FLOAT',(gaps*.001).astype('f'))]:
  att=m.attributes.new(key,ty,'POINT');att.data.foreach_set('value',z)
 o=bpy.data.objects.new('V53.13 / 内藏腰衬',m)
 o['waist13']=True
 o['waist13_info']='0972 evaluated waist · 0973 inner facing material'
 sc.collection.objects.link(o)
 tree=bpy.data.node_groups.new('V53.13 · 腰衬随身与厚度','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):tree.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 link=tree.links.new
 def node(t,x,y):
  n=tree.nodes.new(t);n.location=(x*205,y*200);return n
 skin=node('GeometryNodeObjectInfo',-5,4);skin.transform_space='RELATIVE';skin.inputs['Object'].default_value=oo['0972']
 index=node('GeometryNodeInputNamedAttribute',-5,1);index.data_type='INT';index.inputs['Name'].default_value='waist13_source'
 offset=node('GeometryNodeInputNamedAttribute',-2,-1);offset.data_type='FLOAT';offset.inputs['Name'].default_value='waist13_gap'
 samples=[]
 for j,name in enumerate(['Position','Normal']):
  sm=node('GeometryNodeSampleIndex',-2,3-j*2);sm.domain='POINT';sm.data_type='FLOAT_VECTOR';sm.clamp=False
  link(skin.outputs['Geometry'],sm.inputs['Geometry']);link(node('GeometryNodeInput'+name,-3,3-j*2).outputs[0],sm.inputs['Value']);link(index.outputs[0],sm.inputs['Index'])
  samples.append(sm.outputs[0])
 scale=node('ShaderNodeVectorMath',-1,0);scale.operation='SCALE';link(samples[1],scale.inputs[0]);link(offset.outputs[0],scale.inputs[3])
 put=node('GeometryNodeSetPosition',0,2);link(node('NodeGroupInput',-1,4).outputs[0],put.inputs[0]);link(samples[0],put.inputs['Position']);link(scale.outputs[0],put.inputs['Offset']);link(put.outputs[0],node('NodeGroupOutput',1,2).inputs[0])
 mod=o.modifiers.new('衬里 · 逐点跟随皮肤','NODES');mod.node_group=tree
 m.update();o.update_tag();bpy.context.view_layer.update()
 return o
