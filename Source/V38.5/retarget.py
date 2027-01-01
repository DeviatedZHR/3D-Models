"""Reproducible V38.5 body transfer.
Input: real BVH and the V39 source-rig survey. Outputs local Blender channels, metres,
quaternions in wxyz order, 24 fps. No network, no rig replacement, no time warping.
"""
from pathlib import Path
import argparse, json, numpy as np, re
from scipy.ndimage import gaussian_filter1d,label
from scipy.spatial import ConvexHull
from bvh385 import Bvh,R,axis,smooth,frame,unit,inv,length,deform
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'rig.json').read_text('utf8')); F=D['25']
NAMES=list(dict.fromkeys([n.split('"')[1]for n in D['keyed']]+['FK-Shoulder.L','FK-Shoulder.R']))
STORE=np.load(ROOT/'shoe.npz')
eye=np.eye(3)
ref=lambda n:np.array(F[n]['head'])
mat=lambda n:np.array(F[n]['m'])[:3,:3]
M0=lambda n:np.array(F[n]['M'])[:3,:3]
pelvis=.5*(ref('Thigh.L')+ref('Thigh.R')); O=ref('TORSO-Spine')
leg=sum(length(ref(k)-ref(q))for k,q in [('Thigh.L','Knee.L'),('Knee.L','Foot.L')])
upper=length(ref('UpperArm.L')-ref('Forearm.L'));lower=length(ref('Forearm.L')-ref('Wrist.L'))
def gaus(v,s=.75):
 return gaussian_filter1d(v,s,axis=0,mode='nearest') if s else v.copy()
def blend(a,b,w):
 return a+(b-a)*np.asarray(w).reshape((-1,)+(1,)*(a.ndim-1))
def rotvec(m):return R.from_matrix(m).as_rotvec()
def axisblend(a,b,t):
 w=np.asarray(t)
 return a@R.from_rotvec(rotvec(inv(a)@b)*w[...,None]).as_matrix()
def filterrot(q,s):
 if not s:return q.copy()
 a=gaus(q,s);return frame(a[:,:,0],a[:,:,2])
def angles(v):
 return R.from_matrix(v).as_euler('XYZ',degrees=True)
def mapping(src):
 keys={re.sub('[^a-z0-9]','',n.lower()).replace('mixamorig','').replace('joint','').replace('bip001',''):i for i,n in enumerate(src.names)}
 def lookup(*aliases,f=-1):
  for nm in aliases:
   if nm in keys:return keys[nm]
  return f
 b={}
 for side,ss in [('left','L'),('right','R')]:
  def member(*names,f=-1):
   return lookup(*[k for n in names for k in (side+n,n+side,ss.lower()+n,n+ss.lower())],f=f)
  for k,names in [('hip','upleg thigh femur hip upperleg legup'),('knee','leg knee shin tibia lowerleg calf'),('ankle','foot ankle'),('toe','toebase toes toe toe0 footend'),('clav','shoulder clavicle collar'),('arm','arm upperarm humerus shoulder'),('elbow','forearm lowerarm elbow radius'),('hand','hand wrist'),('index','handindex1 index1 index01 finger1 index finger12'),('mid','handmiddle1 middle1 middle01 middle handend wristend finger2 fingers'),('pink','handpinky1 pinky1 little1 pinky01 handlittle1'),('thumb','handthumb1 thumb1 thumb01 thumb')]:
   b[k+ss]=member(*names.split())
 b['hips']=lookup('hips','pelvis','hip','root')
 b['neck']=lookup('neck','neck1','upperneck','neck01')
 b['head']=lookup('head','head1')
 b['top']=lookup('headend','headtopend','headtop')
 for ss in ('L','R'):
  for target,n in [('mid','hand'),('toe','ankle')]:
   if b[target+ss]<0:
    sub=[j for j,i in enumerate(src.parent) if i==b[n+ss]]
    if sub:b[target+ss]=sub[0]
 if any(b[k]<0 for k in ['head','hips']+[n+s for s in ['L','R']for n in ('hip','knee','ankle','arm','elbow','hand')]):
  raise ValueError(str((b,keys)))
 return b

