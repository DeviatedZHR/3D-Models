from cuff541frame import *
def soft(x):
 t=np.clip(x,0.,1.);return t*t*(3-2*t)
def lin(U,V):
 a=unit(U);b=unit(np.cross(a,V));c=unit(np.cross(b,a));return np.stack([a,c,b],-2)
def setup(k,s,w,star,dr=12,comp=.62,offset=0,bow=9):
 I,J,P,M,o=align(k,s,w,star)
 A=P[k];B=P[s]
 ind=J[[np.argmin(B[171,J,0]),np.argmax(B[171,J,0]),np.argmin(B[171,J,1]),np.argmax(B[171,J,1])]]
 F=X[s][:,ind];Q=lin(F[:,1]-F[:,0],F[:,3]-F[:,2])
 n=norm(B[171,:,:2]);z=B[171,:,2]
 ax=A[171,:,0];ay=A[171,:,1]
 curl=soft((-ax-3)/24)*soft((ay+83)/42)
 gain=soft((-z-4)/12)*soft((z+94)/37)
 factor=np.maximum(n-34,0)*gain*comp/np.maximum(n,1)
 du=np.c_[-dr*curl,np.zeros((len(ax),2))]
 dv=np.c_[-B[171,:,:2]*factor[:,None],-gain*offset]
 da=np.r_[du,np.zeros((99,3))]
 da[297:375,2]=np.repeat([.62,1,.48],26)*bow
 return ind,da@M.T@Q[171].T,dv@M.T@Q[171].T,Q
if __name__=='__main__':
 data=dict(np.load(R/'Tools/cuff541.npz'))
 for kw in pairs:
  k,s,w,star=kw
  ind,da,dv,Q=setup(*kw,dr=9 if k=='0941'else 13)
  data[k+'anchors']=ind;data[k+'warp']=da;data[s+'warp']=dv
 np.savez(R/'Tools/cuff541.npz',**data)
