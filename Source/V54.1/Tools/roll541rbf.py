from roll541solve import *
from scipy.spatial.distance import cdist
def rbf(sx=35,sy=35,sz=25,reg=.003,kind=1):
 q=P/[sx,sy,sz]
 dist=cdist(q,q[rim])
 s=dist[rim]
 if kind==0:k=lambda x:np.exp(-x*x)
 if kind==1:k=lambda x:(1+2*x)*np.exp(-2*x)
 if kind==2:k=lambda x:(1+3*x+3*x*x)*np.exp(-3*x)
 if kind==3:k=lambda x:np.maximum(1-x/2,0)**4*(1+2*x)
 W=k(dist)@np.linalg.inv(k(s)+reg*np.eye(len(s)))
 W*=soft((np.abs(P[:,0])-9)/30)[:,None]*soft((53-P[:,1])/35)[:,None]
 W*=soft((P[:,2]-1280)/42)[:,None]
 W[rim]=np.eye(len(rim))
 return W
if __name__=='__main__':
 H=[]
 for sx in [25,35,47,63,82]:
  for sz in [20,34,50]:
   for kind in range(4):
    w=rbf(sx,sx,sz,.001,kind);H.append(w)
 np.save(T/'rollweights.npy',np.array(H))
 V=np.lib.format.open_memmap(T/'rollvariants.npy','w+',dtype='f',shape=(len(H),*v.shape))
 for j,w in enumerate(H):V[j]=evalw(w)
