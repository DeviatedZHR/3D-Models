from analyse import *
import scipy.optimize as opt
def solve(k,v):
 q=v['q'];rev=v['rev'];a=v['a'];b=v['b'];mn=v['minl'];mx=v['maxl'];du=v['du'];f=v['f0'];g=v['g'];factor=v['factor']
 x0=q[:,1:].copy()
 tri=np.unique(np.concatenate([rev[z]for z in v['dummies']]),axis=0) if 'dummies'in v else v['triangles']
 lb=.509*mx;ub=1.968*mn
 bad=lb>=ub
 actual=v['p0'] if 'p0'in v else g['p'][q[:,0].astype(int)]
 neut=np.linalg.norm(actual[a]-actual[b],axis=1)
 if bad.any():
  target=np.clip(np.sqrt(mx*mn),neut*.65,neut*1.55)
  lb[bad]=target[bad]*.96;ub[bad]=target[bad]*1.04
 move=(du<lb)|(du>ub)
 at=np.unique(np.r_[a[move],b[move]])
 for _ in range(1):
  ss=np.isin(a,at)|np.isin(b,at);at=np.unique(np.r_[a[ss],b[ss]])
 if k.startswith('094'):at=at[q[at,0]<297]
 ss=np.isin(a,at)|np.isin(b,at)
 ts=np.isin(tri,at).any(1);i,j,h=tri[ts].T
 ai=a[ss];bi=b[ss];lb=lb[ss];ub=ub[ss];du0=du[ss]
 def area(x):
  e=x[j]-x[i];z=x[h]-x[i];return e[:,0]*z[:,1]-e[:,1]*z[:,0]
 aref=area(x0);assert min(aref)>0,(min(aref),k)
 denom=np.sqrt(np.maximum(aref,.01))
 def fun(z):
  x=x0.copy();x[at]=z.reshape(-1,2)
  E=x[ai]-x[bi];l=np.maximum(np.linalg.norm(E,axis=1),1e-9)
  y=l-np.clip(l,lb,ub)
  A=area(x);f=np.minimum(0,A-.17*aref)/denom
  DD=x-x0
  W=DD[ai]-DD[bi];w=.1/np.maximum(du0,.1)**1.2
  loss=(DD**2).sum()*.007+np.sum((W**2)*w[:,None])+gain*(y@y+f@f)
  g=DD*.007
  diff=E*(gain*y/l)[:,None]+W*w[:,None]
  np.add.at(g,ai,diff);np.add.at(g,bi,-diff)
  t=gain*f/denom
  for p,r,s in [(i,j,h),(j,h,i),(h,i,j)]:
   d=x[r]-x[s];np.add.at(g,p,np.stack([d[:,1],-d[:,0]],1)*t[:,None])
  return loss,2*g[at].ravel()
 z=x0[at].ravel()
 for gain in [90,10000]:
  z=opt.minimize(fun,z,jac=True,method="L-BFGS-B",options={'maxiter':75,'ftol':1.e-13}).x
  x=x0.copy();x[at]=z.reshape(-1,2)
  if min(area(x)/aref)>.02 and np.linalg.norm(x[ai]-x[bi],axis=1).min()>0 and np.all(np.linalg.norm(x[ai]-x[bi],axis=1)>=lb*.993) and np.all(np.linalg.norm(x[ai]-x[bi],axis=1)<=ub*1.006):break
 l=np.linalg.norm(x[a]-x[b],axis=1)
 return x
def motion(k):
 v=load(k)
 q=v['q'];rev=v['rev'];a=v['a'];b=v['b'];li=v['li'];g=v['g'];factor=v['factor']
 t=np.unique(v['code'].reshape(-1,3),axis=0);v['triangles']=t
 orig=np.load(T/f'{k}.npy')
 old=orig[np.unique(rev,return_index=True)[1],:2].astype('d')*factor;q[:,1:]=old
 v['du']=np.linalg.norm(old[a]-old[b],axis=1)
 pts=d[k+'p'][:,np.unique(rev,return_index=True)[1]].astype('d')
 ds=np.linalg.norm(pts[:,a]-pts[:,b],axis=2)
 arr=np.repeat(orig[None],172,axis=0)
 before=[];after=[]
 for n,l in enumerate(ds):
  before.append(int(((v['du']/l<.5)|(v['du']/l>2)).sum()))
  if not before[-1]:after.append(0);continue
  v.update(minl=l,maxl=l)
  x=solve(k,v)
  arr[n,:,:2]=x[rev]/factor
  ss=np.linalg.norm(x[a]-x[b],axis=1)
  after.append(int(((ss/l<.5)|(ss/l>2)).sum()))
 np.save(T/f'motion{k}.npy',arr)
 print(k,'frames',np.count_nonzero(before),max(before),sum(before),'post',np.count_nonzero(after),sum(after),max(after),'touched',np.count_nonzero(np.any(arr!=orig[None],axis=(0,2))),flush=True)
for k in K[:2]:motion(k)

