"""V52.5 isolated pose for static accessory comparison. Apply only to an independent A-stance copy."""
import bpy,numpy as np
from mathutils import Vector,Matrix
from math import radians
def raise_pose(sc):
 C=bpy.context
 C.window.scene=sc;sc.frame_set(1);C.view_layer.update()
 ob=next(o for o in sc.objects if o.type=='ARMATURE')
 ob.animation_data_clear()
 # Pose-only clavicle lift and lateral compensation for the short rig pivots.
 # Separate depth offsets keep the hands apart where their silhouettes overlap.
 for side,sign in [('L',1),('R',-1)]:
  prev=Matrix.Identity(3)
  for b,y,x in [('Shoulder',-22,0),('UpperArm_1',-116,-7),('Forearm_1',-180,sign*14+5),('Wrist',-207,sign*7+4)]:
   bone=ob.pose.bones['DEF-'+b+'.'+side]
   Q=bone.bone.matrix_local.to_3x3().normalized()
   t=Matrix.Rotation(radians(x),3,'X')@Matrix.Rotation(radians(sign*y),3,'Y')
   if b=='Wrist': t=t@Matrix.Rotation(radians(15.),3,Vector((.412*sign,0.,-.91)))
   a=Q.transposed()@prev.transposed()@t@Q
   bone.rotation_mode='QUATERNION';bone.rotation_quaternion=a.to_quaternion()
   if b=='Shoulder': bone.location=Q.transposed()@Vector((sign*.050,0.,.002))
   prev=t
  for k,deg in [('Index',3.5),('Middle',5.),('Ring',7.),('Pinky',10.)]:
   for j,ratio in enumerate([1.,1.6,.85],1):
    bone=ob.pose.bones[f'DEF-Finger_{k}{j}.{side}']
    Q=bone.bone.matrix_local.to_3x3().normalized()
    M=Matrix.Rotation(radians(sign*ratio*deg),3,'Y')
    bone.rotation_mode='QUATERNION';bone.rotation_quaternion=(Q.transposed()@M@Q).to_quaternion()
 C.view_layer.update()
 return _fit(sc,ob)

def _name(x):
 return x.get('id524',x.get('id523',''))
def _ramp(x,a,b):
 u=np.clip((x-a)/(b-a),0.,1.)
 return u*u*(3.-2.*u)
def _fit(sc,ob):
 # Shape offsets are computed in posed space and mapped back through the
 # weighted bone rotations. No pose keys are written to the shared rest mesh.
 # Sleeves, lapel, dress front, central metal and ribbons are left intact.
 dg=bpy.context.evaluated_depsgraph_get()
 mats={b.name:np.array((b.matrix@b.bone.matrix_local.inverted()).to_3x3()) for b in ob.pose.bones if b.bone.use_deform}
 notes={}
 for x in sc.objects:
  if x.type!='MESH':continue
  n=_name(x)
  if n not in ('0972','0538','0000','0954','0958'):continue
  ev=x.evaluated_get(dg);mm=ev.data
  p=np.empty((len(mm.vertices),3),'f');mm.vertices.foreach_get('co',p.ravel());p=p.astype('d')*1000
  o=np.empty_like(p,dtype='f');x.data.vertices.foreach_get('co',o.ravel());o=o.astype('d')*1000
  t=p.copy()
  a,y,z=p.T;s=np.sign(a);u=abs(a)
  if n=='0972':
   w=_ramp(abs(o[:,0]),119,149)*_ramp(z,1380,1430)*_ramp(z,1580,1520)
   t[:,0]+=s*16*w
   t[:,1]+=w*8.
  elif n=='0538':
   w=_ramp(u,86,130)*_ramp(z,1580,1450)*_ramp(y,-47,-2)
   t[:,0]-=s*22*w
  else:
   c=o.mean(0);d=p.mean(0)
   U,_,V=np.linalg.svd((o-c).T@(p-d))
   if np.linalg.det(U@V)<0: U[:,-1]*=-1
   t=(o-c)@U@V+d
   if n=='0954': t+=np.array([-17.,-5.,4.])
   if n=='0958': t+=np.array([0.,-8.,1.])
   if n=='0000': t+=np.array([7.,-3.,6.])
  delta=t-p;dx=np.linalg.norm(delta,axis=1)
  if dx.max()<.002:continue
  assert np.abs(np.array(x.matrix_world)-np.eye(4)).max()<1e-5
  assert len(x.data.vertices)==len(dx)
  x.data=x.data.copy()
  if not x.data.shape_keys:x.shape_key_add(name='Basis',from_mix=False)
  m=x.data
  assert m.shape_keys.use_relative
  sh=x.shape_key_add(name='V525_RaiseFit',from_mix=False)
  ref=np.empty((len(dx),3),'f')
  m.shape_keys.reference_key.data.foreach_get('co',ref.ravel())
  gp={g.index:mats[g.name] for g in x.vertex_groups if g.name in mats}
  active=np.where(dx>.00005)[0]
  weights=np.zeros((len(active),3,3));total=np.zeros(len(active))
  for i,ix in enumerate(active):
   for pair in m.vertices[int(ix)].groups:
    if pair.group not in gp or pair.weight<=0:continue
    weights[i]+=gp[pair.group]*pair.weight
    total[i]+=pair.weight
  weights[total<=0]=np.eye(3);total[total<=0]=1.
  offset=(np.linalg.inv(weights)@(delta[active]*total[:,None])[:,:,None])[:,:,0]
  ref[active]+=offset*.001
  sh.data.foreach_set('co',ref.ravel());sh.value=1.
  m.shape_keys.update_tag();m.update()
  notes[n]=[int(len(active)),float(dx.max())]
 bpy.context.view_layer.update()
 return notes

