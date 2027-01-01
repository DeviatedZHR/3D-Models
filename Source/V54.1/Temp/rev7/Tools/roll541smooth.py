from roll541band import *
def smooth(g,h,z,j):
 W,Z=band(g,h,z)
 X=np.c_[W,Z]
 M=mat(np.maximum(le,1.0)**-1.5)
 M=sp.diags(1/np.maximum(.0001,np.asarray(M.sum(1))[:,0]))@M
 gain=np.ones(len(P));gain[rim]=0
 gain[[132,137,141,145,149,833,222,225,226,234,365,838,840,837,367]]=0
 gain[[97,159,163]]=.60
 for key,row in rows.items():gain[row[:3]]=[.03,.09,.17]
 gain*=soft((P[:,2]-1320)/27)*soft((-P[:,1]-23)/27)
 for u in range(j):
  X+=.72*gain[:,None]*(M@X-X)
 return X[:,:-1],X[:,-1]
if __name__=='__main__':
 H=[];Z=[]
 for g in (1,.931):
  for h in (.55,.7,.90):
   for z in (6.,8.,10.,12.):
    for j in (1,2,4):
     x,y=smooth(g,h,z,j);H.append(x);Z.append(y)
 np.save(T/'rollweights.npy',np.array(H));np.save(T/'rolllift.npy',np.array(Z))
 V=np.lib.format.open_memmap(T/'rollvariants.npy','w+',dtype='f',shape=(len(H),*v.shape))
 for j,w in enumerate(H):
  V[j]=evalw(w);V[j,:,:,2]+=Z[j]
