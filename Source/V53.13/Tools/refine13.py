from backfit import *
def hinges():
 t=np.vstack([d['0t'+k]for k in ['Dress','0940']])
 e=np.sort(np.stack([t,np.roll(t,1,axis=1)],-1),-1).reshape(-1,2)
 opp=np.roll(t,2,axis=1).ravel()
 ix=np.lexsort(e.T);z=np.flatnonzero((np.diff(e[ix],axis=0)==0).all(1));a,b=e[ix[z]].T
 c0=opp[ix[z]];d0=opp[ix[z+1]]
 z0=(R[a]+R[b])/2
 ok=(sel[a]>.6)&(sel[b]>.6)&(z0[:,2]<1065)&(L(R[a]-R[b])>2.25)
 ids=np.array([a,b,c0,d0]).T[ok]
 def desc(p,ids):
  a,b,c,d=p[ids].transpose(1,0,2);e=b-a;el=L(e);e=e/np.maximum(1.e-8,el[:,None])
  n1=np.cross(e,c-a);n2=np.cross(d-a,e);h=L(n1);g=L(n2)
  n1/=np.maximum(h[:,None],1.e-6);n2/=np.maximum(g[:,None],1.e-6)
  th=np.arctan2((np.cross(n1,n2)*e).sum(1),(n1*n2).sum(1))
  return a,c,d,e,el,n1,n2,h,g,th
 *_,l,n1,n2,h,g,th=desc(R,ids)
 sel0=(abs(th)<.54)&(np.minimum(h,g)*l>4)&(np.minimum(h,g)>1.1)
 return ids[sel0],desc
ids0,desc=hinges()
def fair(X,f):
 p=d[str(f)+'p'][:nz]+off(X,f)[:nz];a,c,d0,e,l,n1,n2,h,g,th=desc(p,ids0)
 ok=(abs(th)>.14)&(abs(th)<2.55)&(np.minimum(g,h)>.52)&(l>1.2)
 i=ids0[ok];s1=((c-a)*e).sum(1)/np.maximum(l,.1);s2=((d0-a)*e).sum(1)/np.maximum(l,.1)
 v1=n1/np.maximum(.5,h[:,None]);v2=n2/np.maximum(.5,g[:,None]);u=s1[:,None]*v1+s2[:,None]*v2
 grad=np.stack([v1+v2-u,u,-v1,-v2],axis=1)[ok]
 base=((np.arange(4)*nz)[:,None]*3+np.arange(3)).reshape(1,-1)
 j=(mapping[i][:,:,None]*3+base[:,None,:])
 val=(grad[:,:,None,:]*wt[f][None,None,:,None]).reshape(-1)
 M=sp.csr_matrix((val,(np.repeat(np.arange(len(i)),48),j.ravel())),shape=(len(i),12*nz));M.eliminate_zeros()
 y=M@X[:,:nz].ravel()-th[ok]*.47
 return M,y,np.full(len(y),.007 if f==160 else .02)
def calc2():
 start0=np.load(T/'pass13.npy')*.57
 start0[3,:nz,2]+=X0[3,:nz,2]*.34
 X=start0.copy();start=start0[:,:nz].ravel();active=np.empty((0,7));hist=[];h=get(X)
 for it in range(15):
  print('it',it,'hits',len(h),h[:1],flush=True)
  if len(h):active=np.unique(np.r_[active,sat(h)],axis=0)
  if not len(h) and it>=7:break
  if it<7:
   g,v,t=path_constraints(X)
   aff=[(g,v,t*.25)]+[fair(X,i) for i in (144,150,157,160,163)]
   g=sp.vstack([a[0]for a in aff]);v=np.concatenate([a[1]for a in aff]);t=np.concatenate([a[2]for a in aff])
   e,q,r=lengthC(X,it)
   a,b=e[:,1:3].astype(int).T
   l0=L(rest[a]-rest[b]);e[:,6]-=np.where(b==N,0,np.minimum(.044*l0,.4))
   deriv=rows(e)[0]@X[:,:nz].ravel()
   hist.append(e[(b==N)|(deriv<e[:,6]+.015)]);e=np.unique(np.vstack(hist),axis=0)
  b=rows(q);c=rows(e);a=rows(active)
  M=sp.vstack([g,b[0],c[0],a[0]],format='csr')
  rhs=np.r_[v,b[1],c[1],a[1]]-M@start
  M.data*=D[M.indices];M.eliminate_zeros()
  soft=np.r_[t,r*1.25,np.where(e[:,2]==N,.0,.002),np.zeros(len(active))]
  mask=(np.diff(M.indptr)>0)&((np.arange(len(rhs))<len(v)+len(r)+len(e)) | (rhs>-12))
  M=M[mask].tocsr()
  delta=project(M.indptr,M.indices,M.data,rhs[mask],soft[mask],135 if it<6 else 460,len(v),M.shape[1])
  X[:,:nz]=(start+delta*D).reshape(4,nz,3)[:,mapping[:nz]]
  np.save(T/f'smooth{it}.npy',X)
  h=get(X)
 stats13(X)
 if not len(h):np.save(T/'smooth.npy',X)
if __name__=='__main__':calc2()
