from roll541harm import *
def alter(W,k=1,h=.3,arm=1,fix=0):
 W=W.copy()
 j=(P[:,1]>-24)&(P[:,0]>100)
 W[j]*=soft((-P[j,1]-13)/11)[:,None]
 W[[370,371,373,374,375,376,377,378,379]]=0.
 for a1,b1 in [(838,151),(840,839),(837,839),(367,368)]:
  W[a1]=W[b1]*k+(1-k)*W[a1]
 W[[159,97,163]]*=h
 W[[95,154,156,164,166]]*=arm
 if fix:
  for i,j in [(148,147),(152,147),(153,150),(157,158),(234,229),(235,228),(361,235),(362,363)]:
   W[i]+=fix*(W[j]-W[i])
 return W
if __name__=='__main__':
 H=[]
 for i in (0,1,2,3):
  base=calc(*[(40,1,1),(35,1.5,1),(26,2.5,1),(37,1.3,1)][i])
  for k in (0,.8,1):
   for h in (0,.45):
    for arm in (1,.8):
     for fix in (0,.40):
      H.append(alter(base,k,h,arm,fix))
 np.save(T/'rollweights.npy',np.array(H))
 V=np.lib.format.open_memmap(T/'rollvariants.npy','w+',dtype='f',shape=(len(H),*v.shape))
 for j,w in enumerate(H):V[j]=evalw(w)
