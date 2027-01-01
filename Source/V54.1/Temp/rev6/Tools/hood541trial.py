"""Back join. Existing 0943 seam is prolonged between 0940 and 0937.
All positions sampled after their respective fitting stacks. Units in mm."""
import numpy as np
from pathlib import Path
B=np.array([14,24,971,972,974])
U=np.array([447,441,437])
F=np.array([[208,33,32],[208,32,209],[209,32,213],[209,213,210],[210,213,214],[210,214,211],[211,214,215],[211,215,212],[212,215,62],[212,62,63]])
def weight(k,v):
 x,y,z=v.T
 def ramp(v,lo,hi):
  q=np.clip((v-lo)/(hi-lo),0,1);return q*q*(3.-2*q)
 if k=='0940':
  w=np.zeros(len(v))
  w[[15,985,14,974]]=[17.,17.,1.8,3.5]
 else:
  w=(24.4-3*ramp(abs(x),5,42))*ramp(abs(x),108,55)*ramp(y,37,67)*ramp(z,1284,1342)*(1.-.55*ramp(y,92,162))
  w[[452,453,454,455,458,519,517]]=0.
 return w
def fdir(V):
 a=V[...,8817,:]-V[...,8994,:];b=V[...,1285,:]-V[...,12,:];n=np.cross(a,b)
 return n/np.linalg.norm(n,axis=-1,keepdims=True)
def apply(s,o):
 import bpy,bmesh
 from shell14 import Graph,add
 for k in ('0937','0940','0943'):
  if o[k].data.users>1:o[k].data=o[k].data.copy()
 s.frame_set(171);bpy.context.view_layer.update()
 for k in ('0937','0940'):
  m=o[k];ev=m.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  v=np.array([q.co[:]for q in ev.vertices])*1000
  ix=np.zeros(len(m.data.vertices),int)
  ix[[u.vertex_index for u in m.data.loops]]=[u.vertex_index for u in ev.loops]
  w=weight(k,v)
  add(m.data,'KS541_hood',w[ix]*.001)
  g=Graph('V54.1 · 后颈顺形 '+k)
  src=g.src(o['Dress'],-11,1)
  def get(i,y):
   n=g.node('FunctionNodeInputInt',-9,y);n.integer=i
   return g.sample(src,g.pos,n.outputs[0],-8,y)
  a=g.vec('SUBTRACT',get(8817,5),get(8994,3),-6,4)
  b=g.vec('SUBTRACT',get(1285,0),get(12,-2),-6,-1)
  n=g.vec('NORMALIZE',g.vec('CROSS_PRODUCT',a,b,-5,3),None,-4,3)
  g.end(m,g.vec('SCALE',n,g.attr('KS541_hood',-3,-1),0,2),True)
  m.data.update();m.update_tag()
 bpy.context.view_layer.update()
 dg=bpy.context.evaluated_depsgraph_get()
 M=o['0943'];me=M.data
 assert len(me.vertices)==208 and len(me.polygons)==116
 bm=bmesh.new();bm.from_mesh(me)
 for k,jj in [('0940',B),('0937',U)]:
  ev=o[k].evaluated_get(dg).data
  for j in jj:bm.verts.new(ev.vertices[int(j)].co)
 bm.verts.ensure_lookup_table()
 for tri in F:
  f=bm.faces.new([bm.verts[int(j)]for j in tri]);f.smooth=True;f.material_index=0
 bm.to_mesh(me);bm.free()
 assert len(me.vertices)==216 and len(me.polygons)==126
 g=Graph('V54.1 · 后领缝合')
 cur=g.start
 for t,(k,jj) in enumerate([('0940',B),('0937',U)]):
  at=208+5*t
  flag=np.zeros(len(me.vertices));flag[at:at+len(jj)]=1
  index=np.zeros(len(me.vertices),int);index[at:at+len(jj)]=jj
  add(me,'KS541_Hood_'+k,flag)
  add(me,'KS541_HoodIdx_'+k,index,'INT')
  a=g.sample(g.src(o[k],-11,-4*t),g.pos,g.attr('KS541_HoodIdx_'+k,-10,-4*t-2,'INT'),-7,-4*t)
  node=g.node('GeometryNodeSetPosition',1+2*t,2-4*t)
  g.link(cur,node.inputs[0]);g.link(g.attr('KS541_Hood_'+k,-3,-4*t),node.inputs['Selection']);g.link(a,node.inputs['Position'])
  cur=node.outputs[0]
 g.link(cur,g.node('NodeGroupOutput',5,4).inputs[0])
 M.modifiers.new(g.g.name,'NODES').node_group=g.g
 me.update();M.update_tag();bpy.context.view_layer.update()

