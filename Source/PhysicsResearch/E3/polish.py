"""Dense unilateral projection with a sequence metric. Keep N and first candidate intact."""
from arm import *
from scipy.optimize import minimize
def project(a,q0):
 if not q0.any():return q0
 n=a.n;D=np.kron(a.D1,eye(3));DD=np.kron(a.D2,eye(3))
 q=q0.copy()
 # penalize only positional shifts from the first optimizer while additionally
 # regularizing the time derivatives of the correction to the original stream.
 base=np.kron(eye(n)+a.D1.T@a.D1*5+a.D2.T@a.D2*26,eye(7))*135**2
 E0,W0,*_=a.fk(q)
 ids=np.arange(n*7).reshape(n,7)
 threshold=.9 if a.support else 1.8
 for step in range(6):
  E,W,C,J,jac,g=a.fk(q)
  X,data=a.contact(q,False)
  gap=data[:,:,0]
  H=base.copy();b=base@(q0-q).ravel()
  def add(j,v,k):
   nonlocal H,b
   H+=k*k*(j.T@j);b+=k*k*(j.T@v.ravel())
  M=block_diag(*J)
  add(M,W0-W,.85)
  add(D@M,-a.D1@(W-a.W),1.1)
  add(DD@M,-a.D2@(W-a.W),3.4)
  if a.support:
   p=W+mv(C,a.palm);T=block_diag(*a.tan)
   add(T@D@block_diag(*jac(p)),T@(a.vel-a.D1@p).ravel(),6.)
  # Choose a collection of spatially distinct active features; protect all
  # of them at once to avoid replacing a thumb contact by a pinky contact.
  rhs=[];mat=[]
  for i in range(n):
   used=[]
   for k in np.argsort(gap[i]):
    if gap[i,k]>threshold+5 or len(used)>=15:break
    p=X[i,k];v=data[i,k,1:4]
    if used and np.min(np.sum((np.array(used)-p)**2,1))<7**2:continue
    used.append(p)
    Jk=np.r_[np.cross(p-a.S[i],v)@g[0][i],np.cross(p-E[i],v)@g[1][i],np.cross(p-W[i],v)@g[2][i]]
    r=np.zeros(7*n);r[ids[i]]=Jk
    mat.append(r);rhs.append(threshold-gap[i,k])
  if not mat:break
  G=np.stack(mat);rhs=np.array(rhs)
  K=solve(H,np.column_stack([b,G.T]),assume_a='pos')
  d0=K[:,0];L=K[:,1:]
  # Nonnegative dual for G*step >= desired-current. Tiny compliance.
  A=G@L+eye(len(G))*.00015;v=G@d0-rhs
  def fun(lam):
   grad=A@lam+v
   return .5*lam@(grad+v),grad
  sol=minimize(fun,np.zeros(len(v)),jac=True,bounds=[(0,None)]*len(v),method='L-BFGS-B',options={'maxiter':400,'ftol':1e-12,'gtol':1e-7})
  d=(d0+L@sol.x).reshape(n,7)
  q=a.limit(q+.86*cliplen(d,.08))
  if norm(d,axis=1).max()<.00008:break
 return q
def run():
 out=P/'ik';out.mkdir()
 origin=refs()
 rows=[];t0=time.perf_counter()
 for c in ['rise','seat','wrist']:
  record=np.load(P/'test1'/(c+'.npz'));states=[];Q=[]
  for i,(lo,hi,phase) in enumerate(windows[c]):
   t1=time.perf_counter()
   fr=span(lo,hi);orig=motion(c)[fr-1]
   x=body(orig);obs=[obstacle(v)for v in x];result=orig.copy();qq=[]
   for s in (0,1):
    a=Arm(orig,s,x,obs,phase)
    q=project(a,record['angles'][i,s])
    result=retarget(result,q,s);qq.append(q)
   sec=time.perf_counter()-t1
   states.append(result);Q.append(qq)
   Y=body(result);S=[obstacle(v)for v in Y]
   for s in (0,1):
    j=41+s*27;d=query_seq(S,Y[:,fingers(s)])[:,:,0].min(1)
    e=norm(result[:,j,4:]-orig[:,j,4:],axis=1)*1000
    for n in range(margin,len(fr)-margin):
     rows.append(dict(clip=c,frame=fr[n],side='LR'[s],phase=phase,min_gap_mm=d[n],shift_mm=e[n],time_s=sec))
    print(c,lo,s,'min gap and peak shift',round(min(d[3:-3]),3),round(max(e[3:-3]),2),flush=True)
  np.savez_compressed(out/(c+'.npz'),padded=np.stack(states),angles=np.stack(Q))
 assert refs()==origin
 table(out/'ik.csv',rows)
 log(out/'run.json',dict(time_s=time.perf_counter()-t0,sha=sha(P/'polish.py')))
if __name__=='__main__':run()
