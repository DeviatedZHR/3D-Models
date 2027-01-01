from cuff541top import *
X=np.load(T/'cuffCache.npz');Z=np.load(T/'cuffProbe.npz')
pairs=[('0941','0938','0935','0955'),('0942','0939','0936','0956')]
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/np.maximum(norm(x)[...,None],1e-6)
def align(k,s,w,d):
 side=1 if k=='0941' else -1
 a=np.array([side,.0,.0]);n=unit(np.array([.30*side,-.21,-.93]));u=unit(a-n*(a@n));v=np.cross(n,u)*(-side)
 M=np.stack([u,v,n],axis=1);o=np.array([260.*side,-19.,1004.])
 I,edges=ring(k)
 J=next(q[:-1]for q in rings(s)if len(q)==22)
 P=X[s][:,J].astype(float)
 c=P[171].mean(0);G=P.mean(1,keepdims=True);V=P[171]-c;u,_,h=np.linalg.svd(V.T@(P-G));Q=u@h
 points={a:((X[a]-G)@Q.transpose(0,2,1)+c-o)@M for a in (k,s,w,d)}
 return I,J,points,M,o
if __name__=='__main__':
 for kw in pairs:
  k,s,w,d=kw;I,J,P,M,o=align(*kw)
  for key,ids in [(k,I),(s,J),(w,np.arange(len(P[w][0])))]:
   q=P[key][:,ids]
   print(key,'171/37 bounds',np.c_[q[[171,37]].min(1),q[[171,37]].max(1)].round(1))
   if key==k:print(np.c_[I,q[171],q[37]].round(1))
