from shell import *
from scipy import sparse as sp
from scipy.sparse.linalg import spsolve
def refine(q,v,t):
 p=np.vstack([q,v])
 x,y,z=p.T
 m=(np.abs(x)<103)&(z<1236)&(z>1194)&(y<-67)
 e=edges(t)[2];a,b=e.T; d=lens(p[a]-p[b])
 sel=(a>=len(q))&(b>=len(q))&m[a]&m[b]&(d>7.5)
 ts=t.copy().tolist();verts=list(p)
 for i,j in e[np.where(sel)[0][np.argsort(-d[sel])]]:
  id=len(verts);verts.append((p[i]+p[j])*.5)
  for h,u in enumerate(ts):
   if i in u and j in u:
    k=next(k for k in range(3)if u[k]!=i and u[k]!=j)
    a,b,c=u[k],u[(k+1)%3],u[(k+2)%3]
    ts[h]=[a,b,id];ts.append([a,id,c])
 return np.array(verts)[len(q):],np.array(ts)
def smooth(q,G,v,t,strength=.014,seam=.52):
 p=np.vstack([q,v]);F=weld(p,np.vstack([G,t]),9)[0]
 P=p.copy();n=len(q);N=len(p)
 for lap in range(3):
  a,b,c=P[F].transpose(1,0,2);A=lens(np.cross(b-a,c-a))
  area=np.bincount(F.ravel(),weights=A.repeat(3)/6,minlength=N)
  m=np.median(area[n:])
  W=sp.csr_matrix((N,N))
  for i in range(3):
   I,J,K=F[:,[i,(i+1)%3,(i+2)%3]].T
   cot=((P[I]-P[K])*(P[J]-P[K])).sum(1)/A
   W+=sp.csr_matrix((.5*cot,(I,J)),shape=(N,N))
  W=W+W.T
  W.data=np.clip(W.data,-.18,9.)
  L=sp.diags(W.sum(1).A.ravel())-W
  # Adjust only the free patch vertices. Include locked rim stencils so the slope continues across the cut.
  weight=np.clip(m/np.maximum(1,area),.25,6)
  weight[:n]*=seam
  Fd=strength*np.clip(area[n:]/m,.14,4.)
  X=L[:,n:].T@sp.diags(weight)
  H=(X@L[:,n:]+sp.diags(Fd)).tocsc()
  delta=spsolve(H,-X@(L@P)-Fd[:,None]*(P[n:]-p[n:]))
  P[n:]+=delta
  d=P[n:]-p[n:]
  P[n:]=p[n:]+d*np.minimum(1.,11./np.maximum(lens(d),1.e-6))[:,None]
 return P[n:]
if __name__=='__main__':
 from inspect_t import check
 d=np.load(ROOT/'Temp/chest.npz')
 b,t=refine(q,d['v'],d['t']);v=smooth(q,G,b,t)
 P=np.vstack([q,v]);F=np.vstack([G,t])
 check(P,F)
 print('delta',np.percentile(lens(v-b),[50,95,99,100]))
 from fastview import display
 display(P,weld(P,F,9)[0],'fb')
