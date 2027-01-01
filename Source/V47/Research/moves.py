"""New V47 control-only stress tracks and one locked motion excerpt. No reads from body geometry."""
from pathlib import Path
import numpy as np, sys, json, hashlib, subprocess
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent; M=P.parent/'Motion';out=P/'moves'
sys.path.insert(0,str(M))
from retarget import prepare, mat, ref, F, R
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,x:p.write_text(json.dumps(x,ensure_ascii=False,indent=1),'utf8')
class Workspace:
 def __truediv__(self,n):return M/n if n=='sources' else out/n
lock=json.loads((P/'holdout.lock.json').read_bytes())
assert lock['inclusive']==[12440,13040] and sha(M/'sources'/lock['source'])==lock['sha256']
def ease(t):
 v=np.clip(t,0.,1.);return v**3*(10+v*(-15+6*v))
def synth():
 clips=[];source={}
 q=np.load(M/'control'/'both.npz');names=q['names'].tolist()
 a0=np.fromfile(M/'both.bin','<f4').reshape(-1,156,7)[0,:,4:].astype(float)
 for id,title,n in [('reach','站立 · 前伸 · 屈肘',97),('squat','双足深蹲',73),('twist','左右扭转',97)]:
  p=np.repeat(q['pos'][:1],n,axis=0).astype(float)
  qu=np.repeat(q['quat'][:1],n,axis=0).astype(float)
  t=np.linspace(0.,1.,n);z=0*t
  def pulse(start,up,down,stop):return ease((t-start)/(up-start))*ease((stop-t)/(stop-down))
  def shift(name,delta):p[:,names.index(name)]+=delta@mat(name)
  def turn(name,angles): # rest-frame basis of each control, Euler delta in character space 
   j=names.index(name);base=R.from_quat(np.roll(qu[:,j],-1,axis=-1));T=R.from_matrix(mat(name));A=R.from_rotvec(angles)
   qu[:,j]=np.roll((T.inv()*A*T*base).as_quat(),1,axis=-1)
   for i in range(1,n):
    if qu[i,j]@qu[i-1,j]<0:qu[i,j]*=-1
  if id=='reach':
   a=pulse(.08,.37,.70,.94);curl=pulse(.40,.58,.69,.87)
   for side,s in zip('LR',[1.,-1.]):
    shift('IK-Wrist.'+side,np.c_[.009*s*a+.038*s*curl,-.34*a+.249*curl,.39*a+.03*curl])
    shift('POLE-UpperArm.'+side,np.c_[.24*s*a,-.41*a,-.32*a])
    turn('IK-Wrist.'+side,np.c_[-1.14*a-.95*curl,z,z])
  elif id=='squat':
   a=pulse(.07,.43,.57,.93)
   pre=pulse(.03,.30,.64,.9)
   shift('TORSO-Spine',np.c_[z,.231*a,-.448*a])
   for bone,factor in [('FK-Spine',.47),('FK-RibCage',.34),('FK-Chest',.19),('FK-Neck',-.26),('FK-Head',-.35)]:
    turn(bone,np.c_[.635*factor*pre,z,z])
   for side,s in zip('LR',[1.,-1.]):
    shift('IK-Wrist.'+side,np.c_[.026*s*pre,.231*a-.484*pre,.351*pre-.448*a])
    shift('POLE-UpperArm.'+side,np.c_[.223*s*pre,-.423*pre,-.18*pre])
    shift('POLE-Thigh.'+side,np.c_[.163*s*a,z,z])
    turn('IK-Wrist.'+side,np.c_[-1.12*pre,z,z])
  else:
   a=pulse(.03,.215,.26,.48)-pulse(.52,.74,.785,.97)
   yaw=.638*a
   for bone,factor in [('FK-Spine',.39),('FK-RibCage',.37),('FK-Chest',.24),('FK-Neck',.10),('FK-Head',.12)]:
    turn(bone,np.c_[z,z,yaw*factor])
   A=R.from_rotvec(np.c_[z,z,yaw])
   for side,s,j in zip('LR',[1.,-1.],[41,68]):
    x=a0[j]-a0[1];v=x+np.c_[.065*s*a*a,-.016*a*a,.03*a*a]
    shift('IK-Wrist.'+side,A.apply(v)-x)
    turn('IK-Wrist.'+side,np.c_[z,z,yaw])
  np.savez_compressed(out/'control'/(id+'.npz'),names=np.array(names),pos=p,quat=qu)
  clips.append(dict(id=id,label=title,frames=n,fps=24,split='stress'))
  source[id]=dict(type='articulated synthetic FK + IK',seed='both f0',sha256=sha(M/'control'/'both.npz'))
 return clips,source
(out/'control').mkdir(parents=True,exist_ok=True)
clips,source=synth()
if '--without-pivot' not in sys.argv:
 clips.append(prepare({k:v for k,v in lock.items()if k!="channels"},Workspace()));source['pivot']=lock
write(out/'clips.json',clips)
subprocess.run([sys.argv[1],'--factory-startup','-b','-t','5','--disable-autoexec','--python-exit-code','1','-P',str(M/'export.py'),'--','--output',str(out)],check=True)
norm=lambda a:np.linalg.norm(a,axis=-1)
angle=lambda a,b:np.degrees(np.arccos(np.clip(np.sum(a*b,axis=1)/(norm(a)*norm(b)),-1,1)))
for c in clips:
 id=c['id'];path=out/(id+'.bin')
 X=np.fromfile(path,'<f4').reshape(c['frames'],156,7)
 assert np.isfinite(X).all()
 stats=dict(sha256=sha(path),frames=len(X),fps=24,pose_shape=list(X.shape),max_quat_normalization_error=float(abs(norm(X[:,:,:4])-1.).max()))
 if id!='pivot':
  p=X[:,:,4:];hip=(p[:,101]+p[:,109])/2;sh=(p[:,37]+p[:,64])/2
  shoulder_span=p[:,37]-p[:,64]
  yaw=np.degrees(np.unwrap(np.arctan2(shoulder_span[:,1],shoulder_span[:,0])));yaw-=yaw[0]
  extent=lambda a:np.round([float(a.min()),float(a.max())],4).tolist()
  stats.update(hip_height_m=extent(hip[:,2]),wrist_forward_m=extent(sh[:,1]-p[:,41,1]),ankle_mm_displacement=float(1000*norm(p[:,[105,113]]-p[0,[105,113]]).max()),torso_deg=extent(angle(sh-hip,np.array([0,0,1]))),knee_deg=extent(angle(p[:,103]-p[:,101],p[:,105]-p[:,103])),elbow_deg=extent(angle(p[:,39]-p[:,37],p[:,41]-p[:,39])),shoulder_yaw_deg=extent(yaw),max_joint_velocity_mps=float(24*norm(np.diff(p[:,[1,3,5,37,39,41,64,66,68,101,103,105,109,111,113]],axis=0)).max()))
 print(id,stats)
 source[id]['runtime']=stats
write(out/'manifest.json',source)



