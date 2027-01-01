from pathlib import Path
from poses13 import *
from measure import *
from scipy import sparse as sp
from scipy.optimize import minimize
import time,sys
T=Path(__file__).resolve().parents[1]/'Temp'
with np.load(T/'all.npz')as z:d=dict(z)
ix=d['ix'];N=ix[7]
rest=d['0p'];orig=d['144p'];p=orig[:N]
x,y,z=(p-[0,49.267,889.404]).T
def s(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def basis():
 # shared tensor quadratic splines with 55 mm pitch
 coord=(p-[0,49.267,889.404])/[55,57,48];j=np.rint(coord).astype(int);r=coord-j
 b=np.stack([.5*(.5-r)**2,.75-r*r,.5*(.5+r)**2],2)
 key=np.array([70*70,70,1]);v=np.arange(N)
 ids=[];vals=[]
 for a in range(3):
  for h in range(3):
   for c in range(3):
    ids.append((j+[a,h,c])@key)
    vals.append(b[:,0,a]*b[:,1,h]*b[:,2,c])
 _,ii=np.unique(np.concatenate(ids),return_inverse=True)
 B=sp.coo_matrix((np.concatenate(vals),(np.tile(v,27),ii.ravel()))).tocsr()
 B=sp.diags(s(rest[:N,2],1138,1060))@B
 r=np.asarray(B.sum(0)).ravel();B=B[:,r>.015]
 return B@sp.diags((1+r[r>.015])**-.35)
def get(dp):
 np.save(T/'input.npy',dp);(T/'input.npy').replace(T/'req.npy')
 f=T/'ans.npy'
 for i in range(1700):
  if f.exists():break
  time.sleep(.015)
 a=np.load(f);f.unlink();return a
def incidence(a,b,n):
 i=np.arange(len(a));return sp.coo_matrix((np.r_[np.ones(len(i)),-np.ones(len(i))],(np.r_[i,i],np.r_[a,b])),shape=(len(a),n)).tocsr()
B=basis();ls=[];names=[];ei=[];wi=[];mb=[]
L=lambda p:np.linalg.norm(p,axis=-1)
for j,label in enumerate(d['names'][:7]):
 f=d['0t'+label]
 e=k.edges(f);a,b=e.T;le=L(rest[a]-rest[b]);ok=(le>.38)&(rest[e,2].mean(1)<1150)
 ei.append(e[ok]);wi.extend([1 if j<2 else .15]*sum(ok))
 if j>1:continue
 for lab,(a,b,t) in lines(rest,f).items():
  M=sp.coo_matrix((np.r_[1-t,t],(np.tile(np.arange(len(a)),2),np.r_[a,b])),shape=(len(a),N)).tocsr()
  G=M[::2]-M[1::2];l=L(G@rest[:N]).sum()
  if l<150:continue
  names.append(label+'_'+lab);ls.append(l);mb.append(G)
A=sp.vstack(mb).tocsr();C=sp.csr_matrix((np.ones(A.shape[0]),(np.repeat(np.arange(len(mb)),[m.shape[0]for m in mb]),np.arange(A.shape[0]))))
E=incidence(*np.vstack(ei).T,N)
L0=L(E@rest[:N]);R=E@p;ls=np.array(ls);wi=np.array(wi)
AB=A@B;EB=E@B;ap=A@p;isv=np.array(['_V'in a for a in names])
frames=list(range(132,170))
wt={i:weights(*d[str(i)+'a'][:2])for i in frames}
# The light flexion component follows the onset of bilateral loading.
target=np.where(isv,1.,1.002)
prior=s(abs(x),154,55)*s(y,-90,-10)
W=.00012+np.column_stack([prior*.00042,prior*.002,prior*.0015])
def stats(val):
 r=[]
 for a in ['Dress','0940']:
  for b in ['V','H']:
   mask=np.array([n.startswith(a+'_'+b)for n in names])
   r.extend([ls[mask]@val[mask]/ls[mask].sum(),max(abs(val[mask]-1))])
 return np.round(r,4)
def check(X,i):
 q=d[str(i)+'p'][:N]+np.einsum('i,ijk->jk',wt[i],X)
 ld=stats((C@L(A@q))/ls);r=L(E@q)/L0
 ed=[np.percentile(r[(np.vstack(ei)[:,0]>=ix[j])&(np.vstack(ei)[:,0]<ix[j+1])&(L0>1)&(q[np.vstack(ei)[:,0],2]<d[str(i)+'a'][-1]+130)],[95,100]).round(3).tolist()for j in (0,1)]
 print(i,ld.tolist(),ed,flush=True)
def fit(u):
 X=u.reshape(-1,3)
 v=AB@X+ap;l=L(v)+1.e-7
 ratio=(C@l)/ls;err=(ratio-target)
 weight=np.where(isv,4250.,np.where(err>0,5800.,1090.))
 a=weight*err;cost=err@a
 g=AB.T@(v*((C.T@(a/ls))/l)[:,None])
 t=EB@X;r=t+R;lr=L(r)+1.e-7;er=lr-L0
 w=.018*wi/(L0+2)
 q=.014*wi/(L(R)+1)
 cost+=w@(er**2)+q@(L(t)**2);g+=EB.T@((er*w/lr)[:,None]*r+q[:,None]*t)
 shift=B@X;k=W*shift
 cost+=np.sum(shift*k)+.00013*(u@u);g+=B.T@k+.00013*X
 return cost,2*g.ravel()
if __name__=='__main__':
 res=minimize(fit,np.zeros(B.shape[1]*3),method='L-BFGS-B',jac=True,options={'maxiter':120})
 guess=np.zeros((4,N,3))
 guess[0]=B@res.x.reshape(-1,3)
 for i in [136,140,143,144,146,150,154,160,165,167,168,169]:check(guess,i)
 np.save(T/'guide.npy',guess)
 h=get(guess);print(len(h),np.unique(h[:,0],return_counts=True))

