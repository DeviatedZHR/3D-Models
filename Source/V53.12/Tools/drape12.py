from projection import *
X0=np.load(T/'seam.npy')
for i in frames:d[str(i)+'p'][:N]+=off(X0,i)
start=(np.load(T/'rot0.npy')-X0)*.91
X=X0+start; active=np.empty((0,7))
mask=(rest[ee[:,0],2]<915)&(rest[ee[:,1],2]<915)&(ee[:,1]<3339)
e=ee[mask];Lr=r0[mask]
g=incidence(mapping[e[:,0]],mapping[e[:,1]],nz)
g=sp.kron(sp.hstack([g*0,g*0,g*0,g],format='csr'),sp.eye(3),format='csr')
g.eliminate_zeros()
stretch=np.empty((0,7))
h=get(X)
for it in range(12):
 print('hits',len(h),flush=True)
 if not len(h) and it>=4:
  np.save(T/'drape2.npy',X)
  check(X,160);break
 if len(h):active=np.unique(np.r_[active,sat(h)],axis=0)
 for fi in range(155,164):
  r=d[str(fi)+'p'][:N];p=r+off(X-X0,fi)
  a,b=e.T;v=p[a]-p[b];l=L(v);bad=l>1.495*Lr
  if not bad.any():continue
  a,b=a[bad],b[bad];n=-v[bad]/l[bad,None]
  hh=-np.sum(n*(r[a]-r[b]),axis=1)-1.495*Lr[bad]
  stretch=np.unique(np.r_[stretch,np.column_stack([np.full(len(a),fi),a,b,n,hh])],axis=0)
 m,b=rows(np.r_[stretch,active])
 M=sp.vstack([g,m],format='csr')
 rhs=np.r_[np.zeros(g.shape[0]),b-m@start[:,:nz].ravel()]
 soft=np.r_[np.full(g.shape[0],.38),np.full(len(stretch),.008),np.zeros(len(active))]
 delta=project(M.indptr,M.indices,M.data,rhs,soft,400,g.shape[0],M.shape[1])
 X=X0+start;X[:,:nz]+=delta.reshape(4,nz,3)[:,mapping[:nz]]
 print('max',abs(delta).max(),np.max((rhs-M@delta)[g.shape[0]:]),flush=True)
 h=get(X)
