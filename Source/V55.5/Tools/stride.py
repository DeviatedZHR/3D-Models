"""Retarget five captured steps using the resting shoe surface, with toe/heel roll and leg-length constraints."""
from pathlib import Path
import sys,json
base=Path(__file__).resolve().parents[1]
motion=base.parent/'V49/Motion';sys.path.insert(0,str(motion))
from bvh385 import Bvh,R,np,smooth,unit,axis,deform,inv,length
from scipy.ndimage import gaussian_filter1d
src=Bvh(motion/'sources/hold/S0_normal_walk_0.bvh')
assert src.sha=='eeb5177978352827450be7f8612c039cfad2b36a1d3bb054136a91b8fbbb762b'
p,m=src.fk(0,1020)
p=p[:,:,[1,0,2]]*[1,-1,1]
rig=np.load(base/'Tools/rig.npz')
D={};i=np.arange(172)
u=np.minimum(617,180+5.*np.maximum(i-3,0));blend=smooth((u-375)/30)
def g(a,k=.68):return gaussian_filter1d(a,k,axis=0,mode='nearest')
def ramp(t,a,b):return smooth((t-a)/(b-a))
def gate(t,a,b,c,d):return ramp(t,a,b)-ramp(t,c,d)
def sample(key):
 a=p[:,src.idx[key]];q=u.astype(int)
 return g((1-blend[:,None])*a[q]+blend[:,None]*(a[q+383]-[-.0966,-3.9123,.0007]),.61)
def joint(n):
 if n[0] in 'LR':n=('Left' if n[0]=='L' else 'Right')+n[1:]
 return sample(n)
