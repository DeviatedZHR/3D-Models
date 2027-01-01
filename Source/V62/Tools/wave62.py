"""A small greeting derived from the right arm of the Bandai two-hand wave.
No clothing channels are manipulated. Input is the immutable original neutral pose.
"""
def wave62(n):
 import math, numpy as np
 from mathutils import Quaternion as Q,Vector,Euler
 from math import sin,pi,radians as rad
 capture=dict(np.load(base/'Tools/wave62.npz'))
 length=len(capture['右腕'])
 A=src.pose.bones
 labels=['肩','腕','腕捩','ひじ','手捩','手首']+[stem+'指'+j for stem in '人中薬小'for j in '１２３']+['親指'+j for j in '０１２']
 keys=[side+k for side in '左右'for k in labels]
 B={k:A[k].bone.matrix_local.to_quaternion() for k in keys}
 rest={k:A[k].rotation_quaternion.copy() for k in keys}
 xyz=lambda k:A[k].bone.head_local.copy()
 def local(k,q):return B[k].inverted()@q@B[k]
 def net(k):return B[k]@p[k]@B[k].inverted()
 def cue(f,a,b,c,d):
  def rise(t):
   u=min(1.,max(0.,t));return u*u*u*(10.+u*(6.*u-15.))
  return rise((f-a)/(b-a))-rise((f-c)/(d-c))
 Z=Vector((0.,0.,1.));Y=Vector((0.,1.,0.));out={k:[]for k in keys}
 for i in range(n):
  p=rest.copy();u=i*384./n;t=2*pi*i/n
  wake=cue(u,31,55,62,99);wave=cue(u,80,94,208,226);raise_arm=cue(u,88,108,188,214)
  air=sin(4*t+.19*sin(2*t)+.23)+.16*sin(7*t-.62)
  sway=.59*sin(2*t-.83)+.41*sin(3*t+.11)
  idx=int(np.clip(round(u-80.),0,length-1))
  for side,sign in [('左',1),('右',-1)]:
   live=wave if sign<0 else 0.
   for name in labels[:6]:
    k=side+name
    if live:p[k]=p[k].slerp(Q(capture[k][idx]),live)
   wave_lift=raise_arm if sign<0 else 0.
   # Hang the arm with a slight elbow angle. The fingertip arc follows the wrist.
   relax=1.-.95*live
   for k,v in [('肩',(.34*air,-sign*(.27*air+.28*sway+.38*wake),.17*sway)),
               ('腕',(.81*air+ .46*sway-2.25-.74*sign,-sign*(2.12+.32*sign+.35*sway+.41*air),sign*(-2.25+.42*sway))),
               ('ひじ',(-9.5-1.54*sign-1.12*air-.89*sway-1.8*wake-.99*raise_arm,0.,0.)),
               ('手首',(1.4*air+2.3,1.33*sway+sign*6.7,sign*(.94*air+1.15)))]:
    key=side+k
    p[key]=local(key,Euler(tuple(rad(a*relax)for a in v),'XYZ').to_quaternion())@p[key]
   if wave_lift>0:
    # Move the upper-arm arc down; let the forearm absorb part of this rotation,
    # retaining the captured oscillation and a palm which faces the observer.
    sh=net('右肩');a=net('右腕');f=net('右ひじ')
    down=Q(Z,rad(7.0*wave_lift))@Q(Y,rad(-22.5*wave_lift))
    residual=Q(Y,rad(-3.5*wave_lift))
    p['右腕']=local('右腕',sh.inverted()@down@sh@a)
    p['右ひじ']=local('右ひじ',(down@sh@a).inverted()@residual@sh@a@f)
   # Avoid concentrated rotation at the secondary forearm under the cuff.
   elbow,roll,wrist=(side+k for k in ('ひじ','手捩','手首'))
   rotation=net(roll)
   if rotation.w<0:rotation.negate()
   angle=rotation.angle;lim=rad(6.4)
   if angle>1.e-6:
    kept=Q().slerp(rotation,lim*math.tanh(angle/lim)/angle)
    residual=kept.inverted()@rotation
    fore=Q().slerp(residual,.47)
    p[elbow]=local(elbow,net(elbow)@fore)
    p[roll]=local(roll,kept)
    p[wrist]=local(wrist,fore.inverted()@residual@net(wrist))
   ray=(xyz(side+'中指１')-xyz(side+'手首')).normalized()
   palm=(xyz(side+'人指１')-xyz(side+'小指１')).cross(ray).normalized()*(-sign)
   for j,stem in enumerate('人中薬小'):
    extend=cue(u-j*1.4,88,107,188,211) if sign<0 else .0
    for k,joint in enumerate('１２３'):
     key=side+stem+'指'+joint
     curl=(.20+.038*j)*(.58 if k==2 else .84 if k==0 else 1.)*(1.-.76*extend)
     curl+=.019*sin(5*t+.48*j+.17*k+sign)+.012*air
     spread=(.107,.027,-.052,-.124)[j]*(.14+.86*extend)*sign if k==0 else 0.
     p[key]=local(key,Q(palm,spread)@Q(ray.cross(palm),curl))@p[key]
   thumb=(xyz(side+'親指２')-xyz(side+'親指０')).normalized()
   for k,joint in enumerate('０１２'):
    key=side+'親指'+joint
    # Abduction precedes the other fingers; no motion along the finger itself.
    q=Q(palm,sign*(-.065+.14*wave_lift)) if k==0 else Q(thumb.cross(palm),(.116+.02*air)*(1.-.52*wave_lift))
    p[key]=local(key,q)@p[key]
  for k in keys:out[k].append(tuple(p[k].normalized()))
 for k in keys:
  q=np.array(out[k]);q[1:]*=np.cumprod(np.where(np.sum(q[1:]*q[:-1],axis=1)<0,-1,1))[:,None];out[k]=q
 return out
