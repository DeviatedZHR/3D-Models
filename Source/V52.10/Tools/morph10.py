"""V52.10 • continuous rest-space displacements (units mm). No connectivity edits."""
import numpy as np
from mathutils import Vector
from math import copysign
def S(x):
 q=np.clip(x,0.,1.);return q*q*(3.-2.*q)
def coords(verts):
 x=np.empty((len(verts),3),'f');verts.foreach_get('co',x.ravel())
 return x.astype(float)*1000
def update(layer,q):
 layer.foreach_set('co',np.ascontiguousarray(q*.001,dtype='f').ravel())
def relax(m,x):
 # Keep light rolling curvature along the clavicles, deltoids and knees, retaining armpit and jaw.
 a,y,z=x.T;u=abs(a)
 w=S((u-60)/33)*S((186-u)/44)*S((z-1297)/30)*S((1381-z)/34)*S((52-y)/38)
 w+=.42*S((z-472)/55)*S((662-z)/65)*S((154-u)/26)
 w+=.52*S((u-209)/42)*S((335-u)/36)*S((z-1000)/67)
 e=np.empty((len(m.edges),2),dtype='i');m.edges.foreach_get('vertices',e.ravel())
 p,q=np.concatenate([e,e[:,::-1]]).T;deg=np.maximum(1,np.bincount(p,minlength=len(x)))[:,None]
 b=x.copy()
 for gain in [.48,-.32,.5,-.30,.48]:
  nb=np.column_stack([np.bincount(p,weights=xx[q],minlength=len(x))for xx in b.T])/deg
  d=nb-b; b+=gain*w[:,None]*d
 d=b-x
 return d*np.minimum(1.,1.05/np.maximum(np.linalg.norm(d,axis=1),1e-10))[:,None]
def path(joints,t):
 shoulder,elbow,wrist=joints;u=elbow-shoulder;v=wrist-elbow
 da=(205.809-np.linalg.norm(u))*(.24+.76*t)
 db=(244.932-np.linalg.norm(v))*t-da*(1-t)*.24/(.24+.76*t)
 dx=np.array([((217.434+214.095)/4.-abs(shoulder[0]))*t,0,0])
 dy=dx+da*u/np.linalg.norm(u);dz=dy+db*v/np.linalg.norm(v)
 return dx,dy,dz
def deform(sc,rig,d,k):
 import bpy
 t=[0.,0.,.5,1.][k]
 B=rig.data.bones
 def head(n):return np.array(B['DEF-'+n+'.L'].head_local)*1000
 g,h,i=map(head,('UpperArm_1','Forearm_1','Wrist'))
 a,b,c=path((g,h,i),t)
 def arm(p):
  x,y,z=p.T;u=abs(x);q=np.column_stack([u,y,z])
  dist=(q-g)@(i-g)/np.linalg.norm(i-g);j=np.dot(h-g,i-g)/np.linalg.norm(i-g)
  # Shoulder, elbow and wrist correspondence. Blend along each bone smoothly through joint sections.
  f1=np.clip((dist-102)/(j-102),0.,1.)*S((dist-102)/49)
  f2=np.clip((dist-j)/(np.linalg.norm(i-g)-j),0.,1.)
  out=a+f1[:,None]*(b-a)+f2[:,None]*(c-b)
  out-=t*.1384*(q-i)*S((dist-np.linalg.norm(i-g)+13)/44)[:,None]
  out[:,0]*=np.sign(x)
  return out
 def lower(p):
  x,y,z=p.T;u=abs(x)
  dz=np.interp(z,[0,26,148.37,553.86,895.02,963,1168,1850],[0,0,7.929,5.15,57.507,67.94,0,0])
  dx=2.96*np.sign(x)*S((z-554)/340)*S((1160-z)/242)*S(u/65)*S((310-u)/86)
  dy=-15.7*S((140-z)/110)*S((15-y)/146)
  return t*np.column_stack([dx,dy,dz])
 def field(p,which):
  x,y,z=p.T;u=abs(x)
  if which in ['Metal','Seat','Pin','0948','0949','0950']or np.min(z)>1410:return np.zeros_like(p)
  if which in ('0935','0936','0938','0939','0941','0942','0954','0955','0956','0000','0845','0846','0847')or which=='arm':
   w=S((u-65)/61)
  elif which=='0972' or which=='0943'or which=='0974'or which=='0937'or which=='0940'or which=='0958':
   w=S((u-58)/72)*S((u+.56*(z-1280)-80)/58)*S((z-817)/62)*S((1425-z)/50)
  else:w=np.zeros_like(x)
  if which in ["0937","0938","0939","0972","0954","0958","0943","0974","0940"]:
   w=np.where((z>1210)&(z<1395),S((u-65)/50)*S((1395-z)/24)*S((u+.56*(z-1280)-80)/58),w)
  out=lower(p)*(1-w[:,None])+arm(p)*w[:,None]
  return out
 info={}
 for n,o in d.items():
  m=o.data;q=coords(m.vertices);delta=field(q,n)
  if n=='0972':delta+=relax(m,q)
  if abs(delta).max()<1.e-6:continue
  if m.shape_keys:
   for block in m.shape_keys.key_blocks:
    v=coords(block.data)
    if block==m.shape_keys.reference_key or np.max(abs(v-q))<.0001:update(block.data,v+delta)
    else:update(block.data,v+delta+(field(v,n)-field(q,n)))
   m.shape_keys.update_tag()
  update(m.vertices,q+delta);m.update()
  info[n]=round(float(np.linalg.norm(delta,axis=1).max()),4)
 # Set actual joint positions without changing parents, bone identifiers, constraints or weight groups.
 bpy.context.view_layer.objects.active=rig
 rig.hide_set(False);rig.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 for e in rig.data.edit_bones:
  n=e.name;p=np.array([e.head,e.tail],float)*1000
  sg=-1 if n.endswith('.R')else 1;sgn=np.array([sg,1.,1.])
  if n=='Root' or n.startswith(('Hair','Silk','V36-Scarf','V36-Ribbon')):continue
  if 'Shoulder.'in n:out=p+np.array([np.zeros(3),a*sgn])
  elif 'UpperArm_1.'in n:out=p+np.array([a,(a+b)*.5])*sgn
  elif 'UpperArm_2.'in n:out=p+np.array([(a+b)*.5,b])*sgn
  elif 'Forearm_1.'in n:out=p+np.array([b,(b+c)*.5])*sgn
  elif 'Forearm_2.'in n:out=p+np.array([(b+c)*.5,c])*sgn
  elif 'Wrist.' in n or 'Finger_'in n or 'Thumb'in n:out=p+c*sgn-.1384*t*(p-i*sgn)
  elif n.startswith('Sleeve'):out=p+arm(p)
  elif n in ['DEF-Head','DEF-Neck']:
   out=p.copy()
  elif 'Thigh_'in n or 'Knee_'in n or 'Foot.'in n or 'Toes.'in n:
   x1=np.interp(p[:,2],[0,148.37,553.86,895.02],[0,0,0,2.96])
   h1=np.interp(p[:,2],[0,148.37,553.86,895.02],[0,7.93,5.15,57.507])
   out=p+t*np.column_stack([sg*x1,-26.6*S((148.37-p[:,2])/148.37),h1])
  else:out=p+lower(p)
  if np.max(abs(p-out))>1.e-6:
   prev=e.z_axis.copy()
   e.head=Vector(out[0]*.001);e.tail=Vector(out[1]*.001)
   e.align_roll(prev)
 bpy.ops.object.mode_set(mode='OBJECT')
 rig.select_set(False)
 return dict(factor=t,displacement=info)
