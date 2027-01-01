"""Bandai Namco BVH to PMX local joint rotations through the existing V53.7 bridge."""
import numpy as np
from mathutils import Quaternion
from math import sin,cos,acos,atan2,pi,degrees
src=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==833)
ks=next(o for o in s.objects if o.type=='ARMATURE' and len(o.pose.bones)==156)
first=540;last=863;nt=last-first+1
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
 bag=a.layers.new('P1').strips.new(type='KEYFRAME').channelbags.new(slot)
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
  t=ad.nla_tracks.new();t.name='M1 · 原动作'
  strip=t.strips.new(t.name,round(old.frame_range[0]),old);strip.action_slot=sl;strip.extrapolation='HOLD'
 t=ad.nla_tracks.new();t.name=title
 st=t.strips.new(title,offset,a);st.action_slot=slot;st.extrapolation='NOTHING'
 return a
