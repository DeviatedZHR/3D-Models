"""From D:/model run python -B V53.10/Temp/kneeMeasure.py 5310 after kneeCheck.py -- all 5310."""
import numpy as np,sys
from pathlib import Path
from scipy.spatial import cKDTree as Tree
x=dict(np.load('V52.9/Temp/ref/X.npz'))
r=dict(np.load('V53.3/Temp/refsX.npz'))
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
report=json.loads(Path('V53.9/Audit/knee539.json').read_text(encoding='utf8'))
st=np.load('V53.10/Temp/knee'+sys.argv[-1]+'.npz')
pr=st['v']
frames=st['frames'].tolist()
report['method']='Isolated W2 + knee5310. Source X original PMX, common project pose at F150 and F160.'
report['script_sha256']=hashlib.sha256(Path('V53.10/Tools/knee5310.py').read_bytes()).hexdigest()
report['intersections_by_frame']=st['log'].tolist()
report['tested_frames']=frames
report['neutral_max_diff_mm']={str(f):float(np.linalg.norm(pr[frames.index(f)]-old[f],axis=1).max()) for f in [0,171] if f in frames}
for i,f in [(1,150),(2,160)]:
 ix=list(r['frames']).index(f)
 js=r['joints'][ix,19:22]
 pg=report['frames'][str(f)]
 pg['W2']=pg.pop('corrected')
 fd=np.flatnonzero((w[idx,2]>505)&(w[idx,2]<640))
 ref=r['v'][ix,B[fd]];assert len(fd)==233 and max(dist[fd])<.42
 for name,trial,centers in [('X1',pr[frames.index(f)],js)]:
  err=np.linalg.norm(ref-trial[idx[fd]],axis=1)
  pg[name]=dict(probes=[val[0]for val in metrics(trial,donor["f"],centers)],rms_mm=round(float(np.sqrt(np.mean(err**2))),3),med_mm=round(float(np.median(err)),3),p95_mm=round(float(np.percentile(err,95)),3),max_mm=round(float(np.max(err)),3),patella_mm=round(float(np.linalg.norm(trial[2314]-centers[1])),3))

 print(f,pg['X1'],flush=True)
# Include absolute bounds on the leg's posterior compression and anterior tension.
t=donor["f"]
t=t[(w[t,2].min(1)>390)&(w[t,2].max(1)<750)]
e=np.unique(np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1),axis=0)
def length(p):
 return np.linalg.norm(p[...,e[:,0],:]-p[...,e[:,1],:],axis=-1)
e=e[length(w)>.025]
report["edge_domain"]="Neutral Z 390 to 750 mm, both legs, triangle edges longer than 0.025 mm. Values relative to F000."
report["edge_ratio"]={}
for key,verts in [("W2",old[frames]),("X1",pr)]:
 ratios=length(verts)/length(w)
 report["edge_ratio"][key]={"count":len(e),"min":round(float(ratios.min()),6),"peak":round(float(ratios.max()),6),"F160_quantiles_01_50_99":np.percentile(ratios[frames.index(160)],[1,50,99]).round(6).tolist()}
print(np.array(st['log']).sum(0),flush=True)
Path('V53.10/Audit/knee'+sys.argv[-1]+'.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
