"""HOLD to P1. One solution for all walk takes. Measured rocker contact on the dressed shoe, constrained leg IK, uncut samples."""
import os,sys,json,hashlib
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
base=Path(__file__).resolve().parents[1]
motion=base.parent/'V49/Motion';sys.path.insert(0,str(motion))
from bvh385 import Bvh,R,np,smooth,unit,axis,deform,inv,length
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import minimize
from scipy.spatial.distance import cdist
# V59 U1 approach cut. Adapted from V56.1/Tools/stride56.py, original algorithm unchanged.
# RAI Institute & Boston Dynamics HOLD, CC BY 4.0. Frame indices here are zero-based and inclusive.
take='approach'
file,lo,hi,sha='S0_normal_walk_0.bvh',6150,6895,'eeb5177978352827450be7f8612c039cfad2b36a1d3bb054136a91b8fbbb762b'
src=Bvh(motion/'sources/hold'/file)
assert src.sha==sha
p,m=src.fk(lo,hi+1)
p=p[::5,:,[1,0,2]]*[1,-1,1];m=m[::5]
rig=np.load(base/'Tools/rig.npz')
n=len(p);t=np.arange(n)
def g(x,s=.75):return gaussian_filter1d(x,s,axis=0,mode='nearest')
def j(k):return p[:,src.idx[k]]
def yaw(v):return np.unwrap(np.arctan2(v[:,1],v[:,0]))
def rz(q):return axis(0,0,q)
def wrapped(v):return (v+np.pi)%(2*np.pi)-np.pi
def runs(mask):
 ix=np.flatnonzero(mask)
 return np.split(ix,np.where(np.diff(ix)>1)[0]+1) if len(ix) else []
# Preserve heading changes while separating gait-frequency pelvic rotation.
hip=g(.5*(j('LeftUpLeg')+j('RightUpLeg')))
waist=unit(g(j('LeftUpLeg')-j('RightUpLeg')))
chest=unit(g(j('LeftArm')-j('RightArm')))
psi=yaw(waist);chi=psi+wrapped(yaw(chest)-psi)
q=g(.6*psi+.4*chi,4.1)
q0=q[0]
Q=np.array([[0.,1,0],[-1.,0,0],[0.,0.,1.]])
head=yaw((Q@m[:,src.idx['Head']]@Q.T)[:,:,0])+np.pi/2
lean=deform(rz(-q),unit(g(j('Neck'))-hip))
back=-lean[:,1]
pel=rz(.9*(psi-q))@axis(.18*back,-.81*waist[:,2],0)
torso=rz(.88*(chi-q))@axis(.73*back,.41*lean[:,0]-.55*chest[:,2],0)
head=rz(g(wrapped(head-q),1.3))@axis(.42*back,-.43*chest[:,2],0)
angle=q-q0
D=dict(yaw=angle,head=head,pel=pel,torso=torso,source_frames=lo+t*5.)
spine=np.array([0.,-.02848,1.03907])
# Leg length ratio in the calibrated actor and target skeletons.
source_len=np.median(length(j('LeftUpLeg')-j('LeftLeg'))+length(j('LeftLeg')-j('LeftFoot')))
target_len=length(np.diff(rig['legL'][:3],axis=0)).sum()
ratio=target_len/source_len
root=deform(rz(-q0),hip-hip[0])*ratio
root[:,2]=0.
# Handle true side stepping in the moving character frame. Long forward strides
# are unaffected. A transverse double-support reach cannot be corrected by
# widening the foot anchors after locking them; map the locomotion path first.
raw_span=deform(rz(-q),j('LeftFoot')-j('RightFoot'))[:,0]
lateral_weight=float(smooth((np.max(abs(raw_span))-.42)/.23))
lateral_scale=1.-.52*lateral_weight
if lateral_weight>0:
 dr=np.diff(root,axis=0);theta=.5*(angle[:-1]+angle[1:])
 u=deform(rz(-theta),dr)
 u[:,0]*=lateral_scale
 root[1:]=np.cumsum(deform(rz(theta),u),axis=0)
