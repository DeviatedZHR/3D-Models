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
 q=dict(np.load(T/f'cuffRigid{k}.npz'))
 lo,hi=(0,453)if b=='0955'else(238,695)
 fs=X[b+'f'];fs=fs[(fs.min(1)>=lo)&(fs.max(1)<hi)]
 u=q[k];v=q[s]
 for i in [0,1,37,76,130,171]:
  print(k,i,'star',count(q['ca'],X[k+'f'],q[b][i],fs),'white',count(q['ca'],X[k+'f'],q[w][i],X[w+'f']))
 for a0,h in [(40,40),(50,30),(55,40),(59,56),(65,50),(74,40),(89,60)]:
  r=np.clip((q['z']+a0+h)/h,0,1);r=r*r*(3-2*r)
  res=[]
  for i in [0,1,2,37,76,130,171]:
   z=v[i]*(1-r[:,None])+q['f']*r[:,None]
   res.append([len(b16.selfcheck(b16.tree(z,X[s+'f']),X[s+'f'])),count(z,X[s+'f'],q['ca'],X[k+'f']),count(z,X[s+'f'],q[w][i],X[w+'f'])])
  print(k,a0,h,np.sum(res,0),flush=True)