def source(src,b,start,stop,fps):
 p,m=src.resample(start,stop,fps)
 # Horizontal orientation is read from shoulder and pelvic baselines, independent of rest pose.
 def find(name):return p[:,b[name]]
 hip=.5*(find('hipL')+find('hipR')); sh=.5*(find('armL')+find('armR'))
 z0=np.mean(find('head')-.5*(find('ankleL')+find('ankleR')),0)
 Z=np.eye(3)[np.argmax(abs(z0))]*np.sign(z0[np.argmax(abs(z0))])
 X=unit(find('hipL')-find('hipR'))+unit(find('armL')-find('armR'))
 X=np.mean(X if length(np.mean(X,axis=0))>1.86 else X[:max(1,int(.4*fps))],axis=0)
 X=X-X.dot(Z)*Z
 coord=inv(frame(X,Z))
 lengths=[np.median(length(find(k+s)-find(q+s)))for s in ('L','R')for k,q in [('hip','knee'),('knee','ankle')]]
 h=leg/(.5*sum(lengths))
 # Subtract one shared scene origin after hierarchy FK. A nonzero Hips position is never added twice.
 offset=(.5*(find('ankleL')+find('ankleR')))[0]
 pos={k:deform(coord,p[:,i]-offset)*h for k,i in b.items()if i>=0}
 spin={k:coord@m[:,i]@coord.T for k,i in b.items()if i>=0}
 center=(pos['hipL']+pos['hipR'])*.5
 arms=(pos['armL']+pos['armR'])*.5
 legspan=np.median(length(pos['hipL']-pos['hipR']))
 shoulder=np.median(length(pos['armL']-pos['armR']))
 armspan=np.median(length(pos['elbowL']-pos['armL'])+length(pos['handL']-pos['elbowL']))
 extra={'axis_to_world':coord.tolist(),'scene_origin':offset.tolist(),'m_per_source_unit':float(h),'avg_leg_units':float(.5*sum(lengths)),'target_leg_m':float(leg),
        'additional_scale_for_shoulder_width':float(length(ref('UpperArm.L')-ref('UpperArm.R'))/shoulder),
        'additional_scale_for_arm':float((upper+lower)/armspan),'hip_width_scale':float(length(ref('Thigh.L')-ref('Thigh.R'))/legspan),
        'source_joints':{k:src.names[v] for k,v in b.items()if v>=0},'root_motion':['/'.join([src.names[i],','.join([a for a,t,_ in ch if t=='position'])]) for i,ch in enumerate(src.channels) if any(t=='position' for _,t,_ in ch)]}
 # Retain the calibration pose for normalization, then evaluate dynamic world rotations.
 refp,refm=src.fk(0,1)
 calibration={k:coord@refm[0,i]@coord.T for k,i in b.items() if i>=0}
 if src.mode=='cmu':
  extra['cmu_frame_zero_for_calibration_only']=True
  extra['T_width_units']=float(length(refp[0,b['handL']]-refp[0,b['handR']]))
 return pos,spin,calibration,extra
class Rig:
 def __init__(self,n):
  self.n=n;self.p={};self.q={}
  for k in NAMES:
   self.p[k]=np.tile(np.array(F[k]['p']),(n,1))
   self.q[k]=np.tile(np.array(F[k]['q']),(n,1))
 def turn(self,k,Q):
  qq=np.roll(R.from_matrix(Q).as_quat(),1,axis=-1)
  qq=np.broadcast_to(qq,(self.n,4)).copy()
  if np.sum(qq[0]*self.q[k][0])<0:qq*=-1
  for j in range(1,len(qq)):
   if np.dot(qq[j-1],qq[j])<0:qq[j]*=-1
  self.q[k]=qq
 def loc(self,k,x):
  self.p[k]=self.p[k]+deform(mat(k).T,x-ref(k))
 def arrays(self):
  return (np.stack([o[k] for k in NAMES],axis=1) for o in [self.p,self.q])

