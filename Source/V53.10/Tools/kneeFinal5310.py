"""Run from the project root with python -B V53.10/Tools/kneeFinal5310.py"""
import numpy as np,sys
from pathlib import Path
from scipy.spatial import cKDTree as Tree
x=dict(np.load('V52.9/Temp/ref/X.npz'))
r=dict(np.load('V53.10/Temp/poseX.npz'))
donor=np.load("V53.4/Temp/result.npz")
old=np.load("V53.9/Temp/kneesweep.npz")["v"]
w=old[0]
idx=np.flatnonzero((w[:,0]>0)&(w[:,2]>460)&(w[:,2]<712))
mask=np.flatnonzero((x['part']==9)&(x['p'][:,2]>367)&(x['p'][:,2]<820))
dist,B=Tree(x['p'][mask]).query(donor["p"][idx]);B=mask[B]
def ray(p,t,c,d):
 d=d/np.linalg.norm(d)
 a=p[t];a=a[(a[:,:,0].min(1)<c[0])&(a[:,:,0].max(1)>c[0])]
 normal=np.cross(d,[1,0,0])
 x,y,z=(a-c).transpose(2,0,1)
 u=(a-c)@normal
 l=(a-c)@d
 mat=np.stack([x,u,l*0+1],axis=1)
 good=abs(np.linalg.det(mat))>.000001
 beta=np.linalg.inv(mat[good])[:,:,2]
 val=(beta*l[good]).sum(1)
 return np.unique(np.round(val[(val>0)&(beta.min(1)>=-.000001)],2)).tolist()
def metrics(p,t,g):
 hip,center,ankle=g
 a,b=hip-center,ankle-center
 a=a/np.linalg.norm(a);b=b/np.linalg.norm(b)
 n=b-a@b*a;n=n/np.linalg.norm(n)
 m=a-a@b*b;m=m/np.linalg.norm(m)
 return [ray(p,t,center,a+b)] + [ray(p,t,center+a*j,n) for j in [65.,90.,120.]]+[ray(p,t,center+b*j,m) for j in [53.,66.,85.]]



import json,hashlib
P=Path('V53.10')
rep=dict(sha256=hashlib.sha256(next((P/'Blender').glob('*.blend')).read_bytes()).hexdigest(),frames={},method='Final evaluated W2/X1 meshes against retargeted X. Same left leg rays through the reference pivots. 233 retained common skin points. All lengths in mm.')
fd=np.flatnonzero((w[idx,2]>505)&(w[idx,2]<640))
assert len(fd)==233 and max(dist[fd])<.42
for f in [150,160]:
 js=r['joints'][f,19:22].astype(float)
 ref=r['v'][f,B[fd]]
 pg=rep['frames'][str(f)]={}
 for name in ('W2','X1','X'):
  if name!='X':
   base=P if name=='X1'else Path('V53.9')
   trial=np.load(base/'Temp'/(name+'.npy'),mmap_mode='r')[f,94683:94683+12003].astype(float)
   t=donor["f"]
   err=np.linalg.norm(ref-trial[idx[fd]],axis=1)
   pg[name]=dict(rms_mm=round(float(np.sqrt(np.mean(err**2))),3),med_mm=round(float(np.median(err)),3),p95_mm=round(float(np.percentile(err,95)),3),max_mm=round(float(np.max(err)),3),patella_mm=round(float(np.linalg.norm(trial[2314]-js[1])),3))
  else:
   trial=r['v'][f].astype(float)
   t=r['f'][(r['part'][r['f']]==9).all(1)]
   pg[name]=dict(patella_mm=round(float(np.linalg.norm(trial[B[np.where(idx==2314)[0][0]]]-js[1])),3))
  pg[name]['probes']=[a[0]if a else None for a in metrics(trial,t,js)]
  print(f,name,pg[name])
(P/'Audit'/'kneeFinal5310.json').write_text(json.dumps(rep,ensure_ascii=False,indent=1),'utf8')