L=joint('LUpLeg');Rr=joint('RUpLeg');center=.5*(L+Rr);hip=unit(L-Rr)
chest=unit(joint('LArm')-joint('RArm'))
def diff(a):return a-a[0]
active=gate(i,0,12,71,91);walk=gate(i,1,16,69,88)
D['arm_envelope']=gate(i,0,12,68,90)
D['src_t']=u;D['cross']=blend
for k,a in [('hips',hip),('chest',chest),('torso',unit(joint('Neck')-center)),('neck',unit(joint('Head')-joint('Neck')))]:D[k]=diff(a)*active[:,None]
# Avoid carrying the source actor's lateral drift into the destination stance.
x=diff(center[:,0])-.030*ramp(i,23,35)+.012*ramp(i,40,46)-.004*ramp(i,51,56)+.007*ramp(i,61,71)
x=(x-.5*(x[0]+x[1]))*.88*gate(i,0,7,73,87)
stride=.775
y=(diff(center[:,1])-.080*gate(i,1,29,65,91))*stride
# Scale the forward displacements around the stationary start and end contacts.
end=-2.325*stride
y=y*gate(i,0,6,68,87)+end*ramp(i,68,87)
y=g(y,.9)
y=np.minimum.accumulate(y);y[0]=0.;y=np.maximum(y,end)
root=np.stack([x,y,np.zeros_like(y)],1)
pel=axis(0.,-D['hips'][:,2]*.54,D['hips'][:,1]*.71)
D['pel']=pel
D['timeline']=i
spine=np.array([0,-.02848,1.03907])
limits=[];S={}
for side,sg in [('L',1),('R',-1)]:
 leg=rig['leg'+side];sole=rig['sole'+side]
 hip0,knee0,ank0,toe0=leg
 upper=length(knee0-hip0);lower=length(ank0-knee0)
 pk=joint(side+'Leg');pf=joint(side+'Foot');toe=joint(side+'SoleToe_Estimated');heel=joint(side+'SoleHeel_Estimated')
 def elev(a):return np.arctan2(-a[:,1],-a[:,2])
 for n,k,j in [('upper','ForeArm','Arm'),('lower','Hand','ForeArm')]:
  v=unit(joint(side+k)-joint(side+j));D[side+n]=elev(v);D[side+n+'x']=v[:,0]
 D[side+'clav']=diff(joint(side+'Arm')[:,2]-joint('Neck')[:,2])
 # Timing comes from heel and toe estimates on the two source takes.
 ranges=([(266,290,356,373,.56,-1.276*stride),(402,429,483,499,.52,-2.286*stride)] if side=='L' else
         [(219,230,283,300,.78,-.632*stride),(333,359,420,436,.59,-1.856*stride),(469,495,536,553,.50,end)])

 # Match both feet to the final rest pose. Retain the toe-to-heel delay at mid-stride.
 angles=np.zeros(len(i));flight=angles.copy();travel=angles.copy();cross=angles.copy()
 prev=0.;px=0.
 for ct,(a,b,c,d,pitch,goal) in enumerate(ranges):
  if ct==len(ranges)-1:goal=end
  swing=gate(u,a,b+8,c-4,d)
  toe_angle=np.arctan2(heel[:,2]-toe[:,2],length((toe-heel)[:,:2]))
  theta=np.clip(toe_angle*pitch,-.196,.514)
  # Final left step uses one extra swing sample and a softer heel-first roll.
  if side=="L" and ct==1:theta=np.interp(u-5*ramp(u,b+6,c-9),u,theta)-.062*gate(u,c-20,c-6,c,d)
  angles+=theta*gate(u,a,a+18,c-6,d)
  rise=np.minimum(toe[:,2],heel[:,2])+.011
  flight+=np.maximum(.009,rise*.415+.005)*gate(u,b,b+12,c-10,c)
  # Parameterize swing from the captured ankle, omitting rolling displacement at contacts.
  sample_y=lambda j:np.interp(j,u,pf[:,1])
  q=np.clip((pf[:,1]-sample_y(b))/(sample_y(c)-sample_y(b)),0.,1.)
  q=q*gate(u,b-1,b+7,c-4,c)+ramp(u,c-4,c)
  q=.84*q+.16*ramp(u,b,c)
  travel+=(goal-prev)*q;prev=goal
  val=(0 if ct==len(ranges)-1 else -.016*sg)
  cross+=(val-px)*ramp(u,b,c);px=val
  cross+=sg*.013*gate(u,b,b+10,c-14,c)
 angles=g(angles,.83)
 Q=axis(angles,0,0)
 rot=sole@inv(Q);lo=rot[:,:,2].min(1)
 # Integrate the ground tangent of the active contact point to model shoe roll.
 rough=np.linspace(-.27,.63,2701);pts=sole@inv(axis(rough,0,0))
 j=np.argmin(pts[:,:,2],axis=1)
 h=pts[np.arange(len(j)),j,2]
 disp=np.cumsum(h)*(rough[1]-rough[0]);disp-=np.interp(0.,rough,disp)
 roll=np.interp(angles,rough,disp)
 goal=np.array([ank0]*len(i))
 goal[:,0]+=cross;goal[:,1]+=travel+roll
 goal[:,2]=ank0[2]+lo[0]-lo+flight
 # Discrete rolling contact: recenter around the no-pitch pose so both edges
 # of the loaded patch share the residual tangential error equally.
 contact=(rot[:,:,2]-lo[:,None]+flight[:,None])<=.002
 dy=np.diff(rot[:,:,1]+goal[:,None,1].astype(float),axis=0)
 err=np.zeros(len(i))
 for t,shared in enumerate(contact[:-1]&contact[1:]):
  if shared.any():err[t+1]=err[t]-.5*(dy[t,shared].min()+dy[t,shared].max())
 for run in np.split(np.flatnonzero(contact.any(1)),np.where(np.diff(np.flatnonzero(contact.any(1)))!=1)[0]+1):
  if len(run):goal[run,1]+=err[run]-err[run[np.argmin(np.abs(angles[run]))]]
 H=deform(pel,hip0-spine)+spine+root
 Lxy=length((goal-H)[:,:2])
 cap=goal[:,2]+np.sqrt(((upper+lower)**2-Lxy**2).clip(.05,None))-H[:,2]
 limits.append(cap)
 S[side]=H,goal,leg,upper,lower
 D['angle'+side]=angles;D['goal'+side]=goal;D['flight'+side]=flight
