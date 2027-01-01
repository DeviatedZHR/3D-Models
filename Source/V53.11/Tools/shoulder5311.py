"""V53.11. Independent, conforming inside shoulders; sample the evaluated skin.
Mesh edges clipped against the garment pattern once in the approved natural pose.
Geometry Nodes keep barycentric correspondence even while the shoulders rotate.
"""
import bpy, numpy as np
from case537 import activate,geom
def pattern(v,t):
 x,y,z=v.T
 # bias-fitted front and back shoulder binding
 q=np.minimum.reduce([abs(x)-117+.0095*(y-9)**2-.09*(z-1360)+np.clip((1320-z)*.55,0,15),z-1284,abs(x)-73,65-y,y+81,abs(x)-118+np.clip((1320-z)*.55,0,15)-.62*np.minimum(y,0)+.009*np.maximum(y-4,0)**2])
 def make():
  verts=[];tri=[];lut={}
  def at(a,b):
   if a==b:p=0.
   else:
    a,b=sorted((a,b));p=q[a]/(q[a]-q[b]);p=min(1.,max(0.,p))
    if p<.015:b=a;p=0
    if p>.985:a=b;p=0
   k=(a,b)
   if k not in lut:lut[k]=len(verts);verts.append((a,b,p))
   return lut[k]
  for f in t[np.max(q[t],1)>0]:
   L=[]
   for a,b in zip(f,np.roll(f,-1)):
    if q[a]>=0:L.append(at(a,a))
    if (q[a]>=0)!=(q[b]>=0):L.append(at(a,b))
   L=list(dict.fromkeys(L))
   for i in range(2,len(L)):tri.append((L[0],L[i-1],L[i]))
  return np.array(verts),np.array(tri)
 return make()
def attach(ob,skin,va,vb,fa,fb,factor,offset):
 def attr(k,val,ty='FLOAT'):
  a=ob.data.attributes.new(k,ty,'POINT');a.data.foreach_set('value',np.ascontiguousarray(val,'f' if ty=='FLOAT' else 'i'))
 for j,v in enumerate([va,vb,fa,fb]):attr('anchor'+str(j),v,'INT')
 attr('mix5311',factor)
 attr('lay5311',offset)
 mod=ob.modifiers.new('V53.11 · 肩部贴边随动','NODES')
 g=mod.node_group=bpy.data.node_groups.new('V53.11 · 内贴边逐点随动','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 link=g.links.new
 def new(t,x,y):
  n=g.nodes.new(t);n.location=(x*220,y*230);return n
 def read(k,x,y,t='FLOAT'):
  n=new('GeometryNodeInputNamedAttribute',x,y);n.data_type=t;n.inputs['Name'].default_value=k;return n.outputs['Attribute']
 def vec(op,a,b,x,y):
  n=new('ShaderNodeVectorMath',x,y);n.operation=op;link(a,n.inputs[0]);link(b,n.inputs['Scale']if op=='SCALE'else n.inputs[1]);return n.outputs[0]
 go=new('GeometryNodeObjectInfo',-6,3);go.inputs[0].default_value=skin;go.transform_space='RELATIVE';surface=go.outputs['Geometry']
 size=new('GeometryNodeAttributeDomainSize',-5,3);link(surface,size.inputs['Geometry'])
 test=new('FunctionNodeCompare',-4,3);test.data_type='INT';test.operation='EQUAL';link(size.outputs['Point Count'],test.inputs[0]);test.inputs[1].default_value=len(skin.data.vertices)
 base=new('GeometryNodeInputPosition',-4,5)
 normal=new('GeometryNodeInputNormal',-5,4)
 def anchor(j,y):
  sw=new('GeometryNodeSwitch',-2,y);sw.input_type='INT';link(test.outputs['Result'],sw.inputs['Switch'])
  for parity,path in enumerate(('False','True')):link(read('anchor'+str(j+2*parity),-3,y-parity,'INT'),sw.inputs[path])
  def at(pos,k):
   q=new('GeometryNodeSampleIndex',0,y-k*1.4);q.data_type='FLOAT_VECTOR';q.domain='POINT';link(surface,q.inputs['Geometry']);link(pos,q.inputs['Value']);link(sw.outputs[0],q.inputs['Index']);return q.outputs[0]
  return vec('ADD',at(base.outputs[0],0),vec('SCALE',at(normal.outputs[0],1),read('lay5311',1,y-2.4),2,y-1),3,y)
 a=anchor(0,2);b=anchor(1,-2)
 lerp=new('ShaderNodeMix',4,2);lerp.data_type='VECTOR';link(read('mix5311',3,3),lerp.inputs[0]);link(a,lerp.inputs[4]);link(b,lerp.inputs[5])
 setp=new('GeometryNodeSetPosition',5,3);link(new('NodeGroupInput',4,4).outputs[0],setp.inputs[0]);link(lerp.outputs[1],setp.inputs['Position']);link(setp.outputs[0],new('NodeGroupOutput',6,3).inputs[0])
 ob.update_tag()
def apply(sc,oo,src):
 activate(sc,171)
 o=oo['0972'];b=bpy.context
 v,f=geom(o,b.evaluated_depsgraph_get())
 assert len(v)==9647
 a,t=pattern(v,f)
 ia=a[:,0].astype('i');ib=a[:,1].astype('i');r=a[:,2]
 ob=o.copy();sc.collection.objects.link(ob)
 for m in list(ob.modifiers):
  if m.type=='MASK':ob.modifiers.remove(m)
 b.view_layer.update()
 fv,_=geom(ob,b.evaluated_depsgraph_get())
 bpy.data.objects.remove(ob,do_unlink=True)
 from mathutils.kdtree import KDTree
 tree=KDTree(len(fv))
 for i,p in enumerate(fv):tree.insert(p,i)
 tree.balance()
 def match(ix):
  q=[tree.find(v[i])for i in ix];assert max(t[2]for t in q)<.001
  return np.array([z[1] for z in q])
 fa,fb=match(ia),match(ib)
 p=v[ia]*(1-r[:,None])+v[ib]*r[:,None]
 me=bpy.data.meshes.new('Y3 · 贴肩内衬');me.from_pydata((p*.001).tolist(),[],t.tolist());me.update()
 add=bpy.data.objects.new('Y3 / Facing',me);sc.collection.objects.link(add);add['id524']='Facing'
 me.materials.append(oo['0943'].data.materials[0])
 uv=me.uv_layers.new(name='Facing5311')
 for tri in me.polygons:
  tri.use_smooth=True
  for ll in tri.loop_indices:
   x,y,z=p[me.loops[ll].vertex_index];uv.data[ll].uv=(.5+x*.002,.5+(y+.35*(z-1365))*.003)
 oo['Facing']=add
 attach(add,o,ia,ib,fa,fb,r,np.where(ia==ib,.001,.000060))
 b.view_layer.update()
 print('Facing',len(p),len(t),flush=True)
 activate(sc,0)

