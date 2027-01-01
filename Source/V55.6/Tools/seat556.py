"""CMU sec. 14_31, second seated cycle. Generate 24 Hz body targets in the V53.7 frame.
Source motion, end pose anthropometry and unmodified sole calibration are all read-only.
"""
from pathlib import Path
import sys,json
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
base=Path(__file__).resolve().parents[1]
proj=base.parent
sys.path.insert(0,str(proj/'V49/Motion'))
from bvh385 import Bvh,axis,deform,unit,length,frame,smooth
src=Bvh(proj/'V49/Motion/sources/cmu/14_31.bvh')
rig=np.load(proj/'V55.5/Tools/rig.npz')
ref=json.loads((proj/'V53.9/Audit/pose539.json').read_text('utf8'))
stand=np.asarray(ref['data']['170']['joints'])/1000.
seated=np.asarray(ref['data']['160']['joints'])/1000.
def hipank(p):return p[19]-p[21]
goal=hipank(seated)-hipank(stand)
n=136
i=np.arange(n)
down=np.array([0.,0.,-1.]);spine=stand[0]
def ease(a,b):return smooth((i-a)/(b-a))
def gate(a,b,c,d):return ease(a,b)-ease(c,d)
def blur(field,s=1.):return gaussian_filter1d(field,s,axis=0,mode='nearest')
def limits(a):return [round(float(a.min()),6),round(float(a.max()),6)]
def describe(a):return {'range':limits(a),'peak_frame_delta':float(abs(np.diff(a)).max())}
t0,t1=1200,1920
P,M=src.fk(t0,t1+1)
def j(k):return P[:,src.idx[k]]
x=np.mean(unit(j('LeftUpLeg')-j('RightUpLeg'))+unit(j('LeftArm')-j('RightArm')),0)
C=frame(x*np.array([1,0,1]),np.array([0,1,0]))
leg=np.median(length(j('LeftUpLeg')-j('LeftLeg'))+length(j('LeftLeg')-j('LeftFoot')))
scale=(length(rig['legL'][0]-rig['legL'][1])+length(rig['legL'][1]-rig['legL'][2]))/leg
# Preserve transition cadence. Shorten sustained sitting while compensating for the foot shuffles.
T=[5,34,51,69,87,103,117,130]
S=[1200,1345,1440,1618,1710,1790,1860,1920]
times=PchipInterpolator(T,S)(np.clip(i,5,130))
def take(v):return blur(PchipInterpolator(np.arange(t0,t1+1),blur(v,2.2))(times),.80)
def pt(k):return take((j(k)-j('Hips')[0])@C)*scale
H=(pt('LeftUpLeg')+pt('RightUpLeg'))*.5
A=(pt('LeftFoot')+pt('RightFoot'))*.5
v=H-A
def pp(v):return np.arctan2(-v[:,1],v[:,2])
def swing(v):return np.arctan2(-v[:,1],-v[:,2])
a=pp(pt('Neck')-H);b=pp(pt('Head:End')-pt('Neck'))
pitch=pp(take((C.T@M[:,src.idx['Hips']]@C)[:,:,2]))
reach=gate(5,23,112,130)
f=gate(5,20,113,130)
settle=gate(29,45,95,110)
active=gate(7,26,111,127)
low=np.mean(H[55:85,2])
high=np.mean(H[[0,1,-1,-2],2])
drop=blur(np.clip((high-H[:,2])/(high-low),0.,1.)*f,.95)
# Hold a stable seat height after weight transfer.
drop=drop*(1-.90*settle)+settle*.90
ratio=np.clip((v[:,1]-.026)/.266,0.,1.)
depth=blur(.615*drop+.385*ratio*active,1.18)
depth=depth*(1-settle)+settle
drift=blur(.0075*np.tanh((v[:,0]+.009)*17.)*active,1.75)
# The spine and head track the recorded lean, without carrying the actor's downward scan into the idle pose.
torso_pitch=blur((a*.73+pitch*.12)*f,1.15)
head_pitch=blur((a*.54+b*.30-.042)*f,1.28)
across=unit(pt('LeftArm')-pt('RightArm'))
twist=blur(np.clip(across[:,1]*.22,-.068,.068)*active,1.55)
roll=blur(np.clip(-across[:,2]*.37,-.048,.048)*active,1.35)
ends=gate(5,10,125,130)
torso_pitch*=ends;head_pitch*=ends;roll*=ends;twist*=ends
torso=axis(0.,roll,twist)@axis(torso_pitch,0,0)
head=axis(0.,-.28*roll,.8*twist+.045*settle)@axis(head_pitch,0,0)
pel_angle=blur((pitch*.237+.037*settle)*reach,1.27)
pel_angle*=ends
pel=axis(pel_angle,0,0)
# Counterbalance at lift-off. Motion is kept in the local chair frame of the PMX body.
y=goal[1]*depth-.057*np.maximum(0.,torso_pitch)*reach
z=goal[2]*drop
rest_center=.5*(rig['legL'][0]+rig['legR'][0])
# Filter angular launch and landing in knee space, where the straight-leg singularity would amplify vertical noise.
h0,k0,a0,_=rig['legL'];l0=length(h0-k0);l1=length(k0-a0)
d0=a0-h0;d1=d0-np.c_[drift,y,z]
def kneeang(v):return np.arccos(np.clip((length(v)**2-l0*l0-l1*l1)/(2*l0*l1),-1,1))
q0=kneeang(d0);q1=kneeang(d1)
q=q0+(blur(q1,1.78)-q0)*ends
zs=d0[2]+np.sqrt(np.maximum(0,l0*l0+l1*l1+2*l0*l1*np.cos(q)-length(d1[:,:2])**2))
w=1.-gate(23,31,97,108)
z=z*(1.-w)+zs*w
d=np.c_[drift*ends,y*ends,z]
d[ends==0]=0.
root=d-(deform(pel,rest_center-spine)-(rest_center-spine))
D=dict(root=root,yaw=np.zeros(n),pel=pel,torso=torso,head=head,source_times=times,seat_weight=settle)
summary={'file':str(src.path),'sha256':src.sha,'source_hz':1/src.dt,'source_frames':src.count,'take':S,'output':T,'fps':24,'frames':n,'root_m':[limits(v)for v in root.T],'torso_pitch_deg':describe(np.degrees(torso_pitch)),'head_pitch_deg':describe(np.degrees(head_pitch)),'pelvis_pitch_deg':describe(np.degrees(pel_angle)),'legs':{}}
for s,label,sg in [('L','Left',1),('R','Right',-1)]:
 h0,k0,a0,t0_=rig['leg'+s]
 h=deform(pel,h0-spine)+spine+root
 u,l=length(k0-h0),length(a0-k0)
 q=a0-h;d=length(q);norm=unit(q)
 bend=k0-h0
 pole=unit(bend-unit(a0-h0)*np.dot(bend,unit(a0-h0)))
 side=sg*.012*reach
 direction=unit(pole+np.c_[side,np.zeros(n),np.zeros(n)])
 pole=unit(direction-norm*np.sum(direction*norm,axis=-1)[:,None])
 # The reference idle pole includes only a tiny sagittal bend. Preserve it at both endpoints.
 along=(u*u+d*d-l*l)/(2*d)
 height=np.sqrt(np.maximum(0.,u*u-along*along))
 k=h+norm*along[:,None]+pole*height[:,None]
 k[:6]=k0;k[130:]=k0
 thigh=unit(k-h);shin=unit(a0-k)
 D['thigh'+s]=thigh;D['shin'+s]=shin
 D['foot'+s]=np.tile(np.eye(3),(n,1,1))
 upper=swing(pt(label+'ForeArm')-pt(label+'Arm'))
 lower=swing(pt(label+'Hand')-pt(label+'ForeArm'))
 # Keep the forearms in front of the bent thighs. Preserve captured elbow phase and side asymmetry.
 flex=blur(np.clip(.49*(lower-upper-.46),0,1.08)*reach+.30*drop,.98)
 upper_rel=blur(.151*drop+.19*(upper+.30)*reach+.185*torso_pitch,.97)
 D['swing'+s]=upper_rel*ends
 D['flex'+s]=flex*ends
 ankle=h+thigh*u+shin*l;err=length(ankle-a0)
 knee=np.degrees(np.arccos(np.clip(np.sum(thigh*shin,axis=-1),-1,1)))
 summary['legs'][s]={'knee_deg':describe(knee),'ankle_peak_error_mm':float(err.max()*1000.),'seat_hip_knee_ankle_m':[h[65].tolist(),k[65].tolist(),a0.tolist()],'swing_deg':describe(np.degrees(upper_rel)),'flex_deg':describe(np.degrees(flex)),'reach_margin_mm':float((u+l-d).min()*1000)}
 assert np.max(err)<1.e-6
for key,val in D.items():
 assert np.isfinite(val).all()
 if key not in ['source_times','seat_weight']:
  assert np.max(np.abs(val[:6]-val[0]))<1e-8,key
  assert np.max(np.abs(val[130:]-val[0]))<1e-8,key
print(json.dumps(summary,ensure_ascii=False,indent=1))
np.savez_compressed(base/'Tools/seat.npz',**D)
(base/'Audit/seat556.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')

