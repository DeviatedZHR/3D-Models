import numpy as np,sys,json
from numba import njit
from pathlib import Path
from scipy.spatial import cKDTree
base=Path('V58/Temp');d=dict(np.load(base/'yc.npz'))
v=d['v0940'].astype(float)*1000;q=d['v0943'].astype(float)*1000
t=d['t0940'];u=d['t0943']
di,map=cKDTree(v[0]).query(q[0]);map[di>.001]=-1
z=(base/'chestFit.py').read_text('utf8')
exec(z[z.index('@njit'):z.index('fold=smooth')])
weight=smooth((v[:,80,2]-v[:,2089,2]-92)/32)*smooth((v[:,105,1]-v[:,54,1]+31)/12)
z0=np.arange(-4,4.01,1.)
ofs=np.array(np.meshgrid(z0,z0,z0)).reshape(3,-1).T.copy()
zone=[79,80,81,82,84,85,86,103,104,105,106]
live=np.isin(t,zone).any(1)
narrow=np.isin(u,[157,158,159,184,185,190,191,192,193,197]).any(1)
ta=np.where(narrow)[0];tb=np.where(live)[0]
aa,bb=np.where(~(map[u[ta]][:,None,:,None]==t[tb][None,:,None,:]).any((2,3)))
i,j=ta[aa],tb[bb]
def trial(ids,O=ofs):
 mask=np.zeros(v.shape[1]+1);mask[ids]=1.
 out=[]
 for fi in np.where(weight>.001)[0]:
  a,b=q[fi,u[i]],v[fi,t[j]]
  good=((a.max(1)+5>b.min(1))&(b.max(1)+5>a.min(1))).all(1)
  out.append([a[good],b[good],mask[map[u[i[good]]]]*weight[fi],mask[t[j[good]]]*weight[fi]])
 counts=score(*[np.concatenate(k)for k in zip(*out)],O)
 ind=np.argmin(counts*100+np.linalg.norm(O,axis=1))
 print(ids,counts[ind],O[ind],np.sum(counts==0),flush=True)
 return O[ind]
def add(ids,delta):
 mask=np.zeros(v.shape[1]+1);mask[ids]=1.
 q[:]+=mask[map][None,:,None]*weight[:,None,None]*delta
 v[:]+=mask[:-1][None,:,None]*weight[:,None,None]*delta
if __name__=='__main__':
 for g in [[79,82],[81,85],[85],[105],[104,105],[79,82,84],[105,106],[81,85,84],[81],[85,105],[80,81],[104,105,106],[81,85,104],[104]]:
  trial(g)
