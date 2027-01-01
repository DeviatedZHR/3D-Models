import numpy as np
from pathlib import Path
import sys
base=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(base.parent/'V53.5/Tools'))
import kit535 as k
def mesh(n,folder=base/'Temp',tag='Y3'):
 if n=='0940':
  ct=np.load(folder/(tag+'_coat.npz'));cf=ct['f'];return ct['p'],cf[0][np.any(cf[0],axis=1)]
 ids=np.flatnonzero(k.lab==n);return np.load(folder/(tag+'.npy'),mmap_mode='r')[:,ids],np.searchsorted(ids,k.F[(k.lab[k.F]==n).all(1)])
def lines(p,f):
 out={}
 def add(n,d,limit):
  mask=(d[f].min(1)<0)&(d[f].max(1)>=0)
  t=f[mask];u=np.roll(t,-1,axis=1)
  a,b=t[(d[t]<0)!=(d[u]<0)],u[(d[t]<0)!=(d[u]<0)]
  k=((0-d[a])/(d[b]-d[a]))[:,None]
  r=(p[a]+(p[b]-p[a])*k).reshape(-1,2,3)
  good=limit(r.mean(1))
  out[n]=[x.reshape(-1,2)[good].flatten()for x in [a,b,k]]
 for th in range(0,360,15):
  c,s=np.cos(np.radians(th+.69)),np.sin(np.radians(th+.69))
  add('V'+str(th),p[:,0]*c+p[:,1]*s,lambda x:(x[:,2]<1080)&(x[:,0]*s-x[:,1]*c>5))
 for z in range(845,1080,25):
  add('H'+str(z),p[:,2]-z-.31,lambda x:x[:,2]>0)
 return out
def lens(v,ln):
 r={}
 for n,(a,b,k)in ln.items():
  p=(v[...,a,:]+(v[...,b,:]-v[...,a,:])*k[:,None])
  r[n]=np.linalg.norm(p[...,1::2,:]-p[...,::2,:],axis=-1).sum(-1)
 return r
def log(v,f,idx=[0,160]):
 ln=lines(v[0],f);r=lens(v[idx],ln)
 print('   '.join(f'{n}:{x[0]:.0f}×{x[-1]/x[0]:.2f}'for n,x in r.items()if x[0]>2))
if __name__=='__main__':
 for n in ['Dress','0940']:
  v,f=mesh(n)
  print(n);log(v,f)

