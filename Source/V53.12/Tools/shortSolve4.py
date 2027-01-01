from pathlib import Path
import numpy as np
T=Path('Temp');S=Path('../V53.11/FoldStudy');U=S/'Temp'
Z=np.load('../V53.5/Temp/shorts.npz');F=Z['f']
p=np.load(U/'Y5.npy',mmap_mode='r')[:,-len(Z['p']):].astype('d')
E=np.unique(np.sort(F[:,[0,1,1,2,2,0]].reshape(-1,2),axis=1),axis=0)
a,b=E.T
L=lambda v:np.linalg.norm(v,axis=-1)
l=L(p[:,a]-p[:,b]);r=l/l[0]

from scipy import sparse as sp
from scipy.optimize import minimize
import time
d=dict(np.load(T/'shortD.npz'));F=d['0973F'];N=len(p[0])
ids=np.arange(len(a));D=sp.csr_matrix((np.r_[np.ones(len(a)),-np.ones(len(a))],(np.r_[ids,ids],np.r_[a,b])),shape=(len(a),N))
def normals(v):
 n=np.zeros_like(v);a,b,c=v[F].transpose(1,0,2);q=np.cross(b-a,c-a)
 for j in range(3):np.add.at(n,F[:,j],q)
 return n/np.maximum(L(n),1.e-8)[:,None]
def s(x,l,h):
 t=np.clip((x-l)/(h-l),0,1)
 return t*t*(3-2*t)
def weights():
 l,r=d['th'].T
 z=np.minimum(l,r)
 return np.column_stack([s(l-r,.05,.33)*s(l,.12,.36),s(z,.10,.72)*s(z,1.37,.72),s(z,.72,1.37)])
W=weights()
def coll(off):
 np.save(T/'shortOut.npy',off[130:]);(T/'shortOut.npy').replace(T/'shortReq.npy')
 f=T/'shortAns.npy'
 for i in range(1200):
  if f.exists():break
  time.sleep(.03)
 q=np.load(f);f.unlink();return q
def solve(f,limit):
 v=p[f];norm=normals(v);orig=D@v
 mask=(.02+np.zeros(N))[:,None]
 if f==160:
  x,y,z=v.T
  mask+=(s(z,604,540)**2*.048)[:,None]
  gate=s(np.sqrt((abs(x)-95)**2+(y-82)**2+(z-686)**2),33,8)
  mask+=(gate**3*5)[:,None]
 from scipy.spatial import cKDTree
 m,h=cKDTree(v).query_pairs(7.0,output_type='ndarray').T
 J=np.arange(len(m));Q=sp.csr_matrix((np.r_[np.ones(len(m)),-np.ones(len(m))],(np.r_[J,J],np.r_[m,h])),shape=(len(m),N))
 AA=Q.T@sp.diags(.02+2./(.2+L(v[m]-v[h]))**2)@Q
 wt=1/np.maximum(l[0],5)**1.15
 def opt(x):
  z=x.reshape(N,3)
  u=D@z;r=orig+u;lr=L(r)+1e-8
  err=(lr-limit*l[0]).clip(0)
  err+=np.minimum(0,lr-.52*l[0])
  c=(z*norm).sum(1)[:,None]
  cost=np.sum((mask*z)*z)+.5*np.sum(c*c)+wt@(L(u)**2+85*err*err)
  grad=mask*z+.5*c*norm+D.T@(wt[:,None]*(u+85*(err/lr)[:,None]*r))
  tmp=AA@z;cost+=np.sum(z*tmp);grad+=tmp
  return cost,2*grad.ravel()
 k=minimize(opt,np.zeros(N*3),method='L-BFGS-B',jac=True,options={'maxiter':150})
 x=k.x.reshape(N,3)
 print('anchor',f,'maxshift',L(x).max(),'perp',abs((x*norm).sum(1)).max(),flush=True)
 return x
def report(X):
 off=np.einsum('ft,tij->fij',W,X);q=p+off
 rr=L(q[:,a]-q[:,b])/l[0]
 for i in (140,146,150,157,160):
  print(i,np.round(np.percentile(rr[i],[50,95,99,100]),3))
 print('peak',np.unravel_index(rr.argmax(),rr.shape),rr.max(),np.max(np.percentile(rr,99,axis=1)))
 h=coll(off)
 print('hits',len(h),np.unique(h[:,1],return_counts=True),np.unique(h[:,0],return_counts=True),flush=True)
 return h
if __name__=='__main__':
 report(np.zeros((3,N,3)))
 X=np.array([solve(f,lim)for f,lim in [(140,1.20),(149,1.17),(160,1.19)]])
 np.save(T/'shortX4.npy',X)
 report(X)

