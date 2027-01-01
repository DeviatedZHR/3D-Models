"""Secondary carriage above the original 36-mass XPBD solution.
Four connected hem modes and two angular modes per side, integrated in body space.
All garment layers sample one shared rest-coordinate field. Rotation is applied through
four feather fields after existing bone deformation. No original keys or clips replaced.
"""
def install_cloth60():
 import json,math,numpy as np
 from mathutils import Vector,Quaternion
 cfg=json.loads((base.parent/'V59/Audit/build-U1.json').read_bytes())
 n=len(cfg['root'])
 assert n==528 and first==4350
 garment=next(o for o in s.objects if o.name.startswith('B1 / Dress') and not o.hide_render)
 group=next(m.node_group for m in garment.modifiers if m.name.startswith('Q1 · 步幅'))
 nodes={n.label:n for n in group.nodes}
 paths=[[nodes['惯性 · '+name].inputs[k].path_from_id('default_value') for k in range(3)]for name in ['左前','右前','左后','右后']]
 def track(owner,prefix):
  ad=owner.animation_data
  assert ad and ad.action is None
  layer=next(t for t in ad.nla_tracks if t.name.startswith(prefix))
  st=layer.strips[0]
  assert st.frame_start==first and st.frame_end==first+n-1 and st.scale==1.
  return {(f.data_path,f.array_index):np.array([f.evaluate(float(i)+st.action_frame_start)for i in range(n)]) for f in st.action.layers[0].strips[0].channelbag(st.action_slot).fcurves}
 old=track(group,'U1 · 衣摆');wcurve=track(ks,'U1 · 羽饰')
 hem=np.stack([np.column_stack([old[p,0] for p in chunk])for chunk in paths],axis=1)
 root=np.array(cfg['root']);yaw=np.unwrap(np.array(cfg['yaw']));pel=np.array(cfg['pel']);chest=np.array(cfg['chest'])
 z=np.zeros((n,3,3));z[:,0,0]=z[:,1,1]=np.cos(yaw);z[:,1,0]=np.sin(yaw);z[:,0,1]=-np.sin(yaw);z[:,2,2]=1.
 def grad(v):return np.gradient(v,1/24.,axis=0)
 def blur(x):
  q=np.concatenate([x[0:1],x[0:1],x,x[-1:],x[-1:]])
  return (q[:-4]+4*q[1:-3]+6*q[2:-2]+4*q[3:-1]+q[4:])/16.
 def accel(W):
  return 11.*np.tanh(np.einsum('ni,nij->nj',blur(grad(grad(W))),z)/11.)
 def dynamics(drive,w,damping,cross=0.):
  # Semi-implicit integration. Links share acceleration and preserve diagonal creases.
  x=np.zeros_like(drive[0]);v=x.copy();trace=[]
  dt=1./120.
  for step,g in enumerate(drive):
   last=drive[max(0,step-1)]
   for j in range(5):
    target=last+((j+1)/5.)*(g-last)
    a=w*w*(target-x)-2.*damping*w*v
    if cross:
     a+=cross*(x[[1,0,3,2]]+x[[2,3,0,1]]-2*x)
    v+=dt*a;x+=dt*v
   trace.append(x.copy())
  return np.array(trace)
 def rotate(y,m):return np.einsum('nij,nj->ni',m,y)
 def mm(v):return np.linalg.norm(v,axis=-1)*1000
 # Moving frame acceleration; relative motion of spine, pelvis and upper garment.
 spine_height=.145*chest[:,:,2]+.055*pel[:,:,2]
 acc=accel(root+rotate(spine_height,z))
 ang=blur(grad(yaw));alpha=grad(ang)
 radius=np.array([[.141,-.103,0],[-.141,-.103,0],[.141,.103,0],[-.141,.103,0]])
 tangent=np.cross([0.,0.,1.],radius)
 force=-(acc[:,None,:]+.69*alpha[:,None,None]*tangent[None,:,:])+ang[:,None,None]**2*radius
 # Damped diagonal fold carries vertical pulses from placket to rear panels.
 rhat=radius/np.linalg.norm(radius,axis=1,keepdims=True)
 lateral=hem[:,:,:2]
 load=np.sum(force*rhat,axis=2)
 force[:,:,2]=.31*force[:,:,2]+.42*load
 omega=np.array([[13.6],[13.6],[11.6],[11.6]])
 rest=.68*hem+.28*force/(omega[None,:,:]**2)
 coupled=dynamics(rest,omega,.57,18.)
 raw=coupled-.51*hem
 # Compression at the inside of a turn is more limited than outward movement.
 normal=(raw*rhat).sum(2)
 raw-=.74*np.minimum(0.,normal)[:,:,None]*rhat
 delta=np.array([.0058,.0053,.0038])*np.tanh(raw/np.array([.0058,.0053,.0038]))
 targethem=hem+delta
 curves={paths[k][a]:targethem[:,k,a,None]for k in range(4)for a in range(3)}
 strip_action(group,'V60 · 衣摆 / 四区牵引与回落',curves,first)
 # Feather span torque due to pivot acceleration and turn inertia. The long lower
 # feathers carry a damped share of the upper vane, with a distinct recovery time.
 feathers={};stats={}
 for side,sign in [('L',1.),('R',-1.)]:
  for layer,freq,radius0 in [('U',13.7,[sign*.21,.114,-.195]),('D',10.3,[sign*.122,.096,-.260])]:
   b=ks.pose.bones['V36-Wing-'+layer+'.'+side];key=b.path_from_id('rotation_quaternion')
   inputQ=np.column_stack([wcurve[key,j] for j in range(4)])
   anchor=np.array(b.bone.head_local)-[0,-.0285,1.0391]
   arm=np.array(radius0)
   seat=np.broadcast_to(anchor,(n,3))
   mass=np.broadcast_to(.73*arm,(n,3))
   origin=rotate(seat,pel)
   world=root+rotate(origin+.62*rotate(mass,pel)+.38*rotate(mass,chest),z)
   torque=np.cross(arm,-accel(world))/np.dot(arm,arm)
   target=.57*torque/(freq*freq)
   target[:,2]-=.033*ang
   target[:,1]+=.097*sign*(chest[:,1,2]-pel[:,1,2])
   if layer=='D':target+=.21*prev
   phi=dynamics(target,freq,.54 if layer=='U' else .48)
   # Cap angular reach while preserving the actual axis of rotation.
   mag=np.maximum(1.e-12,np.linalg.norm(phi,axis=1))
   cap=.057 if layer=='U' else .068
   phi*=((cap*np.tanh(mag/cap))/mag)[:,None]
   prev=phi
   # Every fragment on a vane shares the same spatial bend. Keep the original
   # single-bone socket perfectly still even as the tapered distal arc swings.
   suffix=layer+'.'+side
   g=bpy.data.node_groups.new('V60 · 腰羽渐弯 '+suffix,'GeometryNodeTree')
   for io in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
   def node(t,i,j,label):
    a=g.nodes.new(t);a.location=(205.*i,320.*j);a.label=label;return a
   def bind(a,k,v):
    if isinstance(v,bpy.types.NodeSocket):g.links.new(v,a.inputs[k])
    else:a.inputs[k].default_value=v
   inp=node('NodeGroupInput',0,2,'原羽片').outputs[0]
   ppt=node('GeometryNodeInputPosition',0,1,'蒙皮位置').outputs[0]
   chan={}
   def feed(j,label,signal):
    comb=node('ShaderNodeCombineXYZ',0,j,label)
    for col in range(3):chan[comb.inputs[col].path_from_id('default_value')]=signal[:,col,None]
    return comb.outputs[0]
   pivot=feed(0,'羽根位置',origin+np.array([0.,-.0285,1.0391]))
   angle=feed(-1,'分层余振',phi)
   dist=node('ShaderNodeVectorMath',1,1,'羽根距离');dist.operation='DISTANCE';bind(dist,0,ppt);bind(dist,1,pivot)
   w=node('ShaderNodeMapRange',2,1,'保留根部与折边');w.interpolation_type='SMOOTHSTEP';w.clamp=True
   for i,src0 in enumerate([dist.outputs['Value'],.145,.39 if layer=='U' else .45,0.,1.]):bind(w,i,src0)
   g1=node('ShaderNodeVectorMath',3,0,'远端弯曲');g1.operation='SCALE';bind(g1,0,angle);bind(g1,'Scale',w.outputs[0])
   rot0=node('ShaderNodeVectorRotate',4,1,'弧线回弹');rot0.rotation_type='EULER_XYZ'
   bind(rot0,'Center',pivot);bind(rot0,'Vector',ppt);bind(rot0,'Rotation',g1.outputs[0])
   length=node('ShaderNodeVectorMath',3,-1,'有效运动');length.operation='LENGTH';bind(length,0,g1.outputs[0])
   act=node('ShaderNodeMath',4,-1,'仅驱动时启用');act.operation='GREATER_THAN';bind(act,0,length.outputs['Value']);bind(act,1,1.e-8)
   setp=node('GeometryNodeSetPosition',5,2,'保留安装点');bind(setp,'Geometry',inp);bind(setp,'Selection',act.outputs[0]);bind(setp,'Position',rot0.outputs[0])
   bind(node('NodeGroupOutput',6,2,'输出'),0,setp.outputs[0])
   ids={'U.L':['0729','0775','0798'],'D.L':['0752','0821'],'U.R':['0612','0658','0681'],'D.R':['0635','0704']}[suffix]
   for oid in ids:
    ob=obj(oid);md=ob.modifiers.new(g.name,'NODES');md.node_group=g
   strip_action(g,'V60 · 腰羽 / '+suffix,chan,first)
   stats[b.name]=dict(max_extra_deg=float(np.rad2deg(np.linalg.norm(phi,axis=1)).max()),rms_extra_deg=float(np.rad2deg(np.sqrt(np.sum(phi**2,axis=1).mean()))),angular_frequency=freq)
 assert np.isfinite(delta).all()
 return dict(n=n,substeps=5,hem_field_extra_mm=float(mm(delta).max()),rms_field_extra_mm=float(np.sqrt((mm(delta)**2).mean())),hem_field_max_mm=float(mm(targethem).max()),feathers=stats)
