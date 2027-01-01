from projection import *
X0=np.load(T/'seam.npy')
def rot(theta,y0,z0):
 X=X0.copy();p=d['160p'][:N]+off(X,160)
 x,y,z=p.T
 a=theta*step(y,y0+70,y0-62)*step(rest[:N,2],986,897)*step(abs(x),222,120)
 X[3,:,1]+=(np.cos(a)-1)*(y-y0)-np.sin(a)*(z-z0)
 X[3,:,2]+=(np.cos(a)-1)*(z-z0)+np.sin(a)*(y-y0)
 return X
for i,param in enumerate([(.115,-88,657),(.145,-116,655),(.088,-78,664)]):
 X=rot(*param);np.save(T/f'rot{i}.npy',X)
 h=get(X)
 print('hits',i,len(h),flush=True)
 if len(h):
  print(np.unique(np.stack([h[:,0],np.searchsorted(ix,h[:,1],side='right'),np.searchsorted(ix,h[:,4],side='right')],axis=1),axis=0,return_counts=True),flush=True)
 check(X,160)

