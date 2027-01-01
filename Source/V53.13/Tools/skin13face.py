import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent.resolve()))
from skin13base import *
dom=np.load(Path(__file__).with_name('skin13seam.npz'))
mix=dom['mix'];ia,ib=mix[:,:2].astype('i').T;mu=mix[:,2,None];fc=dom['t']
dd=np.load(U/'skin13eval.npy')
ex=dict(np.load(T/'Z1_extra.npz'))
w=np.load(Path(__file__).with_name('skin13gain.npy'))[:,0]
ix=np.unique(np.r_[ia,ib])
oldbad=[];newbad=[];badt=[]
for f in range(172):
 p=P[f];q=tree(p,k.T)
 facing=tree(ex['p'][f],ex['f'][f]);old=tree(D[f],F);new=tree(dd[f],F)
 oh=hits(old,facing);nh=hits(new,facing)
 if len(oh):oldbad.extend(F[oh[:,0]].ravel())
 if len(nh):newbad.extend(F[nh[:,0]].ravel())
 v=dd[f,ia]+mu*(dd[f,ib]-dd[f,ia])
 res=[q.find_nearest(s)for s in v];l=np.array([a[3]for a in res]);t=np.array([a[0][:]for a in res])
 r=np.zeros((2*len(v),3));r[::2]=v;r[1::2]=v+(t-v)*np.maximum(.05,1-.12/l)[:,None]
 hh=hits(tree(r,fc),facing)
 if len(hh):badt.extend((fc[hh[:,0]]//2).ravel())
 if f in [0,37,130,160]:
  jj=np.unique(fc[hh[:,0]]//2);print(f,len(oh),len(nh),len(hh),mix[jj[[0,-1]]].tolist() if len(jj)else [],flush=True)
for n,ids in [('old',oldbad),('new',newbad),('trim',np.r_[ia[badt],ib[badt]])]:
 ids=np.unique(np.array(ids,'i'));print(n,len(ids),ids,flush=True)
 if len(ids):print(D[0,ids].round(2)[:18],w[ids][:18],flush=True)
np.savez(U/'skin13face.npz',old=oldbad,new=newbad,bad=badt)
