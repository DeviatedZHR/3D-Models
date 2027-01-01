"""Four cross-check tracks and two exact historical controls. No cloth data."""
from pathlib import Path
import numpy as np, sys, json, hashlib, subprocess, shutil
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent
M=P.parent/'Motion'
sys.path.insert(0,str(M))
from retarget import prepare, mat, R
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
class Workspace:
 def __truediv__(self,n):return M/n if n=='sources' else P/n
clips=[];source={}
for id,name,file,window in [('rise','另一段坐起','cmu/14_31.bvh',[1100,2000]),('bend','弯腰','bandai/dataset-1_bow_normal_001.bvh',[0,137])]:
 rec=dict(id=id,label=name,source=file,inclusive=window,sha256=sha(M/'sources'/file),split='cross')
 clips.append(prepare(rec,Workspace()))
 source[id]=rec
# Determine normalized standing position from the two-arm greeting start frame.
q=np.load(M/'control'/'both.npz')
names=q['names'].tolist()
def ease(t):
 v=np.clip(t,0.,1.)
 return v**3*(10+v*(-15+6*v))
for id,title,n in [('chair','常规椅高坐起 · IK',97),('lift','单腿抬膝 · IK',65)]:
 p=np.repeat(q['pos'][:1],n,axis=0).astype(float)
 qu=np.repeat(q['quat'][:1],n,axis=0).astype(float)
 t=np.linspace(0.,1.,n)
 a=ease((t-.05)/.32)*ease((.95-t)/.32)
 transient=4*a*(1-a)
 def shift(name,x,y,z):
  p[:,names.index(name)]+=np.stack([x,y,z],axis=-1)@mat(name)
 if id=='chair':
  shift('TORSO-Spine',0*a,.36*a-.043*transient,-.333*a)
  for sign,side in [(1.,'L'),(-1.,'R')]:
   shift('IK-Wrist.'+side,.045*a*sign,.12*a-.13*transient,-.18*a+.064*transient)
   shift('POLE-UpperArm.'+side,.067*a*sign,.22*a,-.205*a)
  tilt=np.deg2rad(24*transient+5*a)
  for b,f in [('FK-Spine',.55),('FK-RibCage',.45)]:
   i=names.index(b);cur=R.from_quat(np.roll(qu[:,i],-1,axis=-1))
   qu[:,i]=np.roll((cur*R.from_rotvec(tilt[:,None]*np.array([f,0,0]))).as_quat(),1,axis=-1)
 else:
  load=ease(t/.20)*ease((1-t)/.20)
  shift('TORSO-Spine',-.083*load,.025*a,-.018*a)
  shift('IK-Foot.L',.044*a,-.302*a,.319*a)
  for sign,side in [(1.,'L'),(-1.,'R')]:
   shift('IK-Wrist.'+side,-.083*load+.13*sign*a,-.033*a+.068*a*sign,.048*a)
   shift('POLE-UpperArm.'+side,-.083*load+.12*sign*a,.04*a,.005*a)
 np.savez_compressed(P/'control'/(id+'.npz'),names=np.array(names),pos=p,quat=qu)
 clips.append(dict(id=id,label=title,frames=n,fps=24,split='cross'))
 source[id]=dict(type='synthetic articulated IK',seed='both f0',sha256=sha(M/'control'/'both.npz'))
(P/'clips.json').write_text(json.dumps(clips,ensure_ascii=False,indent=1),'utf8')
subprocess.run([sys.argv[1],'--factory-startup','-b','-t','6','--disable-autoexec','--python-exit-code','1','-P',str(M/'export.py'),'--','--output',str(P)],check=True)
for item in json.loads((M/'clips.json').read_bytes()):
 if item['id']in ['happy','right']:
  id=item['id'];shutil.copyfile(M/(id+'.bin'),P/(id+'.bin'))
  clips.append(dict(item,split='cross'));source[id]=dict(reuse='Motion/'+id+'.bin')
for c in clips:
 id=c['id'];path=P/(id+'.bin')
 x=np.fromfile(path,'<f4').reshape(c['frames'],156,7)
 assert np.isfinite(x).all()
 p=x[:,:,4:];hip=(p[:,101]+p[:,109])/2;sh=(p[:,37]+p[:,64])/2
 norm=lambda a:np.linalg.norm(a,axis=-1)
 angle=lambda a,b:np.degrees(np.arccos(np.clip(np.sum(a*b,axis=1)/(norm(a)*norm(b)),-1,1)))
 stats=dict(sha256=sha(path),hip_height_m=[float(hip[:,2].min()),float(hip[:,2].max())],ankle_peak_m=float(p[:,105,2].max()),max_back_deg=float(angle(sh-hip,np.array([0,0,1])).max()),peak_left_knee_deg=float(angle(p[:,103]-p[:,101],p[:,105]-p[:,103]).max()))
 print(id,stats)
 source[id]['runtime']=stats
(P/'manifest.json').write_text(json.dumps(source,ensure_ascii=False,indent=1),'utf8')
(P/'clips.json').write_text(json.dumps(clips,ensure_ascii=False,indent=1),'utf8')
