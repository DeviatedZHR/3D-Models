from midpattern import *
from scipy.sparse.linalg import factorized
# Project proposed deformations to separating half-spaces in the calibration poses.
# Select the separating plane using the previously approved clothed fit.
def sat(h):
 P=np.array([d[str(i)+'p'][ids]for i,*ids in h])
 alpha=np.array([d[str(i)+'a']for i in h[:,0]])
 init=np.vstack([np.zeros_like(p),np.zeros((len(orig)-N,3))]);ref=P+alpha[:,None,None]*init[h[:,1:]]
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
 alpha=np.array([d[str(i)+'a']for i in h[:,0]])
 A=np.repeat(h[:,1:4],3,axis=1).ravel()
 D=np.tile(h[:,4:],(1,3)).ravel()
 n=np.repeat(norm,9,0)
 a=P[:,:3];b=P[:,3:]
 bias=np.einsum('ij,ij->i',(a[:,:,None]-b[:,None]).reshape(-1,3),n)
 margin=np.maximum(.002,np.minimum(.12,.36*gap))
 return np.column_stack([A,np.minimum(N,D),n,(np.repeat(margin,9)-bias)/np.repeat(alpha,9)])
def stat(off):
 v=A@(p+off);r=(C@L(v))/ls
 for a in ['Dress_V','Dress_H','0940_V','0940_H']:
  h=np.array([n.startswith(a)for n in names]);print(a,np.round([ls[h]@r[h]/ls[h].sum(),r[h].min(),r[h].max()],4),flush=True)
def solve():
 dp=np.load(T/'middlefree.npy');start=dp.copy()
 I=sp.eye(N,format='csc')
 # Preserve coincident seams and thin shells.
 from scipy.spatial import cKDTree
 near=cKDTree(p).query_pairs(r=2.25,output_type='ndarray')
 X=incidence(*near.T,N)
 F=I*.052+E.T@sp.diags(36/(L(R)+.15)**1.35)@E+X.T@sp.diags(42/(L(X@p)+.25)**2)@X
 F=F.tocsc();M=factorized(F)
 active=np.empty((0,6))
 for iteration in range(12):
  h=get(dp)
  print(iteration,len(h),'residual',L(dp-start).max(),flush=True)
  stat(dp)
  if not len(h):break
  active=np.unique(np.vstack([active,sat(h)]),axis=0)
  a,b=active[:,:2].astype(int).T;g=active[:,2:5];rhs=active[:,5]
  Z=incidence(a,b,N+1)[:,:N]
  w=np.flatnonzero((Z!=0).sum(0).A1)
  J=Z[:,w].tocsr()
  sub=np.zeros((N,len(w)));sub[w,np.arange(len(w))]=1.
  # local set of contact vertices
  Q=M(sub)[w]
  y=rhs-np.sum(g*(J@start[w]),1)
  # drop inequalities that are very far from activation
  take=y> -12.
  A1=J[take];V=g[take];Y=y[take]
  def fn(k):
   t=A1.T@(k[:,None]*V);q=Q@t
   return .5*np.sum(q*t)-k@Y+.0000001*(k@k),np.sum(V*(A1@q),1)-Y+.0000002*k
  r=minimize(fn,np.zeros(len(Y)),bounds=[(0,None)]*len(Y),method='L-BFGS-B',jac=True,options={'maxiter':500,'ftol':1.e-13,'gtol':.00002})
  print('constraints',len(w),len(Y),r.nit,'min',r.jac.min(),flush=True)
  src=np.zeros_like(dp);src[w]=A1.T@(r.x[:,None]*V)
  dp=start+M(src)
  np.save(T/'midclose.npy',dp)
  if L(dp-start).max()>75:break
 if not len(h):np.save(T/'midpass.npy',dp)
if __name__=='__main__':solve()
