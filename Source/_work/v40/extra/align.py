"""Refine the low-speed support trajectory around a common load-bearing orientation. 
The coarse candidate set comes from systems.py. Simultaneous trajectory optimization avoids choosing unrelated support points at each time.
"""
from systems import *
def fit(h,q):
 # local dynamic programming over pose candidates
 watch=np.flatnonzero(M[:,2:4,2,3].mean(1)*1e3<514)
 pts=qmc.Sobol(5,scramble=False).random_base2(10)
 poses=q+(pts-.5)*[9.,17.,.25,.25,.46]
 costs=[];zz=[];mat=[]
 spacing=np.array([2.,2.,.055,.04,.08])
 for k in watch:
  score,z,g,R0=support(k,h,poses,58)
  loss=score*.17+(np.minimum(g[:,0],g[:,1])-2.3)**2*1.7+(g[:,1]-3.3)**2*.8+(g[:,2]-2.35)**2*2+((poses[:,2]-q[0,2])/.10)**2
  costs.append(loss);zz.append(z);mat.append(R0)
 vals=np.array(costs)
 # choose a curve via successive angular neighbourhood optimization; no clip-index keys
 paths=[];c=vals[0]
 from scipy.spatial.distance import cdist
 dist=cdist(poses/spacing,poses/spacing,'sqeuclidean')*1.2
 for loss in vals[1:]:
  v=c[:,None]+dist
  c=v.min(0)+loss;paths.append(v.argmin(0))
 path=[c.argmin()]
 for k in paths[::-1]:path.append(k[path[-1]])
 path=path[::-1]
 return np.stack([np.interp(times,watch,row)for row in poses[path].T],1)
def run():
 U=np.zeros((len(M),2,10))
 for h in [0,1]:
  q=solve(h);Q=fit(h,q);Q=gaussian_filter1d(Q,.68,axis=0,mode='nearest');W=[];AA=[];Z=[]
  for idx,k in enumerate(times):
   hip=M[k,2:4,:3,3].mean(0)*1e3;pos=M[k,h,:3,3]*1e3
   active=smooth(hip[2],520,505)*smooth(hip[1]-pos[1],139,213)*smooth(abs(pos[0]-hip[0]),230,163)
   a,dz,gap,rot=support(k,h,Q[idx:idx+1],4)
   W.append(active);AA.append(rot[0]);Z.append(dz[0]-.77)
   if active>.68:print(h,k+911,'gap',gap[0].round(1),'dz',dz[0].round(1),flush=True)
  W=gaussian_filter1d(W,1.4,mode='nearest')
  zz=gaussian_filter1d(Z,.9,mode='nearest')
  for j,k in enumerate(times):
   if W[j]<.001:continue
   U[k,h,:2]=Q[j,:2]*W[j]
   U[k,h,2]=max(zz[j],Z[j]-.55)*W[j]**2
   U[k,h,3:6]=R.from_matrix(AA[j]@M[k,h,:3,:3].T).as_rotvec()*W[j]
 np.savez('H.npz',q=U)
if __name__=='__main__':run()
