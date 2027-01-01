"""Bandai Namco BVH to PMX local joint rotations through the existing V53.7 bridge."""
import numpy as np
from mathutils import Quaternion
from math import sin,cos,acos,atan2,pi,degrees
src=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==833)
ks=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
first=180;last=354;nt=last-first+1
z=Vector((0,0,1));x=Vector((1,0,0));fwd=Vector((0,-1,0))
def smooth(v):
 t=max(0.,min(1.,v));return t*t*(3-2*t)
def band(a,b,c,d,j):return smooth((j-a)/(b-a))-smooth((j-c)/(d-c))
def basis(v,n):
 a=v.normalized();b=n.cross(a).normalized();c=a.cross(b)
 return Matrix([a,b,c]).transposed().to_quaternion()
def strip_action(owner,title,dct,offset=first):
 ad=owner.animation_data_create()
 a=bpy.data.actions.new(title);slot=a.slots.new(owner.id_type,owner.name)
 bag=a.layers.new('M1').strips.new(type='KEYFRAME').channelbags.new(slot)
 for path,val in dct.items():
  values=np.asarray(val,dtype='f').copy()
  if values.shape[1]==4:
   values[1:]*=np.cumprod(np.where(np.sum(values[1:]*values[:-1],axis=1)<0,-1.,1.))[:,None]
  for col,v in enumerate(values.T):
   fc=bag.fcurves.new(path,index=col);fc.keyframe_points.add(len(v))
   fc.keyframe_points.foreach_set('co',np.column_stack((np.arange(len(v)),v)).astype('f').ravel())
   for kf in fc.keyframe_points:kf.interpolation='LINEAR'
   fc.update()
 if ad.action:
  old=ad.action;sl=ad.action_slot;old.use_fake_user=True;ad.action=None
  t=ad.nla_tracks.new();t.name='L1 · 原动作'
  strip=t.strips.new(t.name,0,old);strip.action_slot=sl;strip.extrapolation='HOLD'
 t=ad.nla_tracks.new();t.name=title
 st=t.strips.new(title,offset,a);st.action_slot=slot;st.extrapolation='NOTHING'
 return a