# In tight turns the toe rotates well before the ankle moves. Break the
# stance when the sole sweeps under load, including a separate trailing step.
pivot_turn=(np.ptp(angle)>np.pi/2 and length(np.diff(root,axis=0)).sum()<.6*np.ptp(angle))
if n>=33:
 angle_gap=abs(angle[32:]-angle[:-32])
 distance=np.convolve(length(np.diff(root,axis=0)),np.ones(32),'valid')
 pivot_turn=pivot_turn or bool(np.any((angle_gap>np.pi/2)&(distance<.6*angle_gap)))
feet=[]
for side,sign,label in [('L',1,'Left'),('R',-1,'Right')]:
 def reach(n):return j(label+n)
 U=deform(rz(-chi),unit(g(reach('ForeArm')-reach('Arm'),1.)))
 V=deform(rz(-chi),unit(g(reach('Hand')-reach('ForeArm'),1.)))
 swing=np.arctan2(-U[:,1],-U[:,2])
 flex=np.arctan2(-V[:,1],-V[:,2])-swing
 D['swing'+side]=.90*(swing+.10)
 D['flex'+side]=.80*(flex-.31)
 pf=g(reach('Foot'),.60);toe=g(reach('SoleToe_Estimated'),.48);heel=g(reach('SoleHeel_Estimated'),.48)
 speed=length(np.gradient(pf,axis=0))*24
 height=np.minimum(toe[:,2],heel[:,2])
 support=(speed<.83)&(height<.017)
 score=speed+np.maximum(height,0.)*16
 if pivot_turn:
  angular=abs(np.gradient(yaw(toe-heel)))*24
  score=speed+.15*angular+np.maximum(height,0.)*16
  support=(speed<.22)&(angular<1.15)&(height<.009)
 feet.append((side,sign,pf,toe,heel,height,speed,support,score))
# A low turning step can displace the foot by a full shoe length without
# lifting it far above the floor. Split a false long support only if stationary
# anchor patches before and after it disagree and the opposite foot carries load.
if not pivot_turn:
 for idx,(_,_,pf,toe,heel,height,speed,support,score) in enumerate(feet):
  angular=abs(np.gradient(yaw(toe-heel)))*24
  still=support&(speed<.18)&(angular<.85)
  other=feet[1-idx]
  for seq in runs(support):
   patches=runs(still&np.isin(t,seq))
   for left,right in zip(patches,patches[1:]):
    a,b=left[-1],right[0];cross=np.arange(a+1,b)
    if b-a<4 or not other[-2][cross].all():continue
    if length(pf[b,:2]-pf[a,:2])>.09 and np.max(angular[cross])>1.2:
     support[cross]=False
# A walk keeps one foot loaded. Infer the transition from the two independent heel/toe signals.
for i in np.flatnonzero(~(feet[0][-2]|feet[1][-2])):
 feet[int(feet[1][-1][i]<feet[0][-1][i])][-2][i]=True
