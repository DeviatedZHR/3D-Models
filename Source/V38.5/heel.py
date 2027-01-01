from pathlib import Path
import numpy as np,json
from bvh385 import Bvh
p=Path(__file__).resolve().parent
d=json.loads((p/'clips/startstop.json').read_text())
m=Bvh(p/'data/hold'/d['bvh'])
P=m.resample(180,950)[0]
assert len(P)==155
scale=d['calibration']['m_per_source_unit']*1000
arc=[]
for side in ('Left','Right'):
 a=P[:,m.idx[side+'SoleHeel_Estimated']]*scale
 b=P[:,m.idx[side+'SoleToe_Estimated']]*scale
 # Estimate floor locally from the stable contact that follows foot deceleration.
 # Retain the natural drop after the actor's walking foot swings through.
 dxy=np.linalg.norm(np.diff(a[:,:2],axis=0),axis=1)
 h=np.zeros(len(a))
 for j in range(2,len(a)-7):
  z0=np.median(a[j+3:j+7,2])
  fast=np.clip((dxy[j]-6)/19,0,1)
  landing=(np.mean(dxy[j+2:j+6])<25 and np.min(a[j+1:j+4,2])<z0+14)
  if landing and fast>0:
   h[j]=min(31,max(0,(a[j,2]-z0)*.9+1))*fast
 for t in range(len(h)-2,1,-1):
  if h[t]>.5:h[t]=max(h[t],min(h[t+1]+1.1,30))
 h=np.convolve(h,[.19,.62,.19],'same')
 print(side,[(1092+i,round(x,2))for i,x in enumerate(h)if x>3])
 arc.append(h)
np.save(p/'heel.npy',np.stack(arc))