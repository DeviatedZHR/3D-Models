from pathlib import Path
import numpy as np,sys,json
ROOT=Path(__file__).resolve().parents[1]
r=np.load(ROOT.parent/'V53.3/ProbeX/raw.npz');q=r['q'];G=r['G']
def lens(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(1.e-9,lens(x)[...,None])
def weld(v,f,dec=4):
 u=np.unique(f.ravel())
 z,k,iv=np.unique(v[u].round(dec),axis=0,return_index=True,return_inverse=True)
 idx=u[k];mp=np.zeros(len(v),int)-1;mp[u]=idx[iv.ravel()]
 return mp[f],idx,mp
def edges(F):
 e=np.c_[F.ravel(),np.roll(F,-1,axis=1).ravel()]
 E,idx,n=np.unique(np.sort(e,1),axis=0,return_index=True,return_counts=True)
 return e[idx[n==1]],E[n>2],E
def loops(F):
 e,_,_=edges(F);lookup={i:j for i,j in e}
 if len(lookup)<len(e):print('duplicate loop heads',len(e),len(lookup))
 out=[]
 while lookup:
  i=next(iter(lookup));c=[]
  while i in lookup:
   c.append(i);i=lookup.pop(i)
  if c[0]!=i: print('notloop',c[0],i)
  out.append(np.array(c))
 return out
if __name__=='__main__':
 for dec in [9,6,5,4,3,2]:
  f,idx,mp=weld(q,G,dec);e,n,E=edges(f);print(dec,len(idx),len(e),len(n),lens(q[mp[np.unique(G)]]-q[np.unique(G)]).max())
 f=weld(q,G,2)[0]
 for j,b in enumerate(loops(f)):
  p=q[b];print(j,len(b),*p.min(0).round(1),':',*p.max(0).round(1))

