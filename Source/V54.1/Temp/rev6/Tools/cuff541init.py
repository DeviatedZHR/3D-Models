from pathlib import Path
import sys,numpy as np
R=Path(__file__).resolve().parents[1];T=R/'Temp';sys.path.insert(0,str(R.parent/'V53.16/Tools'))
import b16
X=dict(np.load(T/'cuffCache.npz'))
def count(va,fa,vb,fb,raw=False):
 z=np.asarray(b16.hits(b16.tree(va,fa),b16.tree(vb,fb)),dtype='i').reshape(-1,2)
 if len(z):
  z=z[np.linalg.norm(va[fa[z[:,0]]][:,:,None]-vb[fb[z[:,1]]][:,None,:],axis=3).min((1,2))>.001]
 if raw:return z
 return len(z)
pairs=[('0941','0938','0935','0955'),('0942','0939','0936','0956')]
sys.path.insert(0,str(R/'Tools'));from base541 import load541,C,out
u,o=load541('B1',out)
for k,s,w,b in pairs:o[k].modifiers[-1].show_viewport=False
for i in [171,1,0,37,76,130]:
 u.frame_set(i);dg=C.evaluated_depsgraph_get()
 for k,s,w,b in pairs:
  a,fa=b16.geom(o[k],dg);star,fs=b16.geom(o[b],dg);white,fw=b16.geom(o[w],dg)
  lo,hi=(0,453)if b=='0955'else(238,695)
  fs=fs[(fs.min(1)>=lo)&(fs.max(1)<hi)]
  q=np.asarray(b16.selfcheck(b16.tree(a,fa),fa),int).reshape(-1,2)
  if len(q):q=q[np.linalg.norm(a[fa[q[:,0]]][:,:,None]-a[fa[q[:,1]]][:,None,:],axis=3).min((1,2))>.001]
  print(k,i,'self',len(q),'stars',count(a,fa,star,fs),'white',count(a,fa,white,fw),'maxdiff',np.linalg.norm(X[k][i]-a,axis=1).max(),flush=True)
