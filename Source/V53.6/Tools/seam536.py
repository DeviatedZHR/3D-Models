"""U1 join strip follows post-collision garment coordinates, including split UV vertices."""
import bpy,numpy as np,sys
from pathlib import Path
def apply(oo):
 from base536 import track,indexed
 import kit535 as k
 C=bpy.context
 cloth=oo['0943']
 raw=cloth.copy();raw.data=cloth.data.copy()
 raw.name='V53.6 / seam targets / 0943';raw['surface53']=True
 cloth.users_collection[0].objects.link(raw);raw.hide_render=True;raw.hide_set(True)
 raw.hide_select=True
 # Forward all pre-weld dependencies to the unaltered rig-driven seam.
 sources=['0937','0938','0939','0940']
 for n,ob in oo.items():
  if n=='0943':continue
  for m in ob.modifiers:
   if m.type!='NODES' or not m.node_group:continue
   for nd in m.node_group.nodes:
    for sock in nd.inputs:
     if sock.type=='OBJECT' and sock.default_value==cloth:sock.default_value=raw

 for n in sources+['0943']:
  ob=oo[n];a=ob.data.attributes.new('U1_seamrest','FLOAT_VECTOR','POINT')
  a.data.foreach_set('vector',np.ascontiguousarray(k.v[k.lab==n]*.001,'f').ravel())
  if n!='0943':track(ob)
 C.view_layer.update();dg=C.evaluated_depsgraph_get()
 maps={n:indexed(oo[n],dg)[2] for n in sources}
 idx=np.flatnonzero(k.select(' '.join(sources)))
 q=k.v[k.lab=='0943']
 allpts=k.v[idx];dist=k.lens(q[:,None]-allpts[None])
 near=idx[dist.argmin(1)];labels=k.lab[near]
 m=cloth.modifiers.new('V53.6 · 双边接缝跟随','NODES')
 g=m.node_group=bpy.data.node_groups.new('536 / 双边接缝与领缘压合','GeometryNodeTree')
 for io in ['INPUT','OUTPUT']:g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 nodes=g.nodes;link=g.links.new
 def add(t,x,y):
  n=nodes.new(t);n.location=(x,y);return n
 geo=add('NodeGroupInput',-940,500).outputs[0]
 pos=add('GeometryNodeInputPosition',-920,-460).outputs[0]
 for j,n in enumerate(sources):
  x=-700+j*520
  ids=np.flatnonzero(k.lab==n)
  lut=np.full(len(k.lab),-1,'i');lut[ids]=maps[n]
  match=lut[near]
  attr=cloth.data.attributes.new('U1_match_'+n,'INT','POINT')
  attr.data.foreach_set('value',np.ascontiguousarray(match,'i'))
  read=add('GeometryNodeInputNamedAttribute',x,180);read.data_type='INT';read.inputs['Name'].default_value=attr.name
  src=add('GeometryNodeObjectInfo',x,-145);src.transform_space='RELATIVE';src.inputs['Object'].default_value=oo[n]
  test=add('FunctionNodeCompare',x+240,185);test.data_type='INT';test.operation='GREATER_THAN'
  link(read.outputs['Attribute'],test.inputs['A']);test.inputs['B'].default_value=-1
  sample=add('GeometryNodeSampleIndex',x+240,-95);sample.data_type='FLOAT_VECTOR';sample.domain='POINT'
  link(src.outputs['Geometry'],sample.inputs['Geometry']);link(pos,sample.inputs['Value']);anchor=add('GeometryNodeInputNamedAttribute',x,-510);anchor.data_type='FLOAT_VECTOR';anchor.inputs['Name'].default_value='U1_seamrest'
  restore=add('GeometryNodeSetPosition',x,-765)
  link(src.outputs['Geometry'],restore.inputs['Geometry']);link(anchor.outputs['Attribute'],restore.inputs['Position'])
  nr=add('GeometryNodeSampleNearest',x+230,-590);nr.domain='POINT'
  link(restore.outputs['Geometry'],nr.inputs['Geometry']);link(anchor.outputs['Attribute'],nr.inputs['Sample Position'])
  link(nr.outputs['Index'],sample.inputs['Index'])
  s=add('GeometryNodeSetPosition',x+265,510)
  link(geo,s.inputs['Geometry']);link(test.outputs[0],s.inputs['Selection']);link(sample.outputs['Value'],s.inputs['Position'])
  geo=s.outputs[0]
 link(geo,add('NodeGroupOutput',1570,485).inputs[0])
 C.view_layer.update()
 return maps
if __name__=='__main__':
 sys.dont_write_bytecode=True
 sys.path.insert(0,str(Path(__file__).resolve().parent))
 from base536 import *
 from hit535 import tree,selfcheck
 sc,t,oo=start();modify(sc,oo,True)
 maps=apply(oo)
 q=k.v[k.lab=='0943'];refs={}
 for n in maps:
  p=k.v[k.lab==n];D=k.lens(q[:,None]-p[None]);ii,jj=np.where(D<.02)
  ix=np.where((D.min(1)<2.6)&(np.arange(len(q))>=199)&(np.arange(len(q))%2==1))[0]
  if n=='0937':ii=np.r_[ii,ix];jj=np.r_[jj,D[ix].argmin(1)]
  refs[n]=ii,jj
 stats=[]
 for f in range(172):
  activate(sc,f);dg=C.evaluated_depsgraph_get()
  p,tri=geom(oo['0943'],dg);x,body=geom(oo['0972'],dg)
  joints=tree(p,tri);collide=tree(x,body).overlap(joints);cross=selfcheck(joints,tri)
  worst=[]
  for n,(ii,jj)in refs.items():
   v0,ft,mt=indexed(oo[n],dg);dev=k.lens(p[ii]-v0[jj])
   worst.append(dev.max())
  stats.append([len(collide),len(cross),*worst])
  if f%25==0 or (f<5 and (len(cross) or len(collide))):
   print('check',f,len(collide),len(cross),np.round(worst,4),'self',tri[cross[:3]].tolist(),flush=True)
 print('result',np.max(stats,0),np.sum(stats,0),flush=True)