def footrule(p,side,style,still,seat,fps,rfoot):
 n=len(p['ankle'+side]);ank=p['ankle'+side];toe=p.get('toe'+side,ank+np.array([0,-.1,0]))
 base=ref('IK-Foot.'+side)
 # Estimate local foot pitch from toe heading relative to consecutive low-velocity stance frames.
 d=unit(toe-ank)
 angle=np.unwrap(np.arctan2(d[:,0],-d[:,1]));pitch=np.arcsin(-np.clip(d[:,2],-1,1))
 vel=length(np.gradient(ank,axis=0))*fps
 stationary=(vel<max(.115,np.percentile(vel,17)))&(ank[:,2]<np.percentile(ank[:,2],28)+.008)
 if not np.any(stationary):stationary=ank[:,2]<=np.percentile(ank[:,2],14)
 level=np.median(ank[stationary,2])
 # Use the ankle's true transverse axis. Toe vectors alone may cross vertical during toe-off.
 mean=R.from_matrix(rfoot[stationary]).mean().as_matrix()
 base_turn=np.median(angle[stationary])
 arel=rfoot@mean.T@axis(0,0,base_turn)
 angle=np.unwrap(np.arctan2(arel[:,1,0],arel[:,0,0]))
 pitch=np.unwrap(np.arctan2(arel[:,2,1],arel[:,2,2]))
 turn=gaus(angle,1 if style else 0)
 pitch=gaus(pitch,.57 if style else 0)
 if still:turn-=np.median(turn[stationary])
 if style:
  pitch=np.sign(pitch)*np.maximum(0,abs(pitch)-.039)
  pitch=np.clip(pitch*.76,-.31,.72)
  turn=turn*(.13 if still else .73)
 Q=axis(0,0,turn)@axis(pitch,0,0)
 f=ank.copy();f[:,2]-=level
 x=np.array(STORE[side]);z=x[ConvexHull(x).vertices]-base
 moved=z@inv(Q);sole=np.min(moved[:,:,2],axis=1)+base[2]
 if still:
  f[:,:2]-=np.median(f[stationary,:2],0)
  if style:
   f[:,2]-=np.median(f[stationary,2]);f[:,:2]*=0;f[:,2]*=0
   pitch*=0;turn*=0;Q=axis(0,0,turn)@axis(pitch,0,0)
   moved=z@inv(Q);sole=np.min(moved[:,:,2],axis=1)+base[2]
  f[:,:2]+=base[:2]
 else:
  f[:,0]+=(1 if side=='L' else -1)*.019
  f[:,1]+=base[1]
 f[:,2]+=base[2]
 flight=f[:,2]-base[2]+sole
 if style:
  # Distinguish heel lift/toe roll from free swing using actual sole support points.
  flight=gaus(flight,.6)
  flight=np.maximum(0,flight-.004)*smooth((flight-.004)/.012)
  f[:,2]=base[2]-sole+flight
  contact=(flight<.003)&(vel<(.22 if not still else .48))
  ids,total=label(contact)
  for index in range(1,total+1):
   ix=np.where(ids==index)[0]
   if len(ix)<2:continue
   weight=smooth(np.minimum((np.arange(n)-ix[0]+3)/3,(ix[-1]+3-np.arange(n))/3))
   target=np.median(f[ix,:2],0)
   f[:,:2]=blend(f[:,:2],target,weight)
   rot=np.median(turn[ix])
   turn=turn+weight*(rot-turn)
  Q=axis(0,0,turn)@axis(pitch,0,0)
  moved=z@inv(Q);sole=np.min(moved[:,:,2],axis=1)+base[2]
  f[:,2]=base[2]-sole+flight
 metrics=dict(heel_plane_min_mm=round(float(np.min(flight)*1000),3),peak_clearance_mm=round(float(np.max(flight)*1000),3))
 planted=(abs(flight)<.003)&(abs(pitch)<.04)
 step=np.linalg.norm(np.diff(f[:,:2],axis=0),axis=1)[planted[1:]&planted[:-1]]*1000
 metrics.update(planted_steps=len(step),mean_planted_drift_mm=round(float(np.mean(step)),3) if len(step) else None,peak_planted_drift_mm=round(float(np.max(step)),3) if len(step)else None)
 return f,Q,metrics,level


