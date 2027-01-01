from cuff541frame import *
def soft(x):
 t=np.clip(x,0.,1.);return t*t*(3-2*t)
def trial(k,s,w,star):
 q=np.load(T/f'cuff{k}.npz')
 I=q['I'];J=q['J'];A=q[k].copy();B=q[s].copy()
 n=norm(B[171,:,:2]);z=B[171,:,2];x=B[171,:,0]
 rad=norm(A[171,:,:2]);ax=A[171,:,0];ay=A[171,:,1]
 curl=soft((-ax-3)/24)*soft((ay+83)/42)
 def simulate(dr,comp,offset,bow=8):
  a=A.copy();a[:,:,0]-=curl*dr
  b=B.copy()
  # Ease upper folds away from the band.
  gain=soft((-z-4)/12)*soft((z+94)/37)
  factor=np.maximum(n-34,0)*gain*comp/np.maximum(n,1)
  b[:,:,:2]*=(1-factor[None,:,None]);b[:,:,2]-=gain*offset
  return a,b
 return simulate
if __name__=='__main__':
 for k,s,w,star in pairs:
  calc=trial(k,s,w,star)
  res=[]
  for dr in [4,8,12,16]:
   for cp in [0.,.32,.62,.88]:
    for off in [0,10,20,30]:
     a,b=calc(dr,cp,off);res.append((a[[171,37,0]],b[[171,37,0]]))
  np.savez(T/f'cuffSim{k}.npz',A=np.array([q[0]for q in res]),B=np.array([q[1]for q in res]))
