from projection import *
Xref=np.load(T.parent/'Tools/field.npy')
def xc(a,b,n,h,f):
 a=mapping[a.astype('i')];b=mapping[b.astype('i')]
 base=((np.arange(4)*nz)[:,None]*3+np.arange(3)).reshape(1,-1)
 j=(a[:,None]*3+base);l=(b[:,None]*3+base)
 val=(np.repeat(w,9,axis=0)[:,:,None]*n[:,None,:]).reshape(-1,12)
 rows=np.repeat(np.arange(len(a)),24);cols=np.hstack([j,l]).ravel()
 v=np.hstack([val,-val*(b<nz)[:,None]]).ravel()
 take=abs(v)>1.e-10
 M=sp.csr_matrix((v[take],(rows[take],cols[take])),shape=(len(a),12*nz))
 return M,np.array(h)

z=np.load(T/'between.npz')
keys,w,P=[z[k]for k in ['keys','vv','out']]
ok=~np.any((keys>5837)&(keys<5852),axis=1)
keys,w,P=keys[ok],w[ok],P[ok]
h=keys
ext=np.concatenate((Xref,np.zeros((4,len(orig)-N,3))),1)
ref=P-np.einsum('ki,ikjd->kjd',w,ext[:,keys])
def axes(P,h):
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
 A=np.repeat(h[:,:3],3,axis=1).ravel()
 D=np.tile(h[:,3:],(1,3)).ravel()
 n=np.repeat(norm,9,0)
 a=P[:,:3];b=P[:,3:]
 bias=np.einsum('ij,ij->i',(a[:,:,None]-b[:,None]).reshape(-1,3),n)

 margin=np.clip(.52*gap,.012,.15)
 print('gap',gap.min(),gap.max())
 return xc(A,np.minimum(N,D),n,np.repeat(margin,9)-bias,None)
M,y=axes(P,h)
for it in range(7):
 delta=project(M.indptr,M.indices,M.data,y,np.zeros(len(y)),900,0,M.shape[1])
 X=Xref.copy(); X[:,:nz]+=delta.reshape(4,nz,3)[:,mapping[:nz]]
 print('max',abs(delta).max(),'res',np.max(y-M@delta),flush=True)
 h=get(X)
 print('hits',len(h),h[:2],flush=True)
 if not len(h):
  np.save(T.parent/'Tools/field.npy',X);break
 m,b=rows(sat(h))
 M=sp.vstack([M,m],format='csr');y=np.r_[y,b-m@Xref[:,:nz].ravel()]

