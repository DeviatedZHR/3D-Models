"""Build Blender Geometry Nodes sparse sample table. No handlers, no external cache path.
The carrier stores only displacement vectors and a time → active row lookup table.
Both ends of an interval are read to interpolate smoothly at subframes.
"""
import bpy, numpy as np
GROUP='47 · 衣体 | 蒙皮后双样本插值'
CONTROL='V47 · 通用形变'
GT='01 · 姿态'
GS='02 · 接触'
GW='00 · 运行蒙皮对齐'
def control(scene):
 c=bpy.data.objects.new(CONTROL,None)
 scene.collection.objects.link(c)
 c.empty_display_type='CIRCLE';c.empty_display_size=.026
 c.location=(-.32,0,0)
 c.show_name=True
 for k in (GT,GS,GW):
  c[k]=1.;c.id_properties_ui(k).update(min=0,max=1,default=1,description='仅作用于九段新增动捕。0 关闭，1 开启。')
 return c
def bind(owner,path,c,k):
 fc=owner.driver_add(path);d=fc.driver;d.type='AVERAGE'
 v=d.variables.new();v.name='strength';v.type='SINGLE_PROP';v.targets[0].id=c;v.targets[0].data_path=f'["{k}"]'
def graph(source,c,key,name):
 g=bpy.data.node_groups.new(GROUP+' · '+name,'GeometryNodeTree');g.is_modifier=True
 def socket(name,t,io='INPUT'):
  return g.interface.new_socket(name=name,in_out=io,socket_type='NodeSocket'+t)
 socket('Geometry','Geometry','OUTPUT');socket('Geometry','Geometry')

 def node(ty,x,y,label=''):
  n=g.nodes.new(ty);n.location=(x,y)
  if label:n.label=label
  return n
 def plug(v,s):
  if isinstance(v,(float,int,str)):s.default_value=v
  else:g.links.new(v,s)
 def fn(typ,op,p1,p2,x,y):
  n=node(typ,x,y);n.operation=op
  plug(p1,n.inputs[0])
  if p2!=None:plug(p2,n.inputs['Scale' if op=='SCALE' else 1])
  return n.outputs[0]
 def m(op,p1,p2,x,y):return fn('ShaderNodeMath',op,p1,p2,x,y)
 def vm(op,p1,p2,x,y):return fn('ShaderNodeVectorMath',op,p1,p2,x,y)
 def attr(name,d,x,y):
  n=node('GeometryNodeInputNamedAttribute',x,y,name);n.data_type=d
  n.inputs['Name'].default_value=name
  return n.outputs['Attribute']
 src=node('NodeGroupInput',-1450,650)
 info=node('GeometryNodeObjectInfo',-1180,520,'仅数据 | 非显示对象');info.transform_space='ORIGINAL'
 info.inputs['Object'].default_value=source
 channel=attr('d47','FLOAT_VECTOR',-1180,220)
 col=attr('c47'+key[:2],'INT',-130,0)
 time=node('GeometryNodeInputSceneTime',-1450,-290).outputs['Frame']
 time=m('MAXIMUM',time,0.,-1250,-290);time=m('MINIMUM',time,4498.,-1050,-290)
 lo=m('FLOOR',time,None,-850,-290);hi=m('ADD',lo,1.,-650,-460)
 t=m('FRACT',time,None,460,-480)
 def sample(idx,x,y,title):
  n=node('GeometryNodeSampleIndex',x,y,title);n.data_type='FLOAT_VECTOR';n.domain='POINT'
  plug(info.outputs['Geometry'],n.inputs['Geometry']);plug(channel,n.inputs['Value']);plug(idx,n.inputs['Index'])
  return n.outputs['Value']
 def lookup(t,y):
  row=sample(t,-510,y,'时刻 → 行偏移')
  n=node('ShaderNodeSeparateXYZ',-310,y);plug(row,n.inputs[0])
  idx=m('ADD',n.outputs['X'],col,-105,y)
  return sample(idx,125,y,'行 + 局部列 → 位移')
 a,b=lookup(lo,460),lookup(hi,-195)
 dv=vm('SUBTRACT',b,a,400,20)
 off=vm('ADD',a,vm('SCALE',dv,t,635,20),840,200)
 amount=node('ShaderNodeValue',840,20,'V47 · '+key).outputs[0];amount.default_value=1.;bind(amount,'default_value',c,key)
 scaled=vm('SCALE',off,amount,1040,200)
 pos=node('GeometryNodeSetPosition',1240,610,'骨后叠加 · 保留原 Fit')
 plug(src.outputs[0],pos.inputs['Geometry']);plug(scaled,pos.inputs['Offset'])
 plug(pos.outputs[0],node('NodeGroupOutput',1450,610).inputs[0])
 return g
