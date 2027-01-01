"""Skeleton fit in rest space. Transport original local rotations to new axes."""
import bpy, math,numpy as np
from mathutils import Vector, Matrix
from core11 import *
import fit11
def levels(x):return np.clip(x,0,1)**2*(3.-2*np.clip(x,0,1))
def reset(o,o0):
 m=o.data;base=o0.data
 def copy(block,src):
  p=fit11._get(block);q=fit11._get(src);use=q[:,2]<1168.01
  p[use]=q[use];fit11._put(block,p)
 copy(m.vertices,base.vertices)
 if m.shape_keys:
  for b in m.shape_keys.key_blocks:copy(b.data,base.shape_keys.key_blocks[b.name].data)
  m.shape_keys.update_tag()
 m.update()
def warp(o,fun):
 m=o.data
 if m.shape_keys:
  for b in m.shape_keys.key_blocks:fit11._put(b.data,fun(fit11._get(b.data)))
  m.shape_keys.update_tag()
 fit11._put(m.vertices,fun(fit11._get(m.vertices)));m.update()
def skin(p,region):
 x,y,z=p.T;u=abs(x);s=np.sign(x)
 r=p.copy()
 if region in ['arm','joint','coat']:
  w=levels((u-52.)/86.)*levels((u+.58*(z-1296)-56.)/59.)*levels((z-1168)/86) if region!='arm'else np.ones(len(p))
  if region=='joint':w=np.maximum(w,levels((u-163)/48.)*levels((z-858)/50.))
  r[:,1]+=w*(-19.09);r[:,2]+=w*11.63
 if region in ['leg','joint']:
  r[:,0]+=s*np.interp(z,[0,156,559,952.5],[-8.4,-8.4,1.15,0])*levels(u/35)
  r[:,1]+=np.interp(z,[0,156,559,952.5,1020],[-2.86,-2.86,13.14,0,0])
 return r
def init(sc,orig,k):
 ob=ids(sc);o0=ids(orig)
 for n,o in ob.items():
  if n in ['Dress','0940','Cascade','Middle','Turn','0952','0953'] or (n.isdigit() and (1<=int(n)<=8 or 610<=int(n)<=844)):reset(o,o0[n])
 if k>1:
  info=fit11.apply(ob,k);warp(ob['0973'],fit11._shape)
 else:info={}
 if k==3:
  for n,o in ob.items():
   kind='joint' if n in ['0972','0937','0974','0940','0943','Dress','0958']else 'arm' if n in ['0000','0935','0936','0938','0939','0941','0942','0954','0955','0956','0845','0846','0847']else 'leg' if n in [str(i).zfill(4)for i in range(959,967)]else None
   if kind:
    if n in ['0938','0939']:kind='joint'
    if n in ['0940','Dress']:kind='coat'
    warp(o,lambda p:skin(p,kind))
 return info
def rig(sc,orig,k):
 activate(sc,0);rig=rigof(sc);bs=rig.pose.bones;old=rigof(orig).data.bones
 ref=[]
 for code in ['D','X']:
  m=np.load(U/('refs'+code+'.npz'));ref.append(dict(zip(m['names'],m['joints'][0])))
 def mean(n):return (ref[0][n]+ref[1][n])*.5
 C.view_layer.objects.active=rig;rig.hide_set(False);rig.select_set(True)
 basis={b.name:b.matrix_local.to_3x3().normalized() for b in rig.data.bones}
 bpy.ops.object.mode_set(mode='EDIT')
 dif={}
 for e in rig.data.edit_bones:
  n=e.name;prev=e.z_axis.copy()
  p=np.array([e.head,e.tail],float)*1000;q=p.copy()
  a=n[-1];left=a=='L'
  if n.startswith(('Drape_','DEF-clothes_yifu','V36-Wing-')):
   q=np.array([old[n].head_local,old[n].tail_local])*1000
  elif k==3:
   if n in ['DEF-Spine','DEF-RibCage','DEF-Chest','V36-Rigid-Spine','V36-Rigid-Chest']:
    q[:]=np.array([mean(b)for b in (['spine','ribs'] if 'Spine'in n else ['ribs','chest'] if 'Rib' in n else ['chest','neck'])])
   elif n.startswith('DEF-Shoulder.'):q[:]=[mean('clavicle'+a),mean('shoulder'+a)]
   elif n.startswith(('DEF-UpperArm','DEF-Forearm','DEF-Wrist','V36-Rigid-UpperArm','V36-Rigid-Forearm','DEF-Finger','Sleeve_')):
    q=skin(p,'arm')
   elif n.startswith(('DEF-Thigh','DEF-Knee','V36-Rigid-Knee')):
    one,two=(['hip','knee']if 'Thigh'in n else ['knee','ankle'])
    u,v=mean(one+a),mean(two+a);mid=(u+v)*.5
    q[:]=[u,mid] if '_1.'in n else [mid,v]
   elif n.startswith(('DEF-Foot.','V36-Rigid-Foot.')):q[:]=[mean('ankle'+a),mean('toes'+a)]
   elif n.startswith('DEF-Toes.'):q+=mean('toes'+a)-p[0]
  if np.max(abs(q-p))>1.e-4:
   e.head=Vector(q[0]*.001);e.tail=Vector(q[1]*.001);e.align_roll(prev)
   dif[n]=np.round(q,3).tolist()
 bpy.ops.object.mode_set(mode='OBJECT');rig.select_set(False)
 # Rebase animated channels so moving a joint does not change a keyed swing.
 changes={}
 for n in dif:
  b=bs[n];w=b.bone.matrix_local.to_3x3().normalized().transposed()@basis[n]
  if np.max(abs(np.array(w)-np.eye(3)))>.000001:changes[n]=w
 action=rig.animation_data.action
 ch=next(iter(action.layers)).strips[0].channelbag(rig.animation_data.action_slot)
 for n,w in changes.items():
  for name,size in [('rotation_quaternion',4),('location',3)]:
   path=bs[n].path_from_id(name)
   curves=[ch.fcurves.find(path,index=i) for i in range(size)]
   if None in curves:continue
   if size==4:curves=curves[1:]
   assert len(set(len(c.keyframe_points)for c in curves))==1
   for row in zip(*(c.keyframe_points for c in curves)):
    for prop in ['co','handle_left','handle_right']:
     x=w@Vector([getattr(pt,prop)[1] for pt in row])
     for pt,v in zip(row,x):getattr(pt,prop)[1]=v
   for c in curves:c.update()
 rig.update_tag();activate(sc,1)
 return dif