def animate554():
 s.frame_set(171);update()
 B=src.pose.bones
 gl=lambda n:B[n].bone.matrix_local.to_quaternion()
 P=lambda n:B['右'+n].bone.head_local.copy()
 R0=lambda n:B[n].rotation_quaternion.copy()
 U0=(P('ひじ')-P('腕')).normalized();V0=(P('手首')-P('ひじ')).normalized()
 N0=U0.cross(V0).normalized();F0=(P('中指１')-P('手首')).normalized()
 palm=(P('人指１')-P('小指１')).cross(F0).normalized()
 srcD=dict(np.load(base/'Tools/source.npz'))
 names=['上半身','上半身1','上半身2','首','頭','右肩','右腕','右腕捩','右ひじ','右手捩','右手首','左肩','左腕','左ひじ','左手首']
 fingers=[side+k+j for side in '左右' for k in ('人指','中指','薬指','小指') for j in '１２３']
 names+=fingers
 channels={n:[] for n in names}
 def local(n,D):
  g=gl(n);return (g.inverted()@D@g).normalized()
 def rot(n,q):return gl(n)@q@gl(n).inverted()
 Q=Quaternion
 def sat(v,r):return min(r,max(-r,v))
 idle={n:R0(n) for n in names}
 for i in range(nt):
  w=srcD['wave'][i];b=srcD['bow'][i]
  def pt(k,j=i):return Vector(srcD[k][j])
  def ang(k):return atan2(-pt(k).y,pt(k).z)
  def pitch(k,t):return ang(k)-atan2(-pt(k,t).y,pt(k,t).z)
  lift=band(10,20,62,80,i)
  bow=pitch('bow_body',75)*b
  nod=pitch('bow_head',75)*b
  lean=bow*.594+w*pitch('wave_body',0)*.58
  swing=-.064*lift+.58*(pt('wave_shoulders').y-pt('wave_shoulders',0).y)*w+.34*(pt('bow_shoulders').y-pt('bow_shoulders',75).y)*b
  side=.024*lift+.36*(pt('wave_body').x-pt('wave_body',0).x)*w+.31*(pt('bow_body').x-pt('bow_body',75).x)*b
  dt=dict(idle)
  torso=Q()
  for n,v in [('上半身',0.),('上半身1',.55),('上半身2',.45)]:
   d=Q(z,swing*v)@Q(x,lean*v)@Q((0,1,0),side*v)
   dt[n]=local(n,d);torso=torso@d
  skew=band(7,21,61,82,i)
  for n,v in [('首',.54),('頭',.46)]:
   d=Q(x,((nod-bow)*.42+.032*skew+pitch('wave_head',0)*.5*w)*v)@Q(z,(-swing*.74-.06*skew)*v)@Q((0,1,0),(-side*.50-.093*skew)*v)
   dt[n]=local(n,d)
  # Right shoulder, elbow and wrist form one continuous plane from mocap.
  up=pt('wave_up');low=pt('wave_low');hand=pt('wave_finger');normal=pt('wave_palm')
  upper=(up+Vector((-.109,.121,-.291))*lift).normalized()
  lower=Vector((low.x*(1-.40*lift)-.045*lift,low.y+.035*lift,low.z+.078*lift)).normalized()
  # A soft limit on elbow compression keeps the wide inner sleeve from folding through itself.
  a=upper.angle(lower)
  if a>radians(86):
   t=a-radians(86)
   target=radians(86)+radians(7)*math.tanh(t/radians(7)) - min(t*.50,.60*max(0,radians(84)-up.angle(low)))*lift
   lower=upper.slerp(lower,target/a)
  hand=(hand*.6+lower*.4).normalized()
  if hand.angle(lower)>radians(29):hand=lower.slerp(hand,radians(29)/hand.angle(lower))
  plane=upper.cross(lower).normalized()
  arm=basis(upper,plane)@basis(U0,N0).inverted()
  fore=basis(lower,plane)@basis(V0,N0).inverted()
  wrist=basis(hand,normal)@basis(F0,palm).inverted()
  # Spread forearm roll between the forearm and the existing twist joint.
  swinghand=lower.rotation_difference(hand)
  twist=(swinghand@fore).inverted()@wrist
  theta=2*atan2(Vector(tuple(twist)[1:]).dot(V0),twist.w)
  theta=(theta+pi)%(2*pi)-pi
  fore1=Q(lower,theta*.17)@fore
  fore2=Q(lower,theta*.87)@fore
  cl=pt('wave_clav')
  sh=Q((0,1,0),.09*lift+.46*(cl.z-pt('wave_clav',0).z))@Q(z,.108*lift)
  for n,d in [('右肩',sh),('右腕',(torso@sh).inverted()@arm),('右腕捩',Q()),('右ひじ',arm.inverted()@fore1),('右手捩',fore1.inverted()@fore2),('右手首',fore2.inverted()@wrist)]:
   dt[n]=idle[n].slerp(local(n,d),w)
  # Keep both hands clear of the side skirt during the inclination.
  for side,sg in [('右',-1),('左',1)]:
   n=side+'腕'
   lag=-.049*skew if sg>0 else 0
   dt[n]=local(n,Q(x,-lean*.69+lag)@Q((0,1,0),-sg*(.014*bow+.075*skew*(sg>0)+(.105*band(0,7,9,16,i)+.11*band(62,71,75,84,i))*(sg<0))))@dt[n]
   n=side+'ひじ'
   dt[n]=local(n,Q(x,.038*bow+.041*skew*(sg>0)))@dt[n]
  for n in fingers:
   k='人中薬小'.index(n[1])
   bend=((.05+.013*k)*w if n[0]=='右' else 0.)+(.117+.038*k)*band(0,10,159,174,i)*(1.-w*(n[0]=='右'))
   bend*=.5 if n[-1]=='３' else 1.
   spread=[-.056,-.016,.025,.079][k]*skew if n[-1]=='１' else 0
   curl=F0.cross(palm)
   if n[0]=='左':curl=Vector((curl.x,-curl.y,-curl.z));spread=0
   dt[n]=local(n,Q(palm,spread)@Q(curl,bend))@dt[n]
  for n in names:channels[n].append(tuple(dt[n].normalized()))
 curves={B[n].path_from_id('rotation_quaternion'):q for n,q in channels.items()}
 a=strip_action(src,'M1 · 挥手与欠身 / Bandai Namco Research',curves)
 a['source']='© 2022 Bandai Namco Research Inc. CC BY-NC 4.0. Right-arm extraction, timing, pose, spine and gaze adaptation.'
 a['url']='https://github.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset'
 s.frame_end=last;s.frame_preview_start=first;s.frame_preview_end=last;s.use_preview_range=True
 s.frame_set(first);update()
 print('Added',a.name,len(curves),flush=True)
