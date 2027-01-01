"""Independent local palm alignment on load. Ground field from deformed clothing.
No prior pose key times. Work in world mm then transform to IK parent space using Blender.
"""
from pathlib import Path
import numpy as np,sys,json
from scipy.ndimage import map_coordinates,gaussian_filter1d,gaussian_filter,maximum_filter
from scipy.spatial.transform import Rotation as R
from scipy.optimize import least_squares
p=Path(__file__).resolve().parent;w=p.parents[1];Z=np.load(w/'v396/palm/zone_ref.npy')
a=np.load(p/'lapbase.npz');N=a['N'];M=a['M'];X=a['X']
terrain=np.load(p/'surf.npz');times=terrain['D'];terrain=terrain['H']
def smooth(x,a,b):
 t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def orient(yaw,slope,roll,sign):
 sy,cy=np.sin(yaw),np.cos(yaw);sp,cp=np.sin(slope),np.cos(slope)
 y=np.array([sy*cp,-cy*cp,sp])
 x=sign*np.array([-sy*sp,cy*sp,cp])
 x=R.from_rotvec(y*roll).apply(x)
 return np.stack([x,y,np.cross(x,y)],1)
def setup(k,h):
 i=np.where(times==k)[0][0];R0=M[k,h,:3,:3];W0=M[k,h,:3,3]*1e3;hip=M[k,2:4,:3,3].mean(0)*1e3
 q=X[k,N[h]:N[h+1]];z=Z[h]
 X0=(q-W0)@R0;pick=np.flatnonzero(X0[:,1]>-5)[::25]
 Xs=X0[pick];zone=z[pick]
 S0=1-2*h
 H1,H2=terrain[i];H2=H2.copy()
 def filt(a):
  b=a.copy();b[b==0.]=350.
  return gaussian_filter(b,.38)
 H=filt(H1);c=filt(np.maximum(H1,H2+2))
 n=lambda x:np.vstack([(x[:,1]+245.)/3.,(x[:,0]+300.)/3.])
 def surf(x,src):return map_coordinates(src,n(x),order=1,cval=330.)
 regs=[zone==0,zone==1,(zone>=3)&(zone<=6)]
 def calc(y):
  W=W0+y[:3];rot=orient(*y[3:],S0);a=Xs@rot.T+W
  sh=surf(a,c);tr=surf(a,H)
  gap=a[:,2]-sh;grad=a[:,2]-tr
  f=np.array([grad[mask].min() for mask in regs]);k=np.argmin(grad[regs[-1]])
  return gap,f,rot
 def fun(u):
  delta,f,rot=calc(u)
  depth=delta.min()
  return np.r_[np.minimum(delta.min()-1.9,0)*6,np.maximum(np.minimum(f[:2].min()-2.6,32.),-60.)*1.55,np.maximum(np.minimum(f[2]-2.6,32.),-60.)*1.7,
    (f[1]-4.)*.20, (f[0]-5.)*.11,u[:3]*[.075,.067,.04],(u[3:]-origin[3:])*[5.,5.,2.],(rot[:,1]-R0[:,1])*4]
 origin=np.array([0.,7.,-11.,-.61*S0,-.3,-.62])
 def solve():
  cost=1e6;best=None
  for start in [origin,origin+[0,5,0,0,-.03,.5],origin+[0,10,-5,-.24*S0,.08,.57],origin+[0,0,-2,.26*S0,-.25,.10]]:
   r=least_squares(fun,start,bounds=([-19,-14,-37,-1.12 if h==0 else -.7,-.74,-1.17],[19,27,12,.35 if h==0 else 1.,.12,.88]),diff_step=.00002,max_nfev=45)
   if r.cost<cost:cost=r.cost;best=r.x
  gap,f,rot=calc(best)
  return best,gap.min(),f
 return W0,hip,R0,solve,calc
def build():
 U=np.zeros((len(M),2,10));temp=[]
 for h in [0,1]:
  xy=[];weights=[]
  for k in times:
   W0,hip,R0,solve,calc=setup(k,h)
   active=smooth(hip[2],531,503)*smooth(hip[1]-W0[1],138,215)*smooth(abs(W0[0]-hip[0]),237,160)
   if active<.02:continue
   best,gap,f=solve()
   xy.append([k,*best]);weights.append(active)
   print('raw',h,k+911,round(active,3),np.round(best,2),round(gap,2),np.round(f,1),flush=True)
  data=np.array(xy);idx=data[:,0].astype(int)
  W=np.zeros(len(M));W[idx]=weights
  # Smooth load transfer, preserve existing finger articulation.
  W=gaussian_filter1d(W,1.25,mode='nearest')
  series=np.stack([np.interp(np.arange(len(M)),idx,row)for row in data[:,1:].T],axis=1)
  series=gaussian_filter1d(series,1.28,axis=0,mode='nearest')
  for k in times:
   if W[k]<.001:continue
   y=series[k].copy();W0,hip,R0,solve,calc=setup(k,h)
   gap,f,rot=calc(y)
   y[2]+=np.clip(2.1-gap.min(),-6.,14.)
   U[k,h,:3]=y[:3]*W[k]
   U[k,h,3:6]=R.from_matrix(rot@R0.T).as_rotvec()*W[k]
   print('RES',h,k+911,W[k].round(2),np.round(U[k,h,:6],2),flush=True)
 np.savez(p/'seat.npz',q=U)
if __name__=='__main__':build()
