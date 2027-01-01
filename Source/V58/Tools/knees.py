"""HOLD continuous squat retargeting. All muscle/stance rules are shared across subjects."""
from pathlib import Path
import numpy as np,sys,json
from scipy.ndimage import gaussian_filter1d
base=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base.parent/'V49/Motion'))
from bvh385 import Bvh,axis,deform,unit,length,smooth
rig=np.load(base/'Tools/rig.npz')
sources={'fold':('squatting_001',490,965),'foldDeep':('squating_000',895,1800),'foldTest':('squating_000',160,635)}
def track(key):
 variant=sys.argv[1] if len(sys.argv)>1 and sys.argv[1].startswith('D') else ''
 name,a,b=sources[key]
 src=Bvh(base/'Motion'/(name+'.bvh'))
 assert abs(src.dt*120-1)<.0001
 p,_=src.fk(a,b+1);p=p[::5];n=len(p)
 def g(t,s=.85):return gaussian_filter1d(t,s,axis=0,mode='nearest')
 def j(name):return g(p[:,src.idx[name]])
 h=.5*(j('LeftUpLeg')+j('RightUpLeg'))
 f=unit(np.cross(j('LeftUpLeg')-j('RightUpLeg'),[0,0,1]))
 feet=(j('LeftFoot')+j('RightFoot'))*.5
 def dot(a,b):return np.sum(a*b,axis=-1)
 def pitch(v,sign=1):return np.arctan2(dot(f,v),sign*v[:,2])
 def ang(u,v):return np.arccos(np.clip(dot(unit(u),unit(v)),-1,1))
 start=np.percentile(h[:,2],95)
 height=np.clip(start-h[:,2],0.,.44)
 thigh=np.mean([pitch(j(t+'Leg')-j(t+'UpLeg'),-1) for t in ['Left','Right']],axis=0)
 # Fuse measured leg pitch and physical hip excursion. Clamp to supported shoe flexion.
 down=.84*height+.16*np.clip((thigh-.08)*.283,0.,.42)
 down=g(down*smooth(height/.043))
 amount=np.clip(down/.37,0.,1.)
 active=smooth(down/.22)
 bend=pitch(j('Neck')-h)
 back=np.clip(dot(feet-h,f)+.023,0.,.30)
 offset=.54*back*active+.46*.62*down
 # Match the measured knee flexion on the target skeleton rather than overbending the shorter lower leg.
 measured=g(np.mean([ang(j(t+'Leg')-j(t+'UpLeg'),j(t+'Foot')-j(t+'Leg')) for t in ['Left','Right']],axis=0))
 thigh_len,shin_len=[length(a-b)for a,b in zip(rig['legL'][:2],rig['legL'][1:3])]
 span_sq=thigh_len**2+shin_len**2+2.*thigh_len*shin_len*np.cos(measured)
 depth_ik=.79622-np.sqrt(np.maximum(.122,span_sq-(offset-.01332)**2))
 down=g(np.maximum(0.,down+active*(depth_ik-down)),.55)
 amount=np.clip(down/.37,0.,1.)
 tilt=g(.67*np.tanh(1.29*bend))*(.21+.79*smooth(down/.135))
 roll=-.025*np.tanh(5.*(j('LeftArm')-j('RightArm'))[:,2])
 nod=pitch(j('Head')-j('Neck'))
 torso=axis(tilt,0.,0.)@axis(0.,roll,0.)
 head=axis(.48*tilt+.24*np.tanh(nod),-.5*roll,0.)
 pel=axis(.061*tilt,0.,0.)
 h0=.5*(rig['legL'][0]+rig['legR'][0])
 spine=np.array([0.,-.02848,1.03907])
 root=np.stack([np.zeros(n),offset,-down],axis=1)
 root-=deform(pel,h0-spine)-(h0-spine)
 D=dict(root=root,yaw=np.zeros(n),torso=torso,pel=pel,head=head,drop=amount,seat_weight=np.zeros(n),balance=active)
 rec={}
 for side,lr,sign in [('Left','L',1.),('Right','R',-1.)]:
  h1,k,t,_=rig['leg'+lr];H=spine+deform(pel,h1-spine)+root
  A=length(k-h1);B=length(t-k)
  u=unit(t-H);d=length(t-H)
  w=unit(k-h1-unit(t-h1)*np.dot(k-h1,unit(t-h1)))+np.stack([sign*.035*active,np.zeros(n),np.zeros(n)],1)
  w=unit(w-u*dot(u,w)[:,None])
  x=(A*A-B*B+d*d)/(2*d)
  K=H+x[:,None]*u+np.sqrt(np.maximum(0.,A*A-x*x))[:,None]*w
  D['thigh'+lr]=unit(K-H);D['shin'+lr]=unit(t-K)
  D['foot'+lr]=np.tile(np.eye(3),(n,1,1))
  arm=unit(j(side+'ForeArm')-j(side+'Arm'));lower=unit(j(side+'Hand')-j(side+'ForeArm'))
  flex=ang(arm,lower)
  D['swing'+lr]=g(.57*np.clip(pitch(arm,-1),-.13,1.05)+.36*amount+.12*tilt)
  # Share overhead load with elbow flexion when the thorax is already pitching forward.
  travel=D['swing'+lr]+tilt
  beyond=np.maximum(0.,travel-1.124)
  relief=beyond-.078*np.tanh(beyond/.078)
  D['swing'+lr]-=relief
  D['flex'+lr]=g(.63*flex+.24*amount+.68*relief)
  rec[lr]=dict(knee_src_deg=float(np.rad2deg(ang(j(side+'Leg')-j(side+'UpLeg'),j(side+'Foot')-j(side+'Leg'))).max()),knee_deg=float(np.rad2deg(ang(K-H,t-K)).max()),ik_mm=float(length(H+A*D['thigh'+lr]+B*D['shin'+lr]-t).max()*1000))
 np.savez_compressed(base/'Tools'/(key+variant+'.npz'),**D)
 record=dict(source=src.path.name,sha256=src.sha,range=[a,b],frames=n,drop_mm=float(down.max()*1000),lean_deg=float(np.degrees(tilt.max())),src_lean_deg=float(np.degrees(bend.max())),peak=int(np.argmax(down)),leg=rec)
 print(key,record)
 (base/'Audit'/(key+variant+'.json')).write_text(json.dumps(record,indent=1),'utf8')
if __name__=='__main__':
 for k in (sys.argv[1:] if len(sys.argv)>1 and not sys.argv[1].startswith('D') else list(sources)):track(k)
