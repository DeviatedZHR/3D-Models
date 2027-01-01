from trim import *
from solve import handproxies,push,orient
import numpy as np
data=dict(np.load(S/"round5.npz")); K='Game_0951';g=data[K]
D=coords(951)+g@R
hh=coords(849)
hip=blur(smooth(-hh[:,abs(P[849][:,2]-.555)<.024,1].mean(1),.139,.274),1.)
# tuck the rail roots into the junction of the side panel and coat, retaining exposed tips
D[:,:124,2]+=.011*hip[:,None]
D[:,:124,0]-=.0045*hip[:,None]
# Reattach both rigid rivets by barycentric projection to the actual coat surface.
s=P[940]; T=I[940]
q=coords(940)+data['Game_0940']@R
for ids,side in [(slice(124,167),-1),(slice(167,210),1)]:
 c=P[951][ids].mean(0)
 x,y,z=s[T].transpose(1,0,2)
 n=orient(np.cross(y-x,z-x))
 forward=np.array([.40*side,-.914,0])
 e=np.stack([y-x,z-x,forward*np.ones_like(x)],axis=-1)
 coeff=(np.linalg.pinv(e)@(c-x)[...,None])[...,0]
 ok=(coeff[:,0]>=0)&(coeff[:,1]>=0)&(coeff[:,0]+coeff[:,1]<=1)&(abs(n@forward)>.2)
 j=np.argmin(np.where(ok,coeff[:,2],np.inf)+(np.abs(coeff[:,2])>.04)*100)
 a,b,o=coeff[j];print('rivet',side,j,a,b,o)
 A1,A2,A3=q[:,T[j]].transpose(1,0,2)
 nf=orient(np.cross(A2-A1,A3-A1))*np.sign(n[j]@forward)
 target=A1+a*(A2-A1)+b*(A3-A1)+nf*.0022
 shift=target-D[:,ids].mean(1)
 D[:,ids]+=shift[:,None,:]
for side in [1,-1]:
 p,n,r,cap=handproxies(side)[0]
 n[:,1]*=1.4;n=orient(n)
 a=push(D.astype('f'),p,n,.006,.055)
 for ids in [slice(0,124),slice(124,167),slice(167,210)]:
  if (side==-1 and ids.start!=124)or(side==1 and ids.start==124):continue
  if ids.start==0:
   w=np.exp(-.5*((P[951][ids,1,None]-P[951][None,ids,1])/.025)**2)
   u=(a[:,ids,None]*w[None]).max(1)
  else:u=a[:,ids].max(1,keepdims=True)
  D[:,ids]-=blur(u,.56)[:,:,None]*n[:,None,:]
data[K]=outloc(D-coords(951))
print('peak',mm(length(data[K]).max()))
np.savez(S/'candidate.npz',**data)
