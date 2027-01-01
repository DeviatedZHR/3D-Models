"""Whole-clip E3-C constraint passes. No loss terms depend on a frame or clip identifier."""
from initik import *
def setup_hand(a):
 ws=drive.body['weights'][a.ids];bn=drive.body['ids'][a.ids]
 root=41+27*a.s;a.prox=bn[np.arange(len(ws)),ws.argmax(1)]==root
 fore=ws*(bn<root)
 assert set(bn[fore>0])<={root-1,root-2}
 R,B=gl.matrices(a.a);rel=drive.body['pos'][a.ids].astype(float)
 xf=np.zeros_like(a.X)
 for k in range(4):
  j=bn[:,k]
  xf+=fore[:,k][None,:,None]*(mv(R[:,j],(rel-gl.bind[j])[None])*1000+B[:,j]*1000-a.W[:,None])
 a.fore=xf
def hand(a,q,split):
 E,W,C,J,jac,g=a.fk(q)
 h=(a.X-a.fore if split else a.X)@C.swapaxes(1,2)
 X=W[:,None]+h
 if split:X+=a.fore@(exp(q[:,:3])@exp(q[:,3:4]*a.h)).swapaxes(1,2)
 return X,h
def constraints(i,p,h,n,a,E,W,g):
 return np.concatenate([np.cross(p-a.S[i],n)@g[0][i],(np.cross(p-E[i],n)@g[1][i])[:,None],np.cross(h,n)@g[2][i]],axis=1)
def contact_rows(a,q,u,mode,cache,allpoints):
 E,W,C,J,jac,g=a.fk(q)
 X,H=hand(a,q,mode!='B')
 sup=a.sup;n=a.n
 rhs=[];grads=[];ids=[]
 low=1e6;below=0;HH=np.zeros((n,7,7));bb=np.zeros((n,7))
 for i in range(n):
  ix=slice(None) if allpoints else cache[i]
  x=X[i,ix];h=H[i,ix];pr=a.prox[ix]
  y=query(np.ascontiguousarray(x),*a.obs[i],135.,True);gap=y[:,0]
  if allpoints:cache[i]=np.unique(np.r_[a.sub,np.where(gap<15)[0],np.flatnonzero(pr)[np.argsort(gap[pr])[:60]]])
  low=min(low,gap.min());below+=int(gap.min()<0)
  if mode!='B' and sup[i]>.025:
   choices=np.flatnonzero(pr);choices=choices[np.argsort(gap[choices])]
   old=[]
   for k in choices:
    if old and min(norm(x[k]-x[t]) for t in old)<7:continue
    old.append(k)
    if len(old)==3:break
   gg=constraints(i,x[old],h[old],y[old,1:4],a,E,W,g)
   wt=(np.array([16.,6.,4.])[:len(old)]*sup[i])**2
   HH[i]=gg.T@(wt[:,None]*gg);bb[i]=gg.T@(wt*(1.2-gap[old]))
  threshold=1.8-.9*sup[i] if mode=='B' else 1.6-.75*sup[i]
  used=[]
  cand=np.flatnonzero(gap<threshold+6.)
  for k in cand[np.argsort(gap[cand])]:
   if used and np.min(np.sum((x[used]-x[k])**2,1))<36:continue
   used.append(k)
   if len(used)==14:break
  if used:
   grads.extend(constraints(i,x[used],h[used],y[used,1:4],a,E,W,g))
   ids.extend([i]*len(used));rhs.extend(threshold-gap[used])
 u.h+=blocks(HH);u.r+=bb.ravel()
 return ids,grads,rhs,low,below
