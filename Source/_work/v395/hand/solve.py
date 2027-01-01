"""Unilateral support projection on a sampled evaluated-body pass. Millimetres."""
import numpy as np,json
from pathlib import Path
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
path=Path(__file__).resolve().parent
def norm(v):return np.linalg.norm(v)
def unit(v):return v/max(1e-5,norm(v))
def blend(t,a,b):
 q=np.clip((t-a)/(b-a),0,1)
 return q*q*(3-2*q)
def proj(x,y,n,d=10):
 # sample the projected shape, restricted to rays going through both shells
 a=unit(np.cross(n,[0,0,1]if abs(n[2])<.8 else [0,1,0]))
 b=np.cross(n,a);M=np.array([a,b,n]).T
 X=x@M;Y=y@M
 K=cKDTree(Y[:,:2]).query_ball_tree(cKDTree(X[:,:2]),d)
 lens=np.array(list(map(len,K)))
 if not lens.any():return -200.
 J=np.repeat(np.arange(len(Y)),lens);I=np.concatenate([k for k in K if k])
 z=Y[J,2]-X[I,2]
 return np.max(z-.06*np.sum((X[I,:2]-Y[J,:2])**2,axis=1))
def solve(t):
 d=dict(np.load(path/f'f{t}.npz'));pel=d['T'][1:3].mean(0)
 body=d['4'];cloth=np.vstack([d[str(k)]for k in (0,1,2,3,5,10,11,12,13)])
 P=[d[str(j)]for j in (6,7)];A=[d[str(j)]for j in (8,9)]
 field=np.zeros((2,3))
 down=blend(t,782,802)*blend(t,901,881)
 seated=blend(t,934,944)*blend(t,1061,1050)
 for j,h in enumerate('LR'):
  x=1-2*j;w=d['w'+h]-pel
  if w[2]>445:continue
  # use actual outward escape direction except for the clasp and resting hands
  side=np.array([x,-np.clip(-.52*w[1]/max(abs(w[0]),90.),-.25,.48),0.])
  n=unit((1-down)*unit(side)+down*np.array([0.,-1.,0.]))
  if seated>0:
   n=unit((1-seated)*n+seated*np.array([0.,0.,1.]))
  if seated>=.99:
   # retain palm spacing unless the two fingers or cuff sidewalls would intersect
   field[j,0]=x*max(0,89-x*w[0])
   # clear chest behind the wrist, front tension only when cuff overlaps front shell
   field[j,1]=-min(54,max(0,proj(A[j]+field[j],cloth,np.array([0.,-1.,0.]),9)-23))
  hand=P[j]+field[j];cuff=A[j]+field[j]
  skin=proj(hand,body,n,12);panel=proj(hand,cloth,n,11)
  cw=proj(cuff,body,n,12);cp=proj(cuff,cloth,n,12)
  p=max(skin+3,panel-16)
  push=max(0,p,cw-22,cp-39)
  if seated>=.99:push=max(-28,skin+2,panel+1)
  limit=(85+65*down+30*blend(t,885,914)*blend(t,941,930))
  field[j]+=np.clip(push,-30,limit)*n
 if down>.2:
  # clasp: separate overlapping palms in depth only, preserving fingers and timing
  n=np.array([0.,-1.,0.])
  dep=proj(P[1]+field[1],P[0]+field[0],n,6)
  field[1]+=n*min(77.,max(0.,dep+2))*down
 return field
T=np.array(sorted(int(f.stem[1:])for f in path.glob('f[0-9]*.npz')))
v=np.array([solve(f)for f in T]);tt=np.arange(701,1277)
D=PchipInterpolator(T,v,axis=0,extrapolate=True)(tt.clip(T.min(),T.max()))
D=gaussian_filter1d(D,2.05,axis=0,mode='nearest')
np.save(path/'controls.npy',D)
print(np.linalg.norm(D,axis=2).mean(0),np.linalg.norm(D[391:],axis=2).mean(0),flush=True)
for t in [740,790,801,813,844,893,914,920,930,939,944,970,1000,1051,1065,1115,1146,1192,1238]:print(t,D[t-701].round(1).tolist())
