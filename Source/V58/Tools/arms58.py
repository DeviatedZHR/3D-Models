"""24 Hz Bandai BVH to V58 (extended from V56) PMX. All takes share a single rest calibration,
swing/twist transfer, anatomical limit, bilateral clearance and inertial filter.
No frame index windows or clip-specific gains apart from common clip end fades.
"""
from pathlib import Path
import sys,json
base=Path(__file__).resolve().parents[1];lib=base.parent/'V49/Motion'
sys.path.insert(0,str(lib))
from bvh385 import Bvh,R,frame,smooth,axis,np,deform,length,inv,unit
from scipy.ndimage import gaussian_filter1d
rig=json.loads((base.parent/'V56/Tools/arms56_rest.json').read_text('utf8'))
def get(b,n):return np.asarray(rig[b][n])
def xyz(name):return get(name,'head')
def basis(name):return get(name,'rest_R')
def idle(name):return get(name,'local_R')
def world(name):return get(name,'pose_R')@basis(name).T
def dots(a,b):return np.sum(a*b,axis=-1)
def angle(a,b):return np.arccos(np.clip(dots(unit(a),unit(b)),-1.,1.))
def aa(d,r):return R.from_rotvec(unit(d)*np.asarray(r)[...,None]).as_matrix()
def rv(m):return R.from_matrix(m).as_rotvec()
def diff(a,b):return aa(np.cross(a,b),angle(a,b))
def blur(a,w=.83):return gaussian_filter1d(a,w,axis=0,mode='nearest')
def axisblend(a,b,w):return R.from_rotvec(rv(b@inv(a))*np.asarray(w)[...,None]).as_matrix()@a
def prop(a,b,t):return unit(a+(b-a)*np.asarray(t)[...,None])
def rad(a):return np.radians(a)
def drng(v):
 v=np.degrees(v);return [float(np.round(v.min(),3)),float(np.round(v.max(),3))]
def turns(v,d):
 y=d-dots(v,d)[:,None]*v;return unit(y)
def twist(axis,ref,actual):
 a=turns(axis,ref);b=turns(axis,actual)
 t=np.arctan2(dots(axis,np.cross(a,b)),dots(a,b))
 return np.unwrap(t)
def minimum(a,b,t=.035):
 return (a+b-np.sqrt((a-b)**2+t*t))*.5
def maximum(a,b,t=.035):return -minimum(-a,-b,t)
def limit(u,l,start,end):
 a=angle(u,l);excess=np.maximum(0,a-rad(start));slack=rad(end-start)
 delta=slack*np.tanh(excess/slack)-excess
 return deform(aa(np.cross(u,l),delta),l)
