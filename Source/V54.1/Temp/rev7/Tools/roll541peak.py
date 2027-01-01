from pathlib import Path
import numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp'
V=np.load(T/'rollPred.npy').astype(float);P=V[171]
g=np.load(T/'clothFormal_0937.npz');d=np.load(T/'clothUV_R0937.npz');f=g['li'][g['idx']]
f2=np.roll(f,1,1)
uv=d['uv'][g['idx']]*d['res']/d['ppm']
norm=lambda x:np.linalg.norm(x,axis=-1)
length=norm(uv-np.roll(uv,1,axis=1))
e=np.unique(np.sort(np.stack([f,f2],axis=-1).reshape(-1,2),1),axis=0)
L,H=e.T
a0=norm(P[L]-P[H]);a=norm(V[:,L]-V[:,H]);ix=np.searchsorted(L*10000+H,np.minimum(f,f2)*10000+np.maximum(f,f2))
lo=np.zeros(len(e));hi=np.ones(len(e))*1e4
np.maximum.at(lo,ix,length*.504)
np.minimum.at(hi,ix,length*1.98)
area=lambda p:norm(np.cross(p[...,f[:,0],:]-p[...,f[:,1],:],p[...,f[:,2],:]-p[...,f[:,1],:]))*.5
def stats(B):
 z=norm(B[:,L]-B[:,H]);r=z[:,ix]/length
 cond=(r.max(2)>2)|(r.min(2)<.5)
 q=area(B);val=100*(q*cond).sum(1)/q.sum(1)
 print('F130',val[130],np.argmax(val),val.max(),'max',np.max(z/a0),'p95',np.percentile(z[37]/a0,95),'max del',norm(B-V).max())
 return val
if __name__=='__main__':
 stats(V)
 for u in [np.arange(len(V)),[130]]:
  ids=np.flatnonzero((a[u].max(0)>hi)|(a[u].min(0)<lo)|(a[u].max(0)>a0*1.678))
  print('cnt',len(ids))
  print(np.c_[e[ids],a0[ids],a[u].min(0)[ids],a[u].max(0)[ids],lo[ids],hi[ids]].round(2)[:45])
