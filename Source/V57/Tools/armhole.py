"""Repair the order of the hood seam and release the armhole in anterior reach.
No geometry caches, new keyframes, action names, frame switches or script drivers.
Install on the R1 reference pose (F354)."""
def install_armhole(s):
 import bpy,numpy as np
 assert bpy.context.scene==s and s.frame_current==354
 keys=('0938','0939','0940','0943')
 obj={k:next(o for o in s.objects if o.name.startswith('K2 / '+k+'.') and not o.hide_render)for k in keys}
 # Existing return was applied to five connector points *after* welding. Feed
 # that same group into their source instead, so 0943 samples the final seam.
 old=next(m for m in obj['0943'].modifiers if '帽根折返随动' in m.name)
 old.show_viewport=False;old.show_render=False
 meta={'return_source':[3,5,8,2169,2170],'connector':[20,22,24,73,76]}
 def smo(x):
  u=np.clip(x,0.,1.);return u*u*(3-2*u)
 def node(typ,i,lab):
  n=g.nodes.new(typ);r=rows.get(i,0);rows[i]=r+1;n.location=(i*220,520-r*320);n.width=174;n.label=lab;return n
 def link(n,k,x):
  if isinstance(x,bpy.types.NodeSocket):g.links.new(x,n.inputs[k])
  else:n.inputs[k].default_value=x
 def calc(op,i,a,b,vec=False):
  n=node('ShaderNodeVectorMath' if vec else 'ShaderNodeMath',i,op);n.operation=op
  link(n,0,a);link(n,'Scale' if op=='SCALE' else 1,b);return n.outputs[0]
 def ramp(x,a,b,i,lab):
  n=node('ShaderNodeMapRange',i,lab);n.interpolation_type='SMOOTHSTEP';n.clamp=True
  for k,y in enumerate([x,a,b,0.,1.]):link(n,k,y)
  return n.outputs[0]
 def sample(v,i):
  n=node('GeometryNodeSampleIndex',1,'臂向标记 '+str(i));n.data_type='FLOAT_VECTOR';n.domain='POINT'
  link(n,'Geometry',v);link(n,'Value',p);link(n,'Index',i);return n.outputs[0]
 def mask(indices):
  a=None
  for j in indices:
   n=node('ShaderNodeMath',3,'折返 '+str(j));n.operation='COMPARE'
   link(n,0,idx);link(n,1,float(j));link(n,2,.25)
   a=n.outputs[0]if a is None else calc('ADD',4,a,n.outputs[0])
  return a
 def cue(side):
  if k==side:v=inp
  else:
   n=node('GeometryNodeObjectInfo',0,'袖向 '+side);n.transform_space='RELATIVE';link(n,'Object',obj[side]);v=n.outputs['Geometry']
  a,b=(442,112) if side=='0938' else (307,769)
  sep=node('ShaderNodeSeparateXYZ',3,'前伸与抬高')
  link(sep,0,calc('SUBTRACT',2,sample(v,a),sample(v,b),True))
  demand=calc('MULTIPLY',5,ramp(sep.outputs[1],-.002,-.044,4,'前收'),ramp(sep.outputs[2],.040,-.003,4,'抬高卸载'))
  # Require transverse shoulder compression as well. Bowing and abduction
  # can otherwise produce the same global elbow direction as a forward reach.
  axis=node('ShaderNodeSeparateXYZ',3,'肩线扭转')
  link(axis,0,calc('SUBTRACT',2,sample(v,34 if side=='0938' else 806),sample(v,b),True))
  start,end=(.030,.049)if side=='0938' else(-.049,-.069)
  gain=calc('MULTIPLY',5,demand,ramp(axis.outputs[0],start,end,4,'袖山受压'))
  minor=calc('MULTIPLY',5,demand,ramp(axis.outputs[0],-.022,-.037,4,'袖下折边'))if side=='0939' else None
  return gain,minor
 for k in keys[:3]:
  title='S1 · 袖山前伸余量 / '+k
  assert not obj[k].modifiers.get(title)
  g=bpy.data.node_groups.new(title,'GeometryNodeTree');rows={}
  for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
  inp=node('NodeGroupInput',0,'原片').outputs[0]
  idx=node('GeometryNodeInputIndex',0,'点号').outputs[0]
  p=node('GeometryNodeInputPosition',0,'位置').outputs[0]
  offsets=[]
  def displace(off,weight,m):
   offsets.append(calc('SCALE',7,off,calc('MULTIPLY',6,weight,m),True))
  if k!='0940':
   o=obj[k];dg=bpy.context.evaluated_depsgraph_get()
   mesh=o.evaluated_get(dg).data
   v=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',v.ravel())
   assert len(v)>800
   x,y,z=(v.T*1000.)
   amp=smo((z-1228.)/17.)*smo((176.-abs(x))/36.)*smo((1355.-z)/24.)*smo((43.-y)/26.)
   n=node('GeometryNodeIndexSwitch',4,'前袖山分区');n.data_type='FLOAT'
   while len(n.index_switch_items)<len(amp):n.index_switch_items.new()
   link(n,'Index',idx)
   for i,weight in enumerate(amp):n.inputs[i+1].default_value=float(weight)
   n.hide=True
   q,minor=cue(k);vec=(.005,-.00175,0.)if k=='0938' else(-.004,-.002,0.)
   displace(vec,q,n.outputs[0])
   if k=='0939':displace((-.00065,0.,0.),minor,mask([750,751,755]))
   meta[k]={'reach':vec,'points':int((amp>0).sum())}
  else:
   a=cue('0938')[0];b=cue('0939')[0]
   displace((-.0008,-.00065,0.),a,mask([2249,2252]))
   displace((.00125,0.,0.),b,mask([123,126]))
   displace((-.0012,.0012,0.),b,mask([169]))
   # Two small relief zones at the folded lower edge of the armhole.
   # Read shear on the actual rear panels, independent of global facing.
   for i,j,ids,vec in [(54,951,[79,80,81,82],(0.,-.00034,-.00034)),
                       (2088,2087,[2190,2191,2192,2195,2198],(-.0006,0.,0.))]:
    sep=node('ShaderNodeSeparateXYZ',3,'后腋张力')
    link(sep,0,calc('SUBTRACT',2,sample(inp,i),sample(inp,j),True))
    displace(vec,ramp(sep.outputs[1],-.024,-.031,4,'袖下放量'),mask(ids))
   meta['crease_mm']=[.34,.60]
   n=node('GeometryNodeStoreNamedAttribute',6,'原帽根受力范围');n.domain='POINT';n.data_type='FLOAT'
   link(n,'Geometry',inp);link(n,'Name','V541_Return');link(n,'Value',mask(meta['return_source']))
   q=node('GeometryNodeGroup',7,'沿用帽根折返');q.node_tree=old.node_group;link(q,0,n.outputs[0])
   r=node('GeometryNodeRemoveAttribute',8,'仅局部传递');link(r,0,q.outputs[0]);link(r,'Name','V541_Return');inp=r.outputs[0]
  total=offsets[0]
  for i,v in enumerate(offsets[1:]):total=calc('ADD',8+i,total,v,True)
  out=node('GeometryNodeSetPosition',10,'供接条采样');link(out,'Geometry',inp);link(out,'Offset',total)
  link(node('NodeGroupOutput',11,'净空'),0,out.outputs[0])
  obj[k].modifiers.new(title,'NODES').node_group=g
  bpy.context.view_layer.update()
 return meta