S={};limits=[];contact={};rotated={};heading={};toevec={}
for side,sign,pf,toe,heel,height,speed,support,score in feet:
 leg=rig['leg'+side];sole=rig['sole'+side];a,b,c,d=leg
 A=length(b-a);B=length(c-b)
 sj=np.arctan2(heel[:,2]-toe[:,2],length((toe-heel)[:,:2]))
 # Ground tangent estimated by the recorded toe/heel pair, adapted to the rigid full-length target outsole.
 h=angle+np.clip(.59*wrapped(yaw(toe-heel)+np.pi/2-q),-.28,.28)
 if pivot_turn:h=angle+.88*wrapped(yaw(toe-heel)+np.pi/2-q)
 pitch=g(np.arctan(np.tan(sj)*.66),.90)
 pitch=np.clip(pitch,-.39,.80)
 goal=deform(rz(-q0),pf-hip)*ratio+root if lateral_weight>0 else deform(rz(-q0),pf-hip[0])*ratio
 # Express lateral motion in hip spans, leaving forward speed governed by leg lengths.
 # This separately maps the performer's hip width and leg proportions.
 width_factor=length(rig['legL'][0]-rig['legR'][0])/np.median(length(j('LeftUpLeg')-j('RightUpLeg')))
 dx=deform(rz(-q),pf-hip)[:,0]
 goal+=deform(rz(angle),np.c_[dx*(width_factor-ratio),np.full(n,.008),np.zeros(n)])
 if lateral_weight>0:
  rel=deform(rz(-angle),goal-root)
  rel[:,0]*=lateral_scale
  rel[:,0]+=sign*.023*lateral_weight
  goal=root+deform(rz(angle),rel)
 if pivot_turn:goal+=deform(rz(angle),[sign*.017,0.,0.])
 anchors=np.flatnonzero(support)
 for run in runs(support):
  mid=run[np.argmin(score[run])]
  h[run]=np.median(h[run])*.50+h[mid]*.50
 # Interpolate heading residual over swing only, preserving its measured yaw.
 h0=h.copy()
 for run in runs(~support):
  if run[0]>0 and run[-1]<n-1:
   l=run[0]-1;r=run[-1]+1;w=smooth((run-l)/(r-l))
   h[run]=.7*((1.-w)*h[l]+w*h[r])+.3*h0[run]
 heading[side]=h
 world=rz(h)@axis(pitch,0.,0.)
 rot=sole@inv(world);rotated[side]=rot
 floor=rot[:,:,2].min(1)
 flight=np.where(support,0.,np.maximum(.003,g(np.maximum(0.,height+.009),.55)*ratio))
 mask=contact[side]=(rot[:,:,2]-floor[:,None]+flight[:,None])<=.002
 # Hard stance with heel-to-toe rolling. Accumulate the swept displacement of the lowest sole patch.
 rough=np.linspace(-.41,.81,2441);pts=sole@inv(axis(rough,0,0))
 dr=np.cumsum(pts[:,:,2].min(1))*(rough[1]-rough[0]);dr-=np.interp(0.,rough,dr)
 roll=deform(rz(h),np.c_[np.zeros(n),np.interp(pitch,rough,dr),np.zeros(n)])
 delta=np.zeros_like(goal)
 for run in runs(support):
  mid=run[np.argmin(np.abs(pitch[run])+score[run]*.3)]
  ref=goal[mid]-roll[mid]
  tangent=roll[run].copy()
  for k,i in enumerate(run[:-1]):
   overlap=mask[i]&mask[i+1]
   if overlap.any():
    e=rot[i,overlap,:2]-rot[i+1,overlap,:2]
    tangent[k+1:,:2]+=.5*(e.min(0)+e.max(0))-(tangent[k+1,:2]-tangent[k,:2])
  delta[run]=ref+tangent-(tangent[run==mid]-roll[mid])-goal[run]
 # Equal rule on every flight interval, with no labelled footfall times.
 for run in runs(~support):
  l=max(0,run[0]-1);r=min(n-1,run[-1]+1)
  w=smooth((run-l)/(r-l))[:,None]
  delta[run]=(1.-w)*delta[l]+w*delta[r]
 goal+=delta
 goal[:,2]=-floor+flight
 H=deform(pel,a-spine)+spine
 hipW=deform(rz(angle),H)+root
 cap=goal[:,2]+np.sqrt(np.maximum(.015,(A+B)**2-length((goal-hipW)[:,:2])**2))-hipW[:,2]
 limits.append(cap)
 S[side]=(H,hipW,goal,A,B)
 D['foot'+side]=rz(-angle)@world
 D['goal'+side]=goal;D['flight'+side]=flight
 toevec[side]=deform(world,d-c)