def step(u,ids,G,rhs,compliance):
 H=splu(u.h.tocsc())
 d=H.solve(u.r)
 if not ids:return d.reshape(-1,7),0,0.
 n=len(ids)
 cols=np.array(ids)[:,None]*7+np.arange(7)[None]
 M=sp.csr_matrix((np.array(G).ravel(),cols.ravel(),np.arange(n+1)*7),shape=(n,len(u.r)))
 v=M@d-np.asarray(rhs)
 # Same positive contact dual as E3-C. Matrix-free Schur complement action.
 MT=M.T.tocsr()
 def calc(x):
  g=M@H.solve(MT@x)+compliance*x+v
  return .5*x@(g+v),g
 sol=minimize(calc,np.zeros(n),jac=True,bounds=[(0,None)]*n,method='L-BFGS-B',options={'maxiter':500,'ftol':1.e-12,'gtol':1.e-7,'maxcor':6})
 z=d+H.solve(MT@sol.x)
 return z.reshape(-1,7),sol.nit,float(np.max(rhs-M@z,initial=0))
def energy(a,q,q0,mode):
 n=a.n;E,W,C,J,jac,g=a.fk(q)
 E0,W0,*_=a.fk(q0)
 early=mode=='B'
 M=kron(eye(n)+a.D1.T@a.D1*(5 if early else 8)+a.D2.T@a.D2*(26 if early else 39),7)*(135 if early else 78)**2
 u=addsys(M,M@(q0-q).ravel());j=blocks(J)
 u.add(j,W0-W,.85 if early else .7)
 u.add(a.D@j,a.D1@(a.W-W),1.1 if early else 1.7-.75*a.sup[:-1])
 u.add(a.DD@j,a.D2@(a.W-W),3.4 if early else 4.)
 p=W+mv(C,a.palm)
 u.add(a.T@a.D@blocks(jac(p)),a.T@(a.vel-a.D1@p).ravel(),(6 if early else 4.5)*a.sup[:-1])
 if not early:
  vel=a.D1@W
  u.add(blocks(unit(vel)[:,None,:])@a.D@j,norm(a.D1@a.W,axis=1)-norm(vel,axis=1),14+4*a.sup[:-1])
  u.add(a.D@blocks(jac(p)),a.D1@(a.W+a.palm-p),3.5*a.sld[:-1])
 return u
def optimize(a,q0,mode,fun=None):
 q=q0.copy();n=a.n;log=[];cache=[None]*n
 iters={'B':6,'C':10,'C1':12}[mode]
 for k in range(iters):
  u=energy(a,q,q0,mode)
  full=k in (0,iters//2,iters-2,iters-1)
  ids,grads,rhs,low,below=contact_rows(a,q,u,mode,cache,full)
  extra=fun(a,q,q0,u,ids,grads,rhs,k)if fun else {}
  d,it,res=step(u,ids,grads,rhs,.00015 if mode=='B' else .00005)
  q=a.limit(q+(.86 if mode=='B' else .78)*cliplen(d,.085))
  log.append(dict(stage=mode,k=k,all=full,lowest=low,inside_frames=below,n=len(ids),iterations=it,compliant_residual=res,update=norm(d,axis=1).max(),**extra))
  if full:print(mode,a.s,k,'gap',round(low,3),'frames',below,'it',it,'res',round(res,3),'update',round(log[-1]['update'],4),extra,flush=True)
 return q,log
def run(c):
 t=time.perf_counter();h=refs(c);orig,src,x,obs=scene(c)
 Q=np.load(P/'seeds'/f'{c}.npz')['q'];details=[];tune=[];final=[];anim=orig.copy()
 for s in [0,1]:
  a=Arm(orig,s,x,obs,'auto');setup(a,src);setup_hand(a)
  b,lb=optimize(a,Q[s],'B');q,lc=optimize(a,b,'C')
  y=hand(a,q,True)[0];gap=query_seq(obs,y)[:,:,0].min(1)
  details.append(dict(side=s,log=lb+lc,gap=gap))
  anim=retarget(anim,q,s);tune.append(b);final.append(q)
 assert refs(c)==h
 savez(P/'ik'/f'{c}_C.npz',B=tune,q=final,anim=anim)
 write(P/'ik'/f'{c}_C.json',dict(time_s=time.perf_counter()-t,details=details))
if __name__=='__main__':run(sys.argv[1])
