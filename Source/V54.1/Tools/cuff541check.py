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
 q=dict(np.load(T/f'cuff{k}.npz'))
 for i in [171,37,130,0]:
  D=q['D'][i];F=q['F'];tr=b16.tree(D,F)
  print(k,i,'self',len(b16.selfcheck(tr,F)))
  for h in [k,s,w,b]:
   hits=count(D,F,q[h][i],X[h+'f'],True)
   print('to',h,len(hits),np.unique(F[hits[:,0]]),np.unique(X[h+'f'][hits[:,1]]))
