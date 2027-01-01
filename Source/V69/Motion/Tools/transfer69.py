"""CMU BVH, common anatomical arm transfer. Current X2 joint calibration via V58."""
from pathlib import Path
import sys, json, hashlib
here=Path(__file__).resolve().parents[1];root=here.parents[1]
sys.path.insert(0,str(root/'V58/Tools'))
from arms58 import *
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Slerp
takes={'drink':('饮水手势','79_38',1,542),'bend':('前倾取物','15_06',1,961),'talk':('交谈','19_08',40,535),'pick':('俯身拾起','111_18',1,542)}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def clip(x,a):return np.tanh(x/a)*a
def transfer(file,lo,hi):
 b=Bvh(file);p,ori=b.resample(lo,hi,24);n=len(p);M=axis(np.pi*.5,0,0)
 p=blur(p@M.T,.94)
 def pos(k):return p[:,b.idx[k]]
 def both(k):return pos('Left'+k)-pos('Right'+k)
 def euler(s):return np.unwrap(np.arctan2(s[:,1],s[:,0]))
 spine=unit(pos('Neck')-pos('Hips'))
 hip=frame(both('UpLeg'),spine)
 chest=frame(both('Arm'),spine)
 rel=inv(chest)
 base=axis(0,0,-euler(both('UpLeg'))[0])
 facing=euler(both('Arm'))-euler(both('UpLeg'))[0]
 facing=np.unwrap(np.angle(np.exp(1j*facing)))
 # BVH Hips is a displaced root, not the centre of femoral rotation.
 # Match the two proximal femur heads to the actual X2 measurement axis.
 # Keep the anatomical chest frame above for the arms and neck.
 anatomical=unit(pos('Neck')-.5*(pos('LeftUpLeg')+pos('RightUpLeg')))
 local=deform(axis(0,0,-euler(both('Arm'))),anatomical)
 pitch=np.arctan2(-local[:,1],local[:,2])
 tilt=np.arctan2(local[:,0],local[:,2])
 # Keep the measured trunk pitch and twist through the full working range.
 # Only extreme attitudes are eased while the two target feet remain planted.
 def sustain(x,free,end):
  over=np.maximum(np.abs(x)-rad(free),0.)
  return x+np.sign(x)*(rad(end-free)*np.tanh(over/rad(end-free))-over)
 # X2's planted stance has -1.65 degrees of static pitch. Calibrated
 # FK response from planted hip to neck is 0.84 rad/rad in pitch.
 bent=sustain((pitch+rad(1.65))/.84,50,66)
 yaw=sustain(.88*facing,19,35)
 roll=sustain(1.38*tilt,10,19)
 # The neck-hip axis is the average over three nonzero torso segments.
 # Add thoracic rotation relative to the average to recover the intended vector.
 torso=axis(0,0,yaw)@axis(bent*1.10,0,0)@axis(0,roll,0)
 hipYaw=euler(both('UpLeg'));hipYaw=sustain(hipYaw-hipYaw[0],9,15)
 head=deform(rel,unit(pos('Head')-pos('Neck')))
 nod=clip((np.arctan2(-head[:,1],head[:,2])-.12)*.70-.093*bent,.34)
 neck=axis(nod,clip(head[:,0]*.55,.14),-.095*yaw)
 channels={}
 def write(name,delta):
  B=basis(name);local=B.T@delta@B
  q=R.from_matrix(local).as_quat()[:,[3,0,1,2]]
  q[1:]*=np.cumprod(np.where(dots(q[1:],q[:-1])<0,-1.,1.))[:,None]
  channels[name]=q
 for j,q in [('上半身1',.70),('上半身2',.30)]:write(j,R.from_rotvec(q*rv(torso)).as_matrix())
 for j,q in [('首',.54),('頭',.46)]:write(j,R.from_rotvec(q*rv(neck)).as_matrix())
 centre=.5*(pos('LeftArm')+pos('RightArm'))
 arms=[length(pos(k+'Arm')-pos(k+'ForeArm'))+length(pos(k+'ForeArm')-pos(k+'Hand')) for k in ['Left','Right']]
 scale=.45/np.mean(arms)
 def loc(k):return scale*deform(rel,pos(k)-centre)
 L=loc('LeftHand');J=loc('RightHand')
 tuck=blur(smooth((.28-(L-J)[:,0])/.194)*smooth((.30+np.mean([L[:,2],J[:,2]],0))/.139),1.9)
 depth=blur(np.tanh((J[:,1]-L[:,1])/.052),4)
 leading=-1 if (tuck>.6).any() and depth[tuck>.6].mean()<=0 else 1
 heights=blur((L-J)[:,2],3.5)
 highside=(1 if np.sum(heights*tuck)>=0 else -1)
 info={'source':file.name,'raw_seconds':float((hi-lo)*b.dt),'shoulder_yaw_deg':drng(yaw),'torso_pitch_before_deg':drng(pitch),'torso_pitch_after_deg':drng(bent),'chest_approach':round(float(tuck.max()),4)}
 cues=[]
 for code,side,sign in [('Left','左',1),('Right','右',-1)]:
  def bone(k):return xyz(side+k)
  def line(k,j):return unit(loc(code+k)-loc(code+j))
  U=line('ForeArm','Arm');V=line('Hand','ForeArm')
  F=line('FingerBase','Hand')
  N=unit(np.cross(F,line('Thumb','Hand')))*(-sign) if code+'Thumb' in b.idx else -sign*unit(np.cross(F,unit(loc(code[0]+'Thumb')-loc(code+'Hand'))))
  mirror=np.array([sign,1,1]); up=U*mirror;lo0=V*mirror;tip=F*mirror
  hand=loc(code+'Hand')*mirror
  high=smooth((up[:,2]+.83)/1.31)
  low=smooth((-hand[:,2]-.242)/.155)
  extension=smooth((-hand[:,1]-.115)/.22)
  # Shape sleeve clearance as a soft envelope. Upper-arm swing stays close
  # to its recorded plane, bringing elbow forward if the wrist crosses.
  gather=smooth((.265-hand[:,0])/.186)*smooth((.36+hand[:,2])/.156)
  up[:,0]=maximum(up[:,0],.397+.058*low+.063*high+.172*tuck,.055)
  up[:,1]=minimum(up[:,1],.056-.296*gather-.464*tuck-.065*low,.045)
  up[:,2]=minimum(up[:,2],.842,.052)
  up[:,2]+=.079*gather+.034*tuck
  up[:,0]+=.047*extension*(1-gather)
  upper=unit(blur(up,.95))
  # Target in the torso frame, preserving the relative depth and height of
  # crossed hands. Maintain a separate forward lane for the leading cuff.
  elbow=np.array([.108,.002,0.])+upper*.206
  goal=hand.copy()
  goal[:,0]=maximum(goal[:,0],.066+.194*low-.147*tuck,.036)
  goal[:,1]=minimum(goal[:,1],-.317+.215*low-.025*high-.045*tuck,.050)
  goal[:,2]=maximum(goal[:,2],-.421,.017)
  goal[:,1]-=tuck*(.008+.004*leading*sign)
  goal[:,2]+=tuck*(.035*highside*sign+.041)
  target=unit(goal-elbow)
  lo1=prop(target,lo0,.121+.40*extension-.115*tuck)
  lo1[:,1]=minimum(lo1[:,1],-.185-.216*tuck-.32*(1-low)*(1-tuck),.042)
  lo1[:,0]=maximum(lo1[:,0],-.68-.31*tuck+.85*low,.062)
  lower=limit(upper,unit(blur(lo1,.89)),104.,130.)
  # Near the face retain body-relative wrist targets instead of the low
  # sleeve clearance envelope. Use the two anatomical wrist segments and
  # keep the elbow pole close to the recorded lateral bend.
  hum=length(bone('ひじ')-bone('腕'));radial=length(bone('手首')-bone('ひじ'))
  arm=hum+radial
  rawspan=length(pos(code+'Hand')-pos(code+'ForeArm'))+length(pos(code+'ForeArm')-pos(code+'Arm'))
  near=deform(rel,pos(code+'Hand')-pos('Head'))*mirror*(arm/np.mean(rawspan))
  approach=smooth((.875-length(near)/arm)/.139)*smooth((near[:,2]/arm+.43)/.225)*(1.-smooth(tuck/.60))
  approach=blur(approach,1.10)
  info[code+'_near_hand']=dict(engagement=float(approach.max()),steps=int((approach>1e-6).sum()),source_wrist_head_min_mm=round(1000*float(length(near).min()),2))
  if np.any(approach>0):
   # Adapt to the narrow shoulder girdle, preserving a radial buffer
   # for hair and the forward projection of the face.
   spread=.5*length(both('Arm')).mean()*arm/np.mean(rawspan)
   eye=xyz('頭')-xyz(side+'腕')
   anchor=np.array([abs(eye[0]),-.009,0.])
   target=near.copy()
   target[:,0]*=np.sqrt(anchor[0]/spread)
   target[:,0]=maximum(target[:,0],.060,.015)
   target[:,1]=minimum(target[:,1]-.008,-.168,.028)
   # Correct projected span changes near the shoulder without pinning
   # the wrist to one point. Preserve the source distance curve.
   radius=maximum(length(near),.164,.017)
   target*=np.clip(radius/length(target),.92,1.12)[:,None]
   target[:,2]+=abs(eye[2])-.021
   ray=target-anchor;d=length(ray);u=unit(ray)
   # Soften the reach near elbow limits without abrupt directional flips.
   floor=np.sqrt(hum*hum+radial*radial+2*hum*radial*np.cos(rad(134)))
   dist=minimum(maximum(d,floor,.013),arm-.003,.012)
   along=(dist*dist+hum*hum-radial*radial)/(2*dist)
   bend=np.sqrt(np.maximum(0,hum*hum-along*along))
   elbowRef=prop(upper,U*mirror,.55)
   pole=unit(elbowRef-u*dots(elbowRef,u)[:,None])
   arm1=along[:,None]*u+bend[:,None]*pole
   arm2=dist[:,None]*u-arm1
   upper=prop(upper,unit(blur(arm1,.91)),approach)
   lower=prop(lower,unit(blur(arm2,.91)),approach)
   if code+'HandIndex1' in b.idx:
    tip=tip+approach[:,None]*(line('HandIndex1','Hand')*mirror-tip)
  reachhand=prop(lower,tip,.53-.39*tuck)
  handdir=limit(lower,reachhand,15.,24.)
  handdir[:,0]-=.77*tuck+.22*gather
  handdir[:,1]+=.44*tuck
  handdir[:,0]=minimum(handdir[:,0],.76,.045)
  handdir[:,1]=minimum(handdir[:,1],-.097+.24*tuck,.066)
  handdir[:,0]=maximum(handdir[:,0],-.92+.77*low,.05)
  upper*=mirror;lower*=mirror;handdir=unit(blur(handdir*mirror,.82))
  a=bone('ひじ')-bone('腕');b0=bone('手首')-bone('ひじ');f=bone('中指１')-bone('手首')
  palm=unit(np.cross(bone('人指１')-bone('小指１'),f))*(-sign)
  U0=unit(a);V0=unit(b0);F0=unit(f)
  baseU=world(side+'腕');baseV=world(side+'ひじ');baseH=world(side+'手首')
  swing=diff(baseU@U0,upper)
  initialU=swing@baseU;initialV=swing@baseV
  elbow_tw=twist(upper,initialV@V0,lower)
  elbow_tw=blur(elbow_tw,1.24)*(.56+.39*smooth((angle(upper,lower)-.14)/.56))
  elbow_tw=clip(elbow_tw,1.81)
  rollU=aa(upper,elbow_tw)
  armR=rollU@initialU
  foreR=diff(rollU@initialV@V0,lower)@rollU@initialV
  preset=foreR@baseV.T@baseH
  wristR=diff(preset@F0,handdir)@preset
  normal=deform(wristR,palm)
  # Palm basis follows the body's midsagittal plane, with a pronation
  # response to anterior extension and the source finger span.
  aim=unit(np.stack([-sign*(.87-.42*extension),.18+.82*tuck,.12-.76*extension],axis=1))
  theta=twist(handdir,normal,aim)
  theta=clip(blur(theta,1.7),1.82)*(.55+.45*smooth((angle(upper,lower)-.32)/.79))
  finalR=aa(handdir,theta)@wristR
  fore1=aa(lower,.18*theta)@foreR
  fore2=aa(lower,.81*theta)@foreR
  clav=line('Arm','Shoulder')
  sh=axis(0,-sign*(.152*high+.26*(clav[:,2]-clav[0,2])+.075*tuck+.041*gather)*.80,0)@axis(0,0,-sign*(.048*high+.097*tuck+.043*gather+.092*extension))
  shoulderR=aa(upper,.34*elbow_tw)@initialU
  for key,q in [('肩',sh),('腕',inv(sh)@shoulderR),('腕捩',inv(shoulderR)@armR),('ひじ',inv(armR)@fore1),('手捩',inv(fore1)@fore2),('手首',inv(fore2)@finalR)]:write(side+key,q)
  info[code]=dict(elbow_raw_deg=drng(angle(U,V)),elbow_out_deg=drng(angle(upper,lower)),shoulder_raw_deg=drng(angle(U,[0,0,-1])),shoulder_out_deg=drng(angle(upper,[0,0,-1])),wrist_out_deg=drng(angle(handdir,lower)))
  cues.append(extension)
 # Preserve captured timing across the main phrase. Add 0.58s of acceleration and
 # recovery at both ends instead of replacing the first and last recorded poses.
 edge=14;N=n+edge*2
 t=np.arange(N);fade=smooth(t/edge)*smooth((N-1-t)/edge)
 for name,q in channels.items():
  x=R.from_quat(np.pad(q,((edge,edge),(0,0)),mode='edge')[:,[1,2,3,0]]).as_matrix()
  x=axisblend(idle(name),x,fade)
  vals=R.from_matrix(x).as_quat()[:,[3,0,1,2]]
  vals[1:]*=np.cumprod(np.where(dots(vals[1:],vals[:-1])<0,-1.,1.))[:,None]
  vals=blur(vals,1.31);channels[name]=unit(vals)
  assert np.isfinite(channels[name]).all()
 def cue(x):return blur(np.pad(x,(edge,edge),mode='edge')*fade,1.4)
 ctr=deform(base,scale*(pos('Hips')-.5*(pos('LeftFoot')+pos('RightFoot'))))
 drive=cue(clip((ctr[:,0]-np.median(ctr[:,0]))/.068,.96))
 info['traces']=np.stack([drive,cue(yaw),cue(bent),cue(tuck),cue(cues[0]),cue(cues[1])],1).tolist()
 hipForward=cue(clip(ctr[:,1]-np.median(ctr[:,1]),.082))
 hipLower=cue(np.maximum(np.percentile(ctr[:,2],90)-ctr[:,2],0.))
 info['support68']=np.stack([cue(roll),cue(hipYaw),hipForward,hipLower],1).tolist()
 info['angles68']=np.stack([pitch,bent,yaw,roll],1).tolist()
 info['frames']=N;info['leadingFrames']=edge
 return channels,info

