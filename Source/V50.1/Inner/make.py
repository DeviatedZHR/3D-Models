from basis import *
def smooth(x):
 r=np.clip(x,0.,1.);return r*r*(3.-2*r)
def patch():
 X,Y,Z=p.T
 front=smooth(-Y/96.)*smooth((214.-np.abs(X))/120.)*smooth((1040.-Z)/172.)*smooth(np.abs(X)/55.)
 e=front>.0001
 j=ids.copy().astype(int);q=w.copy()
 th=np.where(X>0,101,109)
 for i in np.where(e)[0]:
  n=np.where(j[i]==th[i])[0]
  if n.size:k=n[0]
  else:
   k=np.argmin(q[i])
   if q[i,k]>.0001:
    selectable=np.where((j[i]==1)|(j[i]>=144))[0]
    if len(selectable)<2:continue
    k=selectable[np.argmin(q[i,selectable])]
    z=selectable[np.argmax(q[i,selectable])]
    if z==k:continue
    q[i,z]+=q[i,k];q[i,k]=0.
   j[i,k]=th[i]
  old=q[i,k]; target=.375-.04*smooth((890.-Z[i])/120.)
  q[i]*=1.-front[i]*max(0,target-old)/max(1.e-8,1-old)
  q[i,k]=1.-(q[i].sum()-q[i,k])
  h=np.argsort(-q[i]);q[i],j[i]=q[i,h],j[i,h]
 # quantize preserving 16-bit unit sum
 q=np.rint(q*65535.)
 q[:,0]+=65535.-q.sum(axis=1)
 q/=65535.
 assert q.min()>=0.
 return np.where(e&((j!=ids).any(1)|(np.abs(q-w)>1.e-7).any(1)))[0],j,q
if __name__=='__main__':
 ix,J,W=patch()
 print(len(ix),[(i,W[i].round(3))for i in [264,2330]])
 np.savez_compressed(Path(__file__).with_name('patch.npz'),id946=ix,J946=J[ix],W946=W[ix])

