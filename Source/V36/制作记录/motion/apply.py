import bpy,math
from mathutils import Matrix,Vector,Quaternion,Euler
from math import cos,sin,radians as d
FRAMES={'A':1,'rest':25,'lateral':55,'front':85,'elbow90':109,'elbowDeep':123,'wrist':137,'fist':149,'fingerBase':161,'thumb':169,'chest':191,'headL':221,'headR':245,'up':259,'down':273,'twistL':291,'twistR':311,'bow':325,'lift':345,'squat':369,'return':385}
LABELS=['标准 A','自然垂手','水平侧举','前伸','屈肘 90°','深屈肘','手腕旋转与屈曲','握拳','单指基准','拇指单动 20°','手近胸前','向左看','向右看','抬头','低头','躯干左转','躯干右转','躬身','左腿提膝','浅蹲','回到 A']
# theta from downward, yaw toward the front, elbow flexion, bend-plane rotation, wrist roll and flex, curl
A=(42.75,-3.14,4.1,0.,0.,0.,0.)
rest=(21.,-3.,11.,4.,0.,2.,.16)
half=(48.,-4.,9.,4.,-2.,3.,.11)
wide=(91.,0.,7.,4.,-10.,3.,.03)
reach=(85.,78.,14.,78.,-20.,-3.,.06)
bent=(23.,20.,90.,16.,-18.,-6.,.13)
deep=(21.,14.,119.,18.,-14.,-7.,.15)
show=(24.,21.,94.,14.,34.,22.,.13)
fist=(24.,21.,94.,14.,17.,3.,1.)
open_hand=(24.,21.,94.,14.,9.,0.,0.)
chest=(20.,8.,121.,7.,-19.,6.,.22)
move=(25.,6.,18.,12.,-5.,1.,.18)
def basis(u,v):
 a=u.normalized();b=(v-v.dot(a)*a).normalized()
 return Matrix((a.cross(b),a,b)).transposed()
