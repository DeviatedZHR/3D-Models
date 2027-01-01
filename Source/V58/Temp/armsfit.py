from pathlib import Path
import numpy as np, numba as nb
base=Path(__file__).resolve().parent
d=np.load(base/'armscache.npz')
A=d['0939']*1000;B=d['0943']*1000;f=d['frames'];ta=d['t0939'];tb=d['t0943']
@nb.njit
def det(a,b,c):
 return a[0]*(b[1]*c[2]-b[2]*c[1])+a[1]*(b[2]*c[0]-b[0]*c[2])+a[2]*(b[0]*c[1]-b[1]*c[0])
@nb.njit
def cross(a,b):
 u=b[1]-b[0];v=b[2]-b[0]
 for k in range(3):
  x=a[k]-b[0];y=a[(k+1)%3]-a[k]
  r=det(y,u,v)
  if abs(r)<1e-10:continue
  z=-det(x,u,v)/r
  if not 1e-8<z<1.-1e-8:continue
  i=det(y,x,v)/r
  if not 1e-8<i<1.-1e-8:continue
  j=det(y,u,x)/r
  if j>1e-8 and i+j<1.-1e-8:return True
 return False
@nb.njit
def overlap(a,b):
 for k in range(3):
  if max(a[0,k],a[1,k],a[2,k])<min(b[0,k],b[1,k],b[2,k]) or max(b[0,k],b[1,k],b[2,k])<min(a[0,k],a[1,k],a[2,k]):return False
 return cross(a,b) or cross(b,a)
@nb.njit
def evaluate(X,Y,pairs,ids,coeffs,test,cutoff):
 tests=np.zeros((len(test),len(ids)),np.int32)
 for t in range(len(test)):
  score=0
  for h,k in enumerate(ids):
   x=X[k].copy();y=Y[k].copy()
   for c in range(len(coeffs)):
    for l in range(3):
     for j in range(3):
      if coeffs[c,0]==0:x[coeffs[c,1],l,j]+=test[t,coeffs[c,2],j]
      else:y[coeffs[c,1],l,j]+=test[t,coeffs[c,2],j]
   for i,j in pairs:
    if overlap(x[i],y[j]):
     score+=1;tests[t,h]+=1
     if score>cutoff:break
   if score>cutoff:break
 return tests
def prepare(allowed):
 a0=ta[np.isin(ta,[742,743,744,745,746,747,748,749,752]).any(1)]
 b0=tb[np.isin(tb,[151,156,157,158,159,184,190,191,192]).any(1)]
 mp={156:743,158:745,184:747,190:748,192:752,150:742}
 pairs=np.array([(i,j) for i,x in enumerate(a0)for j,y in enumerate(b0)if not(set(x)&{mp.get(v,-1)for v in y})])
 return a0,b0,mp,pairs
@nb.njit
def check(X,Y,pairs,ids,DX,DY,test,cutoff):
 tests=np.zeros((len(test),len(ids)),np.int32)
 for t in range(len(test)):
  score=0
  for h,k in enumerate(ids):
   x=X[k].copy();y=Y[k].copy()
   for i,l,c in DX:
    for j in range(3):x[i,l,j]+=test[t,c,j]
   for i,l,c in DY:
    for j in range(3):y[i,l,j]+=test[t,c,j]
   for i,j in pairs:
    if overlap(x[i],y[j]):
     score+=1;tests[t,h]+=1
     if score>cutoff:break
   if score>cutoff:break
 return tests
def run(panels,vec,ids,cap=0):
 a,b,mp,pairs=prepare(panels)
 deltaA=np.array([[i,l,c] for c,p in enumerate(panels)for i,e in enumerate(a)for l,x in enumerate(e)if x in p],int).reshape(-1,3)
 deltaB=np.array([[i,l,c] for c,p in enumerate(panels)for i,e in enumerate(b)for l,x in enumerate(e)if mp.get(x,-1)in p],int).reshape(-1,3)
 return check(A[:,a],B[:,b],pairs,ids,deltaA,deltaB,vec,cap)
if __name__=='__main__':
 import itertools
 cases=np.array([np.where(f==i)[0][0] for i in [3780,3865,3851,3768,3807,3797,3845,3867]])
 full=np.arange(8,len(f))
 print('samples',run([[743,745]],np.zeros((1,1,3)),full,999),flush=True)
 vec=np.array(list(itertools.product(np.arange(-5,5.5,.5),repeat=3)))[:,None,:]
 for panel in [[[745]],[[743]],[[743,745]],[[746]],[[746,749]],[[745,746]],[[743,745,746,749]],[[743,745,746]],[[743,745,749]]]:
  score=run(panel,vec,cases).sum(1)
  v=vec[score==0]
  if len(v):
   c=run(panel,v,full).sum(1);v=v[c==0]
  print(panel,len(v),v[np.linalg.norm(v[:,0],axis=1).argsort()[:4]].tolist(),flush=True)
