from pathlib import Path
from measure import *
from scipy import sparse as sp
from scipy.optimize import minimize
import time,sys
T=Path(__file__).resolve().parents[1]/'Temp'
with np.load(T/'solve.npz')as z:d=dict(z)
ix=d['ix'];N=ix[7]
rest=d['0p'];orig=d['160p'];p=orig[:N]
x,y,z=(p-[0,133.82712,626.496]).T
def s(x,a,b):
 t=np.clip((x-a)/(b-a),0,1)
 return t*t*(3-2*t)
def basis():
 # shared tensor quadratic splines with 55 mm pitch
 coord=(p-[0,133.82712,626.496])/[55,57,48];j=np.rint(coord).astype(int);r=coord-j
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
 B=sp.diags(s(z,218,88))@B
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
target=np.where(isv,1.,1.035)
prior=s(abs(x),150,58)*s(y,-98,-10)
# preserve rear fit, anterior clearance, support at the seat
W=.00022+np.column_stack([prior*.002,prior*.11,prior*.025+.09*s(z,-73,-107)])
Q=B.T@sp.diags(np.mean(W,axis=1))@B
print('dof',B.shape,flush=True)
def fit(u,info=False):
 X=u.reshape(-1,3)
 v=AB@X+ap;l=L(v)+1.e-7
 ratio=(C@l)/ls;err=(ratio-target)
 weight=np.where(isv,530.,np.where(err>0,2350.,580.))
 a=weight*err
 cost=err@a
 g=AB.T@(v*((C.T@(a/ls))/l)[:,None])
 t=EB@X;r=t+R;lr=L(r)+1.e-7;er=lr-L0
 w=.029*wi/(L0+2)
 q=.008*wi/(L(R)+1)
 cost+=w@(er**2)+q@(L(t)**2);g+=EB.T@((er*w/lr)[:,None]*r+q[:,None]*t)
 shift=B@X
 k=W*shift
 cost+=np.sum(shift*k)+.00010*(u@u);g+=B.T@k+.00010*X
 if info:
  for a in ['Dress_V','Dress_H','0940_V','0940_H']:
   h=np.array([n.startswith(a)for n in names])
   print(a,np.round([ls[h]@ratio[h]/ls[h].sum(),ratio[h].min(),ratio[h].max()],3))
  print('shift',shift.min(0).round(),shift.max(0).round(),'cost',cost,flush=True)
 return cost,2*g.ravel()
def run():
 u=np.zeros(B.shape[1]*3);fit(u,True)
 res=minimize(fit,u,method='L-BFGS-B',jac=True,options={'maxiter':170,'ftol':1e-8})
 fit(res.x,True)
 off=B@res.x.reshape(-1,3)
 np.save(T/'free.npy',off)
 for a in (.0,.4,.8,1.):
  h=get(a*off);print(a,len(h),np.unique(h[:,0],return_counts=True),flush=True)
if __name__=='__main__':run()
