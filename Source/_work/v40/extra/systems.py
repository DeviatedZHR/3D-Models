"""Select a stable support orientation in each contact interval using footprint samples.
Complies with preselected principal wrist paths. Uses no frame-dependent target pose."""
from support import *
from scipy.stats import qmc
def grid(h):
 # Uniform SO(3) in constrained yaw, pitch, roll coordinates. Jaw-like opposite palms.
 q=qmc.Sobol(5,scramble=False).random_base2(13)
 sg=1-2*h
 if h==0:
  lo=[-9,-2,-1.24,-.62,-1.12];hi=[28,30,-.18,.0,.76]
 else:
  lo=[-8,-3,-.48,-.71,-.99];hi=[24,32,.79,-.01,1.04]
 return lo+(np.array(hi)-lo)*q
def ufield(a):
 from scipy.ndimage import maximum_filter
 b=a.copy();b[b<100]=385.
 return gaussian_filter(b,.34)
def support(k,h,q,dense=60):
 W=M[k,h,:3,3]*1e3;R0=M[k,h,:3,:3];sign=1-2*h
 Hc,Hb=terrain[times.tolist().index(k)];T=ufield(np.maximum(Hc,Hb+1.4))
 Hc=ufield(Hc)
 loc=(X[k,N[h]:N[h+1]]-W)@R0
 ids=np.flatnonzero(loc[:,1]>0)[::dense]
 # Denser points near wrist and distal ends.
 ids=np.union1d(ids,np.flatnonzero(Z[h]<7)[::max(1,dense//2)])
 v=loc[ids];z=Z[h,ids];sy=np.sin(q[:,2]);cy=np.cos(q[:,2]);sp=np.sin(q[:,3]);cp=np.cos(q[:,3])
 y=np.stack([sy*cp,-cy*cp,sp],axis=1);x=sign*np.stack([-sy*sp,cy*sp,cp],axis=1)
 x=R.from_rotvec(y*q[:,4:5]).apply(x)
 rot=np.stack([x,y,np.cross(x,y)],2)
 P=v@rot.transpose(0,2,1)+W
 P[:,:,:2]+=q[:,None,:2]
 # Common lateral bounds between hands. Avoid placing both near the same point.
 cross=np.maximum(0.,8.-np.min(P[:,:,0]*sign,axis=1))
 m=np.array([(P[:,:,1]+245)/3,(P[:,:,0]+300)/3])
 lower=P[:,:,2]-map_coordinates(T,m,order=1,cval=370.)
 glob=lower.min(1)
 arr=P[:,:,2]-map_coordinates(Hc,m,order=1,cval=370.)
 dz=np.clip(1.9-glob,-37.,13.)
 gap=np.stack([arr[:,mask].min(1)+dz for mask in (z==0,z==1,(z>=3)&(z<=6),z==2)],axis=1)
 cost=(np.minimum(gap[:,0],gap[:,1])-2.2)**2+np.maximum(0.,gap[:,1]-5.)**2*.18+(gap[:,2]-2.45)**2*1.25+np.maximum(0.,gap[:,0]-6.)**2*.035+np.minimum(0,glob+dz-1.5)**2*40
 cost+=.04*(q[:,0]**2+q[:,1]**2+dz**2)+2.*cross**2+(q[:,2]+sign*.48)**2*12+q[:,4]**2*5
 return cost,dz,gap,rot
def solve(h):
 q=grid(h)
 # Fit the load-bearing pose from the low-velocity region of the seated end, common orientation to avoid jumps.
 low=M[:,2,2,3]<.502
 watch=np.where(low)[0]
 sel=watch[np.linspace(0,len(watch)-1,3,dtype=int)]
 for it,(num,ids,dense) in enumerate([(285,sel,93),(36,watch[::2],25),(1,watch,5)]):
  c=[]
  for k in ids:
   a=support(k,h,q,dense);c.append(a[0])
  ia=np.argsort(np.mean(c,axis=0));q=q[ia[:num]]
  print('tier',h,it,round(np.mean(c,axis=0)[ia[0]],2),q[0].round(3),flush=True)
 return q
if __name__=='__main__':
 U=np.zeros((len(M),2,10))
 for h in [0,1]:
  q=solve(h);raw=[];W=[]
  for k in times:
   hip=M[k,2:4,:3,3].mean(0)*1e3;pos=M[k,h,:3,3]*1e3
   active=smooth(hip[2],536,504)*smooth(hip[1]-pos[1],124,219)*smooth(abs(pos[0]-hip[0]),245,156)
   a,dz,gap,rot=support(k,h,q,4)
   W.append(active);raw.append(dz[0])
   if active>.68:print(h,k+911,'gap',gap[0].round(1),'dz',dz[0].round(1),flush=True)
  W=gaussian_filter1d(W,1.7,mode='nearest')
  zz=gaussian_filter1d(raw,1.,mode='nearest')
  for j,k in enumerate(times):
   if W[j]<.001:continue
   U[k,h,:2]=q[0,:2]*W[j]
   U[k,h,2]=max(zz[j],raw[j]-.32)*W[j]**2
   U[k,h,3:6]=R.from_matrix(rot[0]@M[k,h,:3,:3].T).as_rotvec()*W[j]
 np.savez('G.npz',q=U)