def transfer(file):
 b=Bvh(file);p,m=b.resample(0,b.count-1,24);n=len(p)
 M=axis(np.pi*.5,0,0)
 p=blur(p@M.T,.85);m=M@m
 def pos(k):return p[:,b.idx[k]]
 def orient(k,j):return unit(blur(m[:,b.idx[k],:,j]))
 def arm(k):return pos(k+'_L')-pos(k+'_R')
 spine=unit(pos('Neck')-pos('Hips'))
 head=unit(pos('Head')-pos('Neck'))
 chest=frame(arm('UpperArm'),spine)
 # Use a torso-relative arm plane so torso inclination never doubles up.
 rel=inv(chest)
 yaw=np.arctan2(chest[:,1,0],chest[:,0,0]);roll=np.arcsin(spine[:,0])
 def tilt(a):return np.arctan2(-a[:,1],a[:,2])
 pitch=tilt(spine)
 bent=np.clip(pitch*.635,-.19,.611)
 torso=axis(0,0,.57*yaw)@axis(bent,0,0)@axis(0,.5*roll,0)
 nod=np.clip((tilt(head)-pitch)*.54,-.29,.45)
 neck=axis(nod,.54*(np.arcsin(head[:,0])-roll),-.21*yaw)
 info={'source':file.name,'sha256':b.sha,'frames':n,'source_count':b.count,'source_rate_hz':1/b.dt,'torso_pitch_before_deg':drng(pitch),'torso_pitch_after_deg':drng(bent)}
 # Everywhere the same 5/24 s end blending into the calibrated pose.
 t=np.arange(n);fade=smooth(t/5.)*smooth((n-1-t)/5.)
 channels={}
 def write(name,global_rel):
  B=basis(name);local=B.T@global_rel@B
  actual=axisblend(idle(name),local,fade)
  q=R.from_matrix(actual).as_quat()[:,[3,0,1,2]]
  q[1:]*=np.cumprod(np.where(dots(q[1:],q[:-1])<0,-1.,1.))[:,None]
  assert np.isfinite(q).all() and np.allclose(length(q),1.)
  channels[name]=q
 for joint,w in [('上半身1',.55),('上半身2',.45)]:write(joint,R.from_rotvec(w*rv(torso)).as_matrix())
 for joint,w in [('首',.54),('頭',.46)]:write(joint,R.from_rotvec(w*rv(neck)).as_matrix())
 # Bilateral sleeve load. A shared shoulder girdle is stressed when
 # both arms reach forwards or when both elbows close under low clavicles.
 def pair(x,y):
  return np.stack([unit(deform(rel,pos(x+'_'+c)-pos(y+'_'+c)))*[s,1,1] for c,s in [('L',1),('R',-1)]],axis=1)
 arms=pair('LowerArm','UpperArm');wrists=pair('Hand','LowerArm');girdle=pair('UpperArm','Shoulder')
 reach=smooth((-arms[:,:,1].max(1)-.38)/.19)
 tuck=smooth((-wrists[:,:,0].max(1)-.26)/.24)*smooth((-girdle[:,:,2].max(1)-.037)/.04)
 tips=[]
 for code,side,sign in [('L','左',1),('R','右',-1)]:
  def u(k):return pos(k+'_'+code)
  def bone(k):return xyz(side+k)
  def orient0(k):return world(side+k)
  def line(k,j):return unit(deform(rel,u(k)-u(j)))
  U=line('LowerArm','UpperArm');V=line('Hand','LowerArm')
  F=deform(rel,sign*orient('Hand_'+code,0));N=deform(rel,-sign*orient('Hand_'+code,1))
  # Mirror the source around the sagittal plane to share limits and collision margins.
  mirror=np.array([sign,1,1])
  up=U*mirror;lo=V*mirror
  high=smooth((up[:,2]+.75)/1.25)
  fold=smooth((-lo[:,0]-.14)/.48)*smooth((.61-lo[:,2])/.33)
  down=smooth((-up[:,2]-.42)/.42)*(1.-fold)
  # Broad sleeves: allow space for the sleeve head and keep the hanging
  # sleeve cuff outside the waist and back feathers.
  up[:,0]=maximum(up[:,0],.504+.174*fold-.062*high,.060)
  up[:,1]=minimum(up[:,1],.064-.515*fold,.055)
  up[:,2]=minimum(up[:,2],.940,.040)
  # Resist simultaneous protraction and rotate the elbows out from the chest.
  up[:,1]+=.405*reach+.083*tuck
  up[:,0]+=.263*reach-.025*tuck
  up=unit(up)
  lo[:,0]=maximum(lo[:,0],-.295-.20*fold,.060)
  lo[:,0]=lo[:,0]*(1.-down*.7)+.445*down*.7
  lo[:,1]=minimum(lo[:,1],-.095-.961*fold,.055)
  lo[:,0]+=.06*high+.034*fold
  # Keep a small positive elbow bend as the hands are drawn in under low shoulders.
  lo[:,2]+=.552*tuck
  lo=unit(lo)
  # Abduct the elbow from the neck in the upper part of a reach. Keep 
  # the forearm and hand free and use symmetric, continuous limb-space limits.
  up[:,1]=minimum(up[:,1],.065-0.26*smooth((up[:,2]+.34)/.95),.03)
  up[:,0]=maximum(up[:,0],.42+(1.02-.42)*smooth((up[:,2]+.27)/.86),.035)
  upper=unit(blur(up*mirror,.64))
  lower=limit(upper,unit(blur(lo*mirror,.64)),85.,96.)
  # Project fingertips away from the symmetry plane during a two-hand gesture.
  hand=limit(lower,prop(lower,F,.60),19.,27.)
  hand=prop(hand,lower,.72*fold)
  # Use the measured neutral plane rather than arbitrary world Euler angles.
  a=bone('ひじ')-bone('腕');b0=bone('手首')-bone('ひじ');f=bone('中指１')-bone('手首')
  palm=unit(np.cross(bone('人指１')-bone('小指１'),f))*(-sign)
  U0=unit(a);V0=unit(b0);F0=unit(f)
  baseU=orient0('腕');baseV=orient0('ひじ');baseH=orient0('手首')
  swing=diff(baseU@U0,upper)
  initialU=swing@baseU;initialV=swing@baseV
  elbow_tw=twist(upper,initialV@V0,lower)
  elbow_tw=blur(elbow_tw,.99)*(.56+.39*smooth((angle(upper,lower)-.14)/.56))
  elbow_tw=np.clip(elbow_tw,-1.85,1.85)
  elbow_tw=elbow_tw*0.92
  rollU=aa(upper,elbow_tw)
  armR=rollU@initialU
  bendR=diff(rollU@initialV@V0,lower)
  foreR=bendR@rollU@initialV
  preset=foreR@baseV.T@baseH
  wristR=diff(preset@F0,hand)@preset
  theta=twist(hand,wristR@palm,N)
  theta=blur(theta,.92)
  amount=.39+.61*smooth((angle(upper,lower)-.38)/.74)
  theta=np.clip(theta,-2.27,2.27)*amount
  finalR=aa(hand,theta)@wristR
  fore1=aa(lower,.18*theta)@foreR
  fore2=aa(lower,.81*theta)@foreR
  clav=line('UpperArm','Shoulder')
  sh=axis(0,-sign*(.115*high+.33*(clav[:,2]-clav[0,2])+.109*smooth((upper[:,2]-.20)/.55)+.045*tuck)*0.78,0)@axis(0,0,-sign*(.036*high+.033*fold))
  for key,q in [('肩',sh),('腕',inv(sh)@armR),('腕捩',np.tile(np.eye(3),(n,1,1))),('ひじ',inv(armR)@fore1),('手捩',inv(fore1)@fore2),('手首',inv(fore2)@finalR)]:write(side+key,q)
  for k,stem in enumerate('人中薬小'):
   for j,num in enumerate('１２３'):
    name=side+stem+'指'+num
    curvature=(.124+.029*k)*(.52 if j==2 else 1.)*(1.-.67*high)
    spread=(.059,.015,-.023,-.076)[k]*high*sign if j==0 else high*0.
    write(name,aa(palm,spread)@aa(np.cross(f,palm),curvature)@basis(name)@idle(name)@basis(name).T)
  wrist=bone('肩')+sh@(bone('腕')-bone('肩'))+upper*length(a)+lower*length(b0)
  tip=wrist+.131*hand;tips.append(tip);info[code+'_tip_z_mm']=round(float(tip[:,2].max()*1000),2)
  info[code]=dict(elbow_raw_deg=drng(angle(U,V)),elbow_out_deg=drng(angle(upper,lower)),shoulder_raw_deg=drng(angle(U,[0,0,-1])),shoulder_out_deg=drng(angle(upper,[0,0,-1])),wrist_raw_deg=drng(angle(F,V)),wrist_out_deg=drng(angle(hand,lower)),hand_roll_deg=drng(theta),arm_roll_deg=drng(elbow_tw),hanging_wrist_x_min_mm=round(float(np.min(sign*wrist[wrist[:,2]<1.045,0]))*1000,2))
 info['fingertip_gap_mm']=float(np.round(length(tips[0]-tips[1]).min()*1000,2))
 info['local_peak_delta_deg']={k:round(float(np.rad2deg(2*np.arccos(np.clip(dots(v[1:],v[:-1]),-1,1))).max()),2)for k,v in channels.items() if '指'not in k}
 return channels,info
if __name__=="__main__":
 data={}
 for name,clip in [('High','both-hands_masculine_050'),('Reach','right-hand_youthful_001')]:
  file='dataset-2_raise-up-'+clip+'.bvh'
  f=base/'Tools'/('arms-'+file)
  q,t=transfer(f)
  t.update(source=file,url='https://raw.githubusercontent.com/BandaiNamcoResearchInc/Bandai-Namco-Research-Motiondataset/master/dataset/Bandai-Namco-Research-Motiondataset-2/data/'+file)
  data[name]=t
  np.savez_compressed(base/'Tools'/('probeArms'+name+'.npz'),**q)
  print(name, t['frames'],t['L_tip_z_mm'],t['R_tip_z_mm'])
 (base/'Audit/arms58.json').write_text(json.dumps(dict(source='© 2022 Bandai Namco Research Inc. All Rights Reserved. CC BY-NC 4.0',method='Full-length BVH FK, 24 fps body-relative swing/twist, clavicle elevation follows arm angle, end blends over five frames, no frame-index changes to clothing.',takes=data),ensure_ascii=False,indent=1),'utf8')
