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
def calc(q,a,z,bow):
 I=q['I'];J=q['J'];l=q['l'];h=q['h'];m=q['m']
 A=a[I];B=z[J];C=B[l]*(1-m[:,None])+B[h]*m[:,None]
 return np.concatenate([A,*[(1-t)*A+t*C+[0,0,g*bow]for t,g in [(.28,.62),(.68,1),(.91,.48)]],B])
for k,s,w,b in pairs:
 q=dict(np.load(T/f'cuff{k}.npz'));sim=dict(np.load(T/f'cuffSim{k}.npz'))
 F=q['F'];fa,fb,fw=X[k+'f'],X[s+'f'],X[w+'f']
 res=[]
 for j in [8,9,24,25,40,41,56,57]:
  for zeta in (-6,-3,0,2,4,6,9,12):
   uv=[]
   for n,i in enumerate([171,37,0]):
    a=sim['A'][j,n];z=sim['B'][j,n];white=q[w][i]
    d=calc(q,a,z,zeta)
    uv.append([count(d,F,a,fa),count(d,F,z,fb),count(d,F,white,fw),len(b16.selfcheck(b16.tree(d,F),F))])
   res.append([j,zeta,*np.sum(uv,0).tolist()])
 print(k,'best',[(res[m]) for m in np.argsort(np.sum(np.array(res)[:,2:],1))[:22]],flush=True)
 np.save(T/f'cuffBow{k}.npy',res)
