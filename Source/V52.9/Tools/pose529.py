"""V52.9 arm study. One continuous local-rotation track relative to the source A rig."""
import bpy,math
from math import radians,sin,pi
from mathutils import Matrix,Vector
def ease(t):
 x=max(0,min(1,t));return x*x*(3-2*x)
def herm(t,ys):
 if t>=len(ys)-1:return ys[-1]
 i=int(t);j=i+1;v=t-i
 a,b=ys[i],ys[j];m=(b-ys[max(i-1,0)])*.5 if i else 0;n=(ys[min(len(ys)-1,j+1)]-a)*.5 if j<len(ys)-1 else 0
 return a+(b-a)*v*v*(3-2*v)+m*v*(v-1)**2+n*v*v*(v-1)
def config(frame,side,old=False):
 sig=1 if side=='L' else -1
 if frame<=0:return (0,)*10
 f=min(72,frame-1);t=min(f,72-f)/12
 w=ease((frame-73)/11)*ease((109-frame)/9) if side=='R' else 0.
 a=herm(t,[0,.10,.50,1])
 u=herm(t,[18,-47,-84,-116 if old else -103])
 v=herm(t,[21.4,-51,-108,-180 if old else -181])
 k=herm(t,[21.4,-54,-120,-207])
 h=herm(t,[0,-10,-17,-22])
 return (h-12*w,u-80*w,v-137*w,k-(137+16*sin((frame-84)*pi/5.5))*w,herm(t,[0,0,-4,-7 if old else 4])+9*w,herm(t,[-10,-4,3,sig*14+5 if old else sig*11+5])+26*w,a,w,50*a if old else (herm(t,[0,6,10,13])+7*w),2*a if old else 0)
def apply_pose(sc,frame,old=False):
 if bpy.context.window.scene!=sc:bpy.context.window.scene=sc
 rig=next(o for o in sc.objects if o.type=='ARMATURE')
 if rig.animation_data and rig.animation_data.action and not rig.get('pose529'):rig.animation_data.action=None
 bs=rig.pose.bones
 for side,sign in [('L',1),('R',-1)]:
  h,u,v,k,ax,ex,a,w,sx,sz=config(frame,side,old)
  prev=Matrix.Identity(3)
  for name,y,x in [('Shoulder',h,0),('UpperArm_1',u,ax),('Forearm_1',v,ex),('Wrist',k,ex-(sign*7+1)*a)]:
   bone=bs['DEF-'+name+'.'+side];Q=bone.bone.matrix_local.to_3x3().normalized()
   z=Matrix.Rotation(radians(x),3,'X')@Matrix.Rotation(radians(sign*y),3,'Y')
   if name=='Wrist':z=z@Matrix.Rotation(radians(15*a+36*w),3,Vector((.412*sign,0.,-.91)))
   bone.rotation_mode='QUATERNION';bone.rotation_quaternion=(Q.transposed()@prev.transposed()@z@Q).to_quaternion()
   if name=='Shoulder':bone.location=Q.transposed()@Vector((sign*sx*.001,0,sz*.001))
   prev=z
  for key,deg in [('Index',3.5),('Middle',5.),('Ring',7.),('Pinky',10.)]:
   for j,r in enumerate([1.,1.6,.85],1):
    b=bs[f'DEF-Finger_{key}{j}.{side}'];Q=b.bone.matrix_local.to_3x3().normalized()
    b.rotation_mode='QUATERNION';b.rotation_quaternion=(Q.transposed()@Matrix.Rotation(radians(sign*r*(deg*a+1.5*w)),3,'Y')@Q).to_quaternion()
 for key,pitch,roll,yaw in [('RibCage',-1.1*a,0,0),('Chest',-1.35*a,0.,-1.15*w),('Neck',1.75*a,0,1*w),('Head',.7*a,2.4*w,2*w)]:
  b=bs['DEF-'+key];b.rotation_mode='QUATERNION';b.rotation_quaternion=(Matrix.Rotation(radians(pitch),3,'X')@Matrix.Rotation(radians(roll),3,'Z')@Matrix.Rotation(radians(yaw),3,'Y')).to_quaternion() if not old else (1,0,0,0)
 bpy.context.view_layer.update()
 return rig