# Shared vertical motion follows source acceleration up to measured extension limits.
cap=np.minimum(*limits)
target=np.minimum(-.009+ratio*(hip[:,2]-np.percentile(hip[:,2],75)),cap-.003)
for _ in range(4):target=np.minimum(g(target,.75),cap-.002)
P0=target*1000
fl=np.array([D['flight'+s]for s in 'LR'])*1000
free=fl>1e-4
goal0=np.array([D['goal'+s]for s in 'LR'])*1000
hips=np.array([S[s][1] for s in 'LR'])*1000
toe0=np.array([toevec[s]for s in 'LR'])*1000
A,B=np.array([[s[3],s[4]] for s in S.values()]).T[:,:,None]*1000
scale=np.array([7.,26.,10.]);hscale=4.
def d2(x):
 y=x[...,2:]-2*x[...,1:-1]+x[...,:-2]
 adj=np.zeros_like(x);adj[...,:-2]+=y;adj[...,1:-1]-=2*y;adj[...,2:]+=y
 return (y*y).sum(),adj
def energy(w):
 p=P0.copy();p+=w[:n]*hscale
 T=goal0.copy();T[free]+=w[n:].reshape((-1,3))*scale
 delta=T-hips;delta[:,:,2]-=p
 co=((delta*delta).sum(2)-A*A-B*B)/(2*A*B)
 q=np.degrees(np.arccos(co.clip(-.99,.99998)))
 J=(-180/np.pi)/(A*B*np.sqrt(1.-co.clip(-.99,.99998)**2))
 q+=J*A*B*np.maximum(0.,co-.99998)
 loss=(w*w).sum();grad=w.copy()
 f,qp=d2(q)
 loss+=f/1.02**2;qp/=1.02**2
 dq=np.diff(q,axis=1);ex=dq-dq.clip(-6.9,6.9)
 loss+=(ex*ex).sum()/.33**2
 qp[:,1:]+=ex/.33**2;qp[:,:-1]-=ex/.33**2
 err=np.minimum(q-(5.8),0.)
 loss+=(err*err).sum()/.65**2;qp+=err/.65**2
 gt=delta*(qp*J)[:,:,None]
 gp=-gt[:,:,2].sum(0)
 f,j=d2(p);loss+=f/.83**2;gp+=j/.83**2
 for t,bound in ((T,10.),(T+toe0,7.)):
  f,j=d2(t.transpose(0,2,1))
  dv=t[:,2:]-2*t[:,1:-1]+t[:,:-2];m=np.linalg.norm(dv,axis=2)
  ex=np.maximum(0.,m-18.);loss+=(ex*ex).sum()/2.6**2
  y=dv*(ex/(2.6**2*np.maximum(1e-9,m)))[:,:,None]
  gt[:,2:]+=y;gt[:,1:-1]-=2*y;gt[:,:-2]+=y
  loss+=f/bound**2;gt+=j.transpose(0,2,1)/bound**2
 grad[:n]+=gp*hscale
 grad[n:]+=(gt[free]*scale).ravel()
 return .5*loss,grad
bounds=[(-5.,5.)]*n
for f in fl[free]:
 bounds.extend([(-2.,2.),(-3.,3.),(max(-3.5,(max(2.6,.52*f)-f)/scale[2]),2.4)])
