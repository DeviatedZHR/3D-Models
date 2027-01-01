from pathlib import Path
import numpy as np, scipy.sparse as sp,json
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
R=Path(__file__).resolve().parents[1]
def direct(k):
 chart=np.load(R/'Temp'/f'clothUV_{k}.npz');axis=chart['axis']
 d=np.load(R/'Temp'/f'cloth_{k}.npz')
 if k=='0937':d=np.load(R/'Temp/cloth_G0937.npz')
 f=d['idx'];p=d['p'][d['li']];xyz=p[f];dp=xyz[:,1:]-xyz[:,0:1];norm=lambda a:np.linalg.norm(a,axis=-1)
 n=np.cross(dp[:,0],dp[:,1]);area=norm(n)*.5;n/=area[:,None]*2
 ref=axis-(n@axis)[:,None]*n
 length=norm(ref);ref/=length[:,None]+1e-12
 # continuous Poisson solve for a periodic direction layer, stored in mm
 old=d['uv'].copy();isextra=k=='Dress'
 if isextra:old[18593*3:]=np.load(R/'Tools/cloth541bake.npz')['KS_Bake16']
 if k=='0937':old=chart['uv']
 xy,ii=np.unique(old,axis=0,return_inverse=True);ii=ii.ravel();idx=ii[f]
 g=sp.coo_matrix((np.ones(idx.size),(idx.ravel(),np.roll(idx,-1,1).ravel())),shape=(len(xy),len(xy)))
 count,labs=connected_components(g,directed=False);tags=labs[idx[:,0]]
 a=idx.ravel();b=np.roll(idx,-1,axis=1).ravel()
 e=(np.roll(xyz,-1,axis=1)-xyz).reshape(-1,3)
 # target local tangent coordinate du, dv
 proj=np.stack([np.cross(ref,n),ref],2)
 t=np.einsum('ni,nij->nj',e,proj.repeat(3,axis=0))
 weights=np.clip(area.repeat(3)/np.maximum(norm(e)**2,.005),.05,5.)
 L=sp.coo_matrix((np.r_[weights,weights,-weights,-weights],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(len(xy),len(xy))).tocsc()
 d0=np.zeros_like(xy);np.add.at(d0,a,-t*weights[:,None]);np.add.at(d0,b,t*weights[:,None])
 solve=spsolve(L+sp.eye(len(xy),format='csc')*1e-7,d0)
 out=np.zeros_like(xy)
 def signed(mapped):
  ab=mapped[:,1:]-mapped[:,0:1];return ab[:,0,0]*ab[:,1,1]-ab[:,0,1]*ab[:,1,0]
 for i in range(count):
  ids=np.flatnonzero(labs==i);fs=np.flatnonzero(tags==i)
  q=xy[ids]-xy[ids].mean(0)
  A=idx[fs];t=np.searchsorted(ids,A)
  s=solve[ids]-solve[ids].mean(0)
  U,S,V=np.linalg.svd(q.T@s)
  if np.linalg.det(U@V)<0:U[:,-1]*=-1
  q=q@U@V
  q*=np.sqrt(2*area[fs].sum()/signed(q[t]).sum())
  for frac in (1,.93,.80,.65,.5,.35,.2,.1,0):
   cand=(1-frac)*q+frac*s;ratio=signed(cand[t])/(2*area[fs])
   if ratio.min()>.24 or frac==0:break
  out[ids]=cand
 # add integer tile translations only, no impact on periodic continuity inside a patch
 v=out[ii]
 b=v[f][:,1:]-v[f][:,0:1]
 dv=(np.linalg.inv(b)@dp)[:,1];dv/=norm(dv)[:,None]+1e-16
 angle=np.arccos(np.clip(abs((dv*ref).sum(1)),0,1))*180/np.pi
 w=area*(length>.25)
 jj=np.argsort(angle);cdf=np.cumsum(w[jj])/w.sum()
 print(k,count,np.interp([.5,.9,.95],cdf,angle[jj]).round(3).tolist(),round(100*w[angle<15].sum()/w.sum(),3),signed(v[f]).min(),flush=True)
 np.save(R/'Temp'/f'clothDir_{k}.npy',v)
if __name__=='__main__':
 for k in 'Dress 0940 0938 0939 0935 0936 0941 0942 0937 0948 0949 0950'.split():direct(k)

