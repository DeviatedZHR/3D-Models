"""Projection and cross-sections in mm, normalized to the common neck reference."""
from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parents[1]
def cut(tr,z,rad=None):
 tr=tr[(tr[:,:,2].min(1)<=z)&(tr[:,:,2].max(1)>z)]
 a=tr.reshape(-1,3);b=np.roll(tr,1,axis=1).reshape(-1,3)
 t=(a[:,2]>z)!=(b[:,2]>z)
 a=a[t];b=b[t]
 p=(a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None])[:,:2].reshape(-1,2,2)
 if rad:p=p[(np.linalg.norm(p,axis=2)<=rad).all(1)]
 return p
def norm(d):return d/np.linalg.norm(d)
def measure(k):
 ref=k in ['D','X']
 data=np.load(R/'Temp'/('refs'+k+'.npz' if ref else ('U1' if k=='N' else k)+'.npz'))
 p=data['part'];lab=p if ref else data['ids'][p]
 f=data['f'];v=data['v'].astype(float);j=data['joints'];names=list(data['names'])
 if k=='N':
  n=np.load(R/'Temp/natural.npz');v[1]=n['v'];j[1]=n['joints']
 def joint(name,i=1):return j[i,names.index(name)]
 out=dict(joints={},width={},section={},span={})
 for jointName in ['shoulder','elbow','wrist']:
  out['joints'][jointName]=round(float(abs(joint(jointName+'L')[0]-joint(jointName+'R')[0])),2)
 def fs(tags):return f[np.isin(lab,tags)[f].all(1)]
 t=v[1][fs([10] if ref else ['0937','0938','0939','0940'])]
 for z in [1340,1300,1260,1220,1200,1160,1120]:
  seg=cut(t,z);out['width'][z]=round(float(np.ptp(seg[:,:,0])),2)
 if not ref:
  out['lapel']=round(float(np.ptp(v[1][lab=='0937',0])),2)
 if k!='N':
  j0=joint('shoulderL',0);d=norm(joint('elbowL',0)-j0);x=norm(np.cross(d,[0,1,0]));y=np.cross(x,d)
  coords=(v[0]-j0)@np.stack((x,y,d)).T
  tr=coords[fs([10]if ref else ['0938'])]
  skin=coords[fs([9]if ref else ['0972'])]
  for z in [100,150,200,250,275,300]:
   seg=cut(tr,z,102);skinSeg=cut(skin,z,64)
   if len(seg):out['span'][z]=np.ptp(seg.reshape(-1,2),axis=0).round(2).tolist()
   if z in [150,250,300]:out['section'][z]=dict(cloth=seg.round(2).tolist(),skin=skinSeg.round(2).tolist())
   if z==100 and len(skinSeg):out['upper']=[round(float(skinSeg[:,:,0].min()),2),round(float(skinSeg[:,:,0].max()),2)]
 print(k,{n:a for n,a in out.items()if n!='section'})
 return out
doc={k:measure(k)for k in ['T1','U1','N','D','X']}
(R/'Audit/profile13.json').write_text(json.dumps(doc,separators=(',',':')),'utf8')

