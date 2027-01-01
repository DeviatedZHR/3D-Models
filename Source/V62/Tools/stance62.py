"""Closed-chain support for a periodic two-foot stance. Uses the calibrated
V56/V59 leg model with live KS rest transforms. Evaluate on the idle reference."""
def stance62(n):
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
  t=i*384./n;u=math.tau*i/n
  def ease(l,r):
   v=min(1.,max(0.,(t-l)/(r-l)))
   return v**3*(10.+v*(6.*v-15.))
  # Foot pressure moves ahead of the shoulder. A quiet recovery extends
  # through the loop boundary. The slow oscillations have whole periods.
  greet=ease(27,92)-ease(152,232)
  notice=ease(23,43)-ease(44,74)
  settle=ease(193,251)-ease(277,355)
  nod=ease(233,262)-ease(268,301)
  press=-.47+1.21*greet+.12*notice+.14*settle+.16*math.sin(2*u-.14)+.11*math.sin(3*u+.41)+.046*math.sin(5*u+.7)
  X=.0255*press
  Y=.0015-.0062*notice-.0061*greet-.0091*nod+.0021*math.sin(3*u+1.1)+.0014*math.sin(4*u+.7)
  roll=-.0187*press+.0021*math.sin(2*u+1.3)
  yaw=.005+.022*press-.01*settle+.0025*math.sin(3*u+.51)
  pitch=.004*math.sin(3*u+.72)+.008*nod
  pel=Euler((pitch,roll,yaw),'XYZ').to_quaternion()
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
  pose.z=cap-(.00123+.00048*(1.+math.sin(3*u+.24))+.00185*nod+.00068*notice+.00066*settle)
  result['carrier'].append(tuple(pose))
  for hip,(sign,side,a,b,c,goal,phi,shoe,rest) in zip(hips,axes):
   hip.z+=pose.z
   ray=goal-hip;d=ray.length;line=ray.normalized()
   L=(b-a).length;M=(c-b).length;along=(d*d+L*L-M*M)/(2*d)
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
