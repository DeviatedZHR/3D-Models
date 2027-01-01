from pathlib import Path
import numpy as np,sys
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R.parent/'V53.16/Bridge'));from over16 import pairs

import scipy.optimize as opt
def solve(k,v):
 q=v['q'];rev=v['rev'];a=v['a'];b=v['b'];mn=v['minl'];mx=v['maxl'];du=v['du'];f=v['f0'];g=v['g'];factor=v['factor']
 x0=q[:,1:].copy()
 tri=np.unique(np.concatenate([rev[z]for z in v['dummies']]),axis=0) if 'dummies'in v else np.unique(v['code'].reshape(-1,3),axis=0)
 lb=.509*mx;ub=1.968*mn
 bad=lb>=ub
 actual=v['p0'] if 'p0'in v else g['p'][q[:,0].astype(int)]
 neut=np.linalg.norm(actual[a]-actual[b],axis=1)
 if bad.any():
  target=np.clip(np.sqrt(mx*mn),neut*.65,neut*1.55)
  lb[bad]=target[bad]*.96;ub[bad]=target[bad]*1.04
 move=(du<lb)|(du>ub)
 if not move.any():return x0[rev]/factor
 at=np.unique(np.r_[a[move],b[move]])
 for _ in range(2):
  ss=np.isin(a,at)|np.isin(b,at);at=np.unique(np.r_[a[ss],b[ss]])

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
 for gain in [7,800,150000]:
  z=opt.minimize(fun,z,jac=True,method="L-BFGS-B",options={'maxiter':240,'ftol':1.e-13}).x
  x=x0.copy();x[at]=z.reshape(-1,2)
  if min(area(x)/aref)>.02 and np.linalg.norm(x[ai]-x[bi],axis=1).min()>0 and np.all(np.linalg.norm(x[ai]-x[bi],axis=1)>=lb*.993) and np.all(np.linalg.norm(x[ai]-x[bi],axis=1)<=ub*1.006):break
 l=np.linalg.norm(x[a]-x[b],axis=1)
 print(k,len(at),'dynImpossible',int((mx>4*mn).sum()),'range',float((mx/mn).max()),'badest',int(((l/mx<.5)|(l/mn>2)).sum()),'area',min(area(x)/aref),flush=True)
 out=np.c_[x[rev]/factor,np.zeros(len(rev))].astype('f')
 return out[:,:2].astype('d')
X=np.load(T/(sys.argv[1]+'.npz'))
order=np.array(list(dict.fromkeys([171,37,130,160,*range(172)])))
for k,tag in [('0937','R0937'),('0943','H0943')]:
 g=np.load(T/f'cloth_HT{k}.npz');c=dict(np.load(T/f'clothUV_{tag}.npz'))
 p=X[k].astype('d')
 f0=g['idx'];li=g['li'];uv=c['uv'].copy()
 start=431 if k=='0943'else 0
 factor=float(c['res'])/float(c['ppm'])
 q,rev=np.unique(np.c_[li[start:],uv[start:]*factor],axis=0,return_inverse=True);rev=rev.ravel()
 Xf=X[k+'f'][np.argsort(order)]
 # A triangle's vertex keys must be resolved within its source face, including quad flips.
 Xf=np.array([f0]*len(p))
 P=g['polys']
 changed=np.flatnonzero((X[k+'f']!=li[f0][None]).any((0,2)))
 for i in changed:
  corners=np.unique(f0[P==P[i]])
  ids=X[k+'f'][np.argsort(order),i,:]
  present=li[corners][None,None,:]==ids[:,:,None]
  assert present.sum()==ids.size,(k,i,ids[:4],li[corners])
  Xf[:,i]=corners[present.argmax(2)]
 print('dynamic triangles',len(changed))
 
 f=Xf[:,f0.min(1)>=start]-start
 tv=np.unique(f.reshape(-1,3),axis=0)
 edges=np.concatenate([np.sort(np.stack([z,np.roll(z,1,1)],-1),-1).reshape(-1,2) for z in [rev[tv]]]);a,b=np.unique(edges,axis=0).T
 xy=q[:,1:];vtx=q[:,0].astype(int);dp=np.linalg.norm(p[:,vtx[a]]-p[:,vtx[b]],axis=2)
 u=solve(k,dict(q=q,rev=rev,a=a,b=b,minl=dp.min(0),maxl=dp.max(0),du=np.linalg.norm(xy[a]-xy[b],axis=1),dummies=[tv],f0=f0,g=g,factor=factor,p0=p[171,vtx]))
 uv[start:]=u.astype("f").astype("d")
 assert uv.min()>0 and uv.max()<1 and not pairs(uv[f0]).size
 for j in (171,37,130,160):
  U=u[f[j]]*factor;P=p[j,li[start:][f[j]]]
  r=np.linalg.norm(U-np.roll(U,1,1),axis=2)/np.linalg.norm(P-np.roll(P,1,1),axis=2)
  print(k,j,r.min(),r.max(),((r<.5)|(r>2)).sum())
 c['uv']=uv
 np.savez(T/f'clothUV_H{k}.npz',**c)
