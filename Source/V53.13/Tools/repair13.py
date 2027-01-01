from backfit import *
def cap(X,limit):
 out=[];maxr=[]
 for f in range(132,170):
  r=d[str(f)+'p'][:nz];p=r+off(X,f)[:nz];e=p[ea]-p[eb];l=L(e);n=-e/l[:,None]
  fr=L(r[ea]-r[eb])/r0;rat=l/r0
  lim=limit+(.047*step(sel[ee].min(1),1,0))
  mask=(rat>lim-.0015)
  aa=ea[mask];bb=eb[mask];nv=n[mask]
  bias=-np.sum(nv*(r[aa]-r[bb]),axis=1)-lim[mask]*r0[mask]
  out.append(np.column_stack([np.full(len(aa),f),aa,bb,nv,bias]))
  maxr.append([rat.max(),rat[r0>1].max()])
  if f in (159,160,161):
   area=np.flatnonzero((r[:,2]<528)&(sel>0))
   out.append(np.column_stack([np.full(len(area),f),area,np.full(len(area),N),np.zeros((len(area),2)),np.ones(len(area)),515.45-r[area,2]]))
 print('peak',np.max(maxr,0),flush=True)
 return np.vstack(out)
def solve13(arg='smooth',dest='repair'):
 X=np.load(T/(arg+'.npy'))
 start=X[:,:nz].ravel().copy()
 active=np.empty((0,7));hist=[];h=get(X)
 for it in range(13):
  print('it',it,len(h),h[:1],flush=True)
  if len(h):active=np.unique(np.r_[active,sat(h)],axis=0)
  if not len(h) and it>=5:break
  if it<7:
   e=cap(X,1.401)
   hist.append(e);e=np.unique(np.vstack(hist),axis=0)
  c=rows(e);a=rows(active)
  M=sp.vstack([c[0],a[0]],format='csr')
  rhs=np.r_[c[1],a[1]]-M@start
  M.data*=D[M.indices];M.eliminate_zeros()
  soft=np.r_[np.where(e[:,2]==N,0.,.0003),np.zeros(len(active))]
  mask=(np.diff(M.indptr)>0)&(rhs>-12)
  M=M[mask].tocsr()
  delta=project(M.indptr,M.indices,M.data,rhs[mask],soft[mask],580,0,M.shape[1])
  X[:,:nz]=(start+delta*D).reshape(4,nz,3)[:,mapping[:nz]]
  np.save(T/f'{dest}{it}.npy',X)
  h=get(X)
 stats13(X)
 if not len(h):np.save(T/(dest+'.npy'),X)
if __name__=='__main__':solve13(*sys.argv[1:])
