from pathlib import Path
import sys,numpy as np,json
R=Path(__file__).resolve().parents[1];sys.path.append(str(R.parent/'V53.8/Tools'))
import vis538 as v
v.U=R/'Temp'
def norm(x):return np.linalg.norm(x,axis=-1)
a=v.readbones('A1');s=v.readbones('A1',True)
def calc(t):
 def angle(a,b,c):
  u=t[:,a]-t[:,b];w=t[:,c]-t[:,b]
  return np.arccos(np.clip((u*w).sum(1)/(norm(u)*norm(w)),-1,1))*180/np.pi
 return {'hip':np.stack([angle(2,x,x+1)for x in (10,19)],1),'knee':np.stack([angle(x,x+1,x+2)for x in (10,19)],1),'elbow':np.stack([angle(x,x+1,x+2)for x in (6,15)],1)}
out={}
for n in ['D','X']:
 b=np.load(R.parent/'V53.10/Temp'/('pose'+n+'.npz'))['joints']
 z={}
 for lab,x in [('target',a),('source',s)]:
  diff=norm((b-b[:,[10,19]].mean(1,keepdims=True))-(x-x[:,[10,19]].mean(1,keepdims=True)))
  pose=calc(x);ref=calc(b)
  z[lab]={'distance':diff.round(5).tolist(),'angleDelta':{k:abs(pose[k]-ref[k]).round(6).tolist()for k in pose},'pelvis':norm((b-x)[:,[10,19]].mean(1)).round(6).tolist()}
  print(n,lab,'m',diff.max(0).round(2),[round(abs(pose[k]-ref[k]).max(),4)for k in pose])
 out[n]=z
(R/'Audit/motion13.json').write_text(json.dumps(out))