def rigsolve(pos,spin,cal,kind,style,fps=24,seatlow=None,seathigh=None):
 p={k:gaus(v,.62 if style else 0) for k,v in pos.items()}
 n=len(p['hipL']);o=Rig(n)
 name=kind.split('_')[0]
 if name in ['sit32','rise32']: name=name[:-2]
 seat=name in ('sit','rise','sitidle')
 wave=name in ('wave','greet','waveboth','wavefull','waveclose')
 still=wave or seat or name in ('bow','bowhappy','idle')
 sidex=p['hipL']-p['hipR'];across=p['armL']-p['armR']
 C=(p['hipL']+p['hipR'])*.5; sh=(p['armL']+p['armR'])*.5
 up=unit(sh-C)
 Z=np.tile(np.array([0,0,1.]),(n,1))
 # Frame the pelvis, rib cage and skull independently. The original rig head controller
 # inherits root space, not the neck, and the shoulder wrappers have 50% stickiness.
 hip=frame(sidex,Z)
 lowerbody=frame(sidex,up)
 thorax=frame(across,up)
 skull=frame(across,unit(p['head']-p.get('neck',sh)))
 def turn(q,k,w=1.):
  r=spin[k]@inv(cal[k])
  # Measured variation about its median rest frame. Avoid assuming a rest T-axis
  # when the source joint has pre-rotations or only an initial moving sample.
  a=R.from_matrix(r).mean().as_matrix()
  b=R.from_matrix(q).mean().as_matrix()
  return axisblend(q,r@a.T@b,w)
 skull=turn(skull,'head',.64)
 hip=turn(hip,'hips',.28)
 hip=axisblend(hip,lowerbody,.28 if seat else .36)
 thorax=filterrot(thorax,.65 if style else 0)
 skull=filterrot(skull,.82 if style else 0)
 hip=filterrot(hip,.70 if style else 0)
 feet={};stats={};level=[]
 for ss in 'LR':
  f,q,st,l=footrule(p,ss,style,still,seat,fps,spin["ankle"+ss])
  feet[ss]=(f,q);stats[ss]=st;level.append(l)
 stance=(p['ankleL']+p['ankleR'])*.5
 U=C.copy()
 U[:,:2]-=np.median(stance[:,:2],axis=0) if still else stance[0,:2]
 U[:,2]=C[:,2]-np.mean(level)-leg
 if not still:U[:,1]+=.015
 else:U[:,1]+=.020
 # Set the two rest heights from the actual recording when a seat is present.
 u=np.zeros(n)
 if seat:
  lo=(np.percentile(U[:,2],4) if seatlow is None else seatlow);hi=(np.percentile(U[:,2],96) if seathigh is None else seathigh)
  u=np.clip((hi-U[:,2])/max(.065,hi-lo),0,1)
  if style:
   if name=='sitidle':u=np.ones_like(u)
   u=gaus(u,.66)
   u=np.minimum(1,np.maximum(0,u))
   U[:,2]=-.336*u
   U[:,1]=U[:,1]*(1.-smooth((u-.14)/.82)*.86)+np.power(u,1.33)*.34*smooth((u-.14)/.82)*.86
   U[:,1]=blend(U[:,1],.34,smooth((u-.73)/.24))
   U[:,0]=.034*np.tanh(U[:,0]/.07)*(1.-.8*u)
   U[:,1]=.34*u**1.33 + .022*np.tanh((U[:,1]-.34*u**1.33)/.062)*(1.-u)
   # CMU 14_31 covers up to ~100 deg head pitch, beyond this character's garment envelope.
   def compress(Q,limits):
    a=np.radians(limits)
    rv=rotvec(Q)
    return R.from_rotvec(a*np.tanh(rv/a)).as_matrix()
   hip=compress(hip,[7,4.5,9]);thorax=compress(thorax,[25,7,13])
   skull=compress(skull,[31,9,19])
   # V38's skirt control uses the local Y of the torso, hence do not drive the
   # deep squat by pitching the pelvis back. Keep its measured lateral sway.
   hip=axisblend(hip,np.broadcast_to(eye,hip.shape),.67*u)
   thorax=axisblend(thorax,np.broadcast_to(eye,hip.shape),.51*u)
 if style and not seat:
  U[:,2]=gaus(U[:,2],.68)
  if still:U[:,2]-=np.percentile(U[:,2],94)
  U[:,2]=np.clip(U[:,2],-.070,.012)
  if name in ('bow','bowhappy'):
   U[:,1]=np.clip(U[:,1],-.079,.085)
 if style:
  # Resolve over-reach in ankle support space by shifting the pelvis;
  # only allow a small residual in the existing elastic limb constraints.
  zmax=np.zeros((n,2))
  for i,ss in enumerate('LR'):
   yh=pelvis+U+deform(hip,ref('Thigh.'+ss)-pelvis)
   v=feet[ss][0]-yh
   zmax[:,i]=np.sqrt(np.maximum(0.,(leg-.0005)**2-np.sum(v[:,:2]**2,axis=1)))+v[:,2]
  allowance=np.minimum(0,zmax.min(axis=1));allowance=np.maximum(allowance,-.045)
  U[:,2]+=gaus(allowance,.73)*(1.-smooth(u/.5))
  stats['pelvis_guard_peak_mm']=round(float(-1000*allowance.min()),3)
 # Compensation for TORSO-Spine pivot offset. The hip stays in the mocap track.
 disp=U+(pelvis-O)-deform(hip,pelvis-O)
 if seat and style:disp[:,2]=-.336*u
 desired=pelvis+U
 o.loc('TORSO-Spine',O+disp)
 T=mat('TORSO-Spine');o.turn('TORSO-Spine',T.T@hip@T)
 parent=hip; current=O+disp+deform(hip,ref('FK-Spine')-O)
 for k,j,w in [('FK-Spine','FK-RibCage',.50),('FK-RibCage','FK-Chest',.87),('FK-Chest','FK-Neck',1.)]:
  target=axisblend(hip,thorax,w)
  B=mat(k);o.turn(k,B.T@inv(parent)@target@B)
  if k=='FK-Chest':chestpivot=current.copy()
  current+=deform(target,ref(j)-ref(k));parent=target
 neck=axisblend(thorax,skull,.49)
 T=mat('FK-Neck');o.turn('FK-Neck',T.T@inv(thorax)@neck@T)
 T=mat('FK-Head');o.turn('FK-Head',T.T@skull@T)
 for ss,h in zip('LR',[1,-1]):
  suf='.'+ss;W='IK-Wrist'+suf;A='UpperArm'+suf;K='IK-Foot'+suf
  f,q=feet[ss]
  o.loc(K,f);o.turn(K,mat(K).T@q@mat(K))
  # Knee pole lives in moving IK foot space. De-rotate target each frame.
  k=p['knee'+ss]-p['hip'+ss];shin=p['ankle'+ss]-p['knee'+ss]
  along=unit(k+shin)
  front=deform(hip,np.array([.055*h,-1,0]))
  measured=unit(k)-unit(shin)
  pole=unit(front+measured*.6)
  dest=desired+deform(hip,ref('Thigh'+suf)-pelvis)+.345*unit(k)+.69*pole
  pole='POLE-Thigh'+suf
  o.loc(pole,ref(K)+deform(inv(q),dest-f))
  # Shape-preserving articulated proportional transfer. The arm IK target is
  # built from two measured directions and two actual character bone lengths.
  a=unit(p['elbow'+ss]-p['arm'+ss]);b=unit(p['hand'+ss]-p['elbow'+ss])
  armroot=chestpivot+deform(thorax,ref(A)-ref('FK-Chest'))
  sideways=deform(thorax,[h,0,0]);forward=deform(thorax,[0,-1,0])
  if 'clav'+ss in p:
   clav=unit(p['arm'+ss]-p['clav'+ss]);lift=deform(inv(thorax),clav)
   lift-=np.median(lift[:max(1,int(.3*fps))],axis=0)
  else:
   lift=deform(inv(thorax),p['arm'+ss]-sh)
   lift=(lift-np.median(lift,axis=0))/.12
  # Control-order axis corrected via world-space swing of the clavicle.
  rv=gaus(np.cross([h,0,0],lift),.68)*.82
  rv*=np.minimum(1,.30/np.maximum(length(rv),1e-6))[:,None]
  armrot=R.from_rotvec(rv).as_matrix()
  mn='FK-Shoulder'+suf
  o.turn(mn,mat(mn).T@armrot@mat(mn))
  armroot+=deform(thorax,deform(axisblend(eye,armrot,.5),ref(A)-ref(mn))-(ref(A)-ref(mn)))
  elbow=armroot+a*upper
  wrist=elbow+b*lower
  active=smooth((wrist[:,2]-armroot[:,2]+.195)/.245)
  # Target palm frame from real digit roots or BVH wrist endpoint if digits absent.
  fingertips=p.get('mid'+ss,p['hand'+ss]+b*.08)
  across_fingers=p.get('pink'+ss,fingertips)-p.get('index'+ss,fingertips)
  hand=unit(fingertips-p['hand'+ss])
  if np.median(length(hand))<.9:
   finger=spin['hand'+ss][:,:,0]*h
   if np.median(np.sum(finger*b,axis=-1))>.6:hand=finger
   else:hand=b
  hand=unit(hand*.67+b*.33)
  span=unit(across_fingers) if np.median(length(across_fingers))>.001 else None
  if style:
   # Clear the oversized sleeves and the measured hip profile without wiping
   # wrist acceleration or the phase difference between the two arms.
   lat=np.sum((wrist-desired)*sideways,axis=-1)
   guard=(.363 if seat else .325 if wave else .359)-.065*active
   if name=='walk' and kind=='walk':guard=.296-.080*active
   if name=='wave' and h<0:guard=.381-.065*active
   if name in ('wavefull','waveclose'):guard=.385-.125*active
   if kind in ('startstop','holdwalk','walk_end') and ss=='L':
    # Clearance is pose-based, strongest as the left sleeve comes against the flank.
    guard+=.027*smooth(1.-abs((wrist-desired)[:,1])/.34)
   if name in ('bow','bowhappy'):guard=.158+0*active
   d=np.maximum(guard-lat,0.)
   wrist+=d[:,None]*sideways
   elbow+=d[:,None]*sideways*.59
   if wave:
    # Keep the original side-to-side timing, below the hairline and forward of the hair.
    raw=elbow+b*lower
    lateral=np.sum((raw-desired)*sideways,axis=-1)
    ta=desired+sideways*(.344+.51*(lateral-.235))[:,None]+forward*(.192+.32*np.sum((raw-desired)*forward,axis=-1))[:,None]
    ta[:,2]=desired[:,2]+.565+.53*(raw[:,2]-desired[:,2]-.806)
    wrist=blend(wrist,ta,active)
    elbow=blend(elbow,desired+sideways*.340+forward*.097+np.array([0,0,.383]),active*.85)
    hand=unit(blend(hand,unit(hand+forward*.18),active))
   if name in ('bow','bowhappy'):
    # Keep the courtesy gesture clear of the brooch and sash, just above the waist.
    wrist[:,0]=desired[:,0]+h*.132+.30*(wrist[:,0]-desired[:,0]-.158*h)
    wrist[:,1]=desired[:,1]-.276+.34*(wrist[:,1]-desired[:,1]+.12)-.011*h
    wrist[:,2]=desired[:,2]+.135+.62*(wrist[:,2]-desired[:,2]-.13)+.021*h
    hand=unit(blend(hand,unit(np.tile([-.82*h,-.32,-.47],(n,1))),.76))
    elbow=blend(elbow,desired+sideways*.254+forward*.091+np.array([0,0,.226]),.74)
   wrist=gaus(wrist,.62)
   hand=unit(gaus(hand,.58))
  # Use a continuous palm roll. When waving the palm's normal is forwards;
  # when walking it points inwards. Avoid instantaneous IK twist flips.
  X=unit(blend(sideways*h,-forward*h,active))
  if span is not None:
   vec=unit(np.cross(hand,span))*h
   X=unit(blend(X,vec*np.where(np.sum(vec*X,axis=-1)<0,-1.,1.)[:,None],.19 if style else .32))
  if seat and style:
   # Contact field around the V38 sleeves. Preserve a small amount of captured asymmetry.
   g=smooth((u-.015)/.89)
   goal=desired+[.159*h,-.2815,.228]
   delta=wrist-goal
   goal+=np.clip(delta,-.025,.025)*.18
   wrist=blend(wrist,goal,g)
   wrist[:,2]+=.085*4*g*(1-g)
   elbow=blend(elbow,desired+[.328*h,.040,.145],g)
   # Goal orientation is blended on SO(3) below, not by blending opposing vectors.
   hand=unit(blend(hand,unit(.68*b+np.array([0,-.32,-.15])),.76))
  rr=wrist-armroot;L=length(rr)
  if style:
   limit=upper+lower-.0045
   wrist=armroot+rr*np.minimum(1,limit/np.maximum(L,1e-6))[:,None]
  o.loc(W,wrist)
  hand=unit(gaus(hand,.65 if style else 0))
  z=unit(np.cross(X,hand));X=unit(np.cross(hand,z))
  palm=np.stack((X,hand,z),axis=-1)
  if seat and style:
   goal=np.array(D['941'][W]['M'])[:3,:3]
   palm=axisblend(palm,goal,smooth((u+.075)/.89))
  if style and name in ('waveboth','walkyouthful','wavefull','waveclose'):
   qq=R.from_matrix(palm).as_quat()
   for i in range(1,n):
    if np.dot(qq[i],qq[i-1])<0:qq[i]*=-1
   # A double-handed wind-down uses more frames to release palm roll.
   palm=R.from_quat(gaus(qq,2.4 if name=='waveboth' else 1.2)).as_matrix()
   if name in ('wavefull','waveclose'):
    palm=axisblend(palm,R.from_quat(gaus(qq,3.35)).as_matrix(),smooth((np.arange(n)-n+26)/6))
  palm=filterrot(palm,1.48 if style and seat else .92 if style else 0)
  if style and kind in ('sit','sitidle','rise'):
   # Settle fingertips onto the lap only during contact. Axis is global +X, its gain follows
   # the measured bilateral seat loading. No data in B are altered.
   gain=smooth((u-.855)/.13)
   palm=axis(np.deg2rad(37.5)*gain,0,0)@palm
  o.turn(W,mat(W).T@palm)
  # Pole helper inherits shoulder motion via the original rig, not the world root.
  line=unit(wrist-armroot);bend=elbow-armroot
  bend=bend-line*np.sum(line*bend,-1)[:,None]
  bias=unit(-forward+sideways*.43)
  bias=blend(bias,unit(-forward*.25+sideways*.72+np.array([0,0,-1.])),active)
  direction=unit(gaus(bend+.061*bias,1.1))
  wp=elbow+.43*direction
  if seat and style:wp=blend(wp,desired+[.4*h,.2,.02],g)
  k='POLE-UpperArm'+suf
  o.loc(k,ref(A)+deform(inv(thorax@axisblend(eye,armrot,.5)),wp-armroot))
  # No hand articulation channel is fabricated as captured data. Layer only
  # a restrained, pose-dependent relaxation in the character treatment.
  if style:
   for digit in ['Index','Middle','Ring','Pinky','Thumb']:
    for j in range(1,4):
     k='FK-Finger_'+digit+str(j)+suf
     curl=(.06 if digit!='Thumb' else .012)*(1-active)
     scl={'Index':5,'Middle':1,'Ring':-3,'Pinky':-6,'Thumb':7}[digit] if j==1 else 0
     q=R.from_quat(np.roll(o.q[k],-1,axis=1)).as_matrix()
     o.turn(k,axisblend(q,axis(curl,0,active*np.deg2rad(scl)),active*.91))
 pos,quat=o.arrays()
 if not np.isfinite(quat).all() or not np.isfinite(pos).all():raise ValueError('non-finite channel data')
 stats['body_delta_min_max_m']=[disp.min(0).round(4).tolist(),disp.max(0).round(4).tolist()]
 stats['largest_local_angle_step_deg']={k:round(float(np.max(np.degrees(2*np.arccos(np.clip(np.abs(np.sum(q[1:]*q[:-1],axis=-1)),0.,1.))))),2) for k,q in o.q.items()if not 'Finger' in k}
 return pos,quat,stats


