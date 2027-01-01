"""V53.13. Preserve the existing seam cut and raised collar. Apply closest-surface correction after rigging."""
from pathlib import Path
import bpy,numpy as np
def apply(sc,oo,src):
 o=oo['Dress'];body=oo['0972']
 name='V53.13 · 内搭侧缘随形'
 assert len(o.data.vertices)==3339 and not o.modifiers.get(name)
 w,limit=np.load(Path(__file__).with_name('skin13alt.npy')).T
 group=bpy.data.node_groups.new(name,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):group.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 link=group.links.new
 def node(ty,x,y):
  n=group.nodes.new(ty);n.location=(x*215,y*215);return n
 def field(key,q,x,y):
  a=o.data.attributes.new(key,'FLOAT','POINT')
  a.data.foreach_set('value',q.astype('f').ravel())
  n=node('GeometryNodeInputNamedAttribute',x,y);n.data_type='FLOAT';n.inputs['Name'].default_value=key
  return n.outputs[0]
 def op(kind,a,b,x,y):
  n=node('ShaderNodeMath',x,y);n.operation=kind;link(a,n.inputs[0])
  if isinstance(b,float):n.inputs[1].default_value=b
  else:link(b,n.inputs[1])
  return n.outputs[0]
 def vec(kind,a,b,x,y):
  n=node('ShaderNodeVectorMath',x,y);n.operation=kind;link(a,n.inputs[0])
  if b is not None:link(b,n.inputs['Scale']if kind=='SCALE'else n.inputs[1])
  return n.outputs[0]
 ref=node('GeometryNodeObjectInfo',-6,-1);ref.transform_space='RELATIVE';ref.inputs[0].default_value=body
 near=node('GeometryNodeProximity',-5,-1);link(ref.outputs['Geometry'],near.inputs['Geometry'])
 d=vec('SUBTRACT',near.outputs['Position'],node('GeometryNodeInputPosition',-5,0).outputs[0],-4,1)
 dist=op('SUBTRACT',near.outputs['Distance'],field('V5313_cloth_gap',limit*.001,-5,-3),-4,-1)
 step=op('MINIMUM',op('MAXIMUM',dist,0.,-3,-1),.005,-2,-1)
 delta=vec('SCALE',vec('NORMALIZE',d,None,-2,1),op('MULTIPLY',step,field('V5313_cloth_weight',w,-2,-2),-1,-1),0,1)
 out=node('GeometryNodeSetPosition',1,2)
 link(node('NodeGroupInput',-1,2).outputs[0],out.inputs[0]);link(delta,out.inputs['Offset']);link(out.outputs[0],node('NodeGroupOutput',2,2).inputs[0])
 o.modifiers.new(name,'NODES').node_group=group;o.data.update();o.update_tag()
 bpy.context.view_layer.update()
 return binding(sc,o,body,oo['Facing'])

def binding(sc,dress,body,facing):
 data=np.load(Path(__file__).with_name('skin13alt.npz'))
 mix=data['mix'];tri=data['t']
 va,vb=mix[:,:2].astype('i').T
 dg=bpy.context.evaluated_depsgraph_get()
 de=dress.evaluated_get(dg).data
 v=np.empty(len(de.vertices)*3,'f');de.vertices.foreach_get('co',v);v=v.reshape(-1,3)
 p=v[va]+(v[vb]-v[va])*mix[:,2,None]
 me=bpy.data.meshes.new('V53.13 · 白色内搭袖窿折边')
 me.from_pydata(np.repeat(p,2,axis=0).tolist(),[],tri.tolist());me.update()
 ob=bpy.data.objects.new('A1 / ArmholeBinding',me);ob['binding13']=True;sc.collection.objects.link(ob)
 me.materials.append(dress.data.materials[0])
 uv=me.uv_layers.new(name='Armhole')
 for f in me.polygons:
  f.use_smooth=True
  for j in f.loop_indices:uv.data[j].uv=(.51,.49)
 def add(k,data,ty):
  a=me.attributes.new(k,ty,'POINT');a.data.foreach_set('value',np.ascontiguousarray(data,'i' if ty=='INT'else'f'))
 add('edgeA13',np.repeat(va,2),'INT');add('edgeB13',np.repeat(vb,2),'INT')
 add('edgeT13',np.repeat(mix[:,2],2),'FLOAT');add('inward13',np.arange(len(p)*2)%2,'FLOAT')
 name='V53.13 · 袖窿折边'
 g=bpy.data.node_groups.new(name,'GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 link=g.links.new
 def node(ty,x,y):
  n=g.nodes.new(ty);n.location=(215*x,230*y);return n
 def read(key,x,y,dt='FLOAT'):
  n=node('GeometryNodeInputNamedAttribute',x,y);n.data_type=dt;n.inputs['Name'].default_value=key;return n.outputs[0]
 def surface(target,x,y):
  n=node('GeometryNodeObjectInfo',x,y);n.transform_space='RELATIVE';n.inputs[0].default_value=target;return n.outputs['Geometry']
 def calc(kind,a,b,x,y):
  n=node('ShaderNodeMath',x,y);n.operation=kind;link(a,n.inputs[0])
  if isinstance(b,float):n.inputs[1].default_value=b
  else:link(b,n.inputs[1])
  return n.outputs[0]
 def vec(kind,a,b,x,y):
  n=node('ShaderNodeVectorMath',x,y);n.operation=kind;link(a,n.inputs[0])
  if b is not None:link(b,n.inputs['Scale']if kind=='SCALE'else n.inputs[1])
  return n.outputs[0]
 vi=surface(dress,-9,3);pos=node('GeometryNodeInputPosition',-8,4).outputs[0]
 def sample(n,y):
  a=node('GeometryNodeSampleIndex',-6,y);a.data_type='FLOAT_VECTOR';a.domain='POINT'
  link(vi,a.inputs['Geometry']);link(pos,a.inputs['Value']);link(read(n,-7,y-1,'INT'),a.inputs['Index'])
  return a.outputs[0]
 a=sample('edgeA13',3);b=sample('edgeB13',0)
 q=vec('ADD',a,vec('SCALE',vec('SUBTRACT',b,a,-5,1),read('edgeT13',-5,0),-4,1),-3,2)
 near=node('GeometryNodeProximity',-2,0);join=node('GeometryNodeJoinGeometry',-3,-1);link(surface(body,-4,-.5),join.inputs['Geometry']);link(surface(facing,-4,-2),join.inputs['Geometry']);link(join.outputs['Geometry'],near.inputs['Geometry']);link(q,near.inputs['Sample Position'])
 delta=vec('SUBTRACT',near.outputs['Position'],q,-1,1)
 dist=near.outputs['Distance']
 length=calc('MAXIMUM',calc('SUBTRACT',dist,.00012,0,0),calc('MULTIPLY',dist,.05,0,-1),1,0)
 shift=vec('SCALE',vec('NORMALIZE',delta,None,1,1),calc('MULTIPLY',length,read('inward13',1,-1),2,0),3,1)
 out=node('GeometryNodeSetPosition',5,3);link(node('NodeGroupInput',4,4).outputs[0],out.inputs[0])
 link(vec('ADD',q,shift,4,2),out.inputs['Position']);link(out.outputs[0],node('NodeGroupOutput',6,3).inputs[0])
 ob.modifiers.new(name,'NODES').node_group=g;ob.update_tag();bpy.context.view_layer.update()
 return ob
