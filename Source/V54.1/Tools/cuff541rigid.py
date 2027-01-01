from cuff541warp import *
def build(kw):
 k,s,w,star=kw
 I,J,P,M,o=align(*kw)
 ind,da,dv0,Q=setup(*kw,dr=3)
 A=X[s][:,ind[0]].astype(float)
 rel=lambda n:(X[n]-A[:,None])@Q.transpose(0,2,1)
 cr=rel(k);sr=rel(s)
 r=P[s][37];n=norm(r[:,:2]);z=r[:,2]
 factor=np.maximum(n-34,0)*soft((-z-4)/12)*soft((z+94)/37)*.62/np.maximum(n,1)
 dv=np.c_[-r[:,:2]*factor[:,None],np.zeros(len(r))]
 f=sr[37]+dv0
 ax=P[k][37,:,0];ay=P[k][37,:,1]
 curl=soft((-ax-3)/24)*soft((ay+83)/42)
 pts=cr[37]+da[:297]
 return cr,sr,f,z,pts,ind,Q,A,I,J
if __name__=='__main__':
 for kw in pairs:
  k,s,w,star=kw;cr,sr,f,z,ca,ind,Q,A,I,J=build(kw)
  np.savez(T/f'cuffRigid{k}.npz',**{k:cr,s:sr,w:(X[w]-A[:,None])@Q.transpose(0,2,1),star:(X[star]-A[:,None])@Q.transpose(0,2,1)},f=f,z=z,ca=ca,ind=ind)