def apply(s):
 rig=s.objects['RIG_FEMEND'];B=rig.pose.bones
 assert rig.animation_data.action is None
 B0={n:(b.matrix.copy(),b.location.copy(),b.rotation_quaternion.copy())for n,b in B.items()}
 tracks={}
 def place(k,n,P=None,q=None):
  m,l0,r0=B0[n]
  M=m.to_3x3().normalized()@r0.to_matrix().transposed()
  if P is not None:tracks.setdefault((n,'location'),{})[k]=tuple(l0+M.transposed()@(P-m.translation))
  if q is not None:
   t=tracks.setdefault((n,'rotation_quaternion'),{})
   if q.dot(Quaternion(t[max(t)]) if t else r0)<0:q=-q
   t[k]=tuple(q)
 def rot(k,n,x=0,y=0,z=0):
  place(k,n,None,Euler(tuple(map(d,(x,y,z))),'XYZ').to_quaternion())
 def pose(k,arm,turn=0.,nod=0.,spin=0.,bend=0.,thumb=0.,lift=0.,squat=0.):
  shift=Vector((-.033*lift,.025*squat,-.034*squat-.0035*lift))
  trunk=Vector((0,-.004,1.116))
  yawPitch=Euler((d(bend),0,d(spin)),'XYZ').to_matrix()
  P=lambda a:trunk+shift+yawPitch@(a-trunk)
  place(k,'TORSO-Spine',B0['TORSO-Spine'][0].translation+shift)
  for n,w in [('FK-Spine',.16),('FK-RibCage',.49),('FK-Chest',.35)]:
   rot(k,n,bend*w,spin*w)
  rot(k,'FK-Neck',nod*.30,turn*.27)
  rot(k,'FK-Head',nod+bend*.63,turn+spin*.87)
  th,ph,fl,rl,roll,flex,curl=arm
  for suf,h in [('.L',1.),('.R',-1.)]:
   S,E,W,Q=[B0[n+suf][0].translation for n in ('UpperArm','Forearm','IK-Wrist','POLE-UpperArm')]
   base=B0['IK-Wrist'+suf]
   # Two-link reference, pole determined from the humeral plane.
   t,p,e,r=map(d,[th,ph,fl,rl])
   U=Vector((h*sin(t)*cos(p),-sin(t)*sin(p),-cos(t)))
   rear=Vector((h*sin(p),cos(p),0))
   drop=Vector((-h*cos(t)*cos(p),cos(t)*sin(p),-sin(t)))
   b=rear*cos(r)+drop*sin(r)
   F=U*cos(e)-b*sin(e);G=U*sin(e)+b*cos(e)
   elbow=S+U*(E-S).length
   wrist=elbow+F*(W-E).length
   pole=elbow+b*.460
   if arm==A:
    wrist=W;pole=Q;rotq=base[2]
   else:
    # Orient the palm continuously from the forearm axis, including a small natural ulnar deviation.
    R=basis(F,G)@Euler((d(-flex*.3),d(roll*h),d(h*flex)),'XYZ').to_matrix()@basis(W-E,Q-E).transposed()
    rotq=(base[2].to_matrix()@base[0].to_3x3().normalized().transposed()@yawPitch@R@base[0].to_3x3().normalized()).to_quaternion()
   offsets={rest:(0,-.002,-.014),wide:(-.005,-.002,.0265),reach:(-.019,-.050,.008),
            bent:(-.005,-.031,-.008),deep:(.0,-.035,.0),show:(.0,-.030,-.005),fist:(.0,-.030,-.005),open_hand:(.0,-.030,-.005),chest:(.0,-.039,.0),move:(0,-.006,-.012)}
   ofs=offsets.get(arm,(0.,-.031,.012) if k in [70,97] else (0.,0.,0.))
   delta=Vector((h*ofs[0],ofs[1],ofs[2]))
   wrist+=delta;pole+=delta
   place(k,'IK-Wrist'+suf,P(wrist),rotq)
   place(k,'POLE-UpperArm'+suf,P(pole))
   for j,digit in enumerate(['Index','Middle','Ring','Pinky']):
    for i,amt in enumerate(((68+j*2,52-j,51+j*2) if k==149 else (71+j*2,87-j,53+j*2)),1):
     rot(k,'FK-Finger_'+digit+str(i)+suf,curl*amt)
   if k==149:
    rot(k,'FK-Finger_Thumb1'+suf,-8,0,5*h)
    rot(k,'FK-Finger_Thumb2'+suf,30)
    rot(k,'FK-Finger_Thumb3'+suf,42)
   else:
    rot(k,'FK-Finger_Thumb1'+suf,curl*10+thumb,0,curl*h*21)
    rot(k,'FK-Finger_Thumb2'+suf,curl*19,0,curl*h*7)
    rot(k,'FK-Finger_Thumb3'+suf,curl*20)
  m,l,r=B0['IK-Foot.L']
  place(k,'IK-Foot.L',m.translation+Vector((.012,-.050,.077))*lift,r@Quaternion((1,0,0),d(lift*8)))
 pose(1,A)
 pose(25,rest)
 pose(40,half)
 pose(55,wide)
 pose(70,(85.,42.,11.,41.,-12.,3.,.06))
 pose(85,reach)
 pose(97,(55.,60.,46.,47.,-12.,-1.,.11))
 pose(109,bent)
 pose(123,deep)
 pose(137,show)
 pose(149,fist)
 pose(161,open_hand)
 pose(169,open_hand,thumb=20.)
 pose(177,open_hand)
 pose(191,chest)
 pose(201,(20.,8.,68.,8.,-12.,4.,.17))
 pose(211,rest)
 pose(221,rest,turn=28.)
 pose(233,rest)
 pose(245,rest,turn=-28.)
 pose(259,rest,nod=-13.)
 pose(273,rest,nod=17.)
 pose(281,rest)
 pose(291,move,spin=18.)
 pose(301,move)
 pose(311,move,spin=-18.)
 pose(325,move,bend=12.)
 pose(334,move)
 pose(345,move,lift=1.)
 pose(356,move)
 pose(369,(29.,14.,22.,14.,-7.,1.,.16),squat=1.,bend=6.)
 pose(378,move)
 pose(385,A)
 # Correct reach on the original IK rig before pole singularities.
 fix=[(2, (-2.4e-05, -0.0, 2.7e-05)), (4, (0.000487, 1e-06, -0.000546)), (6, (0.001448, -7e-06, -0.001709)), (8, (0.002519, -3.6e-05, -0.003187)), (10, (0.003426, -9.2e-05, -0.004718)), (12, (0.003887, -0.000167, -0.005891)), (14, (0.003746, -0.000234, -0.006291)), (16, (0.003116, -0.000265, -0.005808)), (18, (0.00221, -0.000243, -0.004554)), (20, (0.001271, -0.000173, -0.002862)), (22, (0.000505, -8.1e-05, -0.001217)), (24, (6e-05, -1.1e-05, -0.000151)), (26, (4.6e-05, -8e-06, -0.000114)), (28, (0.000562, -0.0001, -0.001323)), (30, (0.001591, -0.000251, -0.003378)), (32, (0.002985, -0.000392, -0.005525)), (34, (0.004339, -0.000447, -0.006839)), (36, (0.00469, -0.000352, -0.006194)), (38, (0.002777, -0.000136, -0.003038)), (40, (-0.002768, 7e-05, 0.002485)), (42, (-0.007764, 3.5e-05, 0.005616)), (44, (-0.008609, -0.0001, 0.004848)), (46, (-0.007607, -0.000167, 0.00317)), (48, (-0.006631, -0.000164, 0.001893)), (50, (-0.006356, -0.000115, 0.00109)), (52, (-0.006002, 0.0, 0.00047)), (54, (-0.003846, 0.000126, 4e-05)), (56, (0.001137, -9.6e-05, 3.1e-05)), (58, (0.005812, -0.000919, 0.000247)), (60, (0.008811, -0.002217, 0.000357)), (62, (0.009218, -0.003349, 0.000238)), (64, (0.006803, -0.003351, 1.7e-05)), (66, (0.002415, -0.001547, -6e-05)), (68, (-0.00221, 0.001789, 0.000114)), (70, (-0.005075, 0.005105, 0.000367)), (72, (-0.005111, 0.00635, 0.000407)), (74, (-0.003621, 0.005573, 0.000264)), (76, (-0.001951, 0.003756, 0.0001)), (78, (-0.000773, 0.001886, 1.1e-05)), (80, (-0.000189, 0.000592, -7e-06)), (82, (-0.0, 2e-06, -0.0)), (84, (1.6e-05, -8.3e-05, 2e-06)), (86, (9e-06, -4.9e-05, 0.0)), (88, (0.000258, -0.001499, -4e-05)), (90, (0.000745, -0.003939, -0.000299)), (92, (0.001344, -0.006166, -0.000849)), (94, (0.001878, -0.007443, -0.001563)), (96, (0.000744, -0.002604, -0.000756)), (98, (-0.000228, 0.000738, 0.000278)), (100, (-0.000431, 0.00135, 0.000628)), (102, (-0.000442, 0.001386, 0.000773)), (104, (-0.000386, 0.001242, 0.000807)), (106, (-0.000297, 0.000989, 0.00073)), (108, (-0.000132, 0.000451, 0.000366))]
 fix.append((55,(-.001585,.000081,-.000014)))
 # Sparse Bezier keyframes on the existing controls. No change to constraint influences or IK/FK mode.
 for (n,attr),samples in tracks.items():
  pb=B[n]
  for fr,value in samples.items():
   setattr(pb,attr,value)
   pb.keyframe_insert(data_path=attr,frame=fr,group=n)
 act=rig.animation_data.action;act.name='36 · 绑定测试 · A 站姿与基础动作'
 curves=[]
 for layer in act.layers:
  for strip in layer.strips:
   for bag in strip.channelbags:
    for fc in bag.fcurves:
     curves.append(fc)
     for k in fc.keyframe_points:
      k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
     fc.update()
 for side,h in [('.L',1),('.R',-1)]:
  name='IK-Wrist'+side
  pb=B[name];m,l0,r0=B0[name]
  M=m.to_3x3().normalized()@r0.to_matrix().transposed()
  channels=sorted([fc for fc in curves if fc.data_path==pb.path_from_id('location')],key=lambda fc:fc.array_index)
  assert len(channels)==3
  poses={t:Vector(tuple(fc.evaluate(t)for fc in channels))+M.transposed()@Vector((h*x,y,z)) for t,(x,y,z) in fix}
  for t,delta in poses.items():
   for i,fc in enumerate(channels):
    k=fc.keyframe_points.insert(t,delta[i],options={'FAST'})
    k.interpolation='BEZIER';k.handle_left_type='AUTO_CLAMPED';k.handle_right_type='AUTO_CLAMPED'
  for fc in channels:fc.update()
 s.frame_start=1;s.frame_end=385;s.render.fps=24;s.render.fps_base=1.0
 for marker in list(s.timeline_markers):s.timeline_markers.remove(marker)
 for n,desc in zip(FRAMES,LABELS):s.timeline_markers.new(str(FRAMES[n])+' · '+desc,frame=FRAMES[n])
 s.frame_set(1);bpy.context.view_layer.update()
 return dict(action=act.name,frames=FRAMES,labels=dict(zip(FRAMES,LABELS)),fps=24,controls=sorted({n for n,a in tracks}),fcurves=len(curves))

