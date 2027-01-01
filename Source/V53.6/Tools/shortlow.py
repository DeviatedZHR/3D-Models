"""Fit the previous 2,088-vertex safety shorts by transferring the body's local
displacement. Optimise two bounded LBS variables per vertex, using a fixed
weight set across all frames. The edge-energy uses the nominal held poses
F140, F150, F160. Test all 172 frames separately in Blender.
"""
import sys,numpy as np,json,os,time
from pathlib import Path
R=Path(__file__).resolve().parents[2]/'V53.5'/'Temp';U=R.parent.parent/'V53.6/Temp'
r=np.load(R/'rig.npz');bones=np.load(R/'bones.npz');b=np.load(R/'shortbind.npz');s=np.load(R/'shorts.npz')
M=bones['M']@bones['bind'];name=r['names']
p=np.load(R/'body.npy');p[p[:,2]>1370]=r['p'][p[:,2]>1370];f=r['f'];v=s['p'];u=s['f']
ir,wr=r['idx'],r['ws'];oi,ow=b['idx'],b['ws']
e=np.unique(np.sort(np.column_stack((u.ravel(),np.roll(u,-1,axis=1).ravel())),1),axis=0)
def norm(a):return np.linalg.norm(a,axis=-1)
def pose(p,i,w,k):
 m=np.einsum('nk,nkij->nij',w,M[k][i,:3])
 return np.einsum('nij,nj->ni',m,np.c_[p,np.ones(len(p))])
def lengths(p): return norm(p[e[:,0]]-p[e[:,1]])
def fullp():
 return np.load(U/'pbind536.npy')
def fit(p0):
 p1=pose(p0,ir,wr,0)
 dsrc=b['source_indices'];bc=b['barycentric'];d=p1-p
 shift=np.einsum('nl,nlj->nj',bc,d[dsrc])
 # Reuse the original normal offset by transferring the local displacement only.
 return v+shift
def optimize(q,pb,goal=1.55):
 from scipy.optimize import minimize
 N=len(q)
 assert name[[1,101,109]].tolist()==['DEF-Spine','DEF-Thigh_1.L','DEF-Thigh_1.R']
 block,dense=np.arange(N),np.zeros((N,len(name)))
 np.add.at(dense,(block[:,None],oi),ow)
 legs=dense[:,101]+dense[:,109]
 l=np.divide(dense[:,101],legs,out=(q[:,0]>0).astype(float),where=legs>.0001)
 # Transfer weight from one thigh to the other around the central gusset. 
 # Near the waistband, transfer weight between pelvis and both thigh bones.
 P=pose(q,oi,ow,0)
 scaleA=np.minimum(1.,np.maximum(0.,(52-np.abs(P[:,0]))/16))*np.clip((931-P[:,2])/12,0,1)*np.clip((P[:,2]-840)/9,0,1)
 scaleB=(P[:,2]>844).astype(float)
 A=np.zeros((N,2,len(name)))
 A[:,0,101]=1.;A[:,0,109]=-1.
 A[:,1,101]=l;A[:,1,109]=1-l;A[:,1,1]=-1.
 lo=np.c_[-dense[:,101]*scaleA,-legs*scaleB];hi=np.c_[dense[:,109]*scaleA,dense[:,1]*scaleB]
 # Exclude conflicting degrees of freedom in overlap.
 overlap=(scaleA>0)&(scaleB>0)
 lo[overlap,1]=0
 sel=np.flatnonzero(np.any(hi-lo>1e-8,1))
 print('active',len(sel),flush=True)
 frames=np.array([140,160,150])
 g0=np.array([pose(q,oi,ow,k)for k in frames])
 basis=np.einsum('dkij,nj->dnki',M[frames,:,:3],np.c_[q,np.ones(N)])
 basis=np.einsum('nkc,dnci->dnki',A,basis)
 normB=np.maximum(norm(basis).max(0),1)
 basis/=normB[None,:,:,None]
 low=lo*normB;high=hi*normB
 ee=e[np.isin(e,sel).any(1)];i,j=ee.T;rl=norm(q[i]-q[j])
 def optimize_fn(flat):
  h=flat.reshape((N,2))
  c=g0+np.einsum('nd,bndk->bnk',h,basis)
  edges=c[:,i]-c[:,j];dist=norm(edges)
  residual=np.maximum(dist-rl[None,:]*goal,0.)+np.minimum(dist-rl[None,:]*.46,0.)
  val=(residual*residual).sum()
  row=edges*(residual/np.maximum(dist,1.e-7))[...,None]
  grad=np.zeros_like(c)
  for d in range(len(frames)):
   for axis in range(3):
    grad[d,:,axis]=np.bincount(i,row[d,:,axis],minlength=N)-np.bincount(j,row[d,:,axis],minlength=N)
  grad=np.einsum('bni,bnki->nk',grad,basis)
  return .5*val+.0005*np.dot(flat,flat),grad.ravel()+.001*flat
 res=minimize(optimize_fn,np.zeros(N*2),method='L-BFGS-B',jac=True,bounds=list(zip(low.ravel(),high.ravel())),options={'maxiter':115,'maxcor':7,'ftol':1e-9})
 w=dense+np.einsum('nk,nki->ni',res.x.reshape(N,2)/normB,A)
 assert w.min()>-1e-7
 ix=np.argsort(-w,axis=1)[:,:8];ws=np.maximum(np.take_along_axis(w,ix,axis=1),0.)
 ws/=ws.sum(1)[:,None];ix[ws<1e-10]=0
 for k in [140,150,160]:
  g=pose(q,ix,ws,k);a=lengths(g)/lengths(q);print(k,a.max(),(a>1.65).sum(),np.percentile(a,99),np.max(norm(g-pose(q,oi,ow,k))),flush=True)
 return ix,ws
if __name__=='__main__':
 pb=fullp();q=fit(pb)
 k,w=optimize(q,pb,goal=1.425)
 assert np.isfinite(w).all() and np.max(abs(w.sum(1)-1))<1e-9 and w.min()>=0.
 assert np.max(norm(pose(q,k,w,0)-q))<1e-6
 np.savez(U/'shortlow.npz',p=q,idx=k,ws=w)