# Follow the captured vertical acceleration within a common feasible hip envelope.
limit=np.minimum(*limits);weight=gate(i,0,11,74,88)
znom=weight*(-.006+.63*(center[:,2]-center[0,2]))
target=np.minimum(znom,limit-.003*weight)
for _ in range(4):target=np.minimum(g(target,.72),limit-.0014*weight)
root[:,2]=target*gate(i,0,4,83,90)
# Inverse-kinematic smoothing on free swing translations and pelvis height.
# Stance translations and shoe rotations stay hard-locked to the rolling solution.
from scipy.optimize import minimize
n=92
P0=root[:n,2].copy()*1000
fl=np.array([D['flight'+s][:n] for s in 'LR'])*1000
free=fl>1e-4
assert not np.any(free[0]&free[1])
goal0=np.array([D['goal'+s][:n] for s in 'LR'])*1000
hips=np.array([S[s][0][:n] for s in 'LR'])*1000
toe0=np.array([deform(axis(D['angle'+s][:n],0,0),rig['leg'+s][3]-rig['leg'+s][2]) for s in 'LR'])*1000
A,B=np.array([[s[3],s[4]] for s in S.values()]).T[:,:,None]*1000
# Millimetres; scale independent coordinates to keep the constrained solve conditioned.
scale=np.array([4.,29.,9.]);hscale=3.
def d2(x):
 y=x[...,2:]-2*x[...,1:-1]+x[...,:-2]
 adj=np.zeros_like(x);adj[...,:-2]+=y;adj[...,1:-1]-=2*y;adj[...,2:]+=y
 return (y*y).sum(),adj
def energy(w):
 p=P0.copy();p[4:86]+=w[:82]*hscale
 T=goal0.copy();T[free]+=w[82:].reshape((-1,3))*scale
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
 err=np.minimum(q-(5.7*weight[:n]+.75),0.)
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
 grad[:82]+=gp[4:86]*hscale
 grad[82:]+=(gt[free]*scale).ravel()
 return .5*loss,grad
bounds=[(-4.,4.)]*82
for f in fl[free]:
 bounds.extend([(-2.,2.),(-3.2,3.2),(max(-2.,(max(2.4,.45*f)-f)/scale[2]),2.)])
res=minimize(energy,np.zeros(len(bounds)),method='L-BFGS-B',jac=True,bounds=bounds,options=dict(maxiter=450,ftol=1e-10))
print('IK smooth',res.message,res.nit)
assert res.success and np.isfinite(res.x).all()
root[4:86,2]+=res.x[:82]*(hscale*.001)
shift=np.zeros_like(goal0);shift[free]=res.x[82:].reshape((-1,3))*scale*.001
for idx,sd in enumerate('LR'):
 D['goal'+sd][:n]+=shift[idx]
 D['flight'+sd][:n]+=shift[idx,:,2]

D['root']=root
print('root',root.min(0),root.max(0))
for side,sg in [('L',1),('R',-1)]:
 H,goal,leg,upper,lower=S[side];H[:,2]+=root[:,2]
 hip0,knee0,ank0,toe0=leg
 v=goal-H;d=length(v);along=unit(v)
 # A knee pole independent of the pelvis orientation avoids flips near extension.
 pole=np.array([sg*.051,-1.,0.])[None]+D['hips'][:,[1,0,2]]*[.38,0,0]
 pole=unit(pole-along*np.sum(pole*along,axis=1,keepdims=True))
 z1=(d**2+upper**2-lower**2)/(2*d)
 radius=np.sqrt(np.maximum(0.,upper**2-z1**2))
 K=H+along*z1[:,None]+pole*radius[:,None]
 D['K'+side]=K;D['H'+side]=H
 D['thigh'+side]=unit(K-H);D['shin'+side]=unit(goal-K);D['foot'+side]=axis(D['angle'+side],0,0)
 knee=np.degrees(np.arccos(np.clip(np.sum(D['thigh'+side]*D['shin'+side],1),-1,1)))
 print(side,'knee',knee[:93].round(1),'reach err mm',np.max(d-upper-lower)*1000,'highest step',max(D['flight'+side])*1000)
np.savez_compressed(base/'Tools/walk.npz',**D)
(base/'Audit/source.json').write_text(json.dumps(dict(file=str(src.path),sha=src.sha,first=[180,405],second=[758,1000],blend=[375,405],frame_rate=24,source_hz=120,step_scale=stride,displacement_m=-end),indent=2),'utf8')