res=minimize(energy,np.zeros(len(bounds)),method='L-BFGS-B',jac=True,bounds=bounds,options=dict(maxiter=750,ftol=1e-9))
assert np.isfinite(res.x).all()
root[:,2]=P0*.001+res.x[:n]*(hscale*.001)
shift=np.zeros_like(goal0);shift[free]=res.x[n:].reshape((-1,3))*scale*.001
# Broad phase on the final rolling outsole and ankle centres. Safe takes are exact pass-throughs.
pred=goal0*.001+shift
before=[rotated[side]+pred[i,:,None]for i,side in enumerate('LR')]
before_sole=min(cdist(a,b).min()for a,b in zip(*before))
before_ankle=float(length((pred[0]-pred[1])[:,:2]).min())
# Project conflicting trajectories in the instantaneous transverse direction. Each
# stance is one rigid horizontal translation, irrespective of local heading changes.
foot_correction=np.zeros_like(pred)
# The shoe counter and distal shank can strike as one foot swings above
# the planted sole. Bound both with a vertical capsule around the ankle,
# scaled by the actual boot width; leave pure vertically separated steps alone.
boot_width=max(float(np.ptp(rig['sole'+side][:,0]))for side in 'LR')
ankle_delta=abs(pred[0]-pred[1])
heel_shank_gap=length(np.c_[ankle_delta[:,:2],np.maximum(0.,ankle_delta[:,2]-.21)]).min()
if before_sole<.012 or before_ankle<.065 or heel_shank_gap<.98*boot_width:
 lateral=deform(rz(angle),[1.,0.,0.])[:,:2]
 d=deform(rz(-angle),pred[0]-pred[1])
 zones=[];cols=[]
 for i,side in enumerate('LR'):
  # The stance interval shares one unknown. Swing flexes independently under a
  # world-space acceleration penalty; negative steps and crossovers are excluded.
  for run in list(runs(~free[i]))+[[u]for u in np.flatnonzero(free[i])]:
   col=np.zeros((2,n,2));col[i,run]=unit(lateral[run].mean(0))*(1-2*i)
   cols.append(col)
  points=rotated[side]@rz(angle)
  zones.append((-1 if i==0 else 1)*points[:,:,0])
 Bmap=np.stack(cols,axis=-1)
 # The support polygon and a padded shank radius bound the clearance. Only
 # longitudinally overlapping soles require a transverse separation constraint.
 width=sum(np.maximum(.045,v.max(1))for v in zones)+.017
 width=np.minimum(width,.128)
 separation=(width+.003)*smooth((.290-abs(d[:,1]))/.125)
 close=separation>.003
 C=((Bmap[0]-Bmap[1])*lateral[:,:,None]).sum(1)[close]
 rhs=(separation-d[:,0])[close]
 Bacc=np.diff(Bmap,n=2,axis=1)
 Z=(Bmap*np.where(free,1.,1.45)[:,:,None,None]).reshape((-1,len(cols)))
 J=Bacc.reshape((-1,len(cols)))
 Hess=Z.T@Z+14.**2*(J.T@J)
 P=np.linalg.solve(Hess,C.T)
 dual=C@P
 def contact_loss(x):
  u=dual@x
  return float(.5*u@x-rhs@x),u-rhs
 sol=minimize(contact_loss,np.zeros(len(rhs)),method='L-BFGS-B',jac=True,bounds=[(0.,None)]*len(rhs),options=dict(maxiter=800,ftol=1e-14,gtol=1e-10))
 assert np.isfinite(sol.x).all()
 foot_correction[:,:,:2]=Bmap@(P@sol.x)
 shift+=foot_correction
 # Maintain a feasible common pelvis on both adjusted ankle targets.
 height_caps=[]
 for i,side in enumerate('LR'):
  H,W,goal,li,lj=S[side];v=goal+shift[i]-W
  height_caps.append(v[:,2]+np.sqrt(np.maximum(.002,(li+lj)**2-length(v[:,:2])**2))-.0011)
 cap=np.minimum(*height_caps)
 relief=np.minimum(cap-root[:,2],0.)
 for _ in range(6):relief=np.minimum(g(relief,.95),relief)
 root[:,2]+=relief
