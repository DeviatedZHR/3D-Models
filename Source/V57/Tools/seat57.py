"""Continuous 120 Hz source window. No time-correction knots. Calibrated on P1's chair and standing rig."""
from pathlib import Path
import numpy as np,sys,json
from scipy.ndimage import gaussian_filter1d
from scipy.interpolate import PchipInterpolator
base=Path(__file__).resolve().parents[1];project=base.parent
sys.path.insert(0,str(project/'V49/Motion'))
from bvh385 import Bvh,axis,deform,unit,length,frame,smooth
src=Bvh(project/'V49/Motion/sources/cmu/14_32.bvh')
rig=np.load(base/'Tools/rig.npz')
ref=np.load(project/'V55.6/Tools/seat.npz')
a,b,key=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
p,m=src.fk(a,b+1);p=p[::5]
def g(t,s=.95):return gaussian_filter1d(t,s,axis=0,mode='nearest')
def j(n):return g(p[:,src.idx[n]])
mid=(j('LeftUpLeg')+j('RightUpLeg'))/2
top,low=np.percentile(mid[:,1],[92,12])
sit=g(np.clip((top-mid[:,1])/(top-low),0,1))
leg=unit(j('LeftLeg')+j('RightLeg')-2*mid)
across=unit(j('LeftArm')-j('RightArm'))
forward=unit(np.cross(across,[0.,1.,0.]))
def lean(v):return np.arctan2((v*forward).sum(1),v[:,1])
pitch=lean(j('Neck')-mid);nod=lean(j('Head:End')-j('Neck'))
if np.median((leg*forward).sum(1)[sit>.9])<0:pitch=-pitch;nod=-nod
n=len(p)
# Convert vertical and thigh signals to height and depth in the target chair.
contact=smooth((sit-.86)/.117)
stroke=sit+(1.-sit)*contact
gate=smooth(sit/.115)
thigh=np.clip(np.arccos(-leg[:,1])/1.50,0.,1.)
depth=g(.68*stroke+.32*thigh*gate)
depth+=(1.-depth)*contact
tilt=g(np.clip(pitch*.79,-.14,.625))*gate
# The chair limits lateral movement. Retain the tilt of the actor's spine, shoulder line and head.
roll=-.032*np.tanh(5.*across[:,1])*gate
torso=axis(tilt,0,0)@axis(0,roll,0)
head=axis(g(.52*tilt+.22*nod*gate),-.42*roll,0)
pel=axis(.155*tilt,0,0)
root=np.zeros((n,3))
root[:,1]=.332*depth-.053*np.maximum(tilt,0)
root[:,2]=-.326*g(stroke)
h0,k0,a0,_=rig['legL'];A=length(h0-k0);B=length(k0-a0)
h0=(rig['legL'][0]+rig['legR'][0])*.5
spine=np.array([0.,-.02848,1.03907])
root-=deform(pel,h0-spine)-(h0-spine)
D=dict(root=root,yaw=np.zeros(n),torso=torso,head=head,pel=pel,seat_weight=contact,drop=stroke)
for label,lr,sg in [('Left','L',1),('Right','R',-1)]:
 h,k,t,_=rig['leg'+lr];H=spine+deform(pel,h-spine)+root
 u=unit(t-H);d=length(t-H)
 v=unit(k-h-unit(t-h)*np.dot(k-h,unit(t-h)))+[sg*.012,0.,0.]
 v=unit(v-u*np.sum(v*u,axis=1)[:,None])
 x=(A*A-B*B+d*d)/(2*d)
 K=H+x[:,None]*u+np.sqrt(np.maximum(0.,A*A-x*x))[:,None]*v
 D['thigh'+lr]=unit(K-H);D['shin'+lr]=unit(t-K)
 D['foot'+lr]=np.tile(np.eye(3),(n,1,1))
 arm=unit(j(label+'ForeArm')-j(label+'Arm'));lower=unit(j(label+'Hand')-j(label+'ForeArm'))
 flex=np.arccos(np.sum(arm*lower,axis=-1).clip(-1,1))
 D['swing'+lr]=.16*stroke+.08*tilt+.065*np.tanh((arm*forward).sum(1)*2)*gate
 D['flex'+lr]=g(.45*np.clip(flex,0,1.8)*gate+.31*stroke+.52*np.maximum(tilt,0))
 assert abs(length(H+A*D['thigh'+lr]+B*D['shin'+lr]-t)).max()<.001
np.savez_compressed(base/'Tools'/(key+'.npz'),**D)
report=dict(source=src.path.name,sha256=src.sha,source_hz=1/src.dt,range=[a,b],frames=n,seat_depth=float(depth.max()),pitch_deg=np.degrees([tilt.min(),tilt.max()]).tolist(),max_knee_step=float(np.rad2deg(np.arccos(np.clip((D['thighL'][1:]*D['thighL'][:-1]).sum(1),-1,1))).max()))
print(report)
(base/'Audit'/(key+'.json')).write_text(json.dumps(report,indent=1),'utf8')