if __name__=='__main__':
 import argparse
 parser=argparse.ArgumentParser()
 parser.add_argument('--out',type=Path,default=here)
 parser.add_argument('--spec',type=Path)
 a=parser.parse_args()
 if a.spec:takes=json.loads(a.spec.read_text('utf-8-sig'))
 here=a.out.resolve()
 for k in ('Temp','Audit'):(here/k).mkdir(exist_ok=True,parents=True)
 ledger={};labels=dict(line.split('\t',1) for line in (root/'V58/Temp/armsindex.txt').read_text('utf-8-sig').splitlines() if '\t' in line)
 for key,(title,code,lo,hi) in takes.items():
  source=root/'V65/Temp'/('upper65-'+code+'.bvh')
  if not source.exists():raise FileNotFoundError(source)
  ch,info=transfer(source,lo,hi)
  out=here/'Temp'/('takes-'+key+'.npz')
  np.savez(out,**ch)
  url='https://github.com/una-dinosauria/cmu-mocap/blob/master/data/'+code.split('_')[0].zfill(3)+'/'+code+'.bvh'
  ledger[key]=dict(title=title,frames=info['frames'],fps=24,source=code+'.bvh',path=source.relative_to(root).as_posix(),range=[lo,hi],source_fps=120,sha256=sha(source),retarget_sha256=sha(out),method='V69 femur-centre CMU FK, supported hip hinge and spinal arc, torso-relative bilateral arm swing and shoulder lead, proximity-weighted anatomical two-bone wrist IK',adapter=sha(Path(__file__)),credit='The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217. Bruce Hahne MotionBuilder BVH 2010.',license='CMU Graphics Lab motion capture, not for separate resale',url=url,source_label=labels.get(code),info=info)
  print(key,info['frames'],info['chest_approach'],info['Right']['elbow_out_deg'])
 (here/'Audit/upper65-sources.json').write_text(json.dumps(ledger,indent=1,ensure_ascii=False),'utf8')
