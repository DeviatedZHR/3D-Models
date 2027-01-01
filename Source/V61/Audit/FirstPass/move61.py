"""One uncut invitation. The full mirrored guide action moves in the upper-body frame.
No scene settings, garment controls or physics tracks are edited here.
"""
def install_move61():
 import numpy as np, math, json, hashlib
 from mathutils import Quaternion as Q, Vector, Euler, Matrix
 from math import sin,cos,pi,radians as rad,degrees
 n=336
 sample(354)
 A=src.pose.bones
 basis=lambda name:A[name].bone.matrix_local.to_quaternion()
 local=lambda name,q:(basis(name).inverted()@q@basis(name)).normalized()
 xyz=lambda name:A[name].bone.head_local.copy()
 x,y,z=(Vector(v) for v in [(1,0,0),(0,1,0),(0,0,1)])
 def ease(t):
  t=min(1.,max(0.,float(t)));return t*t*t*(10.+t*(6.*t-15.))
 def cue(t,a,b,c,d):
  return ease((t-a)/(b-a))-ease((t-c)/(d-c))
 def follow(target,w,lag):
  p=float(target[0]);v=0.;out=[]
  for i in range(n):
   goal=float(target[max(i-lag,0)])
   for _ in range(5):
    v+=(w*w*(goal-p)-1.87*w*v)/120.
    p+=v/120.
   out.append(p)
  return np.asarray(out)
 srcdata=json.loads((base/'Audit/moveguide.json').read_bytes())
 file=base/'Tools/moveguide.npz'
 assert hashlib.sha256(file.read_bytes()).hexdigest()==srcdata['bridge']
 cap=dict(np.load(file));cap0=83
 # Gaze directions are relative to an observer looking from -Y. An eye movement
 # starts at each cue. The neck and rib cage acquire the same target later.
 cues=[(0,-21.,7.2,'listening'),(19,-5.,2.,'notice'),(26,.8,.4,'guest'),
       (65,3.6,3.1,'consider'),(76,27.,1.5,'path'),(90,40.,.9,'path'),
       (130,34.,5.,'check'),(143,1.2,.5,'guest'),(158,-1.4,-.6,'guest'),
       (179,27.,2.8,'path'),(191,32.,2.,'path'),(211,.8,-.6,'guest'),
       (238,0.,1.7,'listen'),(259,.8,6.1,'assent'),(278,-.9,-.5,'guest'),
       (300,2.6,.4,'attend'),(312,.2,.5,'guest')]
 aims=[];labels=[]
 for i in range(n):
  j=max(k for k,v in enumerate(cues) if v[0]<=i)
  t=cues[j];a=np.array(cues[max(0,j-1)][1:3]);b=np.array(t[1:3])
  aims.append(a+(b-a)*ease((i-t[0])/(3.3+.033*np.linalg.norm(b-a))))
  labels.append(t[-1])
 aims=np.array(aims)
 hy=follow(aims[:,0],10.5,3);hp=follow(aims[:,1],9.6,3);ty=follow(aims[:,0],5.8,8)
 blinks=[(9,11.65,12.55,16.7,.977),(74,76.8,77.7,82.3,.969),
         (142,144.25,145.4,149.3,1.),(213,215.6,216.45,220.45,.988),
         (257,261.4,270.4,276.6,1.),(315,317.4,318.25,322.35,.981)]
 names=['下半身','上半身','上半身1','上半身2','首','頭']+[k+l for k in '左右' for l in ('足','ひざ','足首','つま先','肩','腕','腕捩','ひじ','手捩','手首')]+[k+l+'指'+j for k in '左右' for l in '人中薬小' for j in '１２３']
 rest={k:A[k].rotation_quaternion.copy()for k in names}
 poses=[];faces=[];notes=[]
 for i in range(n):
  m=int(np.clip(i-cap0,0,len(cap['u'])-1))
  p=rest.copy()
  b=sin(i*.062+.23*sin(i*.031+.51))+.17*sin(i*.132-.75)
  ready=cue(i,18,29,36,57)
  warm=cue(i,26,54,74,102)
  notice=cue(i,18,29,34,51)
  guiding=cue(i,cap0-5,cap0+11,cap0+133,cap0+153)
  reach=cue(i,cap0+13,cap0+49,cap0+101,cap0+140)
  openarm=cue(i,cap0+20,cap0+55,cap0+95,cap0+128)
  check=cue(i,147,167,176,196)
  ask=cue(i,221,240,249,266)
  yes=cue(i,254,265,266,281)-.19*cue(i,274,282,283,298)
  grin=cue(i,246,265,279,309)
  easeback=cue(i,279,301,334,380)
  sway=.58*sin(.059*i+.3)+.39*sin(.032*i-.9)-.34*ready+.45*check-.54*ask
  for side,sign in [('左',1),('右',-1)]:
   towards=1. if sign>0 else .43
   for k in ('肩','腕','腕捩','ひじ','手捩','手首'):
    key=side+k;p[key]=rest[key].slerp(Q(cap[key][m]),guiding*towards)
   damp=1.-.82*towards*guiding
   for k,v in [('肩',(.49*b,-sign*(.41*b+.43*sway),.17*sway)),('腕',(.78*b+.52*sway,-sign*(4.65+.71*sway+.42*b),.81*sway)),('ひじ',(-3.75-1.21*b-1.41*sway,0.,0.)),('手首',(1.35*b,1.08*sway,sign*.98*b))]:
    key=side+k
    p[key]=local(key,Euler(tuple(rad(damp*a) for a in v),'XYZ').to_quaternion())@p[key]
   # The garment crosses the secondary twist joint. Keep its in-place rotation
   # bounded and spread the residual supination across the forearm and palm.
   # Preserve both total palm orientation and the elbow bend of the capture.
   firstbone,twister,wrist=(side+k for k in ('ひじ','手捩','手首'))
   def net(k):return basis(k)@p[k]@basis(k).inverted()
   R=net(twister);angle=R.angle;limit=rad(6.4)
   if angle>1.e-6:
    limited=Q().slerp(R,limit*math.tanh(angle/limit)/angle)
    excess=limited.inverted()@R
    lower=Q().slerp(excess,.47)
    p[firstbone]=local(firstbone,net(firstbone)@lower)
    p[twister]=local(twister,limited)
    p[wrist]=local(wrist,lower.inverted()@excess@net(wrist))
   if sign>0:
    # Aiming the shoulder in world space preserves the captured elbow flexion,
    # forearm roll and wrist shape while opening the palm toward the aisle.
    sh=basis('左肩')@p['左肩']@basis('左肩').inverted()
    arc=Q(z,rad(35.*reach+4.3*openarm))@Q(x,rad(7.*openarm))
    arc=Euler(tuple(rad(v*reach) for v in (6,-6,20-35.)),'XYZ').to_quaternion()@arc
    p['左腕']=local('左腕',sh.inverted()@arc@sh)@p['左腕']
   f=xyz(side+'中指１')-xyz(side+'手首')
   palm=(xyz(side+'人指１')-xyz(side+'小指１')).cross(f).normalized()*(-sign)
   for j,name in enumerate('人中薬小'):
    show=cue(i,cap0+17+j*1.5,cap0+46+j,cap0+105+j,cap0+143+j) if sign>0 else 0.
    for u,suffix in enumerate('１２３'):
     key=side+name+'指'+suffix
     curl=(.183+.031*j)*(.61 if u==2 else 1.)*(1.-.71*show)
     curl+=.018*sin(i*.078+.37*j+.1*u+sign)*(.82-.5*show)
     spray=(.058,.014,-.017,-.068)[j]*show*sign if u==0 else 0.
     p[key]=local(key,Q(palm,spray)@Q(f.cross(palm),curl))@p[key]
  # Keep the planted support intact, redistribute lateral support through the torso.
  yaw=rad(.86*sway+4.18*math.tanh(float(ty[i])*.040)+1.74*reach)
  lean=rad(.88-.88*b+1.36*warm-.84*notice-1.1*reach+1.75*ask+2.56*yes)
  roll=rad(1.44*sway-.86*warm+.75*reach-1.24*ask+.74*grin)
  chest=Q()
  for k,part in [('上半身1',.47),('上半身2',.53)]:
   captured=Q(cap[k][m])
   rot=Euler((part*lean,part*roll,part*yaw),'XYZ').to_quaternion()@Q().slerp(captured,.085*guiding)
   p[k]=local(k,rot);chest=chest@rot
  turn=39.*math.tanh(.908*hy[i]/39.)+.94*sin(.061*i-.27)+.59*sway+.3*grin
  pitch=.68*hp[i]+.77+.56*b-2.2*notice+2.15*warm-1.56*check+.98*ask+7.26*yes+1.08*grin
  tilt=1.7*sway+.73*b+1.54-5.41*warm+1.04*reach+3.32*check-7.41*ask+2.33*grin-3.1*easeback
  head=Euler(tuple(map(rad,(pitch,tilt,turn))),'XYZ').to_quaternion()
  rel=chest.inverted()@head
  for key,a in [('首',.405),('頭',.595)]:p[key]=local(key,Q().slerp(rel,a))
  shut=max(amount*cue(i,a,c,d,e)for a,c,d,e,amount in blinks)
  sx=.803*math.tanh((aims[i,0]-turn)/15.)
  sy=.531*math.tanh((pitch-aims[i,1])/13.)-.079
  sx*=1.-shut;sy*=1.-shut
  bl=shut+(1.-shut)*(.092+.01*b-.062*notice+.063*warm+.031*reach+.051*check-.032*ask+.11*grin+.014*easeback)
  smile=.09+.016*b+.39*warm+.234*guiding+.068*reach+.196*check+.209*ask+.53*grin+.26*easeback
  joy=.017+.173*warm+.072*guiding+.098*check+.279*grin+.12*easeback
  faces.append(dict(Blink=bl,LidArc=1-abs(2*bl-1),HappyLid=bl*(.12+.11*warm+.52*grin),Smile=smile,Joy=joy,
       Surprise=.125*notice+.067*ask,Doubt=.052*ask,Focus=.047*reach,
       LookLeft=max(0.,-sx),LookRight=max(0.,sx),LookDown=max(0.,-sy),LookUp=max(0.,sy)))
  poses.append(p)
  notes.append(dict(f=first+i,attention=labels[i],aim_deg=aims[i].tolist(),head_deg=[turn,pitch,tilt],eyes=[sx,sy],smile=smile,blink=bl,breath=b,sway=sway))
 strip_action(carrier,'W1 · 引路 / 足底固定',dict(location=np.zeros((n,3)),rotation_euler=np.zeros((n,3))),first)
 curves={A[k].path_from_id('rotation_quaternion'):[tuple(p[k].normalized())for p in poses]for k in names}
 curves[A['全ての親'].path_from_id('location')]=np.zeros((n,3))
 strip_action(src,'W1 · 引路 / 镜像动捕与注意力',curves,first)
 for code in ['0010','0012','0422','0423']:
  keys=obj(code).data.shape_keys
  shape={keys.key_blocks[k].path_from_id('value'):[[row[k]]for row in faces]for k in faces[0]if k in keys.key_blocks}
  strip_action(keys,'W1 · 引路 / 神态 '+code,shape,first)
 update()
 return dict(count=n,start=first,end=first+n-1,source=srcdata,notes=notes,events=dict(notice=19,acknowledge=34,turn=76,gesture=cap0,open=130,confirm=143,return_gaze=211,nod=254,relax=296),camera=dict(min_x=-.51,max_x=.68,gesture_from=86,gesture_to=227,face_clearance_rad=.226),fps=24,title='引路')
