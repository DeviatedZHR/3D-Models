from pathlib import Path
import numpy as np,itertools
d=np.load(Path(__file__).parent/'armsleft.npz')
def intersect(a,b):
 def hit(a,b):
  l=b[:,1]-b[:,0];m=b[:,2]-b[:,0]
  n=np.cross(l,m);x=a-b[:,0,None];v=np.roll(a,-1,1)-a
  def dot(u,w):return (u*w).sum(-1)
  D=dot(v,n[:,None])
  r=-dot(x,n[:,None])/D
  xx=np.cross(v,x)/D[:,:,None]
  t=dot(xx,m[:,None]);u=-dot(xx,l[:,None])
  return np.any((r>=0)&(r<=1)&(t>=0)&(u>=0)&(t+u<=1),1)
 return hit(a,b)|hit(b,a)
for keys,a,b in [([8,9,10,11],('0943',[78,81,79]),('0940',[2234,2233,2231])),([14,15],('0938',[100,99,98]),('0943',[90,91,105]))]:
 A=np.stack([d[a[0]+str(i)][a[1]] for i in keys])
 B=np.stack([d[b[0]+str(i)][b[1]] for i in keys])
 print((A[0]-B[0,0]).round(2),(B[0]-B[0,0]).round(2),intersect(A,B))
 vv=np.array(list(itertools.product(np.arange(-3.,3.1,.25),repeat=3)))
 for sel in ([1],[2],[1,2],[0]):
  scale=np.isin(range(3),sel)
  r=intersect(np.tile(A,(len(vv),1,1)),np.tile(B,(len(vv),1,1))+np.repeat(vv[:,None,:]*scale[:,None],len(A),0))
  good=vv[~r.reshape(-1,len(A)).any(1)]
  print(sel,len(good),good[np.linalg.norm(good,axis=1).argsort()[:4]].tolist())
for i in (7,8,9,10,11,12,13,14,15,16):
 r=d["0938"+str(i)]
 print(i,(r[442]-r[112]).round(),(r[98]-r[95]).round(1),r[104].round(1))
