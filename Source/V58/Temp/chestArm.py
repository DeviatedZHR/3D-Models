import numpy as np, os, sys, json
from numba import njit
from pathlib import Path
from scipy.spatial import cKDTree
base=Path('V58/Temp');d=dict(np.load(base/'yc.npz'))
v=d['v0940'].astype(float)*1000;q=d['v0943'].astype(float)*1000
t=d['t0940'];u=d['t0943']
di,map=cKDTree(v[0]).query(q[0]);map[di>.001]=-1
@njit
def test(a,b):
 for i in range(3):
  j=(i+1)%3
  dx=a[j,0]-a[i,0];dy=a[j,1]-a[i,1];dz=a[j,2]-a[i,2]
  ex=b[1,0]-b[0,0];ey=b[1,1]-b[0,1];ez=b[1,2]-b[0,2]
  fx=b[2,0]-b[0,0];fy=b[2,1]-b[0,1];fz=b[2,2]-b[0,2]
  hx=dy*fz-dz*fy;hy=dz*fx-dx*fz;hz=dx*fy-dy*fx
  det=ex*hx+ey*hy+ez*hz
  if abs(det)<1e-12:continue
  sx=a[i,0]-b[0,0];sy=a[i,1]-b[0,1];sz=a[i,2]-b[0,2]
  p=(sx*hx+sy*hy+sz*hz)/det
  if p<0 or p>1:continue
  qx=sy*ez-sz*ey;qy=sz*ex-sx*ez;qz=sx*ey-sy*ex
  r=(dx*qx+dy*qy+dz*qz)/det
  if r<0 or r+p>1:continue
  tau=(fx*qx+fy*qy+fz*qz)/det
  if 0<=tau<=1:return True
 return False
@njit
def score(a,b,ma,mb,offsets):
 counts=np.zeros(len(offsets))
 A=np.empty((3,3));B=A.copy()
 for i in range(len(offsets)):
  for k in range(len(a)):
   ok=True
   for n in range(3):
    for j in range(3):
     A[j,n]=a[k,j,n]+ma[k,j]*offsets[i,n]
     B[j,n]=b[k,j,n]+mb[k,j]*offsets[i,n]
    if max(A[0,n],A[1,n],A[2,n])<min(B[0,n],B[1,n],B[2,n]) or max(B[0,n],B[1,n],B[2,n])<min(A[0,n],A[1,n],A[2,n]):
     ok=False;break
   if ok and (test(A,B) or test(B,A)):counts[i]+=1
 return counts
def smooth(x):
 h=np.clip(x,0,1);return h*h*(3-2*h)
fold=smooth((v[:,2089,1]-v[:,321,1]-83)/18)
def trials(region,ofs,scale=fold,frames=slice(8,56)):
 mask=np.zeros(v.shape[1]+1);mask[region]=1.
 active=mask[map[u]].any(-1)
 ids=mask[t].any(-1)
 # For pairs involving a moving seam, also consider nearby static panel faces.
 loc=v[0,region].mean(0)
 ta=np.where((np.linalg.norm(q[0,u].mean(1)-loc,axis=1)<66)|active)[0]
 tb=np.where((np.linalg.norm(v[0,t].mean(1)-loc,axis=1)<66)|ids)[0]
 aa,bb=np.where((active[ta,None]|ids[tb][None,:])&~(map[u[ta]][:,None,:,None]==t[tb][None,:,None,:]).any((2,3)))
 i,j=ta[aa],tb[bb]
 out=[];keys=[]
 for fi in np.arange(len(v))[frames]:
  if scale[fi]<.01:continue
  a,b=q[fi,u[i]],v[fi,t[j]]
  good=((a.max(1)+9>b.min(1))&(b.max(1)+9>a.min(1))).all(1)
  out.append([a[good],b[good],mask[map[u[i[good]]]]*scale[fi],mask[t[j[good]]]*scale[fi]])
 rows=[np.concatenate(k)for k in zip(*out)]
 counts=score(*rows,ofs)
 order=np.argsort(counts*1000+np.linalg.norm(ofs,axis=1))
 print('region',region,'base',counts[0],'final',counts[order[0]],ofs[order[:4]].round(2).tolist(),flush=True)
 return ofs[order[0]]
def dirs():
 rng=np.random.default_rng(109)
 r=rng.normal(size=(121,3));r/=np.linalg.norm(r,axis=1)[:,None]
 r=np.concatenate((np.eye(3),-np.eye(3),r))
 return np.concatenate([np.zeros((1,3))]+[r*k for k in [.3,.6,1.,1.5,2.,2.6,3.4]])

ofs=dirs();ofs=np.vstack([ofs,ofs[-127:]*1.30,ofs[-127:]*1.8,ofs[-127:]*2.5])
sleeve=d['v0939'].astype(float)*1000
u1=sleeve[:,161]-sleeve[:,745]
w=smooth((u1[:,2]-172)/55)*smooth((61-u1[:,1])/23)
left=smooth((-u1[:,1]-5)/50)
lz=w*left;rz=w*(1-left)
allregions=[[129,126,131,167,168,169,170],[129,126,131,167,168,169,170,173],[129,126,131,167,168,169,171],[169,171],[169,167,171],[169,167,168,170,171],[167,168,169,170],[170,171],[129,169,171],[129,169,173,171],[169,173],[173],[169]]
for side in [0,1]:
 wgt=lz if side==0 else rz
 print('side',side)
 for region in allregions:
  trials(region,ofs,wgt,slice(6,None,3))
