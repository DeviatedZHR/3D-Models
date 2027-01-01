from pathlib import Path
import sys,json
base=Path(__file__).resolve().parents[1]
motion=base.parent/'V49/Motion';sys.path.insert(0,str(motion))
from bvh385 import Bvh,R,np,smooth,unit,axis,deform,inv,length
from scipy.ndimage import gaussian_filter1d
src=Bvh(motion/'sources/hold/shuffle_turn_in_place.bvh')
assert src.sha=='7087b1c65a9686fcadc2468b471756bb2486e708c75a4ecb9777005e180b401e'
p,m=src.fk(11280,12050)
p=p[:,:,[1,0,2]]*[1,-1,1]
rig=np.load(base.parent/'V55.5/Tools/rig.npz')
def j(n):return p[:,src.idx[n]]
def yaw(v):return np.unwrap(np.arctan2(v[:,1],v[:,0]))
h=.5*(j('LeftUpLeg')+j('RightUpLeg'))
psi=yaw(j('LeftUpLeg')-j('RightUpLeg'))

from scipy.interpolate import PchipInterpolator as pchip
from scipy.spatial.distance import cdist
# Five second section of one uninterrupted turn. Hold 6+ frames at rest at both ends.
def g(v,s=1.1):return gaussian_filter1d(v,s,axis=0,mode='nearest')
t=np.arange(96)
u=np.clip(11350+(t-4)*(11940-11350)/80,11350,11940)
def sample(v,s=1.):return g(pchip(np.arange(len(p))+11280,v)(u),s)
def win(a,b,c,d):return smooth((t-a)/(b-a))-smooth((t-c)/(d-c))
def rz(q):return axis(0,0,q)
def shift(v):return v-v[0]
def rgb(v):return np.asarray(v).round(5).tolist()
ease=win(3,13,75,89)
source=sample(psi)
qtarget=np.pi/2
end=np.array([-.034,0.,0.])
# Scale the recorded pelvis turn with a small follow-through.
q=shift(source)*qtarget/(source[-1]-source[0])
q=g(q,.94)*ease+qtarget*smooth((t-75)/14)
chest0=yaw(j('LeftArm')-j('RightArm'))
Q=np.array([[0.,1,0],[-1.,0.,0.],[0.,0.,1.]])
head0=yaw((Q@m[:,src.idx['Head']]@Q.T)[:,:,0])
hip=sample(unit(j('LeftUpLeg')-j('RightUpLeg')))
chest=sample(unit(j('LeftArm')-j('RightArm')))
tilt=sample(deform(rz(-psi),unit(j('Neck')-h)))
pitch=-shift(tilt[:,1]);roll=shift(tilt[:,0])
lead=g(np.gradient(q),1.9)
relChest=shift(sample(chest0-psi))
relHead=shift(sample(head0-psi))
# Pelvis upper-body and gaze are independent absolute rotations in the travelling frame.
pel=rz(-.55*lead*ease)@axis(.12*pitch*ease,-.82*shift(hip[:,2])*ease,0.)
torso=rz((.92*relChest+1.3*lead)*ease)@axis((.67*pitch+.024)*ease,(.43*roll-.56*shift(chest[:,2]))*ease,0.)
head=rz(np.clip((.83*relHead+3.9*lead),-.15,.43)*ease)@axis((.033+.45*pitch)*ease,-.55*shift(chest[:,2])*ease,0.)
# Centre-of-mass movement retains the original side-to-side weight shifts.
rs=sample(h,1.36)
turn=rz(-source[0]+.66*(q-shift(source)))
root=deform(turn,shift(rs))*.72
root+=smooth((t-8)/72)[:,None]*(end-root[-1])
root=g(root,1.10)*ease[:,None]+smooth((t-75)/14)[:,None]*end
root[:,2]=0.
D=dict(yaw=q,head=head,pel=pel,torso=torso,source_frames=u)
spine=np.array([0.,-.02848,1.03907])
goals={};caps=[];stats={};soles=[];contact={};legs={}
for sd,sign,s in [('L',1,'Left'),('R',-1,'Right')]:
 leg=rig['leg'+sd];a,b,c,d=leg
 A=length(a-b);B=length(b-c);sole=rig['sole'+sd]
 pf=sample(j(s+'Foot'),.6);toe=sample(j(s+'SoleToe_Estimated'),.6);heel=sample(j(s+'SoleHeel_Estimated'),.6)
 fyaw=sample(yaw(j(s+'SoleToe_Estimated')-j(s+'SoleHeel_Estimated')),.7)
 # Static hand offset calibrated at the shoulders; preserve captured elbow motion.
 U=sample(deform(rz(-chest0),unit(j(s+'ForeArm')-j(s+'Arm'))),1.55)
 V=sample(deform(rz(-chest0),unit(j(s+'Hand')-j(s+'ForeArm'))),1.55)
 sa=np.arctan2(-U[:,1],-U[:,2]);ea=np.arctan2(-V[:,1],-V[:,2])-sa
 D['swing'+sd]=(.90*shift(sa)-.039-sign*1.44*lead)*ease
 D['flex'+sd]=(.65*shift(ea)+.066+.5*lead)*ease
 # Recover relative stance positions from the BVH, scaling stance width
 # to the actual shoe width. The last footprint is the bind pose in the final frame.
 hold=[0,27,56] if sd=='L' else [0,45,81]
 events=[(11435,8,11425),(11703,8,11700)] if sd=='L' else [(11563,8,11560),(11864,8,11860)]
 mid=hold[1]
 disp=rz(-source[0])@(pf[mid]-pf[0])
 dst=c[:2]+disp[:2]*.58
 raw_angle=(fyaw[mid]-fyaw[0])/(fyaw[hold[2]]-fyaw[0])
 ang=np.clip(raw_angle,.46,.56)*qtarget
 # The short shuffling steps are unweighted and pivot while the opposite sole carries load.
 travel=np.tile(c[:2],(96,1));heading=np.zeros(96);flight=heading.copy();pitchshoe=heading.copy()
 for k,(raw,w,_) in enumerate(events):
  center=np.argmin(abs(u-raw))
  start=center-6;stop=center+6
  t0=hold[k];t1=hold[k+1]
  # Blend empirical centre and yaw progression with a continuous easing curve.
  v=pf[t1,:2]-pf[t0,:2]
  phase=np.clip((pf[:,:2]-pf[t0,:2])@v/(v@v),0.,1.)
  fphase=np.clip((fyaw-fyaw[t0])/(fyaw[t1]-fyaw[t0]),0.,1.)
  f= smooth((t-start)/(stop-start))
  def norm(z):
   x=g(z,1.55)
   return .60*f+.40*np.clip((x-x[start])/(x[stop]-x[start]),0.,1.)
  pct=norm(phase);r=norm(fphase)
  pct[:start+1]=0.;pct[stop:]=1.;r[:start+1]=0.;r[stop:]=1.
  target=dst if k==0 else (end+rz(qtarget)@c)[:2]
  travel+=pct[:,None]*(target-travel[t0])
  heading+=r*((ang if k==0 else qtarget)-heading[t0])
  env=np.sin(np.pi*np.clip((t-start)/(stop-start),0.,1.))**2
  env[(t<=start)|(t>=stop)]=0.
  shape=g(np.maximum(0.,np.minimum(heel[:,2],toe[:,2])+.0015),1.)
  lift=env*(.010+1.18*shape)
  lift[env>0]=np.maximum(lift[env>0],.00255)
  flight+=lift
  pitchshoe+=env*np.clip(1.3*np.arctan2(heel[:,2]-toe[:,2],length((heel-toe)[:,:2]))+.026*np.sin(2*np.pi*f),-.07,.08)
 footWorld=rz(heading)@axis(pitchshoe,0.,0.)
 rot=sole@inv(footWorld)
 floor=rot[:,:,2].min(1)
 goal=np.c_[travel,c[2]+floor[0]-floor+flight]
 # Remove residual microscopic slip at the contact boundary by matching actual load-bearing skin.
 contactMask=(rot[:,:,2]-floor[:,None]+flight[:,None])<=.002
 for ix in np.flatnonzero((flight>1.e-8)&(flight<=.002)):
  other=ix-1 if flight[ix-1]<flight[ix+1] else ix+1
  shared=contactMask[ix]&contactMask[other]
  if shared.any():goal[ix,:2]=goal[other,:2]+(rot[other,shared,:2]-rot[ix,shared,:2]).mean(0)
 soles.append(rot+goal[:,None,:])
 contact[sd]=contactMask
 H=deform(pel,a-spine)+spine
 V=deform(rz(-q),goal-root)-H
 caps.append(V[:,2]+np.sqrt((A+B)**2-length(V[:,:2])**2))
 goals[sd]=(goal,V,A,B,H,heading)
 D['foot'+sd]=rz(-q)@footWorld
 D['goal'+sd]=goal
 D['flight'+sd]=flight