def apply(o,c,desc,n,frames,delta):
 assert len(o.data.vertices)==delta.shape[1]
 assert np.allclose(np.asarray(o.matrix_world),np.eye(4),atol=1e-6),n
 assert not o.data.is_editmode
 # single-precision table elements address exact integers up to 16,777,216.
 delta=delta.astype('f')
 act=np.max(np.abs(delta),axis=2)>0.0000001
 cols=np.flatnonzero(act.any(axis=0))
 if not len(cols):return {}
 fr=np.flatnonzero(act.any(axis=1))
 # Exact column deduplication: joined UV seams and rigid hardware share displacements.
 trajectories=np.ascontiguousarray(delta[:,cols].transpose(1,0,2))
 _,distinct,back=np.unique(trajectories.reshape(len(cols),-1).view('V'+str(trajectories.shape[1]*12)).reshape(-1),return_index=True,return_inverse=True)
 L=len(distinct)+1
 hi=4501
 data=np.zeros((hi+L*(1+len(fr)),3),'f')
 assert len(data)<16777216
 data[:hi,0]=hi
 data[frames[fr],0]=hi+L*np.arange(1,len(fr)+1)
 data[hi+L:].reshape(-1,L,3)[:,1:,:]=delta[np.ix_(fr,cols[distinct])]
 col=np.zeros(delta.shape[1],'i');col[cols]=back+1
 o.data.attributes.new('c47'+desc[:2],'INT','POINT').data.foreach_set('value',col)
 o.data.update()
 # carrier is referenced solely from Object Info, not linked to any visible scene.
 table=bpy.data.meshes.new('47 / '+n+' / Δ')
 table.vertices.add(len(data))
 table.attributes.new('d47','FLOAT_VECTOR','POINT').data.foreach_set('vector',data.ravel());table.update()
 source=bpy.data.objects.new(table.name,table)
 source['usage']='V47 data table / header 4501 / no geometry'
 source['width']=L
 g=graph(source,c,desc,n)
 mod=o.modifiers.new('47 · '+desc+' | '+n[-4:],'NODES');mod.node_group=g
 return dict(active_columns=len(cols),distinct_vectors=int(L-1),rows=len(fr),num_vectors=len(data),n_vertices=len(col),n_polygons=len(o.data.polygons),source=source.name)


def direct(o,c,desc,n,labels,sets):
 # All chunks use sorted, shared IDs, including the wrist and crotch seams.
 cols=np.unique(np.concatenate([j for j,_ in sets]))
 total=len(labels)
 width=len(cols)+1
 hi=4501
 data=np.zeros((hi+width*(1+total),3),'f')
 assert len(data)<16777216,(n,len(data))
 data[:hi,0]=hi
 data[labels,0]=hi+width*np.arange(1,total+1)
 lookup=np.zeros(len(o.data.vertices),'i');lookup[cols]=np.arange(1,width)
 dst=data[hi+width:].reshape(total,width,3)
 a=0
 for ids,values in sets:
  dst[a:a+len(values),lookup[ids]]=values
  a+=len(values)
 assert a==total and np.isfinite(data).all()
 o.data.attributes.new('c47'+desc[:2],'INT','POINT').data.foreach_set('value',lookup)
 o.data.update()
 table=bpy.data.meshes.new('47 / '+n+' / Δ')
 table.vertices.add(len(data))
 table.attributes.new('d47','FLOAT_VECTOR','POINT').data.foreach_set('vector',data.ravel());table.update()
 source=bpy.data.objects.new(table.name,table)
 source['usage']='V47 data table / header 4501 / isolated'
 source['width']=width
 g=graph(source,c,desc,n)
 mod=o.modifiers.new('47 · '+desc+' | '+n[-4:],'NODES');mod.node_group=g
 return dict(active_columns=len(cols),rows=total,num_vectors=len(data),n_vertices=len(lookup),n_polygons=len(o.data.polygons),source=source.name)

