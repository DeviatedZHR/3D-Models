from projection import *
from scipy.spatial import cKDTree
R=rest[:nz];x,y,z=R.T
sel=step(y,-7,41)*step(z,1102,1061)
ee=np.vstack([k.edges(d['0t'+lab]) for lab in ('Dress','0940')])
ee=ee[(sel[ee].max(1)>0)&(R[ee,2].mean(1)<1100)]
r0=L(R[ee[:,0]]-R[ee[:,1]])
# Preconditioned corrections, taper to zero away from the rear panels.
D=np.tile(np.repeat(sel,3),4)
def aim():
 g=np.zeros((4,N,3))
 for n,f in enumerate([144,150,154,160]):
  p=d[str(f)+'p'][:nz]; xx,yy,zz=p.T
  for lab in ('Dress','0940'):
   ids=np.unique(d['0t'+lab])
   ids=ids[sel[ids]>.01];s=p[ids];tree=cKDTree(s)
   dst,i=tree.query(s,12);sigma=16.
   w=np.exp(-.5*(dst/sigma)**2);w/=w.sum(1)[:,None]
   dev=np.sum((s[i]-s[:,None])*w[:,:,None],1)
   Q=s[i]-s[:,None];norm=np.linalg.eigh((Q*w[:,:,None]).transpose(0,2,1)@Q)[1][:,:,0]
   smooth=norm*np.sum(dev*norm,axis=1)[:,None]
   g[n,ids]=np.clip(smooth,-2.7,2.7)*(.46 if n==3 else .25)
  if n==3:
   # Flatten the loaded hem against the seat, round off the free edge of the footprint.
   target=np.where(np.arange(nz)<ix[1],515.55,515.95)
   dz=np.maximum(0.,zz-target)
   ww=step(zz,549,526)*step(yy,69,127)*step(abs(xx),205,148)
   g[n,:nz,2]=g[n,:nz,2]*(1-ww)-ww*dz*.84
   g[n,:nz,1]-=step(yy,207,247)*step(zz,520,563)*step(zz,694,608)*2.65
  g[n,:nz]*=sel[:,None]
 return g
X0=aim()
ea,eb=ee.T
def lengthC(x,iter):
 out=[];q0=[];soft=[]
 for f in range(134,170):
  r=d[str(f)+'p'][:nz];p=r+off(x,f)[:nz];e=p[ea]-p[eb];l=L(e);X=l/r0;n=-e/l[:,None]
  frac=np.minimum(1,sel[ee].mean(1)*1.5)
  lim=np.where(r0<1.2,1.413,1.358)
  lim=1.46-frac*(1.46-lim)
  mask=(X>lim-.001)
  aa=ea[mask];bb=eb[mask];nv=n[mask]
  bias=-np.sum(nv*(r[aa]-r[bb]),axis=1)-lim[mask]*r0[mask]
  out.append(np.column_stack([np.full(len(aa),f),aa,bb,nv,bias]))
  if f in (144,150,154,157,160,163,165):
   a=L(r[ea]-r[eb])/r0
   m=(a>1.145)&(a<1.35)&(r0>1.25)
   aa=ea[m];bb=eb[m];nv=n[m];bias=-np.sum(nv*(r[aa]-r[bb]),axis=1)-1.164*r0[m]
   q0.append(np.column_stack([np.full(len(aa),f),aa,bb,nv,bias]))
   soft.extend(np.where(a[m]<1.28,.45,1.45))
  if f in (159,160,161):
   area=np.flatnonzero((r[:,2]<528)&(sel>0))
   out.append(np.column_stack([np.full(len(area),f),area,np.full(len(area),N),np.zeros((len(area),2)),np.ones(len(area)),515.48-r[area,2]]))
 return np.vstack(out),np.vstack(q0),np.array(soft)
def stats13(X):
 for f in [144,150,157,160,165]:
  p=d[str(f)+'p'][:N]+off(X,f)
  edge=L(p[ea]-p[eb])/r0
  print(f,stats((C@L(A@p))/ls),np.percentile(edge,[95,100]).round(4),np.round(p[:nz,2].min(),3),[(int((p[i:j,2]<517).sum()),int((p[i:j,2]<520).sum())) for i,j in zip(ix[:2],ix[1:3])],flush=True)
def calc():
 x=X0.copy();start=X0[:,:nz].ravel();active=np.empty((0,7));hist=[];h=get(x)
 for it in range(13):
  if len(h):active=np.unique(np.r_[active,sat(h)],axis=0)
  if not len(h) and it>=5:break
  if it<6:
   g,v,t=path_constraints(x)
   e,q,r=lengthC(x,it);hist.append(e);e=np.unique(np.vstack(hist),axis=0)
  b=rows(q);c=rows(e);a=rows(active)
  M=sp.vstack([g,b[0],c[0],a[0]],format='csr')
  rhs=np.r_[v,b[1],c[1],a[1]]-M@start
  M.data*=D[M.indices];M.eliminate_zeros()
  soft=np.r_[t*.34,r,np.where(e[:,2]==N,.0,.038),np.zeros(len(active))]
  mask=(np.diff(M.indptr)>0)&((np.arange(len(rhs))<len(v)+len(r)+len(e)) | (rhs>-10))
  M=M[mask].tocsr()
  delta=project(M.indptr,M.indices,M.data,rhs[mask],soft[mask],150 if it<5 else 440,len(v),M.shape[1])
  x[:,:nz]=(start+delta*D).reshape(4,nz,3)[:,mapping[:nz]]
  np.save(T/f'back{it}.npy',x)
  print('it',it,'max mm',round(L(x).max(),3),len(rhs),flush=True)
  h=get(x)
  print('hits',len(h),h[:1],flush=True)
 stats13(x)
 if not len(h):np.save(T/'pass13.npy',x)
if __name__=='__main__':calc()
