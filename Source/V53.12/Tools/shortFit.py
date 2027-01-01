from shortSolve4 import *
from scipy.sparse.linalg import factorized
import sys
def sat(h,X):
 names=['0973','0972','Dress','0940']
 P=np.array([np.vstack((p[i+130,ids[:3]],d[names[j]][i,ids[3:]]))for i,j,*ids in h])
 ref=P
 a=ref[:,:3];b=ref[:,3:]
 e=np.roll(a,1,axis=1)-a;f=np.roll(b,1,axis=1)-b
 u=np.cross(e[:,0],e[:,1]);v=np.cross(f[:,0],f[:,1])
 cross=np.cross(e[:,:,None],f[:,None]).reshape(len(a),9,3)
 axes=np.concatenate([u[:,None],v[:,None],cross,np.cross(e,u[:,None]),np.cross(f,v[:,None])],1)
 axes/=np.maximum(1.e-15,L(axes))[:,:,None]
 axes=np.hstack([axes,-axes]);rd=np.swapaxes(axes,1,2)
 delta=(a@rd).min(1)-(b@rd).max(1)
 m=delta.argmax(1)
 norm=axes[np.arange(len(h)),m]
 gap=delta.max(1)
 alpha=W[130+h[:,0],2]
 A=np.repeat(h[:,2:5],3,axis=1).ravel()
 B=np.tile(np.where(h[:,1,None]==0,h[:,5:8],N),(1,3)).ravel()
 n=np.repeat(norm,9,0)
 bias=np.einsum('ij,ij->i',(a[:,:,None]-b[:,None]).reshape(-1,3),n)
 margin=np.maximum(.001,np.minimum(.23,.50*gap))
 Y=np.vstack([X[1],np.zeros((1,3))]);other=np.einsum('ij,ij->i',Y[A]-Y[B],n)*np.repeat(W[130+h[:,0],1],9)
 return np.column_stack([A,B,n,(np.repeat(margin,9)-bias-other)/np.repeat(alpha,9)])
def solve0(X):
 start=X[2].copy();I=sp.eye(N,format='csc')
 v=p[160]
 from scipy.spatial import cKDTree
 m,h=cKDTree(v).query_pairs(7.,output_type='ndarray').T
 J=np.arange(len(m));Q=sp.csr_matrix((np.r_[np.ones(len(m)),-np.ones(len(m))],(np.r_[J,J],np.r_[m,h])),shape=(len(m),N))
 AA=Q.T@sp.diags(.01+1./(.2+L(v[m]-v[h]))**2)@Q
 F=I*.08+D.T@sp.diags(10/(L(D@v)+.15)**1.45)@D+AA
 F=F.tocsc();M=factorized(F)
 active=np.empty((0,6))
 for iteration in range(12):
  off=np.einsum('ft,tij->fij',W,X)
  h=coll(off)
  print('iter',iteration,len(h),L(X[2]-start).max(),flush=True)
  if not len(h):
   report(X)
   return X
  if np.any(W[130+h[:,0],2]<.20):
   print('not suitable')
   return None
  active=np.unique(np.vstack([active,sat(h,X)]),axis=0)
  a1,b1=active[:,:2].astype(int).T;g=active[:,2:5];rhs=active[:,5]
  j=np.arange(len(a1))
  Z=sp.csr_matrix((np.r_[np.ones(len(j)),-np.ones(len(j))],(np.r_[j,j],np.r_[a1,b1])),shape=(len(j),N+1))[:,:N]
  w=np.flatnonzero((Z!=0).sum(0).A1)
  J=Z[:,w].tocsr()
  sub=np.zeros((N,len(w)));sub[w,np.arange(len(w))]=1.
  Q=M(sub)[w]
  y=rhs-np.sum(g*(J@start[w]),1)
  take=y> -10.
  A1=J[take];V=g[take];Y=y[take]
  def fn(k):
   t=A1.T@(k[:,None]*V);q=Q@t
   return .5*np.sum(q*t)-k@Y+.0000001*(k@k),np.sum(V*(A1@q),1)-Y+.0000002*k
  r=minimize(fn,np.zeros(len(Y)),bounds=[(0,None)]*len(Y),method='L-BFGS-B',jac=True,options={'maxiter':800,'ftol':1.e-13,'gtol':.00002})
  print('constraints',len(w),len(Y),r.nit,'min',r.jac.min(),flush=True)
  src=np.zeros_like(start);src[w]=A1.T@(r.x[:,None]*V)
  X[2]=start+M(src)
 return None
if __name__=='__main__':
 j=sys.argv[1]
 X=solve0(np.load(T/('shortX'+j+'.npy')))
 if X is not None:np.save(T/('shortFix'+j+'.npy'),X)

