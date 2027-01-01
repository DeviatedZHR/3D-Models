from pathlib import Path
import numpy as np
def warp(obj,anchor,ids,offsets,mix):
 import bpy
 from shell14 import Graph,add
 if obj.data.users>1:obj.data=obj.data.copy()
 bpy.context.view_layer.update()
 if len(offsets)!=len(obj.data.vertices):
  ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  assert len(ev.loops)==len(obj.data.loops)
  ix=np.zeros(len(obj.data.vertices),int)
  ix[[u.vertex_index for u in obj.data.loops]]=[u.vertex_index for u in ev.loops]
  offsets=offsets[ix];mix=mix[ix]
 g=Graph('V54.1 · 袖口松量 '+obj.name[-8:])
 source=g.start if obj==anchor else g.src(anchor,-10,1)
 q=[]
 for j,i in enumerate(ids):
  t=g.node('FunctionNodeInputInt',-9,4-j*2);t.integer=int(i)
  q.append(g.sample(source,g.pos,t.outputs[0],-8,4-j*2))
 a=g.vec('NORMALIZE',g.vec('SUBTRACT',q[1],q[0],-7,3),None,-6,3)
 b=g.vec('SUBTRACT',q[3],q[2],-7,-1)
 n=g.vec('NORMALIZE',g.vec('CROSS_PRODUCT',a,b,-5,-1),None,-4,-1)
 b=g.vec('NORMALIZE',g.vec('CROSS_PRODUCT',n,a,-3,0),None,-2,0)
 total=None
 for j,d in enumerate([a,b,n]):
  name='KS541turn_'+str(j);add(obj.data,name,offsets[:,j]*.001)
  u=g.vec('SCALE',d,g.attr(name,-1,-2*j),0,3-j*2)
  total=u if total is None else g.vec('ADD',total,u,j,1-j)
 add(obj.data,'KS541turn_gain',mix)
 point=g.vec('ADD',total,q[0],2,4)
 delta=g.vec('SUBTRACT',point,g.pos,3,4)
 g.end(obj,g.vec('SCALE',delta,g.attr('KS541turn_gain',2,-3),4,0),True)
 obj.data.update();obj.update_tag()
def apply(s,o):
 import bpy,bmesh
 from shell14 import Graph,add
 data=np.load(Path(__file__).with_suffix('.npz'))
 for k,key in [('0941','0938'),('0942','0939')]:
  ob=o[k]
  if ob.data.users>1:ob.data=ob.data.copy()
  warp(o[key],o[key],data[k+'anchors'],data[key+'warp'],data[key+'mix'])
  mesh=ob.data
  assert len(mesh.vertices)==297
  old=len(mesh.loops)
  I,J,l,h,u,F=[data[k+q] for q in ('I','J','l','h','m','F')]
  raw=np.array([v.co[:]for v in mesh.vertices])
  cp=np.array([v.co[:] for v in o[key].data.vertices])
  N,Q=len(I),len(J);count=3*N+Q
  bas=np.arange(len(raw),len(raw)+count)
  cmap=np.r_[I,bas]
  # New fold lies in the original band's mesh, sharing the 26 upper-edge vertices.
  bm=bmesh.new();bm.from_mesh(mesh);bm.verts.ensure_lookup_table()
  for v in data[k+'rest']:bm.verts.new(v)
  bm.verts.ensure_lookup_table()
  for tri in cmap[F]:
   face=bm.faces.new([bm.verts[j]for j in tri])
   face.smooth=True;face.material_index=0
  bm.to_mesh(mesh);bm.free()
  assert len(mesh.loops)==old+3*len(F)
  warp(ob,o[key],data[k+'anchors'],data[k+'warp'],data[k+'mix'])
  star='0955' if k=='0941'else '0956'
  warp(o[star],o[key],data[k+'anchors'],data[star+'warp'],data[star+'mix'])
  g=Graph('V54.1 · 反折袖口 '+k)
  edge=g.src(o[key],-12,-3)
  def attr(name,vs,ty='FLOAT'):
   name='KS541cuff_'+name
   add(mesh,name,np.r_[np.zeros(297),vs],ty)
   return g.attr(name,-10,-1,ty)
  def lerp(a,b,w,x,y):
   return g.vec('ADD',a,g.vec('SCALE',g.vec('SUBTRACT',b,a,x,y),w,x+1,y),x+2,y)
  a=g.sample(g.start,g.pos,attr('orig',np.r_[np.tile(I,3),np.zeros(Q)],'INT'),-8,4)
  b=g.sample(edge,g.pos,attr('low',np.r_[np.tile(J[l],3),J],'INT'),-8,-1)
  c=g.sample(edge,g.pos,attr('high',np.r_[np.tile(J[h],3),J],'INT'),-8,-4)
  d=lerp(b,c,attr('u',np.r_[np.tile(u,3),np.zeros(Q)]),-7,-1)
  z=lerp(a,d,attr('span',np.r_[np.repeat([.28,.68,.91],N),np.ones(Q)]),-4,0)
  ta=[]
  for j,i in enumerate(data[k+'anchors']):
   t=g.node('FunctionNodeInputInt',-8,-8-j*2);t.integer=int(i);ta.append(g.sample(edge,g.pos,t.outputs[0],-7,-8-j*2))
  axis=g.vec('NORMALIZE',g.vec('CROSS_PRODUCT',g.vec('SUBTRACT',ta[1],ta[0],-6,-8),g.vec('SUBTRACT',ta[3],ta[2],-6,-11),-5,-8),None,-4,-8)
  z=g.vec('ADD',z,g.vec('SCALE',axis,attr('curl',np.r_[np.repeat([.62,1,.48],26)*(-.009 if k=='0941' else .009),np.zeros(Q)]),-3,-8),0,0)
  node=g.node('GeometryNodeSetPosition',2,2)
  g.link(g.start,node.inputs[0]);g.link(attr('new',np.ones(count)),node.inputs['Selection']);g.link(z,node.inputs['Position'])
  g.link(node.outputs[0],g.node('NodeGroupOutput',3,3).inputs[0])
  ob.modifiers.new(g.g.name,'NODES').node_group=g.g
  mesh.update();ob.update_tag()
 bpy.context.view_layer.update()
