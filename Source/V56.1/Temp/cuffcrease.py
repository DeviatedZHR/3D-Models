"""Sleeve lining and outer cuff clearance in the evaluated, moving forearm frame."""
def install_cuff(s):
 import bpy,re
 obj={re.sub(r'\.\d{3}$','',o.name[5:]):o for o in s.objects if o.type=='MESH' and not o.hide_render and o.name.startswith('K2 / ')}
 body=obj['0972']
 result={}
 for side,inner,outer in [('L','0935',('0938','0941')),('R','0936',('0939','0942'))]:
  for layer,ids,radius in [('内袖',(inner,),.00445),('反折与袖筒',outer,.0096)]:
   name='R1 · '+layer+'随前臂 '+side
   g=bpy.data.node_groups.new(name,'GeometryNodeTree')
   for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
   def node(kind,i,j,lab):
    n=g.nodes.new(kind);n.location=(i*208,j*280);n.label=lab;n.width=178
    return n
   def setv(n,k,v):
    if isinstance(v,bpy.types.NodeSocket):g.links.new(v,n.inputs[k])
    else:n.inputs[k].default_value=v
   def op(mode,a,b,i,j,label='',vec=False):
    n=node('ShaderNodeVectorMath' if vec else 'ShaderNodeMath',i,j,label or mode)
    n.operation=mode;setv(n,0,a)
    if b is not None:setv(n,'Scale' if mode=='SCALE' else 1,b)
    return n.outputs['Value' if mode=='DOT_PRODUCT' else 0]
   art=node('GeometryNodeObjectInfo',0,1,'实际皮肤');art.transform_space='RELATIVE';setv(art,0,body)
   mask=node('GeometryNodeInputNamedAttribute',0,-1,'只读取同侧小臂');mask.data_type='FLOAT';setv(mask,'Name','DEF-Forearm_2.'+side)
   m=op('GREATER_THAN',mask.outputs['Attribute'],.39,1,-1)
   part=node('GeometryNodeSeparateGeometry',2,0,'前臂碰撞面');part.domain='POINT';setv(part,'Geometry',art.outputs['Geometry']);setv(part,'Selection',m)
   p=node('GeometryNodeInputPosition',3,2,'当前裁片坐标').outputs[0]
   prox=node('GeometryNodeProximity',4,1,'皮肤最近点');prox.target_element='FACES';setv(prox,0,part.outputs[0]);setv(prox,'Sample Position',p)
   normal=node('GeometryNodeInputNormal',2,-2,'表面法向')
   interp=node('GeometryNodeFieldOnDomain',3,-2,'顶点平滑');interp.domain='POINT';interp.data_type='FLOAT_VECTOR';setv(interp,0,normal.outputs[0])
   sample=node('GeometryNodeSampleNearestSurface',4,-1,'接触处法向');sample.data_type='FLOAT_VECTOR';setv(sample,'Mesh',part.outputs[0]);setv(sample,'Value',interp.outputs[0]);setv(sample,'Sample Position',p)
   n=op('NORMALIZE',sample.outputs[0],None,5,-1,'滑动方向',True)
   delta=op('SUBTRACT',p,prox.outputs['Position'],5,1,'皮肤至衣片',True)
   sd=op('DOT_PRODUCT',delta,n,6,1,'有向间距',True)
   penetration=op('SUBTRACT',radius,sd,7,1,'目标间距')
   lift=op('MAXIMUM',penetration,0.,8,1,'只推向外侧')
   # Far from the open ends, ignore the projection onto their tangent plane.
   influence=node('ShaderNodeMapRange',7,-1,'远端渐退');influence.clamp=True;influence.interpolation_type='SMOOTHSTEP'
   for i,v in enumerate((prox.outputs['Distance'],.010,.015,1.,0.)):setv(influence,i,v)
   amt=op('MULTIPLY',lift,influence.outputs[0],9,0)
   if layer=='反折与袖筒' and side=='R':
    # White-side narrow fold, topology-specific pin. Its neighbours 381,382 are sewn to the sleeve.
    idx=node('GeometryNodeInputIndex',5,3,'点号').outputs[0]
    test=op('COMPARE',idx,352,6,3,'折线内侧')
    count=node('GeometryNodeAttributeDomainSize',5,4,'反折袖口点数');count.component='MESH'
    carrier=node('NodeGroupInput',4,4,'原裁片')
    setv(count,'Geometry',carrier.outputs[0])
    rim=op('COMPARE',count.outputs['Point Count'],396,6,4,'仅反折边')
    crease=op('MULTIPLY',test,rim,7,3,'折角')
    w=op('SUBTRACT',1.,op('MULTIPLY',crease,.82,8,3),9,3,'保留折角朝向')
    amt=op('MULTIPLY',w,amt,9,2)
   offset=op('SCALE',n,amt,10,0,'分层净空',True)
   out=node('GeometryNodeSetPosition',11,1,'随动净空')
   setv(out,'Geometry',node('NodeGroupInput',10,1,'原裁片').outputs[0]);setv(out,'Offset',offset)
   setv(node('NodeGroupOutput',12,1,'输出'),0,out.outputs[0])
   for key in ids:
    o=obj[key];assert not o.modifiers.get(name)
    o.modifiers.new(name,'NODES').node_group=g
   result[name]=dict(ids=ids,offset_mm=round(radius*1000,3))
 return result

