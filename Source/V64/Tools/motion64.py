"""V64 performance layer. Preserves V62-X2 topology, materials, rest pose and eyes.
All output is pre-physics. Facial intent is attached to the phrase, while stance,
hand relaxation and overlap respond to the measured motion of the arm chain."""
exec((here/'Tools/motion64_stance.py').read_text('utf8'))
def perform(kinds):
 from mathutils import Quaternion as Q
 from math import radians as rad
 sample(354)
 A=src.pose.bones
 rig=np.load(v58/'rig.npz')
 fingers=[side+k+j for side in '左右' for k in ('人指','中指','薬指','小指') for j in '１２３']+[side+'親指'+j for side in '左右' for j in '０１２']
 names=['下半身','上半身','上半身1','上半身2','首','頭']+[side+n for side in '左右' for n in ('足','ひざ','足首','つま先','肩','腕','腕捩','ひじ','手捩','手首')]+fingers
 idle={n:A[n].rotation_quaternion.copy()for n in names}
 B={n:A[n].bone.matrix_local.to_quaternion()for n in names}
 xyz=lambda k:A[k].bone.head_local.copy()
 def local(k,q):return (B[k].inverted()@q@B[k]).normalized()
 def delta(k):return (A[k].matrix.to_quaternion()@B[k].inverted()).normalized()
 def net(row,k):return (B[k]@row[k]@B[k].inverted()).normalized()
 def degrees3(a,b,c):return Euler((rad(a),rad(b),rad(c)),'XYZ').to_quaternion()
 def angle(row,k):
  return 2.*math.acos(min(1.,abs(row[k].normalized().dot(idle[k].normalized()))))
 def filter_signal(vals,sig=2.35):
  size=int(sig*3);g=np.exp(-.5*(np.arange(-size,size+1)/sig)**2)
  return np.convolve(np.pad(vals,size,mode='edge'),g/g.sum(),mode='valid')
 def cue(t,a,b,c,d):return smooth((t-a)/(b-a))-smooth((t-c)/(d-c))
 order=[];lo=first
 for tag in kinds:
  data=dict(np.load(temp/('takes-'+tag+'.npz')))
  squat=tag=='squat'
  if squat:
   poses=seated(data,rig,A,idle,local,delta)
  else:
   assert set(data)<=set(names)
   poses=[dict(idle,**{k:Q(q[i])for k,q in data.items()})for i in range(len(data['左腕']))]
  n=len(poses)
  active={side:filter_signal([smooth((angle(row,side+'腕')+.48*angle(row,side+'ひじ'))/1.10)for row in poses])for side in '左右'}
  gesture=filter_signal(np.maximum(active['左'],active['右']),3.9)
  lean=filter_signal([smooth((net(row,'上半身1').to_euler().x+net(row,'上半身2').to_euler().x-.07)/.36)for row in poses]) if not squat else np.zeros(n)
  stance=stance64(n,tag,gesture,lean,data)
  faces=[]
  for i,p in enumerate(poses):
   u=i/(n-1);w=2*pi*u
   air=sin(2*pi*i/91.+.23)+.16*sin(2*pi*i/55.-.62)
   sway=.59*sin(1.55*w-.83)+.41*sin(2.33*w+.11)
   g=gesture[i]
   # Head and gaze use the same semantic cue with different time constants.
   # Look back to the visitor before the hand arrives at rest.
   progress=u+3.8/(n-1)
   hx=hy=hz=lx=ly=0.;focus=.12;happy=.27
   if tag=='guide':
    open_=cue(u,.05,.27,.31,.47);point=cue(u,.39,.60,.69,.89)
    look=cue(progress,.42,.55,.68,.84)
    hx=2.9*open_-1.35*point;hy=2.7*open_+1.2*point;hz=1.55*open_-6.6*point
    lx=-.38*look+.075*open_;ly=-.128*open_-.056*look
    blink_at=(.39,.865);happy=.30+.23*open_+.18*point
   elif tag=='raise':
    stretch=cue(u,.095,.405,.55,.80);look=cue(progress,.14,.35,.53,.76)
    hx=-6.2*stretch+1.65*cue(u,.52,.77,.79,.95);hy=-2.32*stretch;hz=2.7*stretch
    ly=.32*look;lx=.105*look
    blink_at=(.739,);happy=.3+.31*stretch
   elif tag=='bow':
    greet=cue(u,.05,.25,.31,.46);recover=cue(u,.55,.72,.80,.96)
    hx=.9*greet-1.52*recover;hy=2.3*greet-1.86*recover;hz=1.78*greet-1.63*recover
    ly=-.31*lean[min(n-1,i+5)]+.062*recover;lx=.046*greet
    blink_at=(.106,.401,.828);happy=.34+.20*g-.095*lean[i]
   else:
    drop=float(data['balance'][i]);watch=cue(progress,.05,.21,.25,.49)
    hx=3.6*watch-1.67*drop;hy=-2.75*drop;hz=3.8*drop
    lx=.108*drop;ly=-.28*watch+.085*drop
    blink_at=(.151,.724);happy=.32-.091*drop+.125*cue(u,.64,.84,.89,1.)
   # Resolve foot contacts on the fixed stance. Preserve the captured chest
   # attitude relative to the floor, with a small counter-roll for breathing.
   pelvis=net(p,'上半身')
   for k,v in stance.items():
    if k not in ('carrier','location'):p[k]=Q(v[i])
   offset=net(p,'上半身').inverted()@pelvis
   p['上半身1']=local('上半身1',offset)@p['上半身1']
   p['上半身2']=local('上半身2',degrees3(-.39*air,.51*sway,.48*air))@p['上半身2']
   for k,amount in [('首',.46),('頭',.54)]:
    p[k]=local(k,degrees3((hx+.45*air)*amount,(hy+.6*sway)*amount,(hz-.33*sway)*amount))@p[k]
   # Stagger the eyelid close and release, keeping all original shape keys.
   blink=max(cue(i-f*(n-1),-2.6,-.3,.25,4.58) for f in blink_at)
   if tag=='bow':blink=max(blink,.98*cue(u,.39,.42,.515,.566))
   lx=(lx+.037*sin(1.53*w+.6))*(1.-blink);ly=(ly+.025*air)*(1.-blink)
   faces.append(dict(Blink=blink,LidArc=1.-abs(2*blink-1.),HappyLid=blink*happy*.67,Smile=happy+.025*air,Joy=.46*happy,
    LookLeft=max(0.,-lx),LookRight=max(0.,lx),LookUp=max(0.,ly),LookDown=max(0.,-ly),Focus=focus+.06*g,
    Aa=.025+.033*g+.018*air,Ee=.039*g,Oh=.008*(1+air),Doubt=0.,Surprise=.03*g))
   for side,sign in [('左',1),('右',-1)]:
    lift=active[side][i]
    if squat:
     # The prior balance transfer already included a small outward shoulder
     # rotation in neutral. Fade that offset as the arms return to the waist.
     p[side+'腕']=local(side+'腕',Q(Vector((0,1,0)),sign*.048*(1.-lift)))@p[side+'腕']
    relax=1.-.97*lift
    for k,v in [('肩',(.34*air,-sign*(.27*air+.28*sway),.17*sway)),
                ('腕',(.81*air+.46*sway-2.25-.74*sign,-sign*(2.12+.32*sign+.35*sway+.41*air),sign*(-2.25+.42*sway))),
                ('ひじ',(-9.5-1.54*sign-1.12*air-.89*sway,0.,0.)),
                ('手首',(1.4*air+2.3,1.33*sway+sign*6.7,sign*(.94*air+1.15)))]:
     key=side+k
     p[key]=local(key,degrees3(*(a*relax for a in v)))@p[key]
    follow=active[side][max(0,i-3)]-lift
    wrist=side+'手首'
    p[wrist]=local(wrist,degrees3(1.52*air*lift+6.3*follow,sign*2.27*sway*lift,sign*(1.6*lift+3.8*follow)))@p[wrist]
    # Share pronation along the forearm while retaining the same final palm.
    elbow,roll=side+'ひじ',side+'手捩'
    twist=net(p,roll)
    if twist.w<0:twist.negate()
    theta=twist.angle;limit=rad(9.)
    if theta>1e-5:
     keep=Q().slerp(twist,limit*math.tanh(theta/limit)/theta)
     rest=keep.inverted()@twist
     fore=Q().slerp(rest,.47)
     p[elbow]=local(elbow,net(p,elbow)@fore)
     p[roll]=local(roll,keep)
     p[wrist]=local(wrist,fore.inverted()@rest@net(p,wrist))
    ray=(xyz(side+'中指１')-xyz(side+'手首')).normalized()
    palm=(xyz(side+'人指１')-xyz(side+'小指１')).cross(ray).normalized()*(-sign)
    for j,stem in enumerate('人中薬小'):
     extend=active[side][max(0,i-j)]*(.74 if tag in ('bow','squat') else 1.)
     for k,joint in enumerate('１２３'):
      key=side+stem+'指'+joint
      curl=(.20+.038*j)*(.58 if k==2 else .84 if k==0 else 1.)*(1.-.66*extend)
      curl+=.018*sin(1.55*w+.48*j+.17*k+sign)+.012*air
      spread=(.107,.027,-.052,-.124)[j]*(.14+.67*extend)*sign if k==0 else 0.
      p[key]=local(key,Q(palm,spread)@Q(ray.cross(palm),curl))@idle[key]
    thumb=(xyz(side+'親指２')-xyz(side+'親指０')).normalized()
    for k,joint in enumerate('０１２'):
     key=side+'親指'+joint
     q=Q(palm,sign*(-.065+.14*lift)) if k==0 else Q(thumb.cross(palm),(.116+.02*air)*(1.-.52*lift))
     p[key]=local(key,q)@idle[key]
  order.append(dict(name=tag,start=lo,end=lo+n-1,file=tag))
  strip_action(carrier,'V64 · 支撑 / '+tag,dict(location=stance['carrier'],rotation_euler=np.zeros((n,3))),lo)
  curves={A[k].path_from_id('rotation_quaternion'):[tuple(p[k].normalized())for p in poses] for k in names}
  curves[A['全ての親'].path_from_id('location')]=np.zeros((n,3))
  strip_action(src,'V64 · 动捕 / '+tag,curves,lo)
  for code in ('0010','0012','0422','0423'):
   keys=obj(code).data.shape_keys
   shape={keys.key_blocks[k].path_from_id('value'):[[row[k]]for row in faces] for k in faces[0] if k in keys.key_blocks}
   if shape:strip_action(keys,'V64 · 神态 / '+code+' / '+tag,shape,lo)
  lo+=n
 s.frame_end=lo-1;s.use_preview_range=True;s.frame_preview_start=first;s.frame_preview_end=lo-1
 return order,[]
