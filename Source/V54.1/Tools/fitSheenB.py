from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
T=Path(__file__).resolve().parents[1]/'Temp';d=np.load(T/'fitNeckM.npz')
z=np.load(T/'fitNeckFormalData.npz');p=z['current171'].astype(float);f=z['currentf'];x=z['previousx'].astype(float)-3.65
rows=[[(88,852),(88,90),(87,90),(87,91),(89,91),(89,93),(92,93),(92,95),(95,97),(97,159),(159,163),(163,164),(164,166),(166,168),(168,172),(171,172),(171,176),(171,180)],
 [(246,250),(246,251),(247,251),(247,252),(247,254),(254,359),(254,356),(286,356),(286,354),(288,354),(288,353),(350,353),(350,352),(349,352),(349,351),(345,351)],
 [(134,136),(134,140),(139,140),(139,144),(143,144),(143,148),(143,147),(137,147),(141,147),(145,147),(145,150),(149,150),(149,158),(158,833),(833,834),(834,836),(836,843),(843,844)],
 [(231,241),(231,239),(231,238),(231,233),(224,233),(224,232),(230,232),(228,232),(228,235),(234,235),(234,363),(363,365),(365,366),(366,369),(369,372),(372,373)]]
def norm(v):return np.linalg.norm(v,axis=-1)
def unit(v):return v/np.maximum(.000001,norm(v))[...,None]
def mid(v,e):
 a,b=e.T
 s=(abs(v[a])/(abs(v[a])+abs(v[b])))[:,None]
 return p[a]+s*(p[b]-p[a])
new=x.copy()
for it,row in enumerate(rows):
 e=np.array(row);ii=np.unique(e);initial=np.log(abs(x[ii]))
 t=np.array([np.unique(np.r_[a,b]) for a,b in zip(e[:-1],e[1:])])
 inv=np.linalg.pinv(p[t[:,1:]]-p[t[:,:1]])
 orig=mid(x,e)
 def fn(a):
  z=x.copy()
  z[ii]=np.exp(a)*np.sign(x[ii])
  line=mid(z,e)
  tan=unit(np.diff(line,axis=0));delta=np.diff(tan,axis=0)
  gr=norm(np.einsum('ijk,ik->ij',inv,z[t[:,1:]]-z[t[:,:1]]))
  movement=line-orig
  return np.r_[delta.ravel()*12., (norm(delta)**3)*(46. if it<3 else 265.),(movement/3.3).ravel(),(a-initial)*.70, (np.log(gr/(.385 if it<2 else 1.2)))*1.25, (np.diff(np.log(gr)))*2.5,(movement[[0,-1]]).ravel()]
 ans=least_squares(fn,initial,max_nfev=70,bounds=(initial-2.55,initial+2.55))
 new[ii]=np.sign(x[ii])*np.exp(ans.x)
 print('curve',it)
 for v in (x,new):
  line=mid(v,e);ang=np.linalg.norm(np.diff(unit(np.diff(line,axis=0)),axis=0),axis=1)
  print('angle',np.degrees(2*np.arcsin(ang*.5)).round(1))
out=new+3.65
np.savez(T.parent/'Tools/fitSheenB.npz',value=out,ix=np.load(T.parent/'Tools/fitNeck.npz')['ix'],change=(new!=x))
