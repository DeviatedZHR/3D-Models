"""Bake an independent continuous pose interval on V60-V2. The moving frames are read
from Blender evaluation, including constraints, NLA, rest matrices and carrier motion.
No dependency on action names, camera, paths, event timings or external motion files.
"""
exec(tool('adapt_xpbd'))

def adapt_sample61(start,count,fast=True):
 import bpy, numpy as np
 initial=s.frame_current;sub=s.frame_subframe
 # Meshes are consumers on the KS rig. A direct pose check at the first sampled
 # frame guards against changes to that contract. Restore flags even on error.
 visible=[o for o in s.objects if o.type=='MESH' and not o.hide_viewport] if fast else []
 names=['DEF-Spine','DEF-Chest','DEF-Head']
 inv={name:ks.data.bones[name].matrix_local.inverted() for name in names}
 def frame(k):
  s.frame_set(k)
  rig=evaluate(ks);W=rig.matrix_world
  B=rig.pose.bones
  M=[np.array(W)]+[np.array(B[name].matrix@inv[name]) for name in names]
  def unit(h,t):return np.array((B[t].tail-B[h].head).normalized())
  legs=[unit('DEF-Thigh_1.'+l,'DEF-Thigh_2.'+l) for l in 'LR']
  arms=[unit('DEF-UpperArm_1.'+l,'DEF-UpperArm_2.'+l) for l in 'LR']
  wings=[np.array(B['V36-Wing-'+l].head)for l in ['U.L','D.L','U.R','D.R']]
  return np.array(M),np.array(legs),np.array(arms),np.array(wings)
 try:
  if visible:
   oracle=frame(start)
   for o in visible:o.hide_viewport=True
   update();test=frame(start)
   if any(np.max(abs(a-b))>1e-6 for a,b in zip(oracle,test)):
    for o in visible:o.hide_viewport=False
    visible=[];update()
  mats,legs,arms,pivot=map(np.stack,zip(*(frame(k)for k in range(start,start+count))))
 finally:
  for o in visible:o.hide_viewport=False
  s.frame_set(initial,subframe=sub);update()
 def proper(m):
  u,sv,vt=np.linalg.svd(m[:,:3,:3])
  assert np.all(sv>1e-6) and np.all(np.linalg.det(u@vt)>.99)
  return u@vt
 W=mats[:,0];P=mats[:,1];C=mats[:,2];H=mats[:,3]
 carrier=proper(W)
 yaw=np.unwrap(np.arctan2(carrier[:,1,0],carrier[:,0,0]))
 pelvis=proper(P);chest=proper(C)
 def apply(m,pt):return m[:,:3,:3]@np.asarray(pt)+m[:,:3,3]
 spine=np.array(ks.data.bones['DEF-Spine'].head_local)
 root=apply(W@P,spine)-carrier@spine
 return dict(root=root,yaw=yaw,pel=pelvis,chest=chest,legs=legs,shoulder=arms,
             W=W,head=W@H,H=proper(W@H),C=proper(W@C),carrier=carrier,
             focus=apply(W@H,(0.,-.072,1.515)),pivot=pivot,
             buckle=apply(W@C,(0.,-.156,1.286)),fast_mesh_count=len(visible))