def process(file,kind,start=None,stop=None,fps=24,out=None):
 src=Bvh(Path(file));b=mapping(src)
 start=max(src.first,start if start is not None else src.first)
 stop=min(src.count-1,stop if stop is not None else src.count-1)
 p,m,cal,metric=source(src,b,start,stop,fps)
 o=(ROOT/'clips') if out is None else Path(out)
 o.mkdir(parents=True,exist_ok=True)
 info={'name':kind,'bvh':src.path.name,'dataset':src.mode,'sha256':src.sha,
       'raw_dt':src.dt,'native_fps':1/src.dt,'native_frames':src.count,
       'source_inclusive_start_zero_based':start,'source_inclusive_end_zero_based':stop,
       'fps':fps,'samples':len(p['hipL']),'calibration':metric,
       'rot_order':{src.names[i]:''.join(a for a,t,j in ch if t=='rotation') for i,ch in enumerate(src.channels) if ch},
       'channels':{'names':NAMES,'positions':'bone local metres','quaternions':'bone local WXYZ'},
       'A':'V38 joint regression (retained separately)',
       'B':'proportional directional two-segment retarget, direct measured targets in the existing IK rig',
       'C':'B with contact constraints, style, hand relaxation, reaches and garment clearances'}
 vals={'names':np.array(NAMES)}
 for branch,style in [('B',False),('C',True)]:
  a,q,st=rigsolve(p,m,cal,kind,style,fps)
  vals[branch+'pos']=a;vals[branch+'quat']=q
  info[branch+'_metrics']=st
 if kind=='waveclose':
  # Same-phase splice, with a seven-sample SO(3) crossfade; never accelerate the retained cycles.
  a,b,w=27,119,3
  for branch in 'BC':
   for prop in ('pos','quat'):
    key=branch+prop;v=vals[key]
    head=v[a-w:a+w+1];tail=v[b-w:b+w+1];t=smooth(np.linspace(0.,1.,2*w+1))
    if prop=='pos':mixed=blend(head,tail,t)
    else:
     mixed=np.empty_like(head)
     for j in range(head.shape[1]):
      x=R.from_quat(np.roll(head[:,j],-1,axis=-1)).as_matrix()
      y=R.from_quat(np.roll(tail[:,j],-1,axis=-1)).as_matrix()
      mixed[:,j]=np.roll(R.from_matrix(axisblend(x,y,t)).as_quat(),1,axis=-1)
    z=np.concatenate((v[:a-w],mixed,v[b+w+1:]),axis=0)
    if prop=='quat':
     for j in range(1,len(z)):
      flips=np.sum(z[j]*z[j-1],axis=-1)<0
      z[j,flips]*=-1
     info[branch+'_metrics']['largest_local_angle_step_deg']={k:round(float(np.max(np.degrees(2*np.arccos(np.clip(np.abs(np.sum(q[1:]*q[:-1],axis=-1)),0.,1.))))),2)for k,q in zip(NAMES,z.transpose(1,0,2)) if 'Finger' not in k}
    vals[key]=z
   info[branch+'_metrics']['foot_metrics_range']='Full take before same-phase splice'
  info.update(samples=len(z),same_phase_splice_24fps=[[0,30],[116,157]],crossfade_samples=7,source_ranges_zero_based=[[0,37.5],[145,196]])
 np.savez_compressed(o/(kind+'.npz'),**vals)
 (o/(kind+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
 print(kind,src.path.name,info['samples'],info['C_metrics'])
 return info
if __name__=='__main__':
 ap=argparse.ArgumentParser()
 ap.add_argument('file',type=Path)
 ap.add_argument('kind',help='walk, wave, bow, sit, rise, sitidle, idle or a suffix like walk_soft')
 ap.add_argument('--start',type=int);ap.add_argument('--end',type=int)
 ap.add_argument('--fps',type=float,default=24);ap.add_argument('--out',type=Path)
 a=ap.parse_args()
 process(a.file,a.kind,a.start,a.end,a.fps,a.out)

