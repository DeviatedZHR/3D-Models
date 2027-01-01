"""Closed-chain support for a periodic two-foot stance. Uses the calibrated
V56/V59 leg model with live KS rest transforms. Evaluate on the idle reference."""
def stance64(n,tag,gesture,lean,d):
 import math
 import numpy as np
 from mathutils import Vector, Quaternion, Euler
 assert n>=24
 A=src.pose.bones
 K=ks.data.bones
 centre=K['DEF-Spine'].head_local.copy()
 def delta(k):return (A[k].matrix.to_quaternion()@A[k].bone.matrix_local.to_quaternion().inverted()).normalized()
 def local(k,q):
  b=A[k].bone.matrix_local.to_quaternion()
  return tuple((b.inverted()@q@b).normalized())
 axes=[]
 for side,suffix,sign in [('左','L',1),('右','R',-1)]:
  a,b,c=(K['DEF-'+key+'.'+suffix].head_local.copy()for key in ('Thigh_1','Knee_1','Foot'))
  ankle=c+Vector((-.005*sign,-.013*sign,0.))
  phi=math.radians(4.6*sign+.8)
  shoe=Quaternion((0.,0.,1.),phi)
  rest=[delta(side+key)for key in ('足','ひざ','足首','つま先')]
  axes.append((sign,side,a,b,c,ankle,phi,shoe,rest))
 result={k:[]for k in ['下半身','上半身','carrier']+[side+k for side in '左右' for k in ('足','ひざ','足首','つま先')]}
 for i in range(n):
  u=i/(n-1);w=2*math.pi*u
  air=math.sin(1.26*w+.34)
  g=gesture[min(n-1,i+4)]
  lift=gesture[i]
  load=lean[min(n-1,i+3)]
  # Same ankle position and toe-out as the live idle. Move the centre of
  # pressure first, then lengthen the knees during the upward extension.
  proj={'guide':-.65,'raise':.56,'bow':.22,'squat':.36}[tag]
  press=-.36+(.34+proj)*g+.17*math.sin(w-.15)+.105*math.sin(2*w+.22)
  X=.0255*press
  Y=.002-.006*g+.0017*air+.026*load
  roll=-.0187*press+.0017*air
  yaw=.005+.022*press+.003*math.sin(1.4*w+.23)
  pitch=.003*air+.009*load
  pel=Euler((pitch,roll,yaw),'XYZ').to_quaternion()
  if tag=='squat':
   pel=pel@Matrix(d['pel'][i]).to_quaternion()
   Y+=d['root'][i,1]
  for key in ('上半身','下半身'):result[key].append(local(key,pel))
  # Project the pelvis to the smooth lower envelope of the two maximum
  # reachable heights. Both knee poles stay in front of the ankle line.
  pose=Vector((X,Y,0.));caps=[];hips=[]
  for sign,side,a,b,c,goal,phi,shoe,rest in axes:
   hip=centre+pel@(a-centre)+pose;hips.append(hip)
   h=goal-hip
   span=(b-a).length+(c-b).length
   caps.append(h.z+math.sqrt(span**2-h.x**2-h.y**2))
  cap=.5*(caps[0]+caps[1]-math.hypot(caps[0]-caps[1],.00082))
  dip=.00172+.00044*air+.0055*max(0.,g-lift)+.004*load
  if tag=='raise':dip+=.0034*g*(1.-lift)-.00084*lift
  if tag=='squat':
   # The recorded drop is relative to the standing neutral, not the
   # maximum leg reach. Solve both new joint poles to the same feet.
   dip=.0018+.00029*air
   pose.z=.5*(cap+d['root'][i,2]-math.hypot(cap-d['root'][i,2],.0015))-dip
  else:pose.z=cap-dip
  result['carrier'].append(tuple(pose))
  for hip,(sign,side,a,b,c,goal,phi,shoe,rest) in zip(hips,axes):
   hip.z+=pose.z
   ray=goal-hip;dist=ray.length;line=ray.normalized()
   L=(b-a).length;M=(c-b).length;along=(dist*dist+L*L-M*M)/(2*dist)
   pole=Vector((-.043*sign+.014*press,-1.,0.))
   pole=(pole-line*pole.dot(line)).normalized()
   knee=hip+line*along+pole*math.sqrt(max(0.,L*L-along*along))
   thigh=(knee-hip).normalized();shin=(goal-knee).normalized()
   U=Quaternion(thigh,-.44*phi)@(b-a).rotation_difference(thigh)@rest[0]
   V=Quaternion(shin,-.70*phi)@(c-b).rotation_difference(shin)@rest[1]
   F=shoe@rest[2];T=shoe@rest[3]
   for part,rot in [('足',pel.inverted()@U),('ひざ',U.inverted()@V),('足首',V.inverted()@F),('つま先',F.inverted()@T)]:
    result[side+part].append(local(side+part,rot))
 result['location']=np.zeros((n,3))
 return {k:np.asarray(v)for k,v in result.items()}
