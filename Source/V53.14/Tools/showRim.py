"""For each visible single-layer skin sample, locate the open rim closest to its outgoing sightline. All lengths in mm.
The distance to the ray is NOT a normal garment thickness.
"""
import numpy as np,json
from pathlib import Path
import csv
R=Path(__file__).resolve().parents[1]
p=np.load(R/'Temp/showUpper14.npz');b=json.loads((R/'Audit/showUpperB1.json').read_text())
w=np.load(R/'Temp/B1.npy',mmap_mode='r')
D=np.load(R/'Temp/B1_dress.npz');dv=D['p'];df=D['f']
q=np.load(R/'Tools/dress14.npz')
print(q.files,df.shape,dv.shape, q['base'].shape)
e=df[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)
_,ix,c=np.unique(np.sort(e,1),axis=0,return_index=True,return_counts=True)
rim=e[ix[c==1]];rim=rim[dv[171,rim[:,0],2]>1160]
print('boundary edges',rim.shape, np.percentile(q['gap'][rim],[0,50,100]))
stats={};dist=[];tots=[]
for i in range(172):
 aa,bb,cc=w[i][p['faces']].transpose(1,0,2)
 ns=np.cross(bb-aa,cc-aa);norms=ns/np.maximum(np.linalg.norm(ns,axis=1)[:,None],1e-8)
 pst=(aa+bb+cc)/3+norms*b['grazing']['offset_mm']
 for f,a,ids in b['flags']:
  if f!=i:continue
  az,el=np.radians(a)
  dr=np.array([np.sin(az)*np.cos(el),-np.cos(az)*np.cos(el),np.sin(el)])
  for id in ids:
   pt=pst[id];seg=dv[i,rim]
   u,v=seg[:,0]-pt,seg[:,1]-seg[:,0]
   a0=u-(u@dr)[:,None]*dr;b0=v-(v@dr)[:,None]*dr
   lam=np.clip(-(a0*b0).sum(1)/(b0*b0).sum(1),0,1)
   k=u+lam[:,None]*v
   mu=k@dr;delta=np.linalg.norm(k-mu[:,None]*dr,axis=1);delta[mu<0]=1e6
   j=delta.argmin();z=delta[j];r0=dv[171,rim[j,0]]+lam[j]*(dv[171,rim[j,1]]-dv[171,rim[j,0]])
   pos=p['rest'][id]
   group='front'if pos[1]<-55 else 'back' if pos[1]>30 else 'side'
   stats.setdefault(id,[]).append([i,a,z,mu[j],np.degrees(np.arcsin(norms[id]@dr)),*r0])
   dist.append(z); tots.append([i,id,*a,round(float(z),6),round(float(mu[j]),6),round(float(np.degrees(np.arcsin(norms[id]@dr))),6),*r0.round(4),*pos.round(4)])
assert len(tots)==b['grazing']['rays']
with (R/'Audit/showRimB1.csv').open('w',encoding='utf-8-sig',newline='') as out:
 writer=csv.writer(out)
 writer.writerow(['帧','共用样点编号','方位角_deg','仰角_deg','视线与最近开口边线距离_mm','射线起点至最近边投影_mm','视线偏离切面_deg','开口点_F171_X_mm','开口点_F171_Y_mm','开口点_F171_Z_mm','采样点_F171_X_mm','采样点_F171_Y_mm','采样点_F171_Z_mm'])
 writer.writerows(tots)
if len(tots):print(len(tots),'rays. Median, P95, max distance to closest garment edge',np.percentile(dist,[50,95,100]))

