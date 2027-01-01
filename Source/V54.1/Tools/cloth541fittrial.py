from pathlib import Path
import numpy as np
from scipy.optimize import minimize
T=Path(__file__).resolve().parents[1]/'Temp'
X=np.load(T/'clothFitFinal.npz');k='0940'
f=X[k+'f'];p=X[k];l=np.load(T/'clothFormal_0940.npz')['li']
src=np.load(T/'clothFlow_0940.npz');c=np.load(T/'clothUV_0940.npz');scale=2048/float(c['ppm'])
U=src['attribute'][:,:2].astype('d')*scale
move=np.array([159,160,254,258,265,268,269,276])
move=np.unique(np.r_[move,l[f[171]][np.isin(l[f[171]],[254,258]).any(1)].ravel()])
indices=np.flatnonzero(np.isin(l,move));m=np.zeros(len(l),'i');m[indices]=np.searchsorted(move,l[indices])+1
norm=lambda x:np.linalg.norm(x,axis=-1)
def E(v):return norm(v-np.roll(v,1,-2))
fids=np.flatnonzero(np.isin(l[f],move).any((0,2)))
A=f[:,fids]
P=p[np.arange(172)[:,None,None],l[A]];dp=E(P)
area=norm(np.cross(P[:,:,1]-P[:,:,0],P[:,:,2]-P[:,:,0]))
selected=[262,436,2890,3823,4048,143,4047]
idx=np.isin(fids,selected)
edges=np.stack([A,np.roll(A,1,2)],-1)
ab,ii=np.unique(np.sort(edges,axis=-1).reshape(-1,2),axis=0,return_inverse=True);ii=ii.ravel()
a,b=ab.T
hmin=np.full(len(ab),1e6);hmax=np.zeros(len(ab))
np.minimum.at(hmin,ii,dp.ravel());np.maximum.at(hmax,ii,dp.ravel())
d0=norm(U[a]-U[b])
lb=np.minimum(.510*hmax,d0);ub=np.maximum(1.97*hmin,d0)
original_pass=(d0[ii]/dp.ravel()>=.5)&(d0[ii]/dp.ravel()<=2)
pmin=np.full(len(ab),1e6);pmax=np.zeros(len(ab))
np.minimum.at(pmin,ii[original_pass],dp.ravel()[original_pass]);np.maximum.at(pmax,ii[original_pass],dp.ravel()[original_pass])
lb=np.minimum(.501*pmax,d0);ub=np.maximum(1.999*pmin,d0)
targets=np.unique(ii.reshape(dp.shape)[:,idx].ravel())
lb[targets]=.510*hmax[targets];ub[targets]=1.97*hmin[targets]
tr=np.unique(A.reshape(-1,3),axis=0)
def areas(x):
 h=x[tr]
 return np.linalg.det(h[:,1:]-h[:,0:1])
ref=areas(U)
print('size',len(tr),len(ab),ref.min(),lb[targets].max())
def out(z):return U+np.vstack([np.zeros(2),z.reshape(-1,2)])[m]
def constraint(z):
 x=out(z);d=norm(x[a]-x[b])
 return np.r_[d-lb,ub-d,areas(x)-ref*.38]
inds=(m[a]!=0)|(m[b]!=0)
lb=lb[inds];ub=ub[inds];a=a[inds];b=b[inds]
sol=minimize(lambda z:z@z,np.zeros(len(move)*2),method='SLSQP',constraints=[dict(type='ineq',fun=constraint)],options={'maxiter':180,'ftol':1e-9})
print(sol.success,sol.message,sol.x.round(4),min(constraint(sol.x)))
trial=(out(sol.x)/scale).astype('f').astype('d')*scale
for label,h in [('orig',U),('trial',trial)]:
 r=E(h[A])/dp
 bad=((r<.5)|(r>2)).any(-1)
 res=(bad*area).sum(1)
 print(label,'target',r[:,idx].min(),r[:,idx].max(),int(bad[:,idx].sum()),'standing',fids[bad[171]],'ring',res.max(),res.mean(),areas(h).min())
 if label=='orig':before=bad
 else:print('new issues',int((bad&~before).sum()))
tmp=np.c_[trial/scale,np.zeros(len(l))].astype('f')
np.savez(T/'clothfittrial.npz',attribute=tmp,orig_attribute=src['attribute'],angle=src['angle'],orig_angle=src['angle'])
