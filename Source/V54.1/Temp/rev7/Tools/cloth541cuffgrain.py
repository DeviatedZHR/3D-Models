"""Fiber follows the turnover, across the ring contours, including the folded-back section."""
import numpy as np
def build(d,base,chart):
 f=d['idx'];li=d['li'];p=d['p'][li[f]];tri=li[f]
 levels=np.r_[np.zeros(297),np.repeat([.28,.68,.91],26),np.ones(21)]
 u=levels[tri]
 def norm(v):return np.linalg.norm(v,axis=-1)
 def unit(v):return v/np.maximum(1e-12,norm(v)[...,None])
 edges=p[:,1:]-p[:,0:1]
 n=np.cross(edges[:,0],edges[:,1]);area=norm(n)/2;n=unit(n)
 # Increase of material length across constant-distance ring edges.
 v=unit(np.einsum('nij,nj->ni',np.linalg.pinv(edges),u[:,1:]-u[:,0:1]))
 a=np.cross(v,n)
 dp=np.roll(p,-1,axis=1)-p
 t=np.einsum('ntj,njk->ntk',dp,np.stack([a,v],axis=2))
 def directed(q):
  dv=np.linalg.inv(q[:,1:]-q[:,0:1]) if len(q) else None
  return dv
 def delta(q):
  qq=q[:,1:]-q[:,0:1]
  return qq[:,0,0]*qq[:,1,1]-qq[:,0,1]*qq[:,1,0]
 raw=base.copy();all_fracs=[]
 for at in chart:
  rows=np.unique(at//3)
  pts,index=np.unique(li[f[rows]],return_inverse=True);i=index.reshape(-1,3)
  _,first=np.unique(li[f[rows]],return_index=True)
  x=base[f[rows].ravel()[first]].copy();x-=x.mean(0)
  du=np.roll(x[i],-1,axis=1)-x[i]
  wgt=np.clip(area[rows,None]/np.maximum(1.e-5,norm(dp[rows])**2),.01,5.)
  M=du.reshape(-1,2).T@(t[rows]*wgt[:,:,None]).reshape(-1,2)
  U,S,V=np.linalg.svd(M)
  if np.linalg.det(U@V)<0:U[:,-1]*=-1
  x=x@U@V
  A=np.zeros((len(i)*3,len(pts)))
  A[np.arange(len(i)*3),i.ravel()]=-1;A[np.arange(len(i)*3),np.roll(i,-1,1).ravel()]=1
  q=np.linalg.lstsq(A*np.sqrt(wgt).reshape(-1,1),t[rows].reshape(-1,2)*np.sqrt(wgt).reshape(-1,1),rcond=None)[0]
  samples=d['poses'][:,tri[rows]] if 'poses'in d else p[rows][None]
  phys=norm(samples-np.roll(samples,1,2))
  for frac in [1,.92,.8,.7,.55,.4,.25,.10,0]:
   vv=(x*(1-frac)+q*frac)[i]
   scale=norm(vv-np.roll(vv,1,1))/norm(dp[rows])
   dyn=norm(vv-np.roll(vv,1,1))[None]/phys
   if frac==0 or (np.min(delta(vv)/(2*area[rows]))>.47 and scale.min()>.77 and scale.max()<1.29 and dyn.min()>.54 and dyn.max()<1.90):break
  all_fracs.append(frac)
  raw[f[rows]]=vv
 def evals(x):
  det=directed(x[f]);w=det@edges;across=unit(w[:,1]);tan=unit(w[:,0])
  angle=np.arccos(np.clip(np.abs((across*v).sum(1)),0,1))*180/np.pi
  ix=np.argsort(angle);cdf=np.cumsum(area[ix])/area.sum()
  return tan,np.interp([.50,.90,.95,.99],cdf,angle[ix]).round(4)
 orig,prior=evals(base);warp,after=evals(raw)
 rotation=np.arctan2((n*np.cross(orig,warp)).sum(1),(orig*warp).sum(1))
 angle=np.empty(len(li),'f');angle[f]=rotation[:,None]
 print('fold warp',prior,'->',after,'blend',all_fracs)
 return raw,angle,dict(measurement='V direction to gradient of turnover width, increasing from cuff through three return rows to sleeve, weighted by posed surface area, percentiles 50/90/95/99',atlas_axis=prior.tolist(),grain_axis=after.tolist(),solved_fractions=all_fracs)