def install_adapt61(first,count,*,hair_gain=1.,silk_gain=1.,hem_gain=1.,wing_gain=1.,fast=True,periodic=False):
 """Write additive secondary layers as independent NOTHING-extrapolated strips.
 Install only in a clear interval of a V60-derived character. Pass consecutive
 samples for one continuous action, not a sequence containing time discontinuities.
 """
 import bpy,math,numpy as np
 from mathutils import Quaternion,Vector
 n=count;end=first+n-1
 fps=s.render.fps/s.render.fps_base
 assert int(first)==first and n>=3 and 8<=fps<=120
 assert all(0.<=g<=1.6 for g in (hair_gain,silk_gain,hem_gain,wing_gain))
 fields=['U.L','D.L','U.R','D.R']
 hem_group=next(m.node_group for m in get('Dress').modifiers if m.name.startswith('Q1 · 步幅'))
 groups=bpy.data.node_groups
 ribs={k:groups['V60 · 丝带惯性 '+k] for k in ('0948','0949','0950')}
 wings={k:groups['V60 · 腰羽渐弯 '+k] for k in fields}
 belt=groups['V60 · 后腰 / 饰带随形']
 d=adapt_sample61(first,n,fast)
 pad=min(n,72) if periodic else 0
 if pad:
  for key,values in list(d.items()):
   if isinstance(values,np.ndarray) and values.shape[0]==n:
    d[key]=np.concatenate((values[-pad:],values,values[:pad]),axis=0)
  n+=2*pad
 assert all(np.isfinite(v).all() for v in d.values())
 fps=float(fps);steps=max(3,int(math.ceil(144./fps)))
 theta=d['yaw'];W=d['carrier'];root=d['root'];pel=d['pel'];chest=d['chest']
 pending=[]
 def queue(owner,title,channels):
  assert channels
  for k,v in channels.items():
   v=np.asarray(v);assert v.ndim==2 and len(v)==n and np.isfinite(v).all(),k
   owner.path_resolve(k)
  ad=owner.animation_data
  if ad:
   assert ad.action is None,owner.name
   for track in ad.nla_tracks:
    for st in track.strips:
     if st.frame_end<first or st.frame_start>end or not st.action.layers:continue
     for layer in st.action.layers:
      for sub in layer.strips:
       bag=sub.channelbag(st.action_slot)
       if bag and any(c.data_path in channels for c in bag.fcurves):
        raise RuntimeError('Secondary controls already animated: '+owner.name+' / '+track.name)
  pending.append((owner,'X1 · '+title,{k:v[pad:pad+count] for k,v in channels.items()}))
 def node(g,label):return next(x for x in g.nodes if x.label==label)
 def xyz(g,label,v):
  return {node(g,label).inputs[k].path_from_id('default_value'):v[:,k,None] for k in range(3)}
 def grad(v):return fps*np.gradient(v,axis=0)
 def soft(v,sig=1.):
  sd=max(.4,sig*fps/24.);r=max(1,int(math.ceil(2.5*sd)))
  wt=np.exp(-.5*(np.arange(-r,r+1)/sd)**2);wt/=wt.sum()
  q=np.pad(v,[(r,r)]+[(0,0)]*(v.ndim-1),mode='edge')
  return sum(w*q[k:k+n]for k,w in enumerate(wt))
 def rotate(m,v):return np.einsum('nij,nj->ni',m,v)
 def loc(m,v):return np.einsum('nij,ni->nj',m,v)
 def norm(v):return np.linalg.norm(v,axis=-1)
 def peak(v):return round(float(np.max(norm(v))),6)
 def bound(v,cap):
  x=np.maximum(norm(v)/cap,1e-12)
  return v*(np.tanh(x)/x)[...,None]
 def spring(g,w,z,cross=0.):
  x=g[0].copy();vel=np.zeros_like(x);result=[]
  h=1./(fps*steps)
  for k,to in enumerate(g):
   fr=g[max(k-1,0)]
   for j in range(steps):
    target=fr+(to-fr)*((j+1.)/steps)
    a=w*w*(target-x)-2.*z*w*vel
    if cross:a+=cross*(x[[1,0,3,2]]+x[[2,3,0,1]]-2*x)
    vel+=a*h;x+=vel*h
   result.append(x.copy())
  return np.stack(result)
 def quats(b,rv):
  B=b.bone.matrix_local.to_quaternion();inv=B.inverted()
  return np.asarray([tuple((inv@Quaternion(Vector(v),float(a))@B).normalized()) if a>1e-9 else (1.,0.,0.,0.) for v,a in zip(rv,norm(rv))])
 def stats(q):return dict(max_mm=peak(q*1000),span_mm=np.round(np.ptp(q,axis=0)*1000,4).tolist())
 # Read the true end trajectory of every rest strand from the moving head.
 # Avoid interpreting the head's inherited uniform scale as a change in gravity.
 H=d['H'];head=d['head'];down=-9.81*H[:,2,:]
 hair={};hc={}
 roots=[b for b in ks.pose.bones if b.name.startswith('Hair_') and b.name.endswith('_1')]
 assert len(roots)==10
 for rt in roots:
  group=rt.name[:-2];layer=int(group[-1])
  fringe='Fringe' in group;side='Temple' in group
  w0=(24. if fringe else 18.2 if side else 16.4)*(1.-.085*layer)
  damp=.76 if fringe else .66 if side else .63
  last=np.zeros((n,3))
  for j in (2,3):
   b=ks.pose.bones[group+'_'+str(j)]
   assert b.rotation_mode=='QUATERNION' and not b.constraints
   a=np.array(b.bone.head_local);t=np.array(b.bone.tail_local);axis=t-a;axis/=norm(axis)
   speed=soft(grad(head[:,:3,:3]@t+head[:,:3,3]),.75)
   force=loc(H,-soft(grad(speed),.75)-.62*speed)+.43*down
   force-=np.outer(force@axis,axis)
   normal=np.array([a[0],a[1]-.008,0]);normal/=max(1.e-6,norm(normal))
   force-=np.outer(np.minimum(0.,force@normal),normal)*(.67 if side else .4)
   cap=math.radians((.59,.38)[j-2] if fringe else (2.04,2.55)[j-2] if side else (2.48,2.98)[j-2])
   goal=hair_gain*np.cross(axis,force)*(cap/2.86)
   goal/=np.sqrt(1.+(norm(goal)[:,None]/(cap*1.75))**2)
   if j==3:goal=.74*goal+.48*last
   last=bound(spring(goal,w0*(.8 if j==3 else 1.),damp),cap)
   hc[b.path_from_id('rotation_quaternion')]=quats(b,last)
   hair[b.name]=dict(peak_deg=peak(np.rad2deg(last)),span_deg=np.rad2deg(np.ptp(last,axis=0)).round(4).tolist(),limit_deg=math.degrees(cap))
 queue(ks,'发梢 / 头部惯性',hc)
 # The four layered sectors inherit the existing three-ring 36-particle solver.
 hem,wingbase,proxy=adapt_proxy61(d,fps)
 ang=soft(grad(theta));alpha=grad(ang)
 def local_acc(v):return 11.*np.tanh(loc(W,soft(grad(grad(v))))/11.)
 acc=local_acc(root+rotate(W,.145*chest[:,:,2]+.055*pel[:,:,2]))
 radius=np.array([[.141,-.103,0],[-.141,-.103,0],[.141,.103,0],[-.141,.103,0]])
 tangent=np.cross([0.,0.,1.],radius)
 force=-(acc[:,None,:]+.69*alpha[:,None,None]*tangent)+ang[:,None,None]**2*radius
 rn=radius/norm(radius)[:,None]
 force[:,:,2]=.31*force[:,:,2]+.42*(force*rn).sum(2)
 omega=np.array([[13.6],[13.6],[11.6],[11.6]])
 drift=spring(.68*hem+.28*force/omega**2,omega,.57,18.)-.51*hem
 drift-=.74*np.minimum(0.,(drift*rn).sum(2))[:,:,None]*rn
 limit=np.array([.0058,.0053,.0038])
 delta=limit*np.tanh(drift/limit)
 target=hem+delta
 # Keep clear of the wearer during compressed poses, even with high user gain.
 if hem_gain<=1.:target*=hem_gain
 if hem_gain>1.:target+=(hem_gain-1.)*delta
 curves={}
 for k,zone in enumerate(['左前','右前','左后','右后']):curves.update(xyz(hem_group,'惯性 · '+zone,target[:,k]))
 # Stride and lumbar load: use rig directions rather than source clip labels.
 leg=d['legs']
 split=np.abs(leg[:,0,0]-leg[:,1,0])
 slope=np.abs(np.arctan2(chest[:,2,0],chest[:,2,2]))
 twist=np.abs(np.arctan2(chest[:,1,0],chest[:,0,0]))
 speed=norm(grad(root[:,:2]));corner=np.abs(ang)*speed*np.maximum(0.,-chest[:,1,2]-.07)
 forward=np.maximum(0.,-chest[:,1,2]);crouch=np.minimum(-leg[:,0,1],-leg[:,1,1])
 def smooth(v):u=np.clip(v,0.,1.);return u*u*(3.-2*u)
 load=np.maximum.reduce([smooth((slope-.072)/.025),smooth((split-.15)/.135),
   2.4*smooth((np.abs(ang)-2.65*speed-.8)/.26),2.15*smooth((twist-.098)/.012),
   2.1*smooth((corner-.004)/.006),2.1*smooth((forward-.113)/.018),
   2.1*smooth((split-.12)/.106),1.88*smooth((crouch-.015)/.062)])
 curves[node(hem_group,'侧向负荷').inputs[0].path_from_id('default_value')]=load[:,None]
 queue(hem_group,'外衣与裙摆 / 共用四区',curves)
 # Feather root follows its captured carrier; a bounded secondary field bends the
 # outer span. Original vane, veins and rim strips share one and the same field.
 wc={};wingstats={}
 for k,key in enumerate(fields):
  b=ks.pose.bones['V36-Wing-'+key]
  q=np.clip(wing_gain*wingbase[b.name],-.15,.15)
  wc[b.path_from_id('rotation_quaternion')]=quats(b,q)
  upper=key.startswith('U');sign=1. if key.endswith('L') else -1.
  arm=np.array([sign*.21,.114,-.195] if upper else [sign*.122,.096,-.26])
  mass=.73*arm;freq=13.7 if upper else 10.3
  anchor=d['pivot'][:,k]
  world=d['W'][:,:3,3]+rotate(W,anchor+.62*(pel@mass)+.38*(chest@mass))
  torque=np.cross(arm,-local_acc(world))/np.dot(arm,arm)
  goal=.57*torque/(freq*freq)
  goal[:,2]-=.033*ang
  goal[:,1]+=.097*sign*(chest[:,1,2]-pel[:,1,2])
  goal*=wing_gain
  if not upper:goal+=.21*previous
  previous=bound(spring(goal,freq,.54 if upper else .48),.057 if upper else .068)
  field=wings[key]
  curves=xyz(field,'羽根位置',anchor);curves.update(xyz(field,'分层余振',previous))
  queue(field,'腰羽渐弯 / '+key,curves)
  wingstats[key]=dict(primary_deg=peak(np.rad2deg(q)),bend_deg=peak(np.rad2deg(previous)),span_deg=np.rad2deg(np.ptp(previous,axis=0)).round(4).tolist())
 wc.update(flex61(d))
 queue(ks,'羽饰 / 分层角度',wc)
 # Buckle specific force in torso coordinates. The stand-off is part of
 # construction and remains active when secondary fabric motion is dialled down.
 C=d['C'];v=grad(d['buckle']);speed=loc(C,soft(v,1.52))
 force=-9.81*C[:,2,:]-loc(C,soft(grad(v),1.52))-.47*speed*norm(speed)[:,None]
 ribbons={}
 for key,w,side,lift,stand in [('0948',19.,.0046,.009,.0011),('0949',16.1,.0052,.009,.0115),('0950',13.4,.0069,.007,.0011)]:
  g=ribs[key]
  arc=node(g,'固定上部');L=arc.inputs[1].default_value-arc.inputs[2].default_value
  def bend(v):
   sx=side*np.tanh(silk_gain*v[:,0]/1.6)
   space=silk_gain*(-v[:,1]-.06*v[:,2])
   sy=-stand-lift*(.5+.5*np.tanh((space-.85)/1.65))
   dz=(sx*sx+sy*sy)/(2*L)
   if key=='0950':
    # The longest free ribbon crosses the waist flexion zone. A large bow
    # carries the upper edge in front of the abdomen. Relax the tail toward
    # gravity and preserve its length instead of rotating it back into the coat.
    lean=np.clip(C[:,2,1],0.,.72)
    free=smooth((lean-.21)/.31)
    sy+=free*(np.minimum(sy,-.975*L*lean)-sy)
    dz+=free*(L-np.sqrt(np.maximum(0.,L*L-sx*sx-sy*sy))-dz)
   return np.stack((sx,sy,dz),1)
  near=bend(spring(force,w*1.47,.63));far=bend(spring(force,w,.43))

  if key=='0950':
   # The front of the skirt rides up as the two thighs lift together.
   # Keep the mid-span under the shorter silk layer, free only the tail.
   pitch=np.arctan2(-leg[:,:,1],-leg[:,:,2]).min(axis=1)
   clear=smooth((pitch-.70)/.46)
   far[:,1]+=clear*(np.minimum(far[:,1],-.90*L)-far[:,1])
   far[:,2]+=clear*(L-np.sqrt(np.maximum(0.,L*L-far[:,0]**2-far[:,1]**2))-far[:,2])
  curves=xyz(g,'中段',near);curves.update(xyz(g,'末梢',far))
  queue(g,'丝带 / '+key,curves)
  ribbons[key]=stats(far)
 queue(belt,'后腰饰带 / 服装表面',{node(belt,'启用绑定').outputs[0].path_from_id('default_value'):np.ones((n,1))})
 # Every channel is checked before the first write. Nothing on the old clips is
 # renamed, muted or removed. Repeat with the original parent and fresh interval.
 actions=[]
 for owner,name,curves in pending:
  act=strip_action(owner,name,curves,first)
  actions.append(act.name)
 update()
 return dict(start=first,end=end,n=count,padding=pad,fps=fps,substeps=steps,actions=actions,
             source='evaluated pose matrices and angular frames',hidden_during_sampling=d['fast_mesh_count'],
             gain=dict(hair=hair_gain,silk=silk_gain,hem=hem_gain,wing=wing_gain),
             proxy=proxy,hair=hair,ribbon=ribbons,wing=wingstats,
             hem=dict(peak_mm=peak(target*1000),span_mm=np.ptp(target*1000,axis=0).round(4).tolist(),waist_peak=float(load.max())),
             root=root[pad:pad+count].tolist(),focus=d['focus'][pad:pad+count].tolist())
