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
 q=dict(np.load(T/f'cuff{k}.npz'));sim=np.load(T/f'cuffSim{k}.npz')
 F=q['F'];I=q['I'];J=q['J'];fa,fb,fw=X[k+'f'],X[s+'f'],X[w+'f']
 res=[]
 for j in range(len(sim['A'])):
  uv=[]
  for n,i in enumerate([171,37,0]):
   a=sim['A'][j,n];z=sim['B'][j,n];white=q[w][i]
   ta=b16.tree(a,fa);tb=b16.tree(z,fb);tw=b16.tree(white,fw)
   uv.append([len(b16.hits(ta,tb)),len(b16.hits(ta,tw)),len(b16.hits(tb,tw)),len(b16.selfcheck(tb,fb))])
  res.append(np.sum(uv,0).tolist())
 print(k,'best',[(int(m),res[m]) for m in np.argsort(np.sum(res,1))[:24]],flush=True)
 np.save(T/f'cuffSim{k}.npy',res)
