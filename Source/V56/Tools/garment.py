"""Continuous lower-body response. Read both sides of the hips and knees from the evaluated skin.
Use the same deformation for the lining, facings, turnbacks and jacket; never move anchors above the waist."""
def dynamics():
 fields=[];diagnosis=[]
 for j,(clip,row) in enumerate(zip(clips,order)):
  field,wings,summary=proxy(clip);fields.append(field);diagnosis.append(summary)
  curves={}
  for name,angles in wings.items():
   b=ks.pose.bones[name];g=b.bone.matrix_local.to_quaternion()
   curves[b.path_from_id('rotation_quaternion')]=[tuple(g.inverted()@Euler(tuple(a),'XYZ').to_quaternion()@g) for a in angles]
  strip_action(ks,'Q1 · 羽饰 / '+row['name'],curves,row['start'])
 g=bpy.data.node_groups.new('Q1 · 步幅净空与四区衣摆','GeometryNodeTree')
 for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
 rows={}
 def node(typ,x,name):
  n=g.nodes.new(typ);y=rows.get(x,0);rows[x]=y+1;n.location=(226*x,420-340*y);n.width=180;n.label=name
  return n
 def link(t,k,a):
  if isinstance(a,bpy.types.NodeSocket):g.links.new(a,t.inputs[k])
  else:t.inputs[k].default_value=a
 def op(typ,x,a,b=None):
  n=node('ShaderNodeMath',x,typ);n.operation=typ;link(n,0,a)
  if b is not None:link(n,1,b)
  return n.outputs[0]
 def add(a,b,x):return op('ADD',x,a,b)
 def sub(a,b,x):return op('SUBTRACT',x,a,b)
 def mul(a,b,x):return op('MULTIPLY',x,a,b)
 def times(x,*args):
  q=args[0]
  for j,n in enumerate(args[1:]):q=mul(q,n,x+j)
  return q
 def ramp(v,a,b,x,label):
  n=node('ShaderNodeMapRange',x,label);n.clamp=True;n.interpolation_type='SMOOTHSTEP'
  for j,u in enumerate((v,a,b,0.,1.)):link(n,j,u)
  return n.outputs[0]
 def sep(v,x):
  n=node('ShaderNodeSeparateXYZ',x,'裁片分区');link(n,0,v);return n.outputs
 def blend(a,b,f,x):return add(a,mul(sub(b,a,x),f,x+1),x+2)
 def relu(v,x):return op('MAXIMUM',x,v,0.)
 entry=node('NodeGroupInput',0,'原裁片')
 source=node('GeometryNodeObjectInfo',0,'体表坐标');source.transform_space='RELATIVE';link(source,'Object',get('0972'))
 p=node('GeometryNodeInputPosition',0,'蒙皮顶点').outputs[0]
 r=node('GeometryNodeInputNamedAttribute',0,'绑定空间');r.data_type='FLOAT_VECTOR';link(r,'Name','P1_garment')
 X,Y,Z=sep(r.outputs['Attribute'],1)
 def centers(j,k,label):
  def sample(index):
   n=node('GeometryNodeSampleIndex',1,label);n.data_type='FLOAT_VECTOR';n.domain='POINT'
   link(n,'Geometry',source.outputs['Geometry']);link(n,'Value',p);link(n,'Index',index)
   return sep(n.outputs[0],2)
  a=sample(j);b=sample(k)
  return [mul(.5,add(a[i],b[i],3),4)for i in (0,1)]
 cx,cy=centers(6080,6288,'骨盆')
 lx,ly=centers(2314,2194,'左膝');rx,ry=centers(8751,8631,'右膝')
 w=ramp(X,-.088,.088,2,'左 / 右');back=ramp(Y,-.072,.071,2,'前 / 后')
 left=relu(sub(sub(lx,cx,5),.079,6),7);right=relu(sub(sub(cx,rx,5),.079,6),7)
 side=blend(right,left,w,8)
 d=sub(blend(ry,ly,w,5),cy,8)
 aft=relu(add(d,.004,9),10)
 fwd=relu(sub(-.112,d,9),10)
 lateral=add(times(11,.57,side),add(mul(.180,aft,11),mul(.045,fwd,11),12),13)
 # Preserve side clearance through the zero crossing between front and back swing.
 lateral=add(lateral,mul(.0055,ramp(op('ABSOLUTE',10,d),.085,.012,11,'换步过渡'),12),13)
 dx=times(14,op('SIGN',2,X),ramp(op('ABSOLUTE',3,X),.061,.148,4,'侧褶'),lateral)
 dy=sub(times(11,ramp(Y,-.047,.054,8,'后摆'),aft,.585),times(11,ramp(Y,.036,-.081,8,'前摆'),fwd,.548),13)
 dz=mul(dy,blend(-.245,.13,ramp(d,-.032,.014,10,'提摆'),11),14)
 # The animated part is the small XPBD residual, not a per-vertex correction cache.
 v=[];keys=[]
 for name in ['左前','右前','左后','右后']:
  n=node('ShaderNodeCombineXYZ',3,'惯性 · '+name);keys.append([n.inputs[k].path_from_id('default_value') for k in range(3)])
  v.append(sep(n.outputs[0],4))
 def sway(axis):return blend(blend(v[1][axis],v[0][axis],w,5),blend(v[3][axis],v[2][axis],w,5),back,9)
 off=node('ShaderNodeCombineXYZ',18,'后摆、侧褶与惯性叠加')
 for k,val in enumerate((dx,dy,dz)):link(off,k,add(val,sway(k),17))
 time=node('GeometryNodeInputSceneTime',13,'旧动作保留').outputs['Frame']
 gain=mul(ramp(Z,1.002,.79,14,'腰线固定'),ramp(time,864,870,14,'新动作区'),16)
 move=node('ShaderNodeVectorMath',19,'共用衣层位移');move.operation='SCALE';link(move,0,off.outputs[0]);link(move,'Scale',gain)
 output=node('GeometryNodeSetPosition',20,'保持原折边');link(output,'Geometry',entry.outputs[0]);link(output,'Offset',move.outputs[0])
 # A wide lateral step compresses both inner and outer waist. Move the layers together.
 load=node('ShaderNodeCombineXYZ',10,'侧向负荷')
 loadkey=load.inputs[0].path_from_id('default_value')
 loadvalue=sep(load.outputs[0],11)[0]
 rear=times(6,ramp(Y,-.007,.023,4,'腰后'),ramp(Z,.98,1.036,4,'下缘'),ramp(Z,1.13,1.078,4,'上缘'))
 sideband=times(6,ramp(op('ABSOLUTE',3,X),.084,.108,4,'腰侧'),ramp(Z,.941,.99,4,'下缘'),ramp(Z,1.085,1.034,4,'上缘'),ramp(Y,.025,-.025,4,'侧腹'))
 vec=node('ShaderNodeCombineXYZ',15,'后腰伸展')
 link(vec,0,mul(op('SIGN',3,X),add(mul(.70,rear,10),sideband,11),12))
 link(vec,1,sub(rear,mul(.36,sideband,10),11))
 link(vec,2,mul(.48,rear,10))
 delta=node('ShaderNodeVectorMath',18,'层间共用腰围余量');delta.operation='SCALE';link(delta,0,vec.outputs[0]);link(delta,'Scale',mul(loadvalue,.00165,17))
 apply=node('GeometryNodeSetPosition',21,'侧向松量');link(apply,'Geometry',output.outputs[0]);link(apply,'Offset',delta.outputs[0])
 link(node('NodeGroupOutput',22,'输出'),0,apply.outputs[0])
 for i,(a,row) in enumerate(zip(fields,order)):
  curves={keys[k][j]:a[:,k,j,None] for k in range(4) for j in range(3)}
  curves[loadkey]=clips[i]['waist'][:,None]
  strip_action(g,'Q1 · 衣摆惯性 / '+row['name'],curves,row['start'])
 for k in ('Dress','Trim','0940','Cascade','Middle','Turn','0953'):
  obj=get(k);assert 'P1_garment' in obj.data.attributes
  obj.modifiers.new(g.name,'NODES').node_group=g
 return diagnosis
meta['physical']=dynamics()
