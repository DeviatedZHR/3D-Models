"""S0 HOLD to PMX. Use the existing transfer on the dressed skeleton. Sample M1 as an independent greeting layer."""
def animate555():
 s.frame_set(354);update()
 Q=Quaternion;Y=Vector((0,1,0));A=src.pose.bones
 D=dict(np.load(base/'Tools/walk.npz'));RIG=dict(np.load(base/'Tools/rig.npz'))
 assert len(D['root'])==nt
 def rot(n):return A[n].bone.matrix_local.to_quaternion()
 def local(n,q):return (rot(n).inverted()@q@rot(n)).normalized()
 def idle_d(n):return (A[n].matrix.to_quaternion()@rot(n).inverted()).normalized()
 def old(owner):
  old=owner.animation_data.nla_tracks[-1].strips[0]
  assert old.frame_start==180
  return {(fc.data_path,fc.array_index):fc for fc in old.action.layers[0].strips[0].channelbag(old.action_slot).fcurves}
 prev=old(src)
 def oldquat(n,t):
  path=A[n].path_from_id('rotation_quaternion')
  if (path,0) not in prev:return idle[n].copy()
  def at(q):return Q([prev[path,k].evaluate(q) for k in range(4)]).normalized()
  result=at(t)
  if n.startswith('右') and n[1:] in ('手首','手捩','腕','ひじ'):
   result=result.slerp(at(max(0,t-1.)).slerp(at(t+1.),.5),.52)
  return result
 fingers=[side+k+j for side in '左右' for k in ('人指','中指','薬指','小指') for j in '１２３']
 names=['下半身','上半身','上半身1','上半身2','首','頭']+[side+n for side in '左右' for n in ('足','ひざ','足首','つま先','肩','腕','腕捩','ひじ','手捩','手首')]+fingers
 idle={n:A[n].rotation_quaternion.copy() for n in names}
 channels={n:[] for n in names}
 travel=D['root'].copy()
 carrier=bpy.data.objects.new('N1 · 步行位移',None);carrier.empty_display_type='CIRCLE';carrier.empty_display_size=.18
 for o in list(s.objects):
  if not o.parent and o.type in {'MESH','ARMATURE','LIGHT','EMPTY'}:
   assert len(o.users_scene)==1
   o.parent=carrier;o.matrix_parent_inverse=Matrix.Identity(4)
 s.collection.objects.link(carrier)
 strip_action(carrier,'N1 · 行进路径 / HOLD',{'location':travel})
 def time(i):
  # Ease the returning wrist through the neutral position.
  t=max(0.,i-76)
  return min(86.,t-10*smooth((t-54)/40))
 def nod(i):return .054*band(66,76,77,87,i)+.041*band(141,152,154,167,i)
 for i in range(nt):
  dt=idle.copy();att=D['arm_envelope'][i]
  pel=Matrix(D['pel'][i]).to_quaternion()
  dt['下半身']=local('下半身',pel)
  dt['上半身']=local('上半身',pel)
  incline=.035*att-.68*D['torso'][i,1]
  chest=Q(z,.73*D['chest'][i,1])@Q(x,incline)@Q(Y,.8*D['torso'][i,0])
  dt['上半身1']=local('上半身1',pel.inverted().slerp(chest.inverted(),.53)@chest)
  dt['上半身2']=local('上半身2',pel.inverted().slerp(chest.inverted(),.47)@chest)
  head=Q(z,.045*band(12,32,55,72,i))@Q(x,.018*att-.35*D['neck'][i,1])@Q(Y,-.04*band(36,56,63,77,i))
  for n,amount in [('首',.5),('頭',.5)]:
   dt[n]=local(n,Q().slerp(chest.inverted()@head,amount))
  for side,code,sg in [('右','R',-1),('左','L',1)]:
   a,b,c,d=map(Vector,RIG['leg'+code]);t0=(b-a).normalized();k0=(c-b).normalized()
   dir1=Vector(D['thigh'+code][i]);dir2=Vector(D['shin'+code][i])
   twist=.34*D['hips'][i,1]+sg*.035*att
   upper=Q(dir1,twist)@t0.rotation_difference(dir1)@idle_d(side+'足')
   lower=Q(dir2,twist)@k0.rotation_difference(dir2)@idle_d(side+'ひざ')
   shoe=Matrix(D['foot'+code][i]).to_quaternion()
   foot=shoe@idle_d(side+'足首');toe=shoe@idle_d(side+'つま先')
   for n,v in [('足',pel.inverted()@upper),('ひざ',upper.inverted()@lower),('足首',lower.inverted()@foot),('つま先',foot.inverted()@toe)]:
    dt[side+n]=local(side+n,v)
   # Keep the captured shoulder counter-rotation and the lag of the relaxed hand.
   angle=D[code+'upper'][i];elbow=D[code+'lower'][i]-angle
   swing=.68*(angle+.10)*att
   flex=.51*(elbow-.31)*att
   abduction=(.017+min(.021,abs(swing)*.14)-sg*.051*D[code+'upperx'][i])*att
   for n,m in [('肩',Q(Y,-sg*.69*D[code+'clav'][i]*att)),('腕',Q(Y,-sg*abduction)@Q(x,-swing)),('ひじ',Q(x,-flex)),('手首',Q(x,flex*.27)@Q(Y,.037*sg*att))]:
    dt[side+n]=local(side+n,m)@idle[side+n]
   for n in fingers:
    if n[0]!=side:continue
    bend=.189+.039*'人中薬小'.index(n[1])
    v=lambda name:A[side+name].bone.head_local
    f=v('中指１')-v('手首');palm=(v('人指１')-v('小指１')).cross(f).normalized()*(-sg)
    dt[n]=local(n,Q(f.cross(palm),bend*att*(.56 if n[-1]=='３' else 1.)))@idle[n]
  # Let the look land before the wrist lifts. Carry walking momentum through the recovery.
  w=smooth((i-74)/12)
  for n in names:
   if n not in ('上半身','下半身') and n[-1] not in ('足','ざ','先') and n[1:]!='足首':
    dt[n]=dt[n].slerp(oldquat(n,time(i)),w)
   if n in ('首','頭'):dt[n]=local(n,Q(x,.5*nod(i)))@dt[n]
   channels[n].append(tuple(dt[n].normalized()))
 body=strip_action(src,'N1 · 走近与问候 / HOLD × M1',{A[n].path_from_id('rotation_quaternion'):q for n,q in channels.items()})
 body['credit']='HOLD / RAI Institute & Boston Dynamics, CC BY 4.0. © 2022 Bandai Namco Research Inc., CC BY-NC 4.0.'
 for k in ('0010','0012','0422','0423'):
  keys=obj(k).data.shape_keys;ex=old(keys);curves={}
  for (p,col),fc in ex.items():
   vals=[]
   for i in range(nt):
    blink=band(22,24,25,29,i)+band(63,65,65.8,70,i)
    see=band(4,15,63,80,i)
    v={'Blink':blink,'LidArc':1-abs(2*blink-1),'HappyLid':blink*.25,'LookRight':.12*see*(1-blink),'LookDown':.075*see*(1-blink),'Smile':.102*see+.124*band(64,74,79,92,i),'Joy':.06*see}.get(p.split('"')[1],0.)
    t=smooth((i-75)/8)
    vals.append([(1-t)*v+t*fc.evaluate(time(i))*smooth((nt-1-i)/12)])
   curves[p]=vals
  strip_action(keys,'N1 · 目光与微笑 / '+k,curves)
 # Give the upper and lower waist feathers separate damped responses to torso acceleration.
 swing={}
 vel=np.gradient(travel,axis=0)*24.;acc=np.gradient(vel,axis=0)*24.
 for level,omega in [('U',13.8),('D',10.8)]:
  for code,sg in [('L',1),('R',-1)]:
   p=ks.pose.bones['V36-Wing-'+level+'.'+code]
   axis=p.bone.matrix_local.to_quaternion()
   angle=np.zeros(2);v=np.zeros(2);qs=[]
   for j in range(nt):
    target=np.array([-.102*vel[j,1]-.006*acc[j,1]-.012*acc[j,2]+sg*.18*D['hips'][j,1],.012*acc[j,0]-.011*sg*vel[j,1]])
    target=np.clip(target,[-.046,-.052],[.157,.052])
    for _ in range(5):
     v+=(omega**2*(target-angle)-1.25*omega*v)/120
     angle+=v/120
    gain=band(0,7,90,105,j)
    q=Q(x,angle[0]*gain)@Q(Y,angle[1]*gain)
    qs.append(tuple((axis.inverted()@q@axis).normalized()))
   swing[p.path_from_id('rotation_quaternion')]=qs
 strip_action(ks,'N1 · 腰后光羽惯性',swing)
 s.frame_end=last;s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=last
 s.frame_set(first);update()
 return carrier
