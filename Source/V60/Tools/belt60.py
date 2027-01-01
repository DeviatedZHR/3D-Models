"""Bind the layered rear arc and star trim to the moving shell of the coat."""
def install_belt60():
 import bpy,numpy as np
 from mathutils.bvhtree import BVHTree
 sample(354)
 keys=['0001','0002','0003','0004','0005','0006','0007','0008']
 carrier=obj('0940')
 def meshworld(ob):
  e=evaluate(ob);m=e.data
  v=np.empty((len(m.vertices),3),'f');m.vertices.foreach_get('co',v.ravel())
  W=np.array(e.matrix_world)
  tri=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',tri.ravel())
  return v@W[:3,:3].T+W[:3,3],tri
 p,faces=meshworld(carrier)
 tree=BVHTree.FromPolygons(p.tolist(),faces.tolist(),all_triangles=True)
 bounds=[(2.7,5.1),(5.5,7.8),(8.1,12.3)]*2+[(8.2,13.3),(13.4,15.3)]
 mapping={}
 for key,(lo,hi) in zip(keys,bounds):
  ob=obj(key);q,_=meshworld(ob)
  assert len(q)==len(ob.data.vertices)
  ii=[];bc=[];missing=0
  # Preserve the front/back cross-section of each narrow mesh while adapting its backing.
  x,y,z=q.T
  A=np.column_stack([x**2,x,z,np.ones(len(x))])
  profile=y-A@np.linalg.lstsq(A,y,rcond=None)[0]
  h=.001*(lo+(hi-lo)*(profile-profile.min())/max(np.ptp(profile),1e-5))
  for r in q:
   hit,n,j,d=tree.ray_cast((float(r[0]),.17,float(r[2])),(0.,-1.,0.),.164)
   if hit is None:
    hit,n,j,d=tree.find_nearest(r.tolist());missing+=1
   face=faces[j].copy();a,b,c=p[face]
   if np.cross(b-a,c-a)[1]<0:
    face=face[[0,2,1]];b,c=c,b
   u,v=np.linalg.lstsq(np.array([b-a,c-a]).T,np.array(hit)-a,rcond=None)[0]
   ii.append(face);bc.append((1-u-v,u,v))
  for attr,content in [('V60_Face',ii),('V60_Bary',bc)]:
   field=ob.data.attributes.new(attr,'FLOAT_VECTOR','POINT')
   assert field.name==attr
   field.data.foreach_set('vector',np.array(content,'f').ravel())
  ob.data.attributes.new('V60_Gap','FLOAT','POINT').data.foreach_set('value',h.astype('f'));ob.data.update()
  mapping[key]=dict(offset=[lo,hi],fallback=missing,n=len(q))
 g=bpy.data.node_groups.new('V60 · 后腰 / 饰带随形','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 def node(t,i,j,l):
  n=g.nodes.new(t);n.location=(220*i,375*j);n.label=l;return n
 def bind(n,k,x):
  if isinstance(x,bpy.types.NodeSocket):g.links.new(x,n.inputs[k])
  else:n.inputs[k].default_value=x
 def attr(k,d,i,j):
  n=node('GeometryNodeInputNamedAttribute',i,j,k);n.data_type=d;bind(n,'Name',k);return n.outputs['Attribute']
 def vec(op,a,b,i,j):
  n=node('ShaderNodeVectorMath',i,j,op);n.operation=op;bind(n,0,a)
  if b is not None:bind(n,'Scale' if op=='SCALE' else 1,b)
  return n.outputs[0]
 info=node('GeometryNodeObjectInfo',0,3,'外衣当前表面');info.transform_space='RELATIVE';bind(info,'Object',carrier)
 pos=node('GeometryNodeInputPosition',1,2,'变形后位置')
 indices=node('ShaderNodeSeparateXYZ',1,1,'三角面三个点');bind(indices,0,attr('V60_Face','FLOAT_VECTOR',0,1))
 weights=node('ShaderNodeSeparateXYZ',1,-1,'重心坐标');bind(weights,0,attr('V60_Bary','FLOAT_VECTOR',0,-1))
 pts=[];ws=[]
 for k in range(3):
  n=node('GeometryNodeSampleIndex',2,2-k,'外衣锚点');n.data_type='FLOAT_VECTOR';n.domain='POINT'
  bind(n,'Geometry',info.outputs['Geometry']);bind(n,'Value',pos.outputs[0]);bind(n,'Index',indices.outputs[k])
  pts.append(n.outputs['Value']);ws.append(vec('SCALE',pts[-1],weights.outputs[k],3,2-k))
 center=vec('ADD',vec('ADD',ws[0],ws[1],4,2),ws[2],5,2)
 normal=vec('NORMALIZE',vec('CROSS_PRODUCT',vec('SUBTRACT',pts[1],pts[0],4,0),vec('SUBTRACT',pts[2],pts[0],4,-1),5,0),None,6,0)
 result=vec('ADD',center,vec('SCALE',normal,attr('V60_Gap','FLOAT',5,-1),7,0),8,1)
 start=node('NodeGroupInput',7,3,'饰带');en=node('ShaderNodeValue',8,2,'启用绑定');en.outputs[0].default_value=0.
 setp=node('GeometryNodeSetPosition',9,3,'沿外衣移动');bind(setp,'Geometry',start.outputs[0]);bind(setp,'Selection',en.outputs[0]);bind(setp,'Position',result)
 bind(node('NodeGroupOutput',10,3,'输出'),0,setp.outputs[0])
 for k in keys:
  ob=obj(k);mod=ob.modifiers.new(g.name,'NODES');mod.node_group=g
 strip_action(g,g.name,{en.outputs[0].path_from_id('default_value'):np.ones((528,1))},first)
 update();print('back',mapping,flush=True)
 return mapping
