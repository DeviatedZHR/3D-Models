"""Symmetric upper arm centering. The armature and its rest transforms are preserved."""
import bpy,numpy as np
from mathutils import Matrix
from math import radians
from core13 import activate,rigof
from body12 import smooth,_base
def apply(sc,ob):
 ar=rigof(sc);o=ob['0972'];p=_base(o);d=np.zeros_like(p)
 for sign,side in [(1,'L'),(-1,'R')]:
  base,elbow,wrist=[np.array(ar.data.bones['DEF-'+k+'.'+side].head_local)*1000 for k in ['UpperArm_1','Forearm_1','Wrist']]
  axis=(elbow-base)/np.linalg.norm(elbow-base)
  outer=np.cross(axis,[0.,sign,0.]);outer/=np.linalg.norm(outer)
  radial=(p-base)@outer
  height=(p-base)@axis
  radius=np.linalg.norm(p-base-height[:,None]*axis,axis=1)
  w=smooth((height-12.)/65.)*smooth((418.-height)/121.)*smooth((72.-radius)/19.)*smooth((p[:,0]*sign-118.)/35.)
  pull=(3.3+3.75*np.exp(-((height-101.)/73.)**2)+1.1*np.exp(-((height-279.)/65.)**2))
  d-=outer* (pull*w*smooth((radial+24.)/46.))[:,None]
 for k in o.data.shape_keys.key_blocks:
  flat=np.empty_like(p,dtype='f');k.data.foreach_get('co',flat.ravel())
  k.data.foreach_set('co',np.ascontiguousarray(flat+.001*d,'f').ravel())
 o.data.vertices.foreach_set('co',np.ascontiguousarray(.001*(p+d),'f').ravel())
 o.data.shape_keys.update_tag();o.data.update()
 return dict(affected=int((np.linalg.norm(d,axis=1)>.01).sum()),max_mm=float(np.linalg.norm(d,axis=1).max()))
def display(sc,degree=3.25):
 # Additional display pose after all the diagnostic frames. Work in the shoulder's parent basis.
 ar=rigof(sc);sc.frame_end=171;activate(sc,170)
 ctl={}
 for sign,side in [(1,'L'),(-1,'R')]:
  b=ar.pose.bones['DEF-UpperArm_1.'+side]
  M=b.bone.matrix_local.to_3x3().normalized()
  q=(M.transposed()@Matrix.Rotation(radians(sign*degree),3,'Y')@M@b.rotation_quaternion.to_matrix()).to_quaternion()
  if q.dot(b.rotation_quaternion)<0:q.negate()
  ctl[b.name]=q
 action=ar.animation_data.action
 curves=[c for layer in action.layers for strip in layer.strips for bag in strip.channelbags for c in bag.fcurves if 'UpperArm_1.' in c.data_path and 'rotation_quaternion' in c.data_path]
 assert len(curves)==8
 saved=[[(k.handle_left.copy(),k.handle_right.copy()) for k in c.keyframe_points]for c in curves]
 for n,q in ctl.items():
  b=ar.pose.bones[n]
  b.rotation_quaternion=q
  b.keyframe_insert(data_path='rotation_quaternion',frame=171,group=n)
 for c,handles in zip(curves,saved):
  for j,(l,r) in enumerate(handles):
   k=c.keyframe_points[j];k.handle_left_type=k.handle_right_type='FREE';k.handle_left=l;k.handle_right=r
  c.update()
 sc.timeline_markers.new('自然垂臂 · 展示用',frame=171)
 activate(sc,171)
 return dict(degrees=degree,elbowX=float(ar.pose.bones['DEF-Forearm_1.L'].head.x*1000),wristX=float(ar.pose.bones['DEF-Wrist.L'].head.x*1000))
