"""Three ribbons in the moving chest frame. Neutral data and the buckle remain untouched."""
def install_ribbon60():
 import numpy as np, math, bpy, json
 source=json.loads((base.parent/'V59/Audit/build-U1.json').read_bytes())
 p=np.array(source['root']);yaw=np.array(source['yaw']);chest=np.array(source['chest'])
 n=len(p); assert first==4350 and n==528
 rz=np.zeros_like(chest);rz[:,0,0]=rz[:,1,1]=np.cos(yaw);rz[:,1,0]=np.sin(yaw);rz[:,0,1]=-np.sin(yaw);rz[:,2,2]=1
 frame=rz@chest
 # Drive with specific force at the common support. Smooth only the pose derivative, not the tail.
 pos=p+frame@np.array([0.,-.156,.247])
 vel=24.*np.gradient(pos,axis=0)
 acc=24.*np.gradient(vel,axis=0)
 b=np.arange(-4,5)/1.52;kernel=np.exp(-.5*b*b);kernel/=sum(kernel)
 def filt(v):return np.column_stack([np.convolve(np.pad(x,(4,4),mode='edge'),kernel,'valid')for x in v.T])
 to_local=lambda v:np.einsum('nij,ni->nj',frame,v)
 a=to_local(filt(acc));speed=to_local(filt(vel))
 gravity=-9.81*frame[:,2,:]
 wind=-speed*np.linalg.norm(speed,axis=1,keepdims=True)
 # Damped, critically bounded bend driven in 4 substeps. Forward travel and gravity unconstrain the tips on a bow.
 force=gravity-a+.47*wind
 def spring(goal,w,damp):
  q=goal[0].copy();v=np.zeros_like(q);res=[];h=1./96.
  for t in goal:
   for _ in range(4):
    v+=h*(w*w*(t-q)-2*damp*w*v)
    q+=v*h
   res.append(q.copy())
  return np.array(res)
 labels={}; report={}
 # name, start of free span, tip, natural angular frequency, side travel limit, tail lift, clearance for the brooch chain.
 for name,top,tip,w,side,lift,stand in [('0948',1.257,1.177,19.,.0046,.009,.0011),('0949',1.261,1.156,16.1,.0052,.009,.0115),('0950',1.197,1.103,13.4,.0069,.007,.0011)]:
  ob=obj(name)
  g=bpy.data.node_groups.new('V60 · 丝带惯性 '+name,'GeometryNodeTree')
  for mode0 in ('INPUT','OUTPUT'):g.interface.new_socket(name='Geometry',in_out=mode0,socket_type='NodeSocketGeometry')
  def node(typ,col,row,label):
   k=g.nodes.new(typ);k.location=(col*210,row*245);k.label=label;return k
  def inp(v,i,f):
   if isinstance(f,bpy.types.NodeSocket):g.links.new(f,v.inputs[i])
   else:v.inputs[i].default_value=f
  def scale(vec,fac,c,r):
   z=node('ShaderNodeVectorMath',c,r,'自由弧长');z.operation='SCALE';inp(z,0,vec);inp(z,'Scale',fac);return z.outputs[0]
  def math0(op,f,h,c,r):
   z=node('ShaderNodeMath',c,r,'分区');z.operation=op;inp(z,0,f);inp(z,1,h);return z.outputs[0]
  inp0=node('NodeGroupInput',0,-1,'原裁片')
  loc=node('GeometryNodeInputPosition',0,1,'裁片坐标')
  xyz=node('ShaderNodeSeparateXYZ',1,1,'胸扣至末端');inp(xyz,0,loc.outputs[0])
  arc=node('ShaderNodeMapRange',2,1,'固定上部');arc.clamp=True;arc.interpolation_type='LINEAR'
  for j,val in enumerate((xyz.outputs[2],top,tip,0.,1.)):inp(arc,j,val)
  ratio=arc.outputs[0]
  bend=math0('POWER',ratio,1.33,3,1);far=math0('MULTIPLY',ratio,ratio,3,0)
  # Exact partition of the free length, blended between two oscillators.
  inside=math0('SUBTRACT',bend,far,4,1)
  def response(force0):
   sx=side*np.tanh(force0[:,0]/1.6)
   # Forward is negative Y. Below a small free distance gravity keeps the silk off the garment.
   space=(-force0[:,1]-.06*force0[:,2])
   sy=-stand-lift*(.5+.5*np.tanh((space-.85)/1.65))
   dz=(sx*sx+sy*sy)/(2*(top-tip))
   return np.stack((sx,sy,dz),1)
  q1=response(spring(force,w*1.47,.63))
  q2=response(spring(force,w,.43))
  curves={}
  def field(a,label,row):
   v=node('ShaderNodeCombineXYZ',4,row,label)
   for j in range(3):
    curves[v.inputs[j].path_from_id('default_value')]=a[:,j,None]
   return v.outputs[0]
  x1=scale(field(q1,'中段',2),inside,5,2)
  x2=scale(field(q2,'末梢',-1),far,5,0)
  p1=node('ShaderNodeVectorMath',6,1,'叠加');p1.operation='ADD';inp(p1,0,x1);inp(p1,1,x2)
  out=node('GeometryNodeSetPosition',7,0,'柔性位移');inp(out,0,inp0.outputs[0]);inp(out,'Offset',p1.outputs[0])
  inp(node('NodeGroupOutput',8,0,'输出'),0,out.outputs[0])
  mod=ob.modifiers.new('V60 · 丝带惯性 '+name,'NODES');mod.node_group=g
  ob.modifiers.move(len(ob.modifiers)-1,0)
  strip_action(g,g.name,curves,first)
  report[name]=dict(fixed_above_m=top,tip_m=tip,angular_frequency=w,chain_clearance_mm=stand*1000,max_mm=round(float(np.linalg.norm(q2,axis=1).max()*1000),4),range_mm=np.round(np.ptp(q2,axis=0)*1000,4).tolist())
 return report
