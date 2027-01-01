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
for k,s,w,b in pairs:
 for i in (171,0,1,37,76,130):
  for h in [k,s]:
   v=X[h][i];f=X[h+'f'];z=b16.selfcheck(b16.tree(v,f),f)
   if len(z):
    z=z[np.linalg.norm(v[f[z[:,0]]][:,:,None]-v[f[z[:,1]]][:,None,:],axis=3).min((1,2))>.001]
    print(k,h,i,len(z),np.unique(f[z])[:25])
