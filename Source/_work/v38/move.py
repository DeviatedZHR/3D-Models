import bpy,math
from math import sin,cos,pi,radians as d
from mathutils import Vector,Matrix,Quaternion,Euler
def init(s):
 r=s.objects['RIG_FEMEND'];ctrl=s.objects['37 · 表情与视线']
 for obj,title in [(r,'38 · 身体 · 支撑与落座'),(ctrl,'38 · 神态 · 呼吸与注视')]:
  old=obj.animation_data.action;old.use_fake_user=True
  obj.animation_data.action=old.copy();obj.animation_data.action.name=title
 s.frame_set(1)
def tracks(o):
 return [c for l in o.animation_data.action.layers for strip in l.strips for bg in strip.channelbags for c in bg.fcurves]
def apply(s):
 r=s.objects['RIG_FEMEND'];B=r.pose.bones;C=s.objects['37 · 表情与视线']
 s.frame_set(1)
 ns={(f.data_path.split('"')[1],f.data_path.split('.')[-1])for f in tracks(r)if f.data_path.startswith('pose.bones') and f.data_path.endswith(('location','rotation_quaternion'))}
 for side in '.L','.R':
  for k in ['IK-Foot','POLE-Thigh']:ns.add((k+side,'location'))
  ns.add(('IK-Foot'+side,'rotation_quaternion'))
 ns=sorted(ns);basis={n:B[n].rotation_quaternion.to_matrix()@B[n].matrix.to_3x3().normalized().transposed()for n,_ in ns}
 origin={n:B[n].head.copy()for n,_ in ns}
 frames={}
 for f in [1,25,40,55,70,85,97,109,137,149,161,201,211,325,334,369]:
  s.frame_set(f);frames[f]={q:getattr(B[q[0]],q[1]).copy()for q in ns}
  if f==25:
   rest={n:B[n].head.copy()for n in B.keys()}
 s.frame_set(1);prev={};labels={701:'标准 A',716:'斜举',727:'双臂前伸',740:'屈肘',749:'转腕',757:'握拳',765:'张开',776:'迈步',818:'挥手',851:'鞠躬',876:'回步',918:'屈膝',941:'坐稳',954:'起身',980:'回到 A'}
 def key(t,pose):
  for n,a in ns:
   q=pose[n,a].copy()
   if a=='rotation_quaternion' and n in prev and q.dot(prev[n])<0:q=-q
   if a=='rotation_quaternion':prev[n]=q
   setattr(B[n],a,q);B[n].keyframe_insert(data_path=a,frame=t,group=n)
 for t,f in [(701,1),(710,55),(718,70),(727,85),(731,85),(736,97),(742,109),(749,137),(757,149),(765,161),(771,201),(776,25)]:key(t,frames[f])
 def rot(rx=0,ry=0,rz=0):
  return Euler((d(rx),d(ry),d(rz)),'XYZ').to_quaternion()
 def scene(t,x=0,y=0,z=0,feet=((0,0,0),(0,0,0)),yaw=0,bow=0,lean=0,swing=0,wave=0,wrist=0,sit=0,nod=0,look=0):
  Q=frames[25].copy()
  def move(n,D): Q[n,'location']=Q[n,'location']+basis[n]@Vector(D)
  def turn(n,rx=0,ry=0,rz=0): Q[n,'rotation_quaternion']=rot(rx,ry,rz)
  shift=Vector((x,y,z))
  move('TORSO-Spine',shift)
  for nm,w in [('FK-Spine',.22),('FK-RibCage',.43),('FK-Chest',.35)]:turn(nm,bow*w,yaw*w,lean*w)
  for nm,w in [('FK-Neck',.31),('FK-Head',.69)]:turn(nm,(nod+bow*.57)*w,(look+yaw*.65)*w,lean*.35*w)
  pivot=Vector((0,-.006,1.084));R=rot(bow,-lean,yaw).to_matrix()
  for i,h in enumerate((1,-1)):
   side=['.L','.R'][i]
   fy,fz,tilt=feet[i];F='IK-Foot'+side
   move(F,(0,fy,fz));move('POLE-Thigh'+side,(.33*x+h*.011*sit,fy*.77+.06*sit,.24*z))
   Q[F,'rotation_quaternion']=Q[F,'rotation_quaternion']@rot(tilt)
   act=wave if h==1 else 0.
   n='IK-Wrist'+side;pole='POLE-UpperArm'+side
   # Wrist moves in world space, spine is independent. Counter-swing follows foot contact.
   rotarm=rot((swing*h)*.93).to_matrix()
   shoulder=Vector((.15*h,.006,1.32))
   for a in [n,pole]:
    org=rest[a];relative=org.copy()
    if a==n:
     relative=shoulder+rotarm@(relative-shoulder)
     relative.x-=h*(.017*min(1.,abs(swing)/9)+.034*sit)
     relative.z+=.123*sit;relative.y-=.238*sit
    else:
     relative+=Vector((h*.044,0,-.025))*sit
    target=pivot+R@(relative-pivot)
    if a==pole and 852<=t<=876:target.x-=.100*h*min(1.,max(0.,bow/21.))
    target.y+=.002*bow if a==n else 0
    if h<0 and a==pole:
     if 804<=t<=818:target.x+=.083*math.sin(pi*(t-804)/14)
     if 876<=t<=890:target.x+=.083*math.sin(pi*(t-876)/14)
    if sit:
     g=min(1.,max(0.,(sit-.12)/.88));g=g*g*(3.-2.*g)
     goal=Vector((.151*h,-.264,1.106)) if a==n else Vector((.468*h,.211,.902))
     target.z+=.078*math.sin(pi*g)
     target=target.lerp(goal,g)
    if act:
     goal=Vector((.344+.002*wrist,-.253,1.441+.00053*wrist)) if a==n else Vector((.580,.17,.851))
     target=target.lerp(goal,act)
    move(a,target+shift-org)
   rotq=Q[n,'rotation_quaternion'];qmat=basis[n]
   qa=(qmat@R@rotarm@rot(-42*sit,0,0).to_matrix()@qmat.transposed()).to_quaternion()@rotq
   if sit:
    Y=Vector((-.31*h,-1,-.34)).normalized();X=Vector((0,0,h));Z=X.cross(Y).normalized();X=Y.cross(Z)
    qa=qa.slerp((qmat@Matrix((X,Y,Z)).transposed()).to_quaternion(),g)
   if act:
    # wrist local Y points toward middle finger
    Y=Vector((sin(d(wrist)),-.36,cos(d(wrist)))).normalized()
    X=Vector((0,h,0));Z=X.cross(Y).normalized();X=Y.cross(Z)
    palm=Matrix((X,Y,Z)).transposed()
    qb=(qmat@palm).to_quaternion();qa=qa.slerp(qb,act)
    for digit in ['Index','Middle','Ring','Pinky','Thumb']:
     for j in range(1,4):
      a=('FK-Finger_'+digit+str(j)+side,'rotation_quaternion')
      Q[a]=Q[a].slerp(rot(3,0,float({'Index':5,'Middle':1,'Ring':-3,'Pinky':-6,'Thumb':7}[digit])if j==1 else 0),act)
   Q[n,'rotation_quaternion']=qa
  key(t,Q)
 def walk(t0,direction):
  start=0 if direction==1 else -.49
  up=[0,0];ys=[0,0]
  for step in range(3):
   side=step%2;sign=(1 if side==0 else -1)
   fore=[-.245,-.49,-.49][step]
   for j in range(0 if step==0 else 1,8):
    u=j/7;ease=u*u*(3-2*u);amp=sin(pi*u)
    fy=ys.copy();fy[side]+=ease*(fore-fy[side])
    feet=[(start+direction*a,0,0)for a in fy]
    feet[side]=(feet[side][0],.061*amp**1.6,direction*(-3.6*math.sin(2*pi*u))*amp)
    y=start+direction*(sum(fy)*.5+.010*sin(2*pi*u))
    stride=(fy[1]-fy[0])/.245*direction
    scene(t0+14*step+2*j,x=-.039*sign*amp**1.5,y=y,z=-.014*abs(stride)-.009*amp,feet=feet,yaw=-3.6*stride,bow=2.4*amp+abs(stride),lean=-1.7*sign*amp,swing=12*stride,nod=-1.5*amp)
   ys[side]=fore
 walk(776,1)
 feet=((- .49,0,0),(-.49,0,0))
 for t,w,u,n in [(822,.27,-4,0),(827,.84,-8,-2),(830,1,-14,-3),(835,1,19,-2),(840,1,-13,-2),(845,.88,14,-1),(849,.28,2,1),(852,0,0,0)]:
  scene(t,x=-.016*w,y=-.49,z=-.004*w,feet=feet,wave=w,wrist=u,nod=n,look=4*w,lean=-2*w)
 for t,bow in [(858,10),(863,21),(867,21),(872,6),(876,0)]:
  scene(t,y=-.49+.0021*bow,z=-.00045*bow,bow=bow,feet=feet,nod=bow*.17)
 walk(876,-1)
 for t,u,bend in [(921,.045,6),(924,.18,13),(927,.40,19),(930,.65,20),(933,.84,16),(937,.98,9),(941,1,3),(950,1,3),(954,.98,10),(958,.78,20),(961,.49,21),(964,.24,16),(968,.055,7),(971,0,0)]:
  scene(t,y=.34*u**1.33,z=-.336*u,bow=bend,sit=u,nod=-bend*.40)
 key(980,frames[1]);s.frame_start=701;s.frame_end=980
 for f,label in labels.items():s.timeline_markers.new('38 / '+label,frame=f)
 for n,arr in {'blink':[(713,0),(716,1),(720,0),(753,0),(756,1),(760,0),(801,0),(805,1),(809,0),(851,0),(855,1),(860,0),(879,0),(883,1),(888,0),(925,0),(929,1),(933,0),(958,0),(961,1),(965,0)],'smile':[(810,0),(827,1),(844,1),(862,.35),(876,0),(934,0),(943,.8),(955,0)],'gazeX':[(800,0),(821,-.47),(833,.16),(841,-.2),(851,0)],'gazeY':[(720,0),(732,-.44),(765,-.17),(777,0),(845,0),(862,-.5),(875,0),(914,0),(929,-.5),(940,0),(953,0),(960,-.35),(972,0)]}.items():
  for t,a in [(701,0)]+arr+[(980,0)]:C[n]=float(a);C.keyframe_insert(data_path='["'+n+'"]',frame=t)
 s.frame_set(1);return labels
