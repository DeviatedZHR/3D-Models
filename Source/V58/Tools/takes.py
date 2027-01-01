"""Retarget new clips. This is the only module dealing with the order and names of clips."""
def perform(kinds,overlays=None):
 overlays=overlays or {}
 sample(354)
 A=src.pose.bones; Q=Quaternion; y=Vector((0,1,0))
 rig=np.load(base/'Tools'/'rig.npz')
 fingers=[side+k+j for side in '左右' for k in ('人指','中指','薬指','小指') for j in '１２３']
 names=['下半身','上半身','上半身1','上半身2','首','頭']+[side+n for side in '左右' for n in ('足','ひざ','足首','つま先','肩','腕','腕捩','ひじ','手捩','手首')]+fingers
 idle={n:A[n].rotation_quaternion.copy()for n in names}
 def rot(n):return A[n].bone.matrix_local.to_quaternion()
 def local(n,q):return (rot(n).inverted()@q@rot(n)).normalized()
 def delta(n):return (A[n].matrix.to_quaternion()@rot(n).inverted()).normalized()
 def gait(d,i):
  dt=idle.copy();pel=Matrix(d['pel'][i]).to_quaternion()
  torso=d['torso'][i];head=Matrix(d['head'][i]).to_quaternion()
  # At large lateral lean the belt compresses the waist. Limit only the excess roll in the
  # animated torso's own frame, leaving the head, pelvis and ground contacts independent.
  def ease_limit(a,start,width):
   if abs(a)<=start:return a
   return math.copysign(start+width*math.tanh((abs(a)-start)/width),a)
  slope=math.atan2(torso[2,0],torso[2,2])
  chest=Matrix(torso).to_quaternion()@Q(y,slope-ease_limit(slope,.071,.011))
  # Limit shoulder counter-rotation beyond the free twist of the fitted bodice.
  turn=math.atan2(torso[1,0],torso[0,0])
  if abs(turn)>.098:chest=Q(z,ease_limit(turn,.098,.002)-turn)@chest
  for n in ('上半身','下半身'):dt[n]=local(n,pel)
  for n in ['上半身1','上半身2']:dt[n]=local(n,Q().slerp(pel.inverted()@chest,.5))
  for n in ['首','頭']:dt[n]=local(n,Q().slerp(chest.inverted()@head,.5))
  for side,code,sg in [('右','R',-1),('左','L',1)]:
   a,b,c,_=map(Vector,rig['leg'+code])
   leg=Vector(d['thigh'+code][i]);shin=Vector(d['shin'+code][i])
   shoe=Matrix(d['foot'+code][i]).to_quaternion();h=shoe.to_euler().z
   u=Q(leg,-.44*h)@(b-a).rotation_difference(leg)@delta(side+'足')
   k=Q(shin,-.70*h)@(c-b).rotation_difference(shin)@delta(side+'ひざ')
   foot=shoe@delta(side+'足首');toe=shoe@delta(side+'つま先')
   for n,q in [('足',pel.inverted()@u),('ひざ',u.inverted()@k),('足首',k.inverted()@foot),('つま先',foot.inverted()@toe)]:dt[side+n]=local(side+n,q)
   swing=d['swing'+code][i];flex=d['flex'+code][i]
   # Lateral arm allowance follows stride and forearm height, in chest space.
   # Projected cuff reach in chest space. A nearly straight elbow sends the
   # outer rim aft. Release a little elbow extension, then softly limit the
   # remaining shoulder travel without reversing the swing at saturation.
   if swing<0:
    flex+=.118*smooth((-flex-.020)/.22)*smooth((-swing-.03)/.16)
    limit=max(.062,.151+.45*min(0.,flex)+.060*smooth((flex+.016)/.15))
    swing=ease_limit(swing,.52*limit,.48*limit)
   side_open=max(0.,sg*leg.x)
   tilt=-sg*(d['torso'][i,2,0]-.31*d['pel'][i,2,0])
   gap=.069+.038*smooth(side_open/.155)+.021*smooth((.28-flex)/.30)+.036*smooth((tilt-.008)/.064)-.023*smooth((-tilt-.013)/.063)
   # Finger clearance is smallest when the forearm trails nearly straight.
   gap+=.057*smooth((-swing-.043)/.085)*smooth((.19-flex)/.133)
   # The outstretched knee carries the hem under the hand in a lateral step.
   gap+=.043*smooth((side_open-.11)/.15)*smooth((-swing-.014)/.094)
   arm=Q(y,-sg*gap)@Q(x,-swing)
   for n,m in [('腕',arm),('ひじ',Q(x,-flex)),('手首',Q(y,sg*.04)@Q(x,.26*flex))]:
    dt[side+n]=local(side+n,m)@idle[side+n]
   for n in fingers:
    if n[0]!=side:continue
    v=lambda key:A[side+key].bone.head_local
    f=v('中指１')-v('手首');palm=(v('人指１')-v('小指１')).cross(f).normalized()*(-sg)
    dt[n]=local(n,Q(f.cross(palm),(.19+.03*'人中薬小'.index(n[1]))*(.62 if n[-1]=='３' else 1.)))@idle[n]
  return dt
 tracks=[];lo=first
 for kind in kinds:
  if kind=='upper' or kind.startswith('probeArms'):
   d=dict(np.load(base/'Tools'/(kind+'.npz')))
   assert set(d)<=set(names),list(set(d)-set(names))
   ranges=[(0,158,'左手挥手'),(158,269,'鞠躬致意')] if kind=='upper' else [(0,len(next(iter(d.values()))),kind)]
   for start,stop,label in ranges:
    tracks.append((label,np.zeros((stop-start,3)),np.zeros(stop-start),[dict(idle,**{n:Q(arr[i]) for n,arr in d.items()})for i in range(start,stop)]))
  else:
   d=dict(np.load(base/'Tools'/(kind+'.npz')))
   label={'b57Back':'后退','b57Left':'向左转身','b57Right':'向右转身','b57Soft':'舒缓步行','b57Young':'轻快步行','b57Normal':'自然步行','shuffle':'原地换向','arrival':'转身走近 · 挥手问候','start':'起步与侧转','loop':'大角度转身','arc':'弧线行走'}.get(kind,kind)
   if 'drop' in d:
    label={'chairA':'落座与起身','chairB':'侧身坐起'}.get(kind,kind)
    tracks.append((label,np.zeros_like(d['root']),d['yaw'],seated(d,rig,A,idle,local,delta),np.zeros(len(d['yaw'])),d))
    continue
   d=correct_stance(d,rig)
   # Lateral loading before roll clamping. Use a single scalar for all waist layers.
   slope=np.abs(np.arctan2(d['torso'][:,2,0],d['torso'][:,2,2]))
   split=np.abs(d['thighL'][:,0]-d['thighR'][:,0])
   force=np.maximum((slope-.072)/.025,(split-.15)/.135)
   # A pivot sweeps the garment around planted feet. Estimate turn rate net of translation.
   spin=np.abs(np.gradient(d['yaw']))*24.-2.65*np.linalg.norm(np.gradient(d['root'][:,:2],axis=0),axis=1)*24.
   twist=np.abs(np.arctan2(d['torso'][:,1,0],d['torso'][:,0,0]))
   load=np.array([max(smooth(a),2.4*smooth((b-.8)/.26),2.15*smooth((c-.098)/.012)) for a,b,c in zip(force,spin,twist)])
   # A forward lean in a curve adds a transverse load at the fitted waist.
   speed=24.*np.linalg.norm(np.gradient(d['root'][:,:2],axis=0),axis=1)
   corner=24.*np.abs(np.gradient(d['yaw']))*speed*np.maximum(0.,-d['torso'][:,1,2]-.07)
   # The rear waistband also needs ease when the torso leans forward or the legs open laterally.
   forward=np.maximum(0.,-d['torso'][:,1,2])
   tension=np.maximum.reduce([(corner-.004)/.006,(forward-.113)/.018,(split-.12)/.106])
   load=np.maximum(load,np.array([2.10*smooth(a) for a in tension]))
   # The rear waist is loaded even in short shuffles if both thighs come forward.
   crouch=np.minimum(-d['thighL'][:,1],-d['thighR'][:,1])
   load=np.maximum(load,np.array([1.88*smooth((a-.015)/.062) for a in crouch]))
   poses=[gait(d,i) for i in range(len(d['yaw']))]
   track=d['root'];heading=d['yaw']
   if kind in overlays:
    # Gesture sequencing is separate from fitting. Blend only the gesturing limb.
    file,start,count,limb=overlays[kind]
    hand=dict(np.load(base/'Tools'/(file+'.npz')))
    length=max(len(poses),start+count)
    pad=length-len(poses)
    if pad:
     poses.extend([dict(poses[-1])for _ in range(pad)])
     track=np.pad(track,((0,pad),(0,0)),mode='edge')
     heading=np.pad(heading,(0,pad),mode='edge')
     load=np.pad(load,(0,pad),mode='edge')
    for j in range(count):
     t=start+j
     g=smooth(j/13.)*smooth((count-j-1)/15.)
     for n in hand:
      if n[0] in limb:
       poses[t][n]=poses[t][n].slerp(Q(hand[n][j]),g)
    # Natural settling at the end of a captured stop, anchored feet.
    for t in range(length-pad,length):
     u=(t-(length-pad)+1)/24.
     breath=.012*(1.-cos(3.25*u))
     poses[t]['上半身2']=local('上半身2',Q(x,-.45*breath))@poses[t]['上半身2']
     poses[t]['頭']=local('頭',Q(y,1.5*breath)@Q(x,.42*breath))@poses[t]['頭']
   tracks.append((label,track,heading,poses,load))
 order=[];data=[]
 for j,(title,root,yaw,poses,*force) in enumerate(tracks):
  nt=len(poses);hi=lo+nt-1
  title={'spinFast':'急转回身','spin':'行走换向','spinB':'反向转步','fold':'屈膝下蹲','foldDeep':'慢速深蹲','foldTest':'原地蹲起','probeArmsHigh':'双臂过头','probeArmsReach':'右臂高举','probeArmsTest':'双手高举复核'}.get(title,title)
  order.append(dict(name=title,start=lo,end=hi,file=kinds[j] if len(tracks)==len(kinds) else title))
  paths=np.zeros((nt,3));paths[:,2]=yaw
  strip_action(carrier,'T1 · 路径 / '+title,{'location':root,'rotation_euler':paths},lo)
  curves={A[n].path_from_id('rotation_quaternion'):[tuple(dt[n].normalized()) for dt in poses] for n in names}
  curves[A['全ての親'].path_from_id('location')]=(force[1]['root']-root)@np.array(rot('全ての親').to_matrix()) if len(force)>1 else np.zeros((nt,3))
  strip_action(src,'T1 · 动捕 / '+title,curves,lo)
  # A procedural blink clock, independent of pose and clip identity. No changes to expression geometry.
  for code in ('0010','0012','0422','0423'):
   keys=obj(code).data.shape_keys
   sl=keys.animation_data.nla_tracks[0].strips[0]
   shape={}
   for fc in sl.action.layers[0].strips[0].channelbag(sl.action_slot).fcurves:
    key=fc.data_path;expr=key.split('"')[1];vals=[]
    for i in range(nt):
     t=(lo+i-17)%79;blink=band(0,2.6,3.4,7.6,t);sm=.21+.062*sin((lo+i)*.066)+.23*smooth((poses[i]['左腕'].rotation_difference(idle['左腕']).angle-.25)/.90)
     eye=.1*sin(.049*(lo+i))*(1-blink)
     vals.append([{'Blink':blink,'LidArc':1.-abs(2*blink-1),'HappyLid':.19*blink,'Smile':sm,'Joy':.4*sm,'LookLeft':max(0.,-eye),'LookRight':max(0.,eye)}.get(expr,0.)])
    shape[key]=vals
   strip_action(keys,'T1 · 神态 / '+code+' / '+title,shape,lo)
  def net(row,n):
   return rot(n)@row[n]@rot(n).inverted()
  pelvis=np.array([np.array(net(p,'下半身').to_matrix())for p in poses])
  chest=np.array([np.array((net(p,'上半身')@net(p,'上半身1')@net(p,'上半身2')).to_matrix())for p in poses])
  legs=np.zeros((nt,2,3));shoulder=np.zeros((nt,2,3))
  for h,(side,lr) in enumerate(zip('左右','LR')):
   a,b,c,_=map(Vector,rig['leg'+lr]);v=(b-a).normalized()
   t=(A[side+'ひじ'].head-A[side+'腕'].head).normalized()
   for i,p in enumerate(poses):
    legs[i,h]=pelvis[i]@np.array(net(p,side+'足')@delta(side+'足').inverted()@v)
    shoulder[i,h]=chest[i]@np.array(net(p,side+'肩')@net(p,side+'腕')@delta(side+'腕').inverted()@t)
  data.append(dict(waist=force[0] if force else np.zeros(nt),root=root,yaw=yaw,pel=pelvis,chest=chest,legs=legs,shoulder=shoulder))
  if len(force)>1:
   data[-1]['sit']=force[1]['drop']
   data[-1]['root']=force[1]['root']
  s.timeline_markers.new('T1  /  '+title,frame=lo)
  lo=hi+1
 s.frame_end=lo-1;s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=lo-1
 s['T1_clips']=json.dumps(order,ensure_ascii=False)
 return order,data