# Smooth double support at the two hips. The stance remains a hard constraint.
cap=np.minimum(*caps)
bounce=.005*np.maximum(D['flightL'],D['flightR'])/.024
znom=(-.009+shift(rs[:,2])*.85+bounce*.62)*ease
v=np.minimum(znom,cap-.0020*ease)
for _ in range(5):v=np.minimum(g(v,.75),cap-.0018*ease)
root[:,2]=v*win(3,8,80,89)
D['root']=root
for sd,sg in [('L',1),('R',-1)]:
 goal,V,A,B,H,heading=goals[sd]
 V[:,2]-=root[:,2];u1=unit(V);d=length(V)
 a,b,c,_=rig['leg'+sd]
 z1=(d*d+A*A-B*B)/(2*d)
 radius=np.sqrt(np.maximum(0.,A*A-z1*z1))
 # The pole is guided by the foot direction and relaxed at extension.
 pole=deform(rz(.58*(heading-q)+sg*.054*ease),[0.,-1.,0.])
 pole=unit(pole-u1*(pole*u1).sum(1)[:,None])
 K=H+u1*z1[:,None]+pole*radius[:,None]
 U=unit(K-H);W=unit(H+V-K)
 for f in np.where(ease==0)[0]:
  U[f]=unit(b-a);W[f]=unit(c-b)
 D['thigh'+sd]=U;D['shin'+sd]=W;D['K'+sd]=K
 legs[sd]=np.stack([H,K,H+V],1)
 recon=deform(rz(q),H+A*U+B*W)+root
 gap=length(recon-goal)
 bend=np.degrees(np.arccos((U*W).sum(1).clip(-1,1)))
 df=R.from_matrix(inv(D['foot'+sd][:-1])@D['foot'+sd][1:]).magnitude()
 soleWorld=soles['LR'.index(sd)]
 slip=length(np.diff(soleWorld[:,:,:2],axis=0))[contact[sd][1:]&contact[sd][:-1]]
 stats[sd]=dict(ik_error_mm=float(gap.max()*1e3),peak_knee_deg=float(bend.max()),knee_delta_deg=float(abs(np.diff(bend)).max()),peak_foot_delta_deg=float(np.degrees(df.max())),slip_mm=float(slip.max()*1.e3),lift_mm=float(D['flight'+sd].max()*1.e3),min_z_mm=float(soleWorld[:,:,2].min()*1.e3),swing=np.where(~contact[sd].any(1))[0].tolist())
 print(sd,stats[sd])
both=~(contact['L'].any(1)|contact['R'].any(1))
pair=np.array([cdist(l,r).min() for l,r in zip(*soles)])
stats.update(airborne=np.flatnonzero(both).tolist(),min_shoe_distance_mm=round(pair.min()*1000,2),min_knee_distance_mm=round(length(D['KL']-D['KR']).min()*1000,2),peak_yaw_change_deg=round(np.max(np.abs(np.degrees(np.diff(q)))),2),source=str(src.path),sha256=src.sha,source_range=[11350,11940],fps=24,output_frames=len(t),end_yaw_deg=90.,end_m=rgb(end))
print(stats)
for u0 in range(0,96,3):
 print(u0,'yaw',round(np.degrees(q[u0])), 'root',(root[u0]*1000).round().astype(int),'local ankle pos',*[np.round(goals[k][1][u0]*1000).astype(int).tolist() for k in 'LR'])
assert not both.any() and pair.min()>.01 and max(stats[k]['ik_error_mm'] for k in 'LR')<.01
assert all(np.isfinite(v).all() for v in D.values())
np.savez_compressed(base/'Tools/turn.npz',**D)
(base/'Audit/turn.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),'utf8')
