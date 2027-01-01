"""Signed nearest separation in mm. Positive outside, negative inside; integer oriented ray crossing."""
from base import *
from triangle import build_forest,refit,along,dot,diff,cross,njit,crossing
from functools import lru_cache
@njit(cache=True)
def project(V,T,N,X):
 box=refit(V,T,N);out=np.zeros((len(X),6))
 for i in range(len(X)):
  v=X[i];best=1.e20;face=-1;d=(0.,0.,0.);wn=0;k=0
  while k<len(N):
   hit=box[k,3]>=v[0] and box[k,1]<=v[1]<=box[k,4] and box[k,2]<=v[2]<=box[k,5]
   near=0.
   if not hit:
    for h in range(3):near+=max(box[k,h]-v[h],v[h]-box[k,h+3],0.)**2
    if near>best:k=N[k,0];continue
   for t in range(N[k,1],N[k,1]+N[k,2]):
    a,b,c=diff(V[T[t,0]],v),diff(V[T[t,1]],v),diff(V[T[t,2]],v)
    n=cross(diff(b,a),diff(c,a));l=dot(n,n);dist=dot(n,a)
    if l<1e-23:continue
    if hit and dist*n[0]>0:
     s=a[1]*b[2]-a[2]*b[1];q=b[1]*c[2]-b[2]*c[1];z=c[1]*a[2]-c[2]*a[1]
     if min(s,q,z)>=0 or max(s,q,z)<=0:wn+=1 if n[0]>0 else -1
    if near>best or dist*dist>best*l:continue
    if dot(cross(a,b),n)>=0 and dot(cross(b,c),n)>=0 and dot(cross(c,a),n)>=0:
     d=(n[0]*dist/l,n[1]*dist/l,n[2]*dist/l);best=dot(d,d);face=t
    else:
     for A,B in ((a,b),(b,c),(c,a)):
      e=diff(B,A);dx=along(A,e,min(1.,max(0.,-dot(A,e)/max(dot(e,e),1e-24))))
      if dot(dx,dx)<best:best=dot(dx,dx);d=dx;face=t
   k+=1
  out[i,0]=np.sqrt(best)*(-1. if wn!=0 else 1.);out[i,1]=wn;out[i,2]=face
  for h in range(3):out[i,h+3]=d[h]
 return out
@lru_cache(None)
def tree(k):
 p,t=(extra[k]['pos'],extra[k]['faces']) if k in extra else (xyz[sel(k)],tris(k))
 idx,N,_=build_forest(p,t,np.zeros(len(t),int));return idx,np.ascontiguousarray(t[idx],np.int32),N
def gap(v,x,k=972):
 idx,t,n=tree(k);m=project(v.astype(float)*1000,t,n,x.astype(float)*1000)
 m[:,2]=idx[m[:,2].astype(int)]
 return m
@njit(cache=True)
def selftest(P,T,N,S,zone):
 box=refit(P,T,N);tot=0;length=0.;longest=0.;pair=(0,0);z=0
 for i in range(len(T)):
  a,b,c=P[T[i,0]],P[T[i,1]],P[T[i,2]]
  k=0
  while k<len(N):
   skip=False
   for h in range(3):
    if max(a[h],b[h],c[h])<box[k,h] or min(a[h],b[h],c[h])>box[k,h+3]:skip=True;break
   if skip:k=N[k,0];continue
   for j in range(max(i+1,N[k,1]),N[k,1]+N[k,2]):
    share=False
    for q in range(3):
     if S[i,q]==S[j,0] or S[i,q]==S[j,1] or S[i,q]==S[j,2]:share=True;break
    if share:continue
    _,_,l,_=crossing(P,T,i,j)
    if l>.001:
     tot+=1;length+=l
     if zone[i]or zone[j]:z+=1
     if l>longest:longest=l;pair=i,j
   k+=1
 return tot,length,longest,pair,z
def intersections(k,p,zone):
 idx,t,n=tree(k)
 orig=extra[k]['pos'] if k in extra else xyz[sel(k)]
 m=np.unique(orig,axis=0,return_inverse=True)[1].reshape(-1)
 a,b,c,d,e=selftest(p.astype(float)*1000,t,n,m[t],zone[t].any(1))
 return [a,round(b,4),round(c,4),int(idx[d[0]]),int(idx[d[1]]),e]
if __name__=='__main__':
 from readout import old
 for k,f,j,h in [('guide',38,939,830),('seat',107,946,264),('overhead',26,938,115)]:
  x=old(k,f)
  for l in ('oldraw','oldpose','oldfinal'):
   p=x[l][sel(j)]
   print(k,f,l,gap(x[l+'972'],p)[h,:3],intersections(j,p,np.ones(len(p),bool)),flush=True)
