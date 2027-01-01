from pathlib import Path
from scipy.spatial import cKDTree
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
import numpy as np,json
p=Path(__file__).resolve().parent
def lift(P,s):
 x,y,z=P.T
 def h(x):t=np.clip(x,0,1);return t*t*(3.-2.*t)
 f=h((x*s-27)/45)*h((1525-z)/116)
 m=h((y+66)/63)
 return np.stack([s*f*(m*10+1),f*(m*4-3),f*(9+m*18)],1)
def run():
 m=np.load(p/'motion.npz');c=np.load(p/'haircache.npz');P=c['P'];Y=m['Y'];V=m['vals'];air=c['modes'];C=m['C']
 extra=[]
 for side,sign in enumerate([1,-1]):
  x=P[:,0]*sign;y=P[:,1];ids=np.where((P[:,2]<1441)&(x>46)&(y>-73)&(y<95))[0]
  field=lift(P,sign)[ids]
  A=P[ids][None]+(c['coeff']@air[:,ids].reshape(len(air),-1)).reshape(len(C),-1,3)+V[:,side,None,None]*field
  shift=[]
  for X,t in zip(A,C):
   Z=t[(t[:,0]*sign>43)&(t[:,2]>1350)&(t[:,0]*sign<159)]
   value=0.
   if len(Z):
    # Conservative shoulder support. Avoid overreacting to the neck centre.
    d,j=cKDTree(Z[:,:2]).query(X[:,:2],k=12)
    dz=Z[j,2]+2.95-.023*np.square(d)-X[:,2,None]
    need=dz/np.maximum(7,field[:,2:3])
    value=np.clip(need.max(),0,.51)
   shift.append(value)
  shift=np.array(shift)
  print(side,shift.max(),np.sum(shift>0),[int(j+701) for j in np.where(shift>.03)[0][:45]])
  s=gaussian_filter1d(maximum_filter1d(shift,5),1.1)
  extra.append(np.maximum(shift,s))
 print(np.max(np.array(extra)[:,280:]),np.max(np.array(extra)[:,0]))
 out={'boost':np.array(extra).T.tolist()}
 (p/'clearance.json').write_text(json.dumps(out),'utf8')
if __name__=='__main__':run()