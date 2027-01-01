from basefit import *
from numba import njit
from scipy import sparse as sp
def refresh():
 if (T/'shorts.npy').exists():
  q=np.load(T/'shorts.npy')
  for f in frames:d[str(f)+'p'][ix[7]:ix[8]]=q[f]
refresh()
nz=ix[2]
edges=np.vstack(ei)
m=(edges[:,1]<nz)&(L0>1)&(rest[edges,2].mean(1)<1080)
ee=np.vstack([k.edges(d['0t'+k0]) for k0 in ['Dress','0940']])
ee=ee[rest[ee,2].mean(1)<1150];r0=L(rest[ee[:,0]]-rest[ee[:,1]])
# Keep duplicate seam vertices together after welding.
_,idx,rev=np.unique(np.concatenate([d[str(j)+'p'][:nz]for j in [0,140,160]],axis=1).round(4),axis=0,return_index=True,return_inverse=True)
mapping=np.full(N+1,nz);mapping[:nz]=idx[rev.ravel()]
wtable=np.zeros((172,4))
for f in frames:wtable[f]=wt[f]
def constraints(a,b,n,h,f):
 a=mapping[a.astype('i')];b=mapping[b.astype('i')]
 base=((np.arange(4)*nz)[:,None]*3+np.arange(3)).reshape(1,-1)
 j=(a[:,None]*3+base);l=(b[:,None]*3+base)
 val=(wtable[f,:,None]*n[:,None,:]).reshape(-1,12)
 rows=np.repeat(np.arange(len(a)),24);cols=np.hstack([j,l]).ravel()
 v=np.hstack([val,-val*(b<nz)[:,None]]).ravel()
 take=abs(v)>1.e-10
 M=sp.csr_matrix((v[take],(rows[take],cols[take])),shape=(len(a),12*nz))
 return M,np.array(h)
def rows(z):
 return constraints(z[:,1],z[:,2],z[:,3:6],z[:,6],z[:,0].astype(int))
@njit(cache=True)
def project(ind,ix,d0,target,soft,nround,eq,n):
 u=np.zeros(n);q=np.zeros(len(target));r=np.zeros(len(target))
 for i in range(len(target)):
  a=soft[i]
  for j in range(ind[i],ind[i+1]):a+=d0[j]**2
  r[i]=1./max(a,1e-12)
 for it in range(nround):
  worst=0.
  for i in range(len(target)):
   a=target[i]-soft[i]*q[i]
   for j in range(ind[i],ind[i+1]):
    a-=d0[j]*u[ix[j]]
   v=a*r[i]
   if i>=eq:v=max(v,-q[i])
   if abs(v)<1.e-11:continue
   worst=max(worst,abs(v))
   for j in range(ind[i],ind[i+1]):u[ix[j]]+=v*d0[j]
   q[i]+=v
  if worst<1.e-6:break
 return u
def off(x,f):return np.einsum('i,ijk->jk',wt[f],x)
def sat(h):
 P=np.array([d[str(i)+'p'][ids]for i,*ids in h])
 ref=P.copy()
 for f in np.unique(h[:,0]):
  mask=h[:,0]==f;ref[mask]+=np.vstack([off(startref,f),np.zeros((len(orig)-N,3))])[h[mask,1:]]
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
 A=np.repeat(h[:,1:4],3,axis=1).ravel()
 D=np.tile(h[:,4:],(1,3)).ravel()
 n=np.repeat(norm,9,0)
 a=P[:,:3];b=P[:,3:]
 bias=np.einsum('ij,ij->i',(a[:,:,None]-b[:,None]).reshape(-1,3),n)
 margin=np.minimum(.30,.63*np.maximum(.0005,gap))
 return np.column_stack([np.repeat(h[:,0],9),A,np.minimum(N,D),n,np.repeat(margin,9)-bias])

def path_constraints(X):
 out=[];fix=[];pen=[]
 for f in [140,144,147,150,153,156,160,163,165,167,168]:
  p=d[str(f)+'p'][:N]+off(X,f)
  q=A@p;ll=L(q)+1.e-8;dev=C@ll-ls
  errs=dev/ls
  tol= .00045 if f==160 else .002 if f in [144,150,153] else .007
  aim=np.where(isv,np.clip(errs,-tol,tol),np.clip(errs,-.02,.028))
  sel=np.flatnonzero(abs(errs-aim)>.0001)
  if not len(sel):continue
  B0=sp.hstack([(C@sp.diags(r)@A)[sel,:nz] for r in (q/ll[:,None]).T]).tocoo()
  I=mapping[B0.col%nz]*3+B0.col//nz
  mat=sp.csr_matrix((B0.data,(B0.row,I)),shape=(len(sel),3*nz))
  m=sp.hstack([mat*t for t in wt[f]],format='csr');m.eliminate_zeros()
  out.append(m);fix.append((aim[sel]-errs[sel])*ls[sel]+m@X[:,:nz].ravel())
  pen.extend(np.where(isv[sel],.12 if f==160 else 1.,3.))
 return sp.vstack(out).tocsr(),np.concatenate(fix),np.array(pen)
def length(X,lim):
 c=[]
 for f in frames:
  p=d[str(f)+'p'][:N]+off(X,f);v=p[ee[:,0]]-p[ee[:,1]];l=L(v);bad=l>r0*lim
  if not np.any(bad):continue
  a,b=ee[bad].T;n=-v[bad]/l[bad,None];q=d[str(f)+'p']
  h=-np.sum(n*(q[a]-q[b]),axis=1)-lim*r0[bad]
  c.append(np.column_stack([np.full(len(a),f),a,b,n,h]))
 q=d['160p'];pp=q[:N]+off(X,160)
 for i in np.flatnonzero(pp[:nz,2]<515.3):c.append([[160,i,N,0,0,1,515.42-q[i,2]]])
 return np.vstack(c)
startref=np.load(T/'pass2.npy')
def solve():
 start=startref.copy()
 start[:,:nz]=start[:,mapping[:nz]]
 X=start.copy();active=np.empty((0,7));e0=np.empty((0,7));h=get(X)
 for it in range(15):
  peak=max(np.max(L((d[str(i)+'p'][:N]+off(X,i))[ee[:,0]]-(d[str(i)+'p'][:N]+off(X,i))[ee[:,1]])/r0) for i in frames)
  print(round(peak,4),it,'hits',len(h),'max',round(float(L(X-start).max()),3),flush=True)
  if it>1 and not len(h):
   np.save(T/'pass3.npy',X)
   if it>=5 and not len(length(X,1.565)):break
  if len(h):active=np.unique(np.r_[active,sat(h)],axis=0)
  if it<12:
   e0=np.unique(np.r_[e0,length(X,1.459)],axis=0)
   g,v,t=path_constraints(X)
  e,u=rows(e0);m,b=rows(active)
  M=sp.vstack([g,e,m],format='csr');M.eliminate_zeros()
  rhs=np.r_[v,u,b]-M@start[:,:nz].ravel()
  mask=np.r_[np.ones(len(t)+len(u),bool),rhs[len(t)+len(u):]>-12.]
  soft=np.r_[t,np.full(len(u),.0008),np.zeros(len(b))][mask]
  M=M[mask]
  print('eq,edges,hits',len(t),len(u),len(b),flush=True)
  corr=project(M.indptr,M.indices,M.data,rhs[mask],soft,130 if it<7 else 330,len(t),M.shape[1])
  X[:,:nz]=start[:,:nz]+corr.reshape(4,nz,3)[:,mapping[:nz]]
  np.save(T/'now.npy',X)
  h=get(X)
 for i in [140,144,146,150,153,160,165,168]:check(X,i)
 print('last hits',len(h),h[:3],flush=True)
if __name__=='__main__':solve()
