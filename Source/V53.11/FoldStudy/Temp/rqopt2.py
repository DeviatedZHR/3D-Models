from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'Tools'),str(R/'FoldStudy/Tools'),str(R/'FoldStudy/Temp')]
from base5311 import *
FR=Path(__file__).resolve().parents[1]
import importlib
S=dict(np.load(FR/'Temp/rearrear1orig.npz'))

import rq1 as rl
from collections import defaultdict
names=['Dress','0940','0972','0973']
slices={};ids={};t={};vs=[];coefs=[]
for n in names:
 v=S[n+'v'];ids[n]=np.arange(len(v))+sum(len(vv)for vv in vs)
 vs.append(v);t[n]=ids[n][S[n+'t']];coefs.append(rl.pull(v,n)*1000 if n in rl.labels else np.zeros(len(v)))
v=np.vstack(vs).astype(float);u=np.concatenate(coefs).astype(float);p=v[:,(0,2)];off=u.copy()
def cross(a,b):return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def gen(a,b):
 # Find projected polygon vertices for two potentially intersecting triangles.
 x,y=p[a],p[b];out=[]
 for z,w,c,d in [(x,y,a,b),(y,x,b,a)]:
  ca,cb=w[1]-w[0],w[2]-w[0];den=cross(ca,cb)
  if abs(den)<1.e-7:continue
  r=cross(z-w[0],cb)/den;s=cross(ca,z-w[0])/den
  for i in np.flatnonzero((r>=0)&(s>=0)&(r+s<=1)):
   out.append(([c[i],*d],[1.,r[i]+s[i]-1,-r[i],-s[i]]))
 X=np.roll(x,-1,axis=0)-x;Y=np.roll(y,-1,axis=0)-y
 den=cross(X[:,None,:],Y[None,:,:]);den[abs(den)<1.e-7]=np.nan
 d=y[None,:,:]-x[:,None,:]
 r=cross(d,Y[None,:,:])/den;s=cross(d,X[:,None,:])/den
 for i,j in zip(*np.nonzero((r>=0)&(s>=0)&(r<=1)&(s<=1))):
  out.append(([a[i],a[(i+1)%3],b[j],b[(j+1)%3]],[1-r[i,j],r[i,j],s[i,j]-1,-s[i,j]]))
 return out
def collisions():
 w=v.copy();w[:,1]+=u
 T={n:tree(w,t[n]) for n in names}
 collisions=[]
 for n,m in [('Dress','Dress'),('0940','0940'),('Dress','0940'),('Dress','0972'),('Dress','0973')]:
  q=hits(T[n],T[m]) if n!=m else selfcheck(T[n],t[n])
  if len(q):print(n,m,len(q),end=' ')
  for i,j in q:collisions.append((n,m,int(i),int(j)))
 return collisions
constraints={};cap=ids['0972'][0]
P=np.load(FR.parent/'Temp/Y3.npy',mmap_mode='r')[:,:len(k.lab)][:,k.lab=='Dress']
G=dict(np.load(FR/'Temp/rqgain.npz'))
for rep in range(80):
 q=collisions();print('rep',rep,'max',round(float(abs(u-off).max()),2))
 add=0
 for frame in range(149,166):
  ratio=G[str(frame)]/G['160']
  if ratio<.01 or frame==160:continue
  w=P[frame].copy()
  w[:,1]+=ratio*u[ids['Dress']]
  z=selfcheck(tree(w,t['Dress']),t['Dress'])
  if not len(z):continue
  p2=p;p=P[frame][:,[0,2]]
  for i,j in z:
   key=(frame,int(i),int(j))
   add+=1
   if key in constraints:continue
   lst=[]
   for idx,c in gen(t['Dress'][i],t['Dress'][j]):
    idx=np.array(idx);c=np.array(c)
    d=c@P[frame,idx,1];sign=1 if d>=0 else -1
    c=c*sign; y=abs(d)
    lst.append((idx,c,(-y+min(y*.35,1)+.02)/ratio,c@c))
   constraints[key]=lst
  p=p2
 if not q and not add:break
 for n,m,i,j in q:
  if (n,m,i,j) in constraints:continue
  lst=[]
  for idx,c in gen(t[n][i],t[m][j]):
   idx=np.array(idx);c=np.array(c)
   d=c@v[idx,1];sign=1 if d>=0 else -1
   # require sufficient separation.
   c=c*sign; y=abs(d)
   idx2=idx[idx<cap];coef=c[idx<cap]
   if len(idx2)<1:continue
   norm=coef@coef
   if norm<1.e-9:continue
   lst.append((idx2,coef,-y+min(y*.42,1.8)+.045,norm))
  constraints[(n,m,i,j)]=lst
 for it in range(50):
  for arr in constraints.values():
   for j,c,b,l in arr:
    e=b-c@u[j]
    if e>0:u[j]+=1.1*e/l*c
for n in ['Dress','0940']:
 which=ids[n][abs(u[ids[n]]-off[ids[n]])>.0001]
 print(n,len(which),v[which].min(0),v[which].max(0))
np.savez(FR/'Temp/rqopt2.npz',**{n:u[ids[n]]-off[ids[n]] for n in ['Dress','0940']})