"""V45 body-only transfer, derived from the local V38.5 B branch.
Input: real BVH and the V39 source-rig survey. Outputs local Blender channels, metres,
quaternions in wxyz order, 24 fps. No network, no rig replacement, no time warping.
"""
import json, numpy as np, re
from pathlib import Path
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


def footrule(p,side,still,fps,rfoot):
 n=len(p['ankle'+side]);ank=p['ankle'+side];toe=p.get('toe'+side,ank+np.array([0,-.1,0]))
 base=ref('IK-Foot.'+side)
 vel=length(np.gradient(ank,axis=0))*fps
 stationary=(vel<max(.115,np.percentile(vel,17)))&(ank[:,2]<np.percentile(ank[:,2],28)+.008)
 if not np.any(stationary):stationary=ank[:,2]<=np.percentile(ank[:,2],14)
 level=np.median(ank[stationary,2])
 # Estimate bind orientation from low-speed stances in heading space.
 d=unit(toe-ank)
 angle=np.unwrap(np.arctan2(d[:,0],-d[:,1]))
 rel=axis(0,0,-angle[stationary])@rfoot[stationary]
 Q=rfoot@R.from_matrix(rel).mean().as_matrix().T
 f=ank.copy();f[:,2]-=level
 if still:
  f[:,:2]+=base[:2]-np.median(f[stationary,:2],0)
 else:
  f[:,0]+=(1 if side=='L' else -1)*.019
  f[:,1]+=base[1]
 x=np.array(STORE[side]);z=x[ConvexHull(x).vertices]-base
 sole=(z@inv(Q))[:,:,2].min(1)+base[2]
 flight=gaus(f[:,2]+sole,.5)
 flight=np.maximum(0,flight-.004)*smooth((flight-.004)/.012)
 contact=(flight<.003)&(vel<(.22 if not still else .48))
 ids,total=label(contact)
 for index in range(1,total+1):
  ix=np.where(ids==index)[0]
  if len(ix)<2:continue
  weight=smooth(np.minimum((np.arange(n)-ix[0]+3)/3,(ix[-1]+3-np.arange(n))/3))
  target=np.median(f[ix,:2],0)
  f[:,:2]=blend(f[:,:2],target,weight)
  Q=axisblend(Q,R.from_matrix(Q[ix]).mean().as_matrix(),weight)
 sole=(z@inv(Q))[:,:,2].min(1)+base[2]
 f[:,2]=base[2]-sole+flight+.0001
 return f,Q,dict(minimum_mm=1000*float(min(flight)),peak_mm=1000*float(max(flight)),contact_samples=int(sum(contact))),level

def rigsolve(pos,spin,cal,fps=24):
 p=pos
 n=len(p['hipL']);o=Rig(n)
 still=max(np.linalg.norm(np.ptp(p['ankle'+s][:,:2],axis=0)) for s in 'LR') < .15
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
 hip=axisblend(hip,lowerbody,.36)
 thorax=filterrot(thorax,0)
 skull=filterrot(skull,0)
 hip=filterrot(hip,0)
 feet={};stats={};level=[]
 for ss in 'LR':
  f,q,st,l=footrule(p,ss,still,fps,spin["ankle"+ss])
  feet[ss]=(f,q);stats[ss]=st;level.append(l)
 stance=(p['ankleL']+p['ankleR'])*.5
 U=C.copy()
 U[:,:2]-=np.median(stance[:,:2],axis=0) if still else stance[0,:2]
 U[:,2]=C[:,2]-np.mean(level)-leg
 if not still:U[:,1]+=.015
 else:U[:,1]+=.020
 # Compensation for TORSO-Spine pivot offset. The hip stays in the mocap track.
 disp=U+(pelvis-O)-deform(hip,pelvis-O)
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
  # Controller convention follows the calibrated FK shoulder wrapper.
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
  # Use a continuous palm roll. When waving the palm's normal is forwards;
  # when walking it points inwards. Avoid instantaneous IK twist flips.
  X=unit(blend(sideways*h,-forward*h,active))
  if span is not None:
   vec=unit(np.cross(hand,span))*h
   X=unit(blend(X,vec*np.where(np.sum(vec*X,axis=-1)<0,-1.,1.)[:,None],.32))
  o.loc(W,wrist)
  hand=unit(gaus(hand,0))
  z=unit(np.cross(X,hand));X=unit(np.cross(hand,z))
  palm=np.stack((X,hand,z),axis=-1)
  # Calibrate a single local palm basis for the whole take. Keep recorded wrist rotation.
  # End Sites may have zero length. Weight reliable cross axes, ignore brief singularities.
  srcR=spin['hand'+ss]
  weights=np.clip(length(np.cross(unit(blend(sideways*h,-forward*h,active)),hand)),.001,1)**2
  A0=R.from_matrix(inv(srcR)@palm).mean(weights=weights).as_matrix()
  palm=srcR@A0
  o.turn(W,mat(W).T@palm)
  # Pole helper inherits shoulder motion via the original rig, not the world root.
  line=unit(wrist-armroot);bend=elbow-armroot
  bend=bend-line*np.sum(line*bend,-1)[:,None]
  bias=unit(-forward+sideways*.43)
  bias=blend(bias,unit(-forward*.25+sideways*.72+np.array([0,0,-1.])),active)
  direction=unit(gaus(bend+.061*bias,1.1))
  wp=elbow+.43*direction
  k='POLE-UpperArm'+suf
  o.loc(k,ref(A)+deform(inv(thorax@axisblend(eye,armrot,.5)),wp-armroot))
 pos,quat=o.arrays()
 if not np.isfinite(quat).all() or not np.isfinite(pos).all():raise ValueError('non-finite channel data')
 stats['body_delta_min_max_m']=[disp.min(0).round(4).tolist(),disp.max(0).round(4).tolist()]
 stats['largest_local_angle_step_deg']={k:round(float(np.max(np.degrees(2*np.arccos(np.clip(np.abs(np.sum(q[1:]*q[:-1],axis=-1)),0.,1.))))),2) for k,q in o.q.items()if not 'Finger' in k}
 return pos,quat,stats

# Nominal resampling 24Hz with terminal roundoff per source take.
def prepare(rec, workspace=ROOT):
 src=Bvh(workspace/'sources'/rec['source'])
 assert src.sha==rec['sha256']
 a,b=rec['inclusive']
 assert a>=src.first and a<b<src.count
 pos,m,cal,metric=source(src,mapping(src),a,b,24)
 P,Q,metrics=rigsolve(pos,m,cal,24)
 key=rec['id']
 o=workspace/'control';o.mkdir(exist_ok=True)
 np.savez_compressed(o/(key+'.npz'),names=np.array(NAMES),pos=P,quat=Q)
 info=dict(**rec,native_frames=src.count,dt=src.dt,native_fps=1/src.dt,output_fps=24,output_frames=len(P),
           source_joints=src.names,parents=src.parent,channels=src.channels,calibration=metric,metrics=metrics)
 (o/(key+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=1),'utf8')
 print(key,len(P),metrics['body_delta_min_max_m'],sorted(metrics['largest_local_angle_step_deg'].items(),key=lambda x:-x[1])[:3],flush=True)
 return dict(id=key,label=rec['label'],frames=len(P),fps=24,split=rec['split'])
if __name__=='__main__':
 clips=[prepare(rec) for rec in json.loads((ROOT/'split.lock.json').read_bytes()) if rec['split']!='reserve']
 (ROOT/'clips.json').write_text(json.dumps(clips,ensure_ascii=False,indent=1),'utf8')