D['root']=root;stats={};soles=[]
for idx,side in enumerate('LR'):
 sign=1-2*idx
 H,W,goal,A,B=S[side]
 goal+=shift[idx]
 D['flight'+side]+=shift[idx,:,2]
 V=deform(rz(-angle),goal-root)-H;u=unit(V);d=length(V)
 radius=(d*d+A*A-B*B)/(2*d)
 pole=deform(rz(.55*(heading[side]-angle)+sign*.036),[0,-1.,0])
 pole=unit(pole-u*(pole*u).sum(1)[:,None])
 K=H+u*radius[:,None]+pole*np.sqrt(np.maximum(0.,A*A-radius**2))[:,None]
 U=unit(K-H);Z=unit(H+V-K)
 D['thigh'+side]=U;D['shin'+side]=Z;D['K'+side]=K
 gap=length(deform(rz(angle),H+A*U+B*Z)+root-goal)
 bend=np.degrees(np.arccos((U*Z).sum(1).clip(-1,1)))
 foot=D['foot'+side]
 df=R.from_matrix(inv(foot[:-1])@foot[1:]).magnitude()
 soleWorld=rotated[side]+goal[:,None,:];soles.append(soleWorld)
 mask=contact[side]
 slip=length(np.diff(soleWorld[:,:,:2],axis=0))[mask[1:]&mask[:-1]]
 stats[side]=dict(ik_error_mm=float(gap.max()*1e3),peak_knee_deg=float(bend.max()),knee_delta_deg=float(abs(np.diff(bend)).max()),peak_foot_delta_deg=float(np.degrees(df.max())),slip_mm=float(slip.max()*1.e3),lift_mm=float(D['flight'+side].max()*1.e3),min_z_mm=float(soleWorld[:,:,2].min()*1.e3),support_runs=[[int(r[0]),int(r[-1])] for r in runs(mask.any(1))])
 print(side,stats[side])
both=~(contact['L'].any(1)|contact['R'].any(1))
pair=np.array([cdist(l,r).min() for l,r in zip(*soles)])
stats.update(airborne=np.flatnonzero(both).tolist(),min_shoe_distance_mm=round(pair.min()*1000,2),min_knee_distance_mm=round(length(D['KL']-D['KR']).min()*1000,2),peak_yaw_change_deg=round(np.max(np.abs(np.degrees(np.diff(angle)))),2),source=str(src.path),sha256=src.sha,script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),source_range=[lo,hi],fps=24,output_frames=n,end_yaw_deg=np.rad2deg(angle[-1]),end_m=root[-1].tolist(),leg_length_ratio=ratio,solver=res.message,iterations=res.nit)
stats.update(width_factor=width_factor,original_path_m=float(length(np.diff(hip[:,:2],axis=0)).sum()),path_m=float(length(np.diff(root[:,:2],axis=0)).sum()))
stats['separation']={'counter_guard_mm':float(.98*boot_width*1000),'pivot_turn':bool(pivot_turn),'transverse_weight':lateral_weight,'transverse_scale':lateral_scale,'peak_abduction_difference':float(max(D['thighL'][:,0]-D['thighR'][:,0])),'original_sole_mm':float(before_sole*1000),'original_ankle_mm':before_ankle*1000,'peak_translation_mm':float(length(foot_correction).max()*1000)}
print(stats)
assert all(np.isfinite(a).all()for a in D.values())
assert np.allclose(D['source_frames'],np.arange(lo,hi+1,5)) and len(root)==150
assert abs(angle[0])<1e-8 and not both.any()
stats.update(origin="RAI Institute and Boston Dynamics, HOLD",license="CC BY 4.0",url="https://github.com/rai-opensource/hold/tree/main/data/bvh/100_percent_scale",source_fps=1./src.dt,source_step=5,source_indices_zero_based=True,rig_sha256=hashlib.sha256((base/'Tools/rig.npz').read_bytes()).hexdigest(),derived_from="V56.1/Tools/stride56.py")
final_local=(root-root[-1])@rz(angle[-1])
stats['initial_xyz_relative_to_end_m']=final_local[0].tolist()
stats['start_deg_relative_to_end']=float(np.rad2deg(-angle[-1]))
out=base/'Tools/approach.npz'
np.savez_compressed(out,**D)
stats['motion_sha256']=hashlib.sha256(out.read_bytes()).hexdigest()
(base/'Audit/approach.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),'utf8')
