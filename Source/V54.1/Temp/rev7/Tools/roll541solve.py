from pathlib import Path
import numpy as np,sys
R=Path(__file__).resolve().parents[1];T=R/'Temp'
c=np.load(R/'Tools/collar541.npz');m=np.load(T/'collarmapping.npy')
raw=np.load(T/'collarraw.npz')
v=raw['0937'];P=v[171];f=raw['0937f']
b=np.load(T/'collarPeaks.npy')[4]
rim=np.r_[129,c['rim'][:6],842,218,219,c['rim'][[6,7,8,10,11,12]],371]
# zero pad outermost anchors to protect the back and the brooch
rim=np.r_[126,rim]
ctrl=b[:,rim]-v[:,rim]
ctrl[:,0]=0;ctrl[:,8:10]=0;ctrl[:,-1]=0
ctrl[:,10,1]=6
def soft(t):
 x=np.clip(t,0,1);return x*x*(3-2*x)
def weight(radius=56,ex=1.0,sz=1.15,smooth=0):
 W=np.zeros((len(P),len(rim)))
 for u in (np.arange(9),np.arange(9,len(rim))):
  side=-1 if u[0]==0 else 1
  q=P[rim[u]]
  # spherical shoulder field adjusted for arc progress
  def phi(p):return np.arctan2(-p[:,1]-7,p[:,0]*side-15)
  t=phi(q);t[0]=max(t[0],t[1]+.15)
  if np.any(np.diff(t)>=0):print('angles',t);raise ValueError
  x=phi(P);j=np.clip(np.searchsorted(-t,-x)-1,0,len(t)-2)
  frac=np.clip((x-t[j])/(t[j+1]-t[j]),0,1)
  point=q[j]*(1-frac[:,None])+q[j+1]*frac[:,None]
  dist=np.linalg.norm((P-point)*[1,1,sz],axis=1)
  scale=soft((radius-dist)/(radius-5))**ex
  scale*=soft((side*P[:,0]-17)/24)
  w=np.eye(len(u))[j]*(1-frac[:,None])+np.eye(len(u))[j+1]*frac[:,None]
  W[:,u]=w*scale[:,None]
 if smooth>0:
  e=np.unique(np.sort(f[:,[[0,1],[1,2],[2,0]]].reshape(-1,2),1),axis=0)
  B=np.zeros((len(P),len(P)))
  B[e[:,0],e[:,1]]=1/np.maximum(1,np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1))
  B+=B.T;B/=np.maximum(B.sum(1,keepdims=True),.00001)
  W=(1-smooth)*W+smooth*B@W
 for i in range(len(rim)):W[rim[i]]=np.eye(len(rim))[i]
 return W
def evalw(W):
 return v+np.einsum('ij,fjk->fik',W,ctrl,optimize=True)
if __name__=='__main__':
 print(rim)
 A=[];H=[]
 for r in (35,42,52,60,70,82,96,122):
  for sz in (1,1.7):
   for sm in (0,.55):
    W=weight(r,1,sz,sm)
    A.append(evalw(W).astype('f'));H.append(W)
    print(len(A)-1,r,sz,sm,flush=True)
 np.save(T/'rollweights.npy',np.array(H))
 np.save(T/'rollvariants.npy',np.array(A))
