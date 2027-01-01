from pathlib import Path
import numpy as np,sys
T=Path(__file__).resolve().parent;TMP=T.parent
K=['0938','0939','0941','0942']
d=np.load(T/('motion.npz' if (T/'motion.npz').exists() else 'sample.npz'))
def load(k):
 g=np.load(TMP/f'clothFormal_{k}.npz');li=g['li'];tag=str(g['atlas_tag']);f0=g['idx']
 c=np.load(TMP/f'clothUV_{tag}.npz')
 factor=float(c['res'])/float(c['ppm'])
 uv=np.load(TMP/f'clothFlow_{tag}.npz')['attribute'][:,:2].astype('d')*factor
 q,rev=np.unique(np.c_[li,uv],axis=0,return_inverse=True);rev=rev.ravel()
 code=rev[d[k+'f']];X=d[k+'p'];pts=X[np.arange(len(X))[:,None,None],d[k+'f']]
 edge=np.sort(np.stack([code,np.roll(code,1,2)],3),3).reshape(-1,2)
 dist=np.linalg.norm(pts-np.roll(pts,1,2),axis=-1).ravel().astype('d')
 ids=np.argsort(edge[:,0]*len(q)+edge[:,1],kind='stable')
 edge=edge[ids];ii=np.flatnonzero(np.r_[True,(edge[1:]!=edge[:-1]).any(1)])
 minl=np.minimum.reduceat(dist[ids],ii);maxl=np.maximum.reduceat(dist[ids],ii)
 a,b=edge[ii].T
 du=np.linalg.norm(q[a,1:]-q[b,1:],axis=1)
 return locals()
if __name__=='__main__':
 for k in K:
  v=load(k);globals().update(v)
  bad=(du/minl>2)|(du/maxl<.5)
  print(k,len(X),len(q),len(a),sum(bad),'impossible',sum(maxl>4*minl),'worst dyn',max(maxl/minl),'scale',min(du/maxl),max(du/minl))
  print(np.c_[a,b,du,minl,maxl,du/maxl,du/minl][bad][:6].round(3))

