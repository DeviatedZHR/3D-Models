def seated(d,rig,A,idle,local,delta):
 out=[];Q=Quaternion;Y=Vector((0,1,0))
 for i,weight in enumerate(d['drop']):
  dt=idle.copy()
  pel=Matrix(d['pel'][i]).to_quaternion()
  chest=Matrix(d['torso'][i]).to_quaternion()
  head=Matrix(d['head'][i]).to_quaternion()
  for n in ('上半身','下半身'):dt[n]=local(n,pel)
  for n in ('上半身1','上半身2'):dt[n]=local(n,Q().slerp(pel.inverted()@chest,.5))
  for n in ('首','頭'):dt[n]=local(n,Q().slerp(chest.inverted()@head,.5))
  for side,code,sg in [('左','L',1.),('右','R',-1.)]:
   a,b,c,_=map(Vector,rig['leg'+code])
   u=(b-a).rotation_difference(Vector(d['thigh'+code][i]))@delta(side+'足')
   l=(c-b).rotation_difference(Vector(d['shin'+code][i]))@delta(side+'ひざ')
   foot=delta(side+'足首')
   for n,v in [('足',pel.inverted()@u),('ひざ',u.inverted()@l),('足首',l.inverted()@foot),('つま先',foot.inverted()@delta(side+'つま先'))]:
    dt[side+n]=local(side+n,v)
   active=smooth(weight/.14);fold=float(d['seat_weight'][i]);bend=chest.to_euler().x
   arm=Q(Y,-sg*(.067+.024*smooth(bend/.45)-.052*fold+.078*fold*smooth((-bend-.012)/.07)))@Q(x,-d['swing'+code][i]-bend)
   fore=Q(z,-sg*(.195*active+.62*fold))@Q(x,-d['flex'+code][i]+.23*fold)
   hand=Q(Y,sg*(.06*active-.67*fold))@Q(x,.24*d['flex'+code][i])
   if 'balance' in d:
    # Squat counterbalance in thoracic space. The arm leads the hip, then returns with the captured cadence.
    reach=float(d['balance'][i])
    arm=Q(Y,-sg*(.048+.107*reach))@Q(x,-d['swing'+code][i]-bend)
    fore=Q(z,-sg*.254*reach)@Q(x,-d['flex'+code][i])
    hand=Q(Y,sg*.08*reach)@Q(x,.13*reach)
   for n,m in [('腕',arm),('ひじ',fore),('手首',hand)]:dt[side+n]=local(side+n,m)@idle[side+n]
   # Turn the palms toward the lap as the elbows come in. Twist about the
   # hand's own central ray to keep the wrist and fingertip trajectory continuous.
   handbone=side+'手首';basis=A[handbone].bone.matrix_local.to_quaternion()
   ray=basis.inverted()@(A[side+'中指１'].bone.head_local-A[handbone].bone.head_local)
   dt[handbone]=dt[handbone]@Q(ray,sg*(.31*active+.69*fold))
   for n in idle:
    if n.startswith(side)and n[-1] in '１２３':
     f=A[side+'中指１'].bone.head_local-A[side+'手首'].bone.head_local
     palm=(A[side+'人指１'].bone.head_local-A[side+'小指１'].bone.head_local).cross(f).normalized()*(-sg)
     dt[n]=local(n,Q(f.cross(palm),.215-.045*fold))@idle[n]
  out.append(dt)
 return out
def chair_cloth(data):
 sl=ks.animation_data.nla_tracks[0].strips[0]
 tier=sl.action.layers[0].strips[0].channelbag(sl.action_slot).fcurves
 pitch=np.mean(np.arctan2(-data['legs'][:,:,1],-data['legs'][:,:,2]),axis=1)
 phase=np.interp(pitch,[0,.415,.593,.827,1.194,1.384],[130,140,145,150,155,160])
 phase[pitch<.012]=171
 cloth={}
 for fc in tier:
  k=fc.data_path
  if 'Drape_' in k or 'clothes_' in k:
   if k not in cloth:cloth[k]=np.zeros((len(pitch),4 if 'rotation' in k else 3))
   cloth[k][:,fc.array_index]=[fc.evaluate(t)for t in phase]
 return cloth